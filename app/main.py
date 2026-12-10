import streamlit as st
import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from detector import check_company

st.set_page_config(page_title="INTERSAFE | Corporate Verification", page_icon="ðŸ›¡ï¸", layout="wide")

st.markdown("""
<style>
.main {background-color: #F8FAFC;}
h1 {color: #0F172A;}
.stButton>button {background-color: #0F172A; color: white; width: 100%; border-radius: 8px; padding: 12px;}
</style>
""", unsafe_allow_html=True)

st.title("ðŸ›¡ï¸ INTERSAFE")
st.subheader("Corporate Verification & Ghost Company Detection Platform")
st.write("Verify company authenticity using CIN, MCA records and live web verification.")

col1, col2 = st.columns([3,1])
with col1:
    company = st.text_input("Company Name", placeholder="Example: HDFC Bank, Google, Infosys")
with col2:
    st.write("")
    st.write("")
    search = st.button("Verify Company")

if search and company:
    with st.spinner("Verifying company records..."):
        result = check_company(company)

    if result.get("found"):
        color = "#16A34A" if result["safe_score"] >= 80 else "#D97706"
        st.markdown(f"<h3 style='color:{color}'>{result['verdict']}</h3>", unsafe_allow_html=True)
    else:
        st.error(f"{result['verdict']}")
        st.warning(result.get("message", ""))

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Safe Score", f"{result['safe_score']}%")
    c2.metric("Risk Score", f"{result['risk_score']}%")
    c3.metric("Status", result['status'])
    c4.metric("CIN", result['cin'])

    tab1, tab2, tab3 = st.tabs(["Company Details", "Verification Checks", "Official Links"])
    with tab1:
        st.write(f"**Company:** {result['company_name']}")
        st.write(f"**CIN:** {result['cin']}")
        st.write(f"**Incorporation Date:** {result['incorporation_date']}")
        st.write(f"**State:** {result['state']}")
        st.write(f"**City:** {result['city']}")
        st.write(f"**Sector:** {result['sector']}")
    with tab2:
        for chk in result['checks']:
            st.write(f"âœ… {chk}")
        st.write(f"**Source:** {result['source']}")
    with tab3:
        if result.get("website"):
            st.link_button("Visit Official Website", result["website"])
        st.link_button("Search on MCA Portal", "https://www.mca.gov.in/content/mca/global/en/home.html")
        st.link_button("Search on Google", f"https://www.google.com/search?q={company} company CIN")

    st.divider()
    st.write("**Feedback:** Was this result helpful? Share your experience to improve verification accuracy.")
    st.text_area("Your Feedback", placeholder="Write your feedback here...")
    if st.button("Submit Feedback"):
        st.success("Thank you. Your feedback has been recorded.")

elif search:
    st.warning("Please enter a company name to verify.")
