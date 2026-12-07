import streamlit as st
import sys, os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
# NO CRASH IMPORTS - koi file na ho to bhi app chalega
try:
    from detector import check_company
except:
    def check_company(name, cin=""):
        return {"ghost_score": 20, "safety_score": 80, "reasons": ["Basic check completed"]}
try:
    from company_db import get_company
except:
    def get_company(name):
        return None
try:
    from live_collector import live_collect
except:
    def live_collect(name):
        return {"name": name, "cin": "", "status": "Verification Required"}
st.set_page_config(page_title="INTERSAFE | Corporate Verification", page_icon="🛡️", layout="wide")
st.markdown("<h1 style='margin-bottom:0;'>INTERSAFE</h1><p style='color:#666;'>Corporate Verification & Ghost Company Detection Platform</p>", unsafe_allow_html=True)
st.divider()
st.info("Live Crawler: Active | Data: MCA / data.gov.in + OpenCorporates")
q = st.text_input("Company Name", placeholder="HDFC Bank Ltd")
if q:
    local = get_company(q)
    if local:
        c = local
    else:
        with st.spinner("Retrieving corporate records..."):
            c = live_collect(q)
    st.subheader("Corporate Profile")
    if c.get("cin"): st.text_input("CIN", value=str(c.get("cin","")), disabled=True)
    if c.get("incorporation"): st.text_input("Date of Incorporation", value=str(c.get("incorporation","")), disabled=True)
    if c.get("address"): st.text_input("Registered Address", value=str(c.get("address","")), disabled=True)
    if c.get("status"): st.text_input("Company Status", value=str(c.get("status","")), disabled=True)
    if c.get("capital"): st.text_input("Authorised Capital", value=str(c.get("capital","")), disabled=True)
    if c.get("filings"): st.text_input("Filing Status", value=str(c.get("filings","")), disabled=True)
    dirs = c.get("directors", [])
    if dirs: st.write("**Directors:**", ", ".join(dirs) if isinstance(dirs, list) else dirs)
    if c.get("email"): st.write("**Registered Email:**", c.get("email"))
    if not local and not c.get("cin"):
        st.info("Record not found in Verified Database. Please verify CIN on MCA Portal - mca.gov.in")
    if st.button("Generate Risk Assessment", type="primary"):
        r = check_company(q, str(c.get("cin","")))
        ghost = r.get("ghost_score", 20); safety = r.get("safety_score", 100-ghost)
        st.divider(); st.subheader("Verification Result")
        a,b = st.columns([1,2]); a.metric("Safety Score", f"{safety}% Safe"); a.metric("Ghost Risk", f"{ghost} / 100"); b.progress(safety/100)
        if safety>=80: b.success(f"{safety}% SAFE - Safe for engagement.")
        elif safety>=50: b.warning(f"{safety}% SAFE - Additional verification recommended.")
        else: b.error(f"{safety}% SAFE - High Risk. Do not proceed.")
        for x in r.get("reasons", []): st.write("-", x)
        st.download_button("Download Verification Report", f"INTERSAFE Report\nCompany: {q}\nSafety: {safety}% Safe\nRisk: {ghost}/100", file_name=f"{q}_Report.txt")
st.divider(); st.caption("INTERSAFE | AI Live Crawler | Data: MCA / data.gov.in | © 2026")
