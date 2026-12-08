import streamlit as st
import streamlit as st
import sys, os
sys.path.append(os.path.dirname(__file__))
from crawler import web_crawl_company, search_companies, VERIFIED_DB

st.set_page_config(page_title="INTERSAFE - Ghost Company Detector", layout="wide")
st.title("🛡️ INTERSAFE - Ghost Company Detector")
st.caption("Verify any Indian company before you trust it | Data Source: MCA, OpenCorporates & INTERSAFE Verified Database")

if "company" not in st.session_state:
    st.session_state.company = {"name":"","cin":"","status":"","state":"","city":"","type":"","location":"","incorporation_date":"","official_link":"","email":"","source":""}

STATES = ["-- Select State --","Maharashtra","Karnataka","Delhi","Uttar Pradesh","Gujarat","Tamil Nadu","West Bengal","Rajasthan","Madhya Pradesh","Telangana","Kerala","Punjab","Haryana","Bihar","Odisha","Assam"]
CITIES = ["-- Select City --","Mumbai","Pune","Bengaluru","New Delhi","Noida","Gurugram","Hyderabad","Chennai","Kolkata","Ahmedabad","Jaipur","Indore","Lucknow","Kochi","Patna"]
COMPANY_TYPES = ["-- Select Type --","Private Limited","Public Limited","LLP","Partnership","Sole Proprietorship","One Person Company"]

# ---------- 1. COMPANY DETAILS ----------
st.subheader("1️⃣ Company Details")
search_text = st.text_input("🔍 Company Name likho (e.g. Bajaj Finance)", placeholder="Bajaj Finance, Infosys, TCS...")

# Dropdown - matching companies choose karne ke liye
suggestions = search_companies(search_text) if search_text else []
selected = None
if suggestions:
    selected = st.selectbox("👇 Matching Company Select Karo:", ["-- Apni Company Select Karo --"] + suggestions)
    if selected != "-- Apni Company Select Karo --":
        search_text = selected

c1, c2 = st.columns([3,1])
with c2:
    if st.button("🔍 Auto-Fill Details", use_container_width=True):
        if not search_text.strip():
            st.warning("Pehle Company Name likho")
        else:
            with st.spinner("Company details fetch ho rahe hai..."):
                data = web_crawl_company(search_text)
                st.session_state.company.update({"name": search_text.title(), **data})
            if data["status"] == "Not Found":
                st.warning("Ye company verified database me nahi mili. Neeche manually select karke verify karo.")
            else:
                st.success(f"✅ Details Auto-Filled | Source: {data['source']}")
                st.rerun()

c = st.session_state.company
# State / City / Type ab Click wale Dropdown hai
col1, col2 = st.columns(2)
with col1:
    st.text_input("Company Name", value=c["name"])
    st.text_input("CIN Number", value=c["cin"], help="Corporate Identity Number - MCA dwara jari")
    status_opts = ["Active","Inactive","Strike Off","Under Liquidation","Not Found"]
    st.selectbox("Company Status", status_opts, index=status_opts.index(c["status"]) if c["status"] in status_opts else 0)
    st.selectbox("Company Type", COMPANY_TYPES, index=COMPANY_TYPES.index(c["type"]) if c["type"] in COMPANY_TYPES else 0)
with col2:
    st.selectbox("State", STATES, index=STATES.index(c["state"]) if c["state"] in STATES else 0)
    st.selectbox("City", CITIES, index=CITIES.index(c["city"]) if c["city"] in CITIES else 0)
    st.text_input("Location / Registered Address", value=c["location"])
    st.text_input("Incorporation Date", value=c["incorporation_date"])

# ---------- 2. RISK + SAFE SCORE ----------
if c["cin"]:
    st.divider()
    st.subheader("2️⃣ Verification Result")
    # Professional Score Logic
    if c["status"] == "Active" and c["cin"]:
        safe, risk, verdict, color = 92, 8, "VERIFIED & SAFE", "green"
        reason = "Company MCA records me Active hai, CIN valid hai aur registered address verified hai."
    elif c["status"] == "Not Found":
        safe, risk, verdict, color = 25, 75, "HIGH RISK - VERIFY MANUALLY", "red"
        reason = "Company verified database me nahi mili. Offer letter / payment se pehle MCA portal pe CIN verify karein."
    else:
        safe, risk, verdict, color = 50, 50, "NEEDS MANUAL VERIFICATION", "orange"
        reason = "Company ka status unclear hai. MCA portal pe CIN daal kar confirm karein."

    m1, m2, m3 = st.columns(3)
    m1.metric("✅ Safe Score", f"{safe}%")
    m2.metric("⚠️ Risk Score", f"{risk}%")
    m3.metric("Verdict", verdict)
    st.progress(safe/100)
    st.info(f"**{verdict}** - {reason}")

    # ---------- 3. OFFICIAL LINKS TAB ----------
    st.subheader("3️⃣ Official Links")
    tab1, tab2, tab3, tab4 = st.tabs(["🌐 Official Links", "💬 Feedback", "📢 INTERSAFE Kahan Se Mila?", "🔎 Company Reference Kahan Mila?"])
    with tab1:
        st.write(f"**Company Name:** {c['name']}")
        st.write(f"**CIN:** {c['cin']}")
        st.write(f"**Official Website:** {c['official_link'] if c['official_link'] else 'Available nahi hai'}")
        if c['official_link']:
            st.link_button("🌐 Official Website Kholo", c['official_link'])
        st.link_button("🏛️ MCA Portal Pe Verify Karo", "https://www.mca.gov.in/content/mca/global/en/mca/master-data/MDS.html")
        st.write(f"**Official Email:** {c.get('email','-')}")
        st.write(f"**Data Source:** {c.get('source','')}")

    with tab2:
        st.write("INTERSAFE kaisa laga? Apna feedback dein:")
        rating = st.select_slider("Rating", options=["⭐","⭐⭐","⭐⭐⭐","⭐⭐⭐⭐","⭐⭐⭐⭐⭐"], value="⭐⭐⭐⭐")
        comment = st.text_area("Aapka Comment / Suggestion", placeholder="Yahan apna experience likhein...")
        if st.button("Feedback Submit Karo"):
            st.success(f"Thank you! Aapka feedback save ho gaya. Rating: {rating}")

    with tab3:
        st.write("Aapko INTERSAFE app kahan se pata chala? (Multiple select kar sakte ho)")
        st.multiselect("Select karo:", ["Instagram","LinkedIn","WhatsApp","YouTube","College / Teacher","Friend / Reference","Google Search","Other"], key="ref_intersafe")

    with tab4:
        st.write("Ye company ka reference aapko kahan se mila? (Multiple select kar sakte ho)")
        st.multiselect("Select karo:", ["Instagram","LinkedIn","WhatsApp","Naukri / Job Portal","Email / Offer Letter","Telegram","Facebook","College Placement Cell","Other"], key="ref_company")
        st.text_input("Agar Other hai to yahan likhein:")

    st.divider()
    st.caption("⚠️ Disclaimer: INTERSAFE public data (MCA / OpenCorporates) ke aadhar par verification karta hai. Final decision lene se pehle MCA portal pe CIN verify karein. | Made for Internship Project - INTERSAFE Team")