import json
from prompts import SYSTEM_PROMPT, build_user_prompt

def build_messages(payload: dict):
    """
    Returns messages in a standard chat format used by most LLM APIs.
    """
    user_prompt = build_user_prompt(payload)
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]

def safe_payload(payload: dict) -> str:
    """
    Pretty JSON for readability (and less chance the model misreads values).
    """
    return json.dumps(payload, indent=2)
