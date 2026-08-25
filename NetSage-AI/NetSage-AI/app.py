import streamlit as st
import pandas as pd
import plotly.express as px
import os
from datetime import datetime
from rule_checker import run_rule_checker
from ai_diagnosis import diagnose_network

st.set_page_config(page_title="NetSage AI", page_icon="🌐", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
.stApp { background: linear-gradient(135deg, #081120, #101b33); }
.main-title { font-size: 52px; font-weight: 800; color: white; margin-bottom: 0; }
.subtitle { font-size: 18px; color: #aab6cf; margin-bottom: 25px; }
.section-title { color: white; font-size: 26px; font-weight: 700; }
.warning-box { background:#382d14; border:1px solid #d89f22; padding:15px; border-radius:12px; color:white; }
</style>
""", unsafe_allow_html=True)

BASE = os.path.dirname(os.path.abspath(__file__))
def path(name): return os.path.join(BASE, name)
CASES_FILE = path("cases.csv")
AI_RESULTS_FILE = path("ai_results.csv")
HUMAN_REVIEW_FILE = path("human_review.csv")
RESPONSIBLE_LOG_FILE = path("responsible_ai_log.csv")

def ensure(name, cols):
    if not os.path.exists(name):
        pd.DataFrame(columns=cols).to_csv(name, index=False)

ensure(AI_RESULTS_FILE, ["timestamp","case_id","root_cause","confidence","osi_layer","concept_tag"])
ensure(HUMAN_REVIEW_FILE, ["timestamp","case_id","ai_root_cause","human_status","final_root_cause","reviewer_comment"])
ensure(RESPONSIBLE_LOG_FILE, ["timestamp","case_id","ai_answer","human_correction","status","reason"])

@st.cache_data
def load_cases():
    return pd.read_csv(CASES_FILE)

cases_df = load_cases()

with st.sidebar:
    st.title("🌐 NetSage AI")
    st.caption("Cisco Network Troubleshooting Assistant")
    st.divider()
    page = st.radio("NAVIGATION", ["🏠 Home","🔍 Diagnose","📁 Cases","👨‍💻 Human Review","📊 Dashboard","🛡 AI Safety Log"])
    st.divider()
    st.caption("Human review is required before applying any fix.")

if page == "🏠 Home":
    st.markdown('<div class="main-title">🌐 NetSage AI</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">AI-Assisted Cisco Network Troubleshooting with Human Review</div>', unsafe_allow_html=True)
    c1,c2,c3,c4=st.columns(4)
    c1.metric("📁 Lab Cases", len(cases_df))
    c2.metric("🤖 AI Status","Ready")
    c3.metric("👨‍💻 Human Review","Required")
    c4.metric("🛡 Safety Mode","Active")
    st.divider()
    st.markdown('<div class="section-title">How It Works</div>', unsafe_allow_html=True)
    a,b,c,d=st.columns(4)
    a.info("### 1️⃣ Evidence\nCollect symptoms and show-command output.")
    b.info("### 2️⃣ Analyze\nRules and AI identify likely faults.")
    c.warning("### 3️⃣ Review\nAccept, edit, or reject the diagnosis.")
    d.success("### 4️⃣ Verify\nApply approved fix and test connectivity.")
    st.markdown('<div class="warning-box">⚠️ <b>Safety Rule:</b> NetSage AI never automatically applies configuration changes.</div>', unsafe_allow_html=True)

elif page == "🔍 Diagnose":
    st.title("🔍 Network Diagnosis")
    mode=st.radio("Input Mode",["Select Dataset Case","Manual Packet Tracer Input"],horizontal=True)
    if mode=="Select Dataset Case":
        cid=st.selectbox("Select Case",cases_df["case_id"].tolist())
        row=cases_df[cases_df["case_id"]==cid].iloc[0]
        case_id=cid
        symptom=st.text_area("🚨 Network Symptom",str(row["symptom"]))
        topology=st.text_area("🗺 Network Topology",str(row["topology_note"]))
        show_output=st.text_area("💻 Cisco Show Command Output",str(row["show_outputs"]),height=220)
    else:
        case_id=st.text_input("Case ID","MANUAL_CASE")
        symptom=st.text_area("🚨 Network Symptom")
        topology=st.text_area("🗺 Network Topology")
        show_output=st.text_area("💻 Cisco Show Command Output",height=220)
    if st.button("🚀 Analyze Network",use_container_width=True,type="primary"):
        if not symptom.strip() or not show_output.strip():
            st.error("Please enter the symptom and show-command output.")
        else:
            rules=run_rule_checker(show_output,symptom)
            diag=diagnose_network(symptom,topology,show_output,rules)
            st.session_state["current_case_id"]=case_id
            st.session_state["current_diagnosis"]=diag
            pd.DataFrame([{"timestamp":datetime.now(),"case_id":case_id,"root_cause":diag["root_cause"],"confidence":diag["confidence"],"osi_layer":diag["osi_layer"],"concept_tag":diag["concept_tag"]}]).to_csv(AI_RESULTS_FILE,mode="a",header=False,index=False)
            st.success("Analysis completed!")
    if "current_diagnosis" in st.session_state:
        d=st.session_state["current_diagnosis"]
        st.divider()
        c1,c2,c3,c4=st.columns(4)
        c1.metric("Confidence",f'{d["confidence"]}%')
        c2.metric("OSI Layer",d["osi_layer"])
        c3.metric("Concept",d["concept_tag"])
        c4.metric("Human Review","Required")
        st.error(f'### Likely Root Cause\n{d["root_cause"]}')
        left,right=st.columns(2)
        with left:
            st.subheader("🔎 Evidence")
            for x in d["evidence"]: st.info(x)
        with right:
            st.subheader("⌨ Next Commands")
            for x in d["next_commands"]: st.code(x)
        st.subheader("🔧 Suggested Fix")
        for i,x in enumerate(d["fix_steps"],1): st.write(f"**{i}.** {x}")
        st.warning("⚠️ HUMAN REVIEW REQUIRED — Do not automatically apply the fix.")

elif page == "📁 Cases":
    st.title("📁 Troubleshooting Case Dataset")
    st.metric("Total Cases",len(cases_df))
    q=st.text_input("Search Cases")
    df=cases_df if not q else cases_df[cases_df.astype(str).apply(lambda r:r.str.contains(q,case=False,na=False).any(),axis=1)]
    st.dataframe(df,use_container_width=True,height=500)
    st.download_button("⬇ Download Cases CSV",df.to_csv(index=False),"cases.csv","text/csv")

elif page == "👨‍💻 Human Review":
    st.title("👨‍💻 Human Review Center")
    if "current_diagnosis" not in st.session_state:
        st.info("First run a diagnosis from the Diagnose page.")
    else:
        d=st.session_state["current_diagnosis"]; cid=st.session_state["current_case_id"]
        st.info(d["root_cause"])
        status=st.radio("Reviewer Decision",["Accepted","Edited","Rejected"],horizontal=True)
        final=st.text_area("Final Human Diagnosis",d["root_cause"])
        note=st.text_area("Reviewer Notes")
        if st.button("💾 Save Human Review",type="primary",use_container_width=True):
            pd.DataFrame([{"timestamp":datetime.now(),"case_id":cid,"ai_root_cause":d["root_cause"],"human_status":status,"final_root_cause":final,"reviewer_comment":note}]).to_csv(HUMAN_REVIEW_FILE,mode="a",header=False,index=False)
            if status in ["Edited","Rejected"]:
                pd.DataFrame([{"timestamp":datetime.now(),"case_id":cid,"ai_answer":d["root_cause"],"human_correction":final,"status":status,"reason":note}]).to_csv(RESPONSIBLE_LOG_FILE,mode="a",header=False,index=False)
            st.success(f"Review saved: {status}")

elif page == "📊 Dashboard":
    st.title("📊 Analytics Dashboard")
    review=pd.read_csv(HUMAN_REVIEW_FILE)
    total=len(review); accepted=len(review[review["human_status"]=="Accepted"]) if total else 0
    agreement=accepted/total*100 if total else 0
    a,b,c=st.columns(3)
    a.metric("Total Cases",len(cases_df)); b.metric("Human Reviews",total); c.metric("AI Agreement Rate",f"{agreement:.1f}%")
    left,right=st.columns(2)
    with left:
        x=cases_df["concept_tag"].value_counts().reset_index(); x.columns=["Issue Type","Count"]
        st.plotly_chart(px.bar(x,x="Issue Type",y="Count",text="Count"),use_container_width=True)
    with right:
        x=cases_df["severity"].value_counts().reset_index(); x.columns=["Severity","Count"]
        st.plotly_chart(px.pie(x,names="Severity",values="Count",hole=.4),use_container_width=True)
    if total:
        x=review["human_status"].value_counts().reset_index(); x.columns=["Review Status","Count"]
        st.plotly_chart(px.bar(x,x="Review Status",y="Count",text="Count"),use_container_width=True)

else:
    st.title("🛡 Responsible AI Log")
    log=pd.read_csv(RESPONSIBLE_LOG_FILE); n=len(log)
    a,b=st.columns(2); a.metric("AI Corrections",n); b.metric("Required Minimum",5)
    if n>=5: st.success("Responsible AI requirement completed.")
    else: st.warning(f"You need {5-n} more AI corrections.")
    st.dataframe(log,use_container_width=True,height=500)
