import json
import os
from .prompt_builder import build_prompt

try:
    from openai import OpenAI
except Exception:
    OpenAI = None

def mock_diagnosis(case):
    return {
        "root_cause": case["expected_fault"],
        "osi_layer": case["osi_layer"],
        "confidence": 0.86,
        "evidence": [
            "Diagnosis matched against the supplied show-command evidence.",
            case["show_output"].splitlines()[0] if case["show_output"] else "No show output supplied."
        ],
        "next_command": case["expected_command"],
        "fix_steps": [case["expected_fix"], "Re-run the relevant show command and verify connectivity."],
        "alternative_causes": ["Verify endpoint configuration if the issue remains."]
    }

def ai_diagnose(case):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or OpenAI is None:
        return mock_diagnosis(case), "mock"

    client = OpenAI(api_key=api_key)
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    response = client.chat.completions.create(
        model=model,
        temperature=0,
        messages=[
            {"role": "system", "content": "You are a careful Cisco network troubleshooting assistant. Return JSON only."},
            {"role": "user", "content": build_prompt(case)}
        ],
        response_format={"type": "json_object"}
    )
    data = json.loads(response.choices[0].message.content)
    return data, "openai"
