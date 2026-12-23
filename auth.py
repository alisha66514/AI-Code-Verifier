import hashlib
import hmac
import secrets
import sqlite3
import time
from contextlib import contextmanager

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

DB = "users.db"
router = APIRouter(prefix="/auth")
bearer = HTTPBearer(auto_error=False)


@contextmanager
def database():
    connection = sqlite3.connect(DB)
    try:
        with connection:
            yield connection
    finally:
        connection.close()


with database() as db:
    db.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, email TEXT UNIQUE, salt BLOB, password BLOB)")
    db.execute("CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, user_id INTEGER, expires INTEGER)")


class Credentials(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=8, max_length=128)


def hash_password(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)


def digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def new_session(db, user_id: int) -> dict:
    token = secrets.token_urlsafe(32)
    db.execute("INSERT INTO sessions VALUES (?, ?, ?)", (digest(token), user_id, int(time.time()) + 86400))
    return {"token": token}


@router.post("/signup")
def signup(data: Credentials):
    email = data.email.strip().lower()
    if "@" not in email:
        raise HTTPException(400, "Enter a valid email")
    salt = secrets.token_bytes(16)
    try:
        with database() as db:
            cursor = db.execute(
                "INSERT INTO users (email, salt, password) VALUES (?, ?, ?)",
                (email, salt, hash_password(data.password, salt)),
            )
            return new_session(db, cursor.lastrowid)
    except sqlite3.IntegrityError:
        raise HTTPException(409, "This email is already registered")


@router.post("/login")
def login(data: Credentials):
    with database() as db:
        row = db.execute("SELECT id, salt, password FROM users WHERE email = ?", (data.email.strip().lower(),)).fetchone()
        if not row or not hmac.compare_digest(row[2], hash_password(data.password, row[1])):
            raise HTTPException(401, "Wrong email or password")
        return new_session(db, row[0])


def current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer)) -> int:
    if credentials:
        with database() as db:
            row = db.execute(
                "SELECT user_id FROM sessions WHERE token = ? AND expires > ?",
                (digest(credentials.credentials), int(time.time())),
            ).fetchone()
        if row:
            return row[0]
    raise HTTPException(401, "Please log in")