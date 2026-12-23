from dotenv import load_dotenv
from e2b import CommandExitException, Sandbox, TimeoutException

load_dotenv()
TEMPLATE = "code-verifier"


def run_tests(code: str, tests: str, timeout: int = 60) -> dict:
    try:
        with Sandbox.create(template=TEMPLATE, timeout=timeout + 30,
                            allow_internet_access=False) as sandbox:
            sandbox.files.write("/home/user/project/solution.py", code)
            sandbox.files.write("/home/user/project/test_solution.py", tests)
            try:
                result = sandbox.commands.run(
                    "cd /home/user/project && python -m pytest -q -p no:cacheprovider .",
                    timeout=timeout,
                )
            except CommandExitException as error:
                result = error
    except TimeoutException:
        return {"status": "TIMEOUT", "exit_code": None, "output": ""}
    except Exception as error:
        print(f"Sandbox error: {error}")
        return {"status": "ERROR", "exit_code": None, "output": "Sandbox is unavailable."}

    status = {0: "PASS", 1: "FAIL"}.get(result.exit_code, "ERROR")
    output = (result.stdout + result.stderr)[-4000:]
    return {"status": status, "exit_code": result.exit_code, "output": output}


if __name__ == "__main__":
    tests = "from solution import divide\n\ndef test_decimal():\n    assert divide(5, 2) == 2.5\n"
    for label, op in [("GOOD", "/"), ("BUGGY", "//")]:
        result = run_tests(f"def divide(a, b):\n    return a {op} b\n", tests)
        print(label, result["status"])
