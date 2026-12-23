import re


def extract_code(text: str) -> str:
    match = re.search(r"```(?:python)?[ \t]*\r?\n(.*?)```", text, re.DOTALL | re.IGNORECASE)
    return (match.group(1) if match else text).strip() + "\n"