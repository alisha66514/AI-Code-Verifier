from dotenv import load_dotenv
from langchain_groq import ChatGroq

from agents.code_utils import extract_code

load_dotenv()
llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0)


def suggest_fix(code: str, feedback: str = "") -> str:
    prompt = f"""Fix the bugs in this Python code.

Rules:
- Return the COMPLETE corrected module as one python code block.
- Keep the same function and class names.
- If test feedback is given, fix the cause. Do not hardcode test values.

Original code:
{code}

Previous attempt and test feedback:
{feedback or "None"}
"""
    return extract_code(llm.invoke(prompt).content)