# AI Code Verifier

A multi-agent platform that reviews Python code, finds bugs, writes tests, suggests a fix and runs the tests against that fix inside a Docker sandbox.

## How it works

```mermaid
flowchart LR
    A[Code] --> B[Reviewer] --> C[Bug Detector] --> D[Test Generator] --> E[Fix Agent] --> F[Docker Tests]
    F -->|FAIL, up to 2 retries| E
    F --> G[Verdict and report]
```

## Features
- LangGraph workflow with conditional retries
- Tests run in an isolated container (no network, memory, CPU and time limits)
- FastAPI backend and React (Vite) frontend
- Sign up and login (SQLite, hashed passwords)

## Tech stack
Python 3.10, LangGraph, LangChain Groq, FastAPI, React, Docker, pytest, SQLite

## Run locally
Requirements: Python 3.10, Node.js, Docker Desktop and a Groq API key.

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create a `.env` file containing `GROQ_API_KEY=your_key`, then:

```powershell
docker build -t code-verifier-sandbox sandbox
uvicorn api:api --reload
```

In a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## Limitations
- A PASS only means the AI-generated tests passed; it is not proof of correctness.
- Runs locally; it is not hardened for public deployment.

## Screenshots

![Login](screenshots/login.png)

![Code editor](screenshots/code.png)

![Verification result](screenshots/result.png)
