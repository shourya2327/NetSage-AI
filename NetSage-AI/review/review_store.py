from pathlib import Path
from datetime import datetime
import pandas as pd

LOG = Path(__file__).resolve().parents[1] / "data" / "review_log.csv"
COLUMNS = ["timestamp","case_id","ai_diagnosis","human_decision","corrected_diagnosis","reason"]

def save_review(case_id, ai_diagnosis, decision, corrected="", reason=""):
    row = pd.DataFrame([{
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "case_id": case_id,
        "ai_diagnosis": ai_diagnosis,
        "human_decision": decision,
        "corrected_diagnosis": corrected,
        "reason": reason
    }])
    if LOG.exists():
        old = pd.read_csv(LOG)
        out = pd.concat([old, row], ignore_index=True)
    else:
        out = row
    out.to_csv(LOG, index=False)

def load_reviews():
    if not LOG.exists():
        return pd.DataFrame(columns=COLUMNS)
    return pd.read_csv(LOG)
