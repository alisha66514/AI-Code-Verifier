from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0
)


def detect_bugs(code: str) -> str:

    response = llm.invoke(
        f"""
        You are a Python Bug Detection Agent.

        Analyze the following Python code.

        Identify:
        1. Logical bugs
        2. Runtime errors
        3. Edge cases

        For each bug provide:
        - Bug name
        - Severity (Low, Medium, High)
        - Reason
        - Suggested fix

        Do not execute the code.
        Do not invent bugs.

        Python code:
        {code}
        """
    )

    return response.content