import ast

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()
llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0)


def review_code(code: str) -> str:
    try:
        ast.parse(code)
        syntax = "Python checked this code: syntax and indentation are VALID. Do not report them."
    except SyntaxError as error:
        syntax = f"Python found a syntax error on line {error.lineno}: {error.msg}"

    prompt = f"""Review this Python code for logic errors, runtime errors, edge cases and readability.
Keep it short.

{syntax}

```python
{code}
```
"""
    return llm.invoke(prompt).content
