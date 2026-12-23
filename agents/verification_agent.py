
from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0
)


def verify_fix(original_code: str, fix_report: str) -> str:

    response = llm.invoke(
        f"""
        You are a strict Python Verification Agent.

        Compare the original code with the proposed fix.

        Check:
        1. Were the original bugs fixed?
        2. Was functionality preserved?
        3. Were new bugs introduced?
        4. What tests are still needed?

        Give a detailed explanation.

        Select exactly ONE final verdict:

        PASS:
        No known issues remain in static review.

        FAIL:
        A specific issue remains or a new bug exists.

        NEEDS TESTING:
        Static review is insufficient to establish correctness.

        IMPORTANT:
        - Do not claim tests were executed.
        - Do not use PASS just because code looks correct.
        - Your final line MUST use exactly this format:

        VERDICT: PASS

        OR

        VERDICT: FAIL

        OR

        VERDICT: NEEDS TESTING

        Original code:
        {original_code}

        Proposed fix report:
        {fix_report}
        """
    )

    return response.content
