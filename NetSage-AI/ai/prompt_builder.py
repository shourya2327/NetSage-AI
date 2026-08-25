import json

def build_prompt(case):
    return f"""
You are NetSage AI, a Cisco network troubleshooting assistant.

Analyze only the supplied symptom, topology and show-command evidence.
Do not invent facts. If evidence is insufficient, say so and recommend a command.

Return ONLY valid JSON:
{{
  "root_cause": "string",
  "osi_layer": "string",
  "confidence": 0.0,
  "evidence": ["string"],
  "next_command": "string",
  "fix_steps": ["string"],
  "alternative_causes": ["string"]
}}

SYMPTOM:
{case["symptom"]}

TOPOLOGY:
{case["topology"]}

SHOW OUTPUT:
{case["show_output"]}
""".strip()
