import hashlib
import hmac
import os
import secrets
import time

import psycopg
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

load_dotenv()
router = APIRouter(prefix="/auth")
bearer = HTTPBearer(auto_error=False)


def database():
    return psycopg.connect(os.environ["DATABASE_URL"], prepare_threshold=None)


with database() as db:
    db.execute("CREATE TABLE IF NOT EXISTS users (id SERIAL PRIMARY KEY, email TEXT UNIQUE, salt BYTEA, password BYTEA)")
    db.execute("CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, user_id INTEGER, expires BIGINT)")
    db.execute("CREATE TABLE IF NOT EXISTS runs (user_id INTEGER, created BIGINT)")


class Credentials(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=8, max_length=128)


def hash_password(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)


def digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def new_session(db, user_id: int) -> dict:
    token = secrets.token_urlsafe(32)
    db.execute("INSERT INTO sessions VALUES (%s, %s, %s)", (digest(token), user_id, int(time.time()) + 86400))
    return {"token": token}


@router.post("/signup")
def signup(data: Credentials):
    email = data.email.strip().lower()
    if "@" not in email:
        raise HTTPException(400, "Enter a valid email")
    salt = secrets.token_bytes(16)
    try:
        with database() as db:
            row = db.execute(
                "INSERT INTO users (email, salt, password) VALUES (%s, %s, %s) RETURNING id",
                (email, salt, hash_password(data.password, salt)),
            ).fetchone()
            return new_session(db, row[0])
    except psycopg.errors.UniqueViolation:
        raise HTTPException(409, "This email is already registered")


@router.post("/login")
def login(data: Credentials):
    with database() as db:
        row = db.execute("SELECT id, salt, password FROM users WHERE email = %s", (data.email.strip().lower(),)).fetchone()
        if not row or not hmac.compare_digest(row[2], hash_password(data.password, row[1])):
            raise HTTPException(401, "Wrong email or password")
        return new_session(db, row[0])


def current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer)) -> int:
    if credentials:
        with database() as db:
            row = db.execute(
                "SELECT user_id FROM sessions WHERE token = %s AND expires > %s",
                (digest(credentials.credentials), int(time.time())),
            ).fetchone()
        if row:
            return row[0]
    raise HTTPException(401, "Please log in")


def limited_user(user_id: int = Depends(current_user)) -> int:
    since = int(time.time()) - 86400
    with database() as db:
        mine, total = db.execute(
            "SELECT COUNT(*) FILTER (WHERE user_id = %s), COUNT(*) FROM runs WHERE created > %s",
            (user_id, since),
        ).fetchone()
        if mine >= 5 or total >= 30:
            raise HTTPException(429, "Daily limit reached. Try again tomorrow.")
        db.execute("INSERT INTO runs VALUES (%s, %s)", (user_id, int(time.time())))
    return user_id
