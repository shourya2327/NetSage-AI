from pathlib import Path
import pandas as pd
from checker.rule_engine import check_case
from ai.diagnosis import ai_diagnose

ROOT = Path(__file__).resolve().parent
cases = pd.read_csv(ROOT / "data" / "cases.csv")

if __name__ == "__main__":
    case = cases.iloc[0].to_dict()
    print("CASE:", case["case_id"])
    print("RULE CHECK:", check_case(case))
    diagnosis, source = ai_diagnose(case)
    print("AI SOURCE:", source)
    print("DIAGNOSIS:", diagnosis)
