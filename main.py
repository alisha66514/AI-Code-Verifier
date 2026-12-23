from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from agents.reviewer import review_code
from agents.bug_detector import detect_bugs
from agents.test_generator import generate_tests
from agents.fix_agent import suggest_fix
from sandbox.runner import run_tests


class AgentState(TypedDict):
    code: str
    review: str
    bugs: str
    tests: str
    fix: str
    verdict: str
    test_output: str
    feedback: str
    retry_count: int
    max_retries: int


def reviewer_node(state: AgentState):
    print("\n[1/5] Reviewer Agent Running...")
    return {"review": review_code(state["code"])}


def bug_detector_node(state: AgentState):
    print("\n[2/5] Bug Detector Agent Running...")
    return {"bugs": detect_bugs(state["code"])}


def test_generator_node(state: AgentState):
    print("\n[3/5] Test Generator Agent Running...")
    return {"tests": generate_tests(state["code"])}


def fix_agent_node(state: AgentState):
    print("\n[4/5] Fix Agent Running...")
    return {"fix": suggest_fix(state["code"], state["feedback"])}


def verification_node(state: AgentState):
    print("\n[5/5] Running tests in Docker sandbox...")
    result = run_tests(state["fix"], state["tests"])
    status, output = result["status"], result["output"]
    verdict = status if status in ("PASS", "FAIL") else "NEEDS TESTING"
    print(f"Test status: {status}")

    return {
        "verdict": verdict,
        "test_output": output,
        "feedback": f"Code:\n{state['fix']}\nTest status: {status}\n{output}",
    }


def prepare_retry_node(state: AgentState):
    count = state["retry_count"] + 1
    print(f"\nRetry Attempt: {count}")
    return {"retry_count": count}


def route_after_verification(state: AgentState):
    if state["verdict"] == "FAIL" and state["retry_count"] < state["max_retries"]:
        return "retry"
    return "end"

workflow = StateGraph(AgentState)
workflow.add_node("reviewer", reviewer_node)
workflow.add_node("bug_detector", bug_detector_node)
workflow.add_node("test_generator", test_generator_node)
workflow.add_node("fix_agent", fix_agent_node)
workflow.add_node("verification", verification_node)
workflow.add_node("prepare_retry", prepare_retry_node)

workflow.add_edge(START, "reviewer")
workflow.add_edge("reviewer", "bug_detector")
workflow.add_edge("bug_detector", "test_generator")
workflow.add_edge("test_generator", "fix_agent")
workflow.add_edge("fix_agent", "verification")
workflow.add_conditional_edges(
    "verification",
    route_after_verification,
    {"retry": "prepare_retry", "end": END},
)
workflow.add_edge("prepare_retry", "fix_agent")

app = workflow.compile()


if __name__ == "__main__":
    print("===== AI Code Verification Platform =====")
    print("Paste your Python code. Type END when finished.\n")

    lines = []
    while (line := input()).strip() != "END":
        lines.append(line)
    code = "\n".join(lines)

    if not code.strip():
        print("No code entered.")
    else:
        result = app.invoke({
            "code": code, "review": "", "bugs": "", "tests": "", "fix": "",
            "verdict": "", "test_output": "", "feedback": "",
            "retry_count": 0, "max_retries": 2,
        })

        for title, key in [
            ("REVIEW REPORT", "review"), ("BUG REPORT", "bugs"),
            ("TEST CASES", "tests"), ("FIXED CODE", "fix"),
            ("TEST OUTPUT", "test_output"),
        ]:
            print(f"\n===== {title} =====")
            print(result[key])

        print(f"\nVERDICT: {result['verdict']}")
        print("Total Retries:", result["retry_count"])