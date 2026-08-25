# NetSage AI

AI-assisted Cisco-style network troubleshooting with deterministic rule checks and mandatory human review.

## Features
- 30 built-in Packet Tracer-style troubleshooting cases
- VLAN, routing, DHCP, DNS, ACL, NAT and wireless scenarios
- Deterministic Python rule checker
- Optional OpenAI-compatible AI diagnosis
- Mock AI fallback when no API key is configured
- Structured diagnosis: root cause, OSI layer, confidence, evidence, next command, fix steps
- Human review: Accept / Edit / Reject
- Responsible AI log with corrected cases
- Streamlit dashboard

## Run

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env
streamlit run dashboard/app.py
```

If `OPENAI_API_KEY` is empty, the app uses a deterministic mock diagnosis engine so the project works without an API key.

## Project structure

- `data/cases.csv` - 30 cases
- `ai/diagnosis.py` - AI/mock diagnosis
- `checker/rule_engine.py` - deterministic checks
- `review/review_store.py` - human review persistence
- `dashboard/app.py` - Streamlit UI
