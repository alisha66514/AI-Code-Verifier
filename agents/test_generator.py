from dotenv import load_dotenv
from langchain_groq import ChatGroq

from agents.code_utils import extract_code

load_dotenv()
llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0)


def generate_tests(code: str) -> str:
    prompt = f"""Write pytest tests for the Python code below.

Rules:
- The code is saved as solution.py. Import from it: from solution import ...
- Test the INTENDED behaviour (names, docstrings), even if the current code is buggy.
- Do not copy or redefine the code under test.
- No network, no file writes, only pytest and the standard library.
- Do not guess behaviour that the code gives no hint about.
- Return only one python code block.

Code:
{code}
"""
    return extract_code(llm.invoke(prompt).content)