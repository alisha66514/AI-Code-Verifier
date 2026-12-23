import subprocess
import tempfile
import uuid
from pathlib import Path

IMAGE = "code-verifier-sandbox"


def run_tests(code: str, tests: str, timeout: int = 60) -> dict:
    if subprocess.run(["docker", "info"], capture_output=True).returncode != 0:
        return {"status": "ERROR", "exit_code": None,
                "output": "Docker is not running. Start Docker Desktop and try again."}

    name = f"verify-{uuid.uuid4().hex[:8]}"

    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, "solution.py").write_text(code, encoding="utf-8")
        Path(tmp, "test_solution.py").write_text(tests, encoding="utf-8")

        command = [
            "docker", "run", "--rm", "--name", name,
            "--network", "none",
            "--memory", "256m", "--memory-swap", "256m",
            "--cpus", "1",
            "--pids-limit", "64",
            "--read-only", "--tmpfs", "/tmp",
            "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges",
            "-e", "PYTHONDONTWRITEBYTECODE=1",
            "-v", f"{tmp}:/work:ro",
            IMAGE,
            "python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "/work",
        ]

        try:
            result = subprocess.run(
                command, capture_output=True, text=True,
                encoding="utf-8", errors="replace", timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "kill", name], capture_output=True)
            return {"status": "TIMEOUT", "exit_code": None, "output": ""}

    status = {0: "PASS", 1: "FAIL"}.get(result.returncode, "ERROR")
    output = (result.stdout + result.stderr)[-4000:]
    return {"status": status, "exit_code": result.returncode, "output": output}
