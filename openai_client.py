import os
from openai import OpenAI

def explain_with_openai(system_prompt: str, user_prompt: str, model: str = "gpt-4.1") -> str:
    """
    Calls OpenAI to generate a KPI explanation.
    The model must only explain using provided numbers.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY not found. Set it in PowerShell before running."
        )

    client = OpenAI()

    response = client.responses.create(
        model=model,
        input=[
            {"role": "developer", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )

    return response.output_text
