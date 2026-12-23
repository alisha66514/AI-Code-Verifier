
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from agents.reviewer import review_code
from agents.bug_detector import detect_bugs
from agents.test_generator import generate_tests
from agents.fix_agent import suggest_fix
from agents.verification_agent import verify_fix


# 1. Shared workflow state
class CodeReviewState(TypedDict):
    code: str
    review_report: str
    bug_report: str
    test_report: str
    fix_report: str
    verification_report: str


# 2. Reviewer Agent node
def reviewer_node(state: CodeReviewState):
    result = review_code(state["code"])

    return {
        "review_report": result
    }


# 3. Bug Detector node
def bug_detector_node(state: CodeReviewState):
    result = detect_bugs(state["code"])

    return {
        "bug_report": result
    }


# 4. Test Generator node
def test_generator_node(state: CodeReviewState):
    result = generate_tests(state["code"])

    return {
        "test_report": result
    }


# 5. Fix Suggestion node
def fix_agent_node(state: CodeReviewState):
    result = suggest_fix(state["code"])

    return {
        "fix_report": result
    }


# 6. Verification node
def verification_node(state: CodeReviewState):
    result = verify_fix(
        state["code"],
        state["fix_report"]
    )

    return {
        "verification_report": result
    }


# 7. Build LangGraph workflow
builder = StateGraph(CodeReviewState)

builder.add_node("reviewer", reviewer_node)
builder.add_node("bug_detector", bug_detector_node)
builder.add_node("test_generator", test_generator_node)
builder.add_node("fix_agent", fix_agent_node)
builder.add_node("verification", verification_node)


# 8. Connect agents
builder.add_edge(START, "reviewer")
builder.add_edge("reviewer", "bug_detector")
builder.add_edge("bug_detector", "test_generator")
builder.add_edge("test_generator", "fix_agent")
builder.add_edge("fix_agent", "verification")
builder.add_edge("verification", END)


# 9. Compile workflow
code_review_graph = builder.compile()


# 10. Function to run complete workflow
def run_code_review(code: str):

    initial_state = {
        "code": code,
        "review_report": "",
        "bug_report": "",
        "test_report": "",
        "fix_report": "",
        "verification_report": ""
    }

    result = code_review_graph.invoke(initial_state)

    return result
