from prompts import SYSTEM_PROMPT, build_user_prompt
from openai_client import explain_with_openai

payload = {
    "kpi_name": "revenue",
    "comparison_type": "WoW",
    "current_period": {"start": "2026-01-21", "end": "2026-01-27"},
    "previous_period": {"start": "2026-01-14", "end": "2026-01-20"},
    "current_total": 107652.96,
    "previous_total": 106352.98,
    "percent_change": 0.0122,
    "supporting_totals": {
        "orders_current": 2158,
        "sessions_current": 69978,
        "days_present_current": 7,
        "days_expected": 7
    },
    "uncertainty": {
        "status": "WARN",
        "reasons": [
            "Change is small (1.2%), may not be meaningful."
        ]
    },
    "filters": None
}

user_prompt = build_user_prompt(payload)

text = explain_with_openai(
    system_prompt=SYSTEM_PROMPT,
    user_prompt=user_prompt
)

print(text)
