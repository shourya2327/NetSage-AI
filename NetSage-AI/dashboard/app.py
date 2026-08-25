import os
import sys
from pathlib import Path
import pandas as pd
import streamlit as st
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from checker.rule_engine import check_case
from ai.diagnosis import ai_diagnose
from review.review_store import save_review, load_reviews

load_dotenv(ROOT / ".env")

st.set_page_config(page_title="NetSage AI", page_icon="🌐", layout="wide")

@st.cache_data
def load_cases():
    return pd.read_csv(ROOT / "data" / "cases.csv")

cases = load_cases()
reviews = load_reviews()

st.sidebar.title("🌐 NetSage AI")
page = st.sidebar.radio("Navigation", ["Dashboard", "Troubleshoot", "Human Review", "Responsible AI"])

if page == "Dashboard":
    st.title("🌐 NetSage AI")
    st.subheader("AI-Assisted Cisco Network Troubleshooting")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Cases", len(cases))
    c2.metric("Categories", cases["category"].nunique())
    accepted = int((reviews["human_decision"] == "Accepted").sum()) if not reviews.empty else 0
    corrected = int((reviews["human_decision"].isin(["Edited","Rejected"])).sum()) if not reviews.empty else 0
    c3.metric("Accepted", accepted)
    c4.metric("AI Corrections", corrected)

    st.markdown("### Case coverage")
    st.bar_chart(cases["category"].value_counts())

    if not reviews.empty:
        st.markdown("### Human review outcomes")
        st.bar_chart(reviews["human_decision"].value_counts())
    else:
        st.info("No human reviews yet. Diagnose a case and review it.")

    st.markdown("### Safety principle")
    st.warning("AI recommendations never become an accepted fix automatically. A human must Accept, Edit, or Reject every diagnosis.")

elif page == "Troubleshoot":
    st.title("🔍 Troubleshoot a Network Case")
    selected = st.selectbox("Select a lab case", cases["case_id"].tolist())
    case = cases[cases["case_id"] == selected].iloc[0].to_dict()

    st.markdown(f"### {case['case_id']} — {case['category']} — {case['severity']}")
    st.write("**Symptom:**", case["symptom"])
    st.write("**Topology:**", case["topology"])

    with st.expander("Show-command evidence", expanded=True):
        st.code(case["show_output"], language="text")

    if st.button("🤖 Analyze Case", type="primary"):
        with st.spinner("Running deterministic checks + AI diagnosis..."):
            rules = check_case(case)
            diagnosis, source = ai_diagnose(case)

        st.session_state["last_case"] = case
        st.session_state["last_rules"] = rules
        st.session_state["last_diagnosis"] = diagnosis
        st.session_state["last_source"] = source

    if "last_diagnosis" in st.session_state and st.session_state.get("last_case", {}).get("case_id") == selected:
        diagnosis = st.session_state["last_diagnosis"]
        rules = st.session_state["last_rules"]

        st.markdown("## AI Diagnosis")
        a, b = st.columns(2)
        a.metric("Confidence", f"{float(diagnosis.get('confidence',0))*100:.0f}%")
        b.metric("AI Source", st.session_state["last_source"].upper())

        st.write("**Root cause:**", diagnosis.get("root_cause"))
        st.write("**OSI layer:**", diagnosis.get("osi_layer"))
        st.write("**Next command:**")
        st.code(diagnosis.get("next_command", ""), language="text")

        st.write("**Evidence:**")
        for item in diagnosis.get("evidence", []):
            st.write("•", item)

        st.write("**Recommended fix:**")
        for step in diagnosis.get("fix_steps", []):
            st.write("•", step)

        st.write("**Rule checker:**")
        if rules["findings"]:
            for f in rules["findings"]:
                st.error(f["finding"])
        else:
            st.success("No deterministic rule conflict found.")

        st.markdown("---")
        st.subheader("👨‍💻 Human Review")
        decision = st.radio("Decision", ["Accepted", "Edited", "Rejected"], horizontal=True)
        corrected = ""
        reason = ""

        if decision != "Accepted":
            corrected = st.text_area("Corrected diagnosis")
            reason = st.text_area("Why was the AI diagnosis changed/rejected?")

        if st.button("Save Human Review"):
            save_review(
                case["case_id"],
                diagnosis.get("root_cause", ""),
                decision,
                corrected,
                reason
            )
            st.success("Human review saved. The decision is now part of the Responsible AI log.")
            st.rerun()

elif page == "Human Review":
    st.title("👨‍💻 Human Review Log")
    reviews = load_reviews()
    if reviews.empty:
        st.info("No reviews have been recorded yet.")
    else:
        st.dataframe(reviews, use_container_width=True)

elif page == "Responsible AI":
    st.title("🛡️ Responsible AI")
    reviews = load_reviews()

    st.markdown("### Human oversight policy")
    st.write("NetSage AI only recommends. A human reviewer is responsible for accepting, editing, or rejecting every diagnosis.")

    if reviews.empty:
        st.info("Add reviews from the Troubleshoot page.")
    else:
        total = len(reviews)
        corrected = int((reviews["human_decision"].isin(["Edited","Rejected"])).sum())
        agreement = int((reviews["human_decision"] == "Accepted").sum())
        x, y, z = st.columns(3)
        x.metric("Reviewed", total)
        y.metric("Accepted", agreement)
        z.metric("Corrected", corrected)

        st.markdown("### Corrected AI responses")
        corrected_df = reviews[reviews["human_decision"].isin(["Edited","Rejected"])]
        if corrected_df.empty:
            st.info("No corrected cases yet. For the project requirement, document at least 5.")
        else:
            st.dataframe(corrected_df, use_container_width=True)

        st.markdown("### Requirement check")
        if corrected >= 5:
            st.success("At least 5 corrected AI responses documented.")
        else:
            st.warning(f"{corrected}/5 corrected cases documented.")
