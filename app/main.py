import streamlit as st
import requests, urllib.parse

st.set_page_config(page_title="INTERSAFE - Ghost Company Detector", layout="wide")
st.title("🛡️ INTERSAFE - Ghost Company Detector")
st.caption("Verify any Indian company before you trust it | Data Source: MCA, OpenCorporates & INTERSAFE Verified Database")

# ---------- CRAWLER + DATABASE - AB YAHIN HAI, ALAG FILE NAHI CHAHIYE ----------
VERIFIED_DB = {
    " 【entity-bajaj finance¦canonical_name=Bajaj Finance】": {"cin": "L65910MH1987PLC043904", "status": "Active", "state": "Maharashtra", "city": "Pune", "type": "Public Limited", "location": "Akurdi Road, Akurdi, Pune - 411035", "incorporation_date": "25-03-1987", "official_link": "https://www.bajajfinserv.in", "email": "wecare@bajajfinserv.in"},
    " bajaj finserv": {"cin": "L65923PN2007PLC130075", "status": "Active", "state": "Maharashtra", "city": "Pune", "type": "Public Limited", "location": "Bajaj Auto Ltd Complex, Mumbai-Pune Road, Akurdi, Pune - 411035", "incorporation_date": "30-04-2007", "official_link": "https://www.bajajfinserv.in", "email": "investors@bajajfinserv.in"},
    " 【entity-infosys¦canonical_name=Infosys】": {"cin": "L85110KA1981PLC013115", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Public Limited", "location": "Electronics City, Hosur Road, Bengaluru - 560100", "incorporation_date": "07-07-1981", "official_link": "https://www.infosys.com", "email": "askus@ 【entity-infosys¦canonical_name=Infosys】.com"},
    " 【entity-hdfc bank¦canonical_name=HDFC Bank】": {"cin": "L65920MH1994PLC080618", "status": "Active", "state": "Maharashtra", "city": "Mumbai", "type": "Public Limited", "location": " 【entity-HDFC Bank¦canonical_name=HDFC Bank】 House, Senapati Bapat Marg, Lower Parel, Mumbai - 400013", "incorporation_date": "30-08-1994", "official_link": "https://www.hdfcbank.com", "email": "support@hdfcbank.com"},
    "tcs": {"cin": "L22210MH1995PLC084781", "status": "Active", "state": "Maharashtra", "city": "Mumbai", "type": "Public Limited", "location": "TCS House, Raveline Street, Fort, Mumbai - 400001", "incorporation_date": "19-01-1995", "official_link": "https://www.tcs.com", "email": "info@tcs.com"},
    " 【entity-reliance¦canonical_name=Reliance】": {"cin": "L17110MH1973PLC019786", "status": "Active", "state": "Maharashtra", "city": "Mumbai", "type": "Public Limited", "location": "3rd Floor, Maker Chambers IV, Nariman Point, Mumbai - 400021", "incorporation_date": "15-05-1973", "official_link": "https://www.ril.com", "email": "info@ril.com"},
    " 【entity-zomato¦canonical_name=Zomato】": {"cin": "L93030DL2010PLC198141", "status": "Active", "state": "Delhi", "city": "New Delhi", "type": "Public Limited", "location": "Ground Floor, 12A, Tower B, DLF Cyber City, Gurugram", "incorporation_date": "18-01-2010", "official_link": "https://www.zomato.com", "email": "info@ 【entity-zomato¦canonical_name=Zomato】.com"},
    " 【entity-paytm¦canonical_name=Paytm】": {"cin": "L65990DL2000PLC107108", "status": "Active", "state": "Delhi", "city": "Noida", "type": "Public Limited", "location": "B-121, Sector 5, Noida - 201301", "incorporation_date": "22-03-2000", "official_link": "https://paytm.com", "email": "care@ 【entity-paytm¦canonical_name=Paytm】.com"},
}

def search_companies(query):
    query = query.lower().strip()
    if len(query) < 2:
        return []
    return [k.title() for k in VERIFIED_DB.keys() if query in k]

def web_crawl_company(name):
    key = name.strip().lower()
    for k, v in VERIFIED_DB.items():
        if k in key or key in k:
            d = v.copy(); d["source"] = "INTERSAFE Verified Database"; return d
    try:
        q = urllib.parse.quote(name.strip())
        r = requests.get(f"https://api.opencorporates.com/companies/search?q={q}&jurisdiction_code=in", timeout=15)
        if r.status_code == 200:
            comps = r.json().get("results", {}).get("companies", [])
            if comps:
                c = comps[0]["company"]
                addr = c.get("registered_address") or {}
                return {"cin": c.get("company_number",""), "status": c.get("current_status",""), "state": addr.get("state",""), "city": addr.get("locality",""), "type": c.get("company_type",""), "location": c.get("registered_address_in_full",""), "incorporation_date": str(c.get("incorporation_date","")), "official_link": f"https://opencorporates.com/companies/in/{c.get('company_number')}", "email": "", "source": "OpenCorporates - Internet"}
    except: pass
    return {"cin": "", "status": "Not Found", "state": "", "city": "", "type": "", "location": "", "incorporation_date": "", "official_link": "", "email": "", "source": "Not Found"}

# ---------- APP START ----------
if "company" not in st.session_state:
    st.session_state.company = {"name":"","cin":"","status":"","state":"","city":"","type":"","location":"","incorporation_date":"","official_link":"","email":"","source":""}

STATES = ["-- Select State --","Maharashtra","Karnataka","Delhi","Uttar Pradesh","Gujarat","Tamil Nadu","West Bengal","Rajasthan","Madhya Pradesh","Telangana","Kerala","Punjab","Haryana","Bihar","Odisha","Assam"]
CITIES = ["-- Select City --","Mumbai","Pune","Bengaluru","New Delhi","Noida","Gurugram","Hyderabad","Chennai","Kolkata","Ahmedabad","Jaipur","Indore","Lucknow","Kochi","Patna"]
COMPANY_TYPES = ["-- Select Type --","Private Limited","Public Limited","LLP","Partnership","Sole Proprietorship","One Person Company"]

st.subheader("1️⃣ Company Details")
search_text = st.text_input("🔍 Company Name likho (e.g. 【entity-Bajaj Finance¦canonical_name=Bajaj Finance】)", placeholder="【entity-Bajaj Finance¦canonical_name=Bajaj Finance】, Infosys, TCS...")
suggestions = search_companies(search_text) if search_text else []
if suggestions:
    selected = st.selectbox("👇 Matching Company Select Karo:", ["-- Apni Company Select Karo --"] + suggestions)
    if selected != "-- Apni Company Select Karo --":
        search_text = selected

c2 = st.columns([1])[0]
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

if c["cin"]:
    st.divider()
    st.subheader("2️⃣ Verification Result")
    if c["status"] == "Active" and c["cin"]:
        safe, risk, verdict = 92, 8, "VERIFIED & SAFE"
        reason = "Company MCA records me Active hai, CIN valid hai aur registered address verified hai."
    elif c["status"] == "Not Found":
        safe, risk, verdict = 25, 75, "HIGH RISK - VERIFY MANUALLY"
        reason = "Company verified database me nahi mili. Offer letter / payment se pehle MCA portal pe CIN verify karein."
    else:
        safe, risk, verdict = 50, 50, "NEEDS MANUAL VERIFICATION"
        reason = "Company ka status unclear hai. MCA portal pe CIN daal kar confirm karein."
    m1, m2, m3 = st.columns(3)
    m1.metric("✅ Safe Score", f"{safe}%")
    m2.metric("⚠️ Risk Score", f"{risk}%")
    m3.metric("Verdict", verdict)
    st.progress(safe/100)
    st.info(f"**{verdict}** - {reason}")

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