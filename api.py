import os
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from auth import router, limited_user
from main import app as graph

api = FastAPI(title="AI Code Verification Platform")

api.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", os.getenv("FRONTEND_URL", "")],
    allow_methods=["*"],
    allow_headers=["*"],
)

api.include_router(router)


class VerifyRequest(BaseModel):
    code: str = Field(min_length=1, max_length=10_000)


@api.get("/health")
def health():
    return {"status": "ok"}


@api.post("/verify")
def verify(request: VerifyRequest, user_id: int = Depends(limited_user)):

    try:
        result = graph.invoke({
            "code": request.code, "review": "", "bugs": "", "tests": "",
            "fix": "", "verdict": "", "test_output": "", "feedback": "",
            "retry_count": 0, "max_retries": 2,
        })
    except Exception as error:
        print(f"Workflow error: {error}")
        raise HTTPException(status_code=502, detail="Verification workflow failed")

    keys = ["review", "bugs", "tests", "fix", "verdict", "test_output", "retry_count"]
    return {key: result[key] for key in keys}


