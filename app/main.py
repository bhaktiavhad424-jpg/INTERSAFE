import streamlit as st
import requests, urllib.parse, re
import sqlite3
import pandas as pd

st.set_page_config(page_title="INTERSAFE - Ghost Company Detector", layout="wide")
st.title("🛡️ INTERSAFE - Ghost Company Detector")
st.write("Verify any Indian company before you trust it")

# ---------- DATABASE FOR BULK CHECK ----------
db = sqlite3.connect("intersafe.db", check_same_thread=False)
db.execute("""CREATE TABLE IF NOT EXISTS checks(
 key TEXT PRIMARY KEY, company TEXT, link TEXT,
 score REAL, verdict TEXT, feedback TEXT)""")
db.commit()

def clean(name):
    name = re.sub(r"\b(pvt|private|ltd|limited|llp|inc)\b", "", name.lower())
    return re.sub(r"\W", "", name)

# ---------- VERIFIED DATABASE ----------
VERIFIED_DB = {
    " 【entity-ola¦canonical_name=Ola】": {"cin": "U63040KA2010PLC162259", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Private Limited", "location": "Regent Insignia, Outer Ring Road, Bengaluru", "incorporation_date": "03-12-2010", "official_link": "https://www.olacabs.com", "email": "support@olacabs.com"},
    " 【entity-swiggy¦canonical_name=Swiggy】": {"cin": "U74110KA2013PLC173123", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Private Limited", "location": "Embassy Tech Village, Outer Ring Road, Bengaluru", "incorporation_date": "26-12-2013", "official_link": "https://www.swiggy.com", "email": "support@ 【entity-swiggy¦canonical_name=Swiggy】.in"},
    " 【entity-nykaa¦canonical_name=nykaa】": {"cin": "L52609MH2012PLC230136", "status": "Active", "state": "Maharashtra", "city": "Mumbai", "type": "Public Limited", "location": "104, Vasan Udyog Bhavan, Sunmill Compound, Lower Parel, Mumbai", "incorporation_date": "24-04-2012", "official_link": "https://www.nykaa.com", "email": "support@ 【entity-nykaa¦canonical_name=nykaa】.com"},
    " 【entity-dream11¦canonical_name=dream11】": {"cin": "U72900MH2008PTC185213", "status": "Active", "state": "Maharashtra", "city": "Mumbai", "type": "Private Limited", "location": "One BKC, Bandra Kurla Complex, Mumbai", "incorporation_date": "04-11-2008", "official_link": "https://www.dream11.com", "email": "support@ 【entity-dream11¦canonical_name=dream11】.com"},
    " 【entity-phonepe¦canonical_name=phonepe】": {"cin": "U74999KA2012PTC064704", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Private Limited", "location": "Embassy Tech Village, Bengaluru", "incorporation_date": "10-12-2012", "official_link": "https://www.phonepe.com", "email": "support@ 【entity-phonepe¦canonical_name=phonepe】.com"},
    " 【entity-bajaj finance¦canonical_name=bajaj finance】": {"cin": "L65910MH1987PLC043904", "status": "Active", "state": "Maharashtra", "city": "Pune", "type": "Public Limited", "location": "Akurdi Road, Akurdi, Pune - 411035", "incorporation_date": "25-03-1987", "official_link": "https://www.bajajfinserv.in", "email": "wecare@bajajfinserv.in"},
    " 【entity-infosys¦canonical_name=Infosys】": {"cin": "L85110KA1981PLC013115", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Public Limited", "location": "Electronics City, Hosur Road, Bengaluru - 560100", "incorporation_date": "07-07-1981", "official_link": "https://www.infosys.com", "email": "askus@ 【entity-infosys¦canonical_name=Infosys】.com"},
    " 【entity-hdfc bank¦canonical_name=HDFC Bank】": {"cin": "L65920MH1994PLC080618", "status": "Active", "state": "Maharashtra", "city": "Mumbai", "type": "Public Limited", "location": " 【entity-HDFC Bank¦canonical_name=HDFC Bank】 House, Senapati Bapat Marg, Lower Parel, Mumbai - 400013", "incorporation_date": "30-08-1994", "official_link": "https://www.hdfcbank.com", "email": "support@【entity-hdfcbank.com¦canonical_name=HDFC Bank】"},
    "tcs": {"cin": "L22210MH1995PLC084781", "status": "Active", "state": "Maharashtra", "city": "Mumbai", "type": "Public Limited", "location": "TCS House, Raveline Street, Fort, Mumbai - 400001", "incorporation_date": "19-01-1995", "official_link": "https://www.tcs.com", "email": "info@tcs.com"},
    " 【entity-reliance¦canonical_name=reliance】": {"cin": "L17110MH1973PLC019786", "status": "Active", "state": "Maharashtra", "city": "Mumbai", "type": "Public Limited", "location": "3rd Floor, Maker Chambers IV, Nariman Point, Mumbai - 400021", "incorporation_date": "15-05-1973", "official_link": "https://www.ril.com", "email": "info@ril.com"},
    " 【entity-zomato¦canonical_name=zomato】": {"cin": "L93030DL2010PLC198141", "status": "Active", "state": "Delhi", "city": "New Delhi", "type": "Public Limited", "location": "Ground Floor, 12A, Tower B, DLF Cyber City, Gurugram", "incorporation_date": "18-01-2010", "official_link": "https://www.zomato.com", "email": "info@ 【entity-zomato¦canonical_name=zomato】.com"},
    " 【entity-paytm¦canonical_name=Paytm】": {"cin": "L65990DL2000PLC107108", "status": "Active", "state": "Delhi", "city": "Noida", "type": "Public Limited", "location": "B-121, Sector 5, Noida - 201301", "incorporation_date": "22-03-2000", "official_link": "https://paytm.com", "email": "care@ 【entity-paytm¦canonical_name=Paytm】.com"},
}

STATES = ["-- Select State --", "Maharashtra", "Karnataka", "Delhi", "Uttar Pradesh", "Gujarat", "Tamil Nadu", "West Bengal", "Rajasthan", "Madhya Pradesh", "Telangana", "Kerala", "Punjab", "Haryana", "Bihar", "Odisha", "Assam"]
CITIES = ["-- Select City --", "Mumbai", "Pune", "Bengaluru", "New Delhi", "Noida", "Gurugram", "Hyderabad", "Chennai", "Kolkata", "Ahmedabad", "Jaipur", "Indore", "Lucknow", "Kochi", "Patna"]
COMPANY_TYPES = ["-- Select Type --", "Private Limited", "Public Limited", "LLP", "Partnership", "Sole Proprietorship", "One Person Company"]
STATUS_OPTS = ["Active", "Found on Internet - Verify CIN", "Inactive", "Strike Off", "Under Liquidation", "Not Found"]

def search_companies(query):
    query = query.lower().strip()
    if len(query) < 2:
        return []
    return [k.title() for k in VERIFIED_DB.keys() if query in k]

def web_crawl_company(name):
    name_clean = name.strip()
    key = name_clean.lower()
    for k, v in VERIFIED_DB.items():
        if k in key or key in k:
            d = v.copy()
            d["source"] = "INTERSAFE Verified Database"
            return d
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        q = urllib.parse.quote(name_clean)
        r = requests.get(f"https://api.opencorporates.com/companies/search?q={q}", headers=headers, timeout=12)
        if r.status_code == 200:
            comps = r.json().get("results", {}).get("companies", [])
            if comps:
                c = comps[0]["company"]
                addr = c.get("registered_address") or {}
                return {"cin": c.get("company_number", ""), "status": c.get("current_status", "Active"), "state": addr.get("state", ""), "city": addr.get("locality", ""), "type": c.get("company_type", ""), "location": c.get("registered_address_in_full", ""), "incorporation_date": str(c.get("incorporation_date", "")), "official_link": f"https://opencorporates.com/companies/in/{c.get('company_number')}", "email": "", "source": "Internet - OpenCorporates"}
    except:
        pass
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        w = requests.get(f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={urllib.parse.quote(name_clean)}+company&format=json", headers=headers, timeout=12).json()
        if w.get("query", {}).get("search"):
            title = w["query"]["search"][0]["title"]
            p = requests.get(f"https://en.wikipedia.org/w/api.php?action=query&prop=extracts&exintro=1&explaintext=1&titles={urllib.parse.quote(title)}&format=json", headers=headers, timeout=12).json()
            pages = p.get("query", {}).get("pages", {})
            page = list(pages.values())[0]
            summary = page.get("extract", "")
            city = ""
            m = re.search(r"Headquarters.*?([A-Z][a-z]+(?:\s[A-Z][a-z]+)*)", summary, re.DOTALL)
            if m:
                city = m.group(1).split(",")[0].strip()
            date_m = re.search(r"Founded.*?(\d{1,2}\s\w+\s\d{4}|\d{4})", summary)
            founded = date_m.group(1) if date_m else ""
            loc = ""
            if "Headquarters" in summary:
                loc = summary.split("Headquarters")[1].split(".")[0].strip()[:200]
            if not loc:
                loc = summary[:250] + "..." if summary else ""
            official = f"https://en.wikipedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}"
            return {"cin": "", "status": "Found on Internet", "state": "", "city": city, "type": "Private Limited", "location": loc, "incorporation_date": founded, "official_link": official, "email": "", "source": "Internet - 【entity-Wikipedia¦canonical_name=Wikipedia】"}
    except:
        pass
    return {"cin": "", "status": "Found on Internet", "state": "", "city": "", "type": "", "location": "", "incorporation_date": "", "official_link": f"https://www.google.com/search?q={urllib.parse.quote(name_clean)}+official+website", "email": "", "source": "Internet - Web Search"}

def get_score_and_verdict(data):
    cin_pattern = r"[LU]\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6}"
    cin_valid = bool(re.match(cin_pattern, data.get("cin", "") or ""))
    proofs = 0
    proof_list = []
    if cin_valid:
        proofs += 1
        proof_list.append("CIN Valid Hai")
    if data.get("official_link"):
        proofs += 1
        proof_list.append("Official Website Mila")
    if data.get("location"):
        proofs += 1
        proof_list.append("Registered Address Mila")
    if data.get("incorporation_date"):
        proofs += 1
        proof_list.append("Incorporation Date Mila")
    if data.get("city") and data.get("state"):
        proofs += 1
        proof_list.append("City / State Mila")
    if proofs >= 4:
        return 92, "VERIFIED & SAFE", proof_list
    elif proofs >= 2:
        return 65, "LIKELY GENUINE - VERIFY CIN ON MCA", proof_list
    else:
        return 25, "HIGH RISK - VERIFY MANUALLY", proof_list

# ---------- SESSION STATE ----------
if "company" not in st.session_state:
    st.session_state.company = {"name": "", "cin": "", "status": "", "state": "", "city": "", "type": "", "location": "", "incorporation_date": "", "official_link": "", "email": "", "source": ""}

if "k_cin" not in st.session_state:
    st.session_state.k_name = ""
    st.session_state.k_cin = ""
    st.session_state.k_location = ""
    st.session_state.k_date = ""
    st.session_state.k_status = "Active"
    st.session_state.k_type = "-- Select Type --"
    st.session_state.k_state = "-- Select State --"
    st.session_state.k_city = "-- Select City --"

# ---------- 1. COMPANY DETAILS ----------
st.subheader("1. Company Details")
search_text = st.text_input("Company Name", placeholder="Company Name likho...")
suggestions = search_companies(search_text) if search_text else []
if suggestions:
    selected = st.selectbox("Matching Company Select Karo:", ["-- Apni Company Select Karo --"] + suggestions)
    if selected != "-- Apni Company Select Karo --":
        search_text = selected

if st.button("Auto-Fill Details", use_container_width=True):
    if not search_text.strip():
        st.warning("Pehle Company Name likho")
    else:
        with st.spinner("Database + Internet se dhoond rahe hai..."):
            data = web_crawl_company(search_text)
            st.session_state.company.update({"name": search_text.title(), **data})
            st.session_state.k_name = search_text.title()
            st.session_state.k_cin = data["cin"]
            st.session_state.k_location = data["location"]
            st.session_state.k_date = data["incorporation_date"]
            st.session_state.k_status = data["status"] if data["status"] in STATUS_OPTS else "Active"
            st.session_state.k_type = data["type"] if data["type"] in COMPANY_TYPES else "-- Select Type --"
            st.session_state.k_state = data["state"] if data["state"] in STATES else "-- Select State --"
            st.session_state.k_city = data["city"] if data["city"] in CITIES else "-- Select City --"
        st.success(f"Details Auto-Filled | Source: {data['source']}")
        st.rerun()

c = st.session_state.company
col1, col2 = st.columns(2)
with col1:
    st.text_input("Company Name", key="k_name")
    st.text_input("CIN Number", key="k_cin")
    st.text_input("Company Status", key="k_status")
    st.text_input("Company Type", key="k_type")
with col2:
    st.text_input("State", key="k_state")
    st.text_input("City", key="k_city")
    st.text_input("Location / Registered Address", key="k_location")
    st.text_input("Incorporation Date", key="k_date")

# ---------- 2. VERIFICATION ----------
if c["name"]:
    st.divider()
    st.subheader("2. Verification Result")
    safe, verdict, proof_list = get_score_and_verdict(c)
    risk = 100 - safe
    if verdict == "VERIFIED & SAFE":
        reason = f"Company {len(proof_list)} jagah se verify ho gayi hai: {', '.join(proof_list)}. Ye company genuine lag rahi hai."
    elif "LIKELY" in verdict:
        reason = f"Company {len(proof_list)} jagah se mili hai: {', '.join(proof_list)}. Final confirmation ke liye MCA portal pe CIN check karein."
    else:
        reason = "Company ka koi solid proof internet pe nahi mila. Payment / Offer Letter se pehle MCA portal pe CIN verify karein."
    m1, m2, m3 = st.columns(3)
    m1.metric("Safe Score", f"{safe}%")
    m2.metric("Risk Score", f"{risk}%")
    m3.metric("Verdict", verdict)
    st.progress(safe / 100)
    st.success(f"Overall Safety Score: {safe}%")
    st.info(f"{verdict} - {reason}")
    st.write(f"Proofs Found: {len(proof_list)} / 5 - {', '.join(proof_list) if proof_list else 'Koi proof nahi mila'}")

    st.subheader("3. Official Links")
    tab1, tab2, tab3, tab4 = st.tabs(["Official Links", "Feedback", "INTERSAFE Kahan Se Mila?", "Company Reference Kahan Mila?"])
    with tab1:
        st.write(f"Company Name: {c['name']}")
        st.write(f"CIN: {c['cin'] if c['cin'] else 'Not Found - MCA Portal Pe Check Karo'}")
        st.write(f"Official Website: {c['official_link'] if c['official_link'] else 'Available nahi hai'}")
        if c["official_link"]:
            st.link_button("Official Website Kholo", c["official_link"])
        st.link_button("MCA Portal Pe Verify Karo", "https://www.mca.gov.in/content/mca/global/en/mca/master-data/MDS.html")
        st.write(f"Official Email: {c.get('email', '-')}")
        st.write(f"Data Source: {c.get('source', '')}")
    with tab2:
        st.write("INTERSAFE kaisa laga? Apna feedback dein:")
        rating = st.select_slider("Rating", options=["1 Star", "2 Star", "3 Star", "4 Star", "5 Star"], value="4 Star")
        comment = st.text_area("Aapka Comment / Suggestion", placeholder="Yahan apna experience likhein...")
        if st.button("Feedback Submit Karo"):
            try:
                db.execute("UPDATE checks SET feedback=? WHERE key=?", (comment, clean(c['name'])))
                db.commit()
            except:
                pass
            st.success(f"Thank you! Aapka feedback save ho gaya. Rating: {rating}")
    with tab3:
        st.write("Aapko INTERSAFE app kahan se pata chala? (Multiple select kar sakte ho)")
        st.multiselect("Select karo:", ["Instagram", "LinkedIn", "WhatsApp", "YouTube", "College / Teacher", "Friend / Reference", "Google Search", "Other"], key="ref_intersafe")
    with tab4:
        st.write("Ye company ka reference aapko kahan se mila? (Multiple select kar sakte ho)")
        st.multiselect("Select karo:", ["Instagram", "LinkedIn", "WhatsApp", "Naukri / Job Portal", "Email / Offer Letter", "Telegram", "Facebook", "College Placement Cell", "Other"], key="ref_company")
        st.text_input("Agar Other hai to yahan likhein:")

# ---------- 4. BULK CHECK ----------
st.divider()
st.subheader("4. Bulk Check - Ek Saath Bahut Saari Company Check Karo")
st.write("CSV file upload karo jisme 'company' naam ka column ho. Example: company column me Ola, Swiggy, Nykaa likha ho.")
file = st.file_uploader("Bulk check (CSV with 'company' column)", type="csv")
if file:
    df = pd.read_csv(file).dropna(subset=["company"])
    rows = []
    for comp in df["company"]:
        data = web_crawl_company(str(comp))
        score, verdict, proofs = get_score_and_verdict(data)
        rows.append({"company": comp, "CIN": data["cin"], "score": score, "verdict": verdict, "official_link": data["official_link"]})
        try:
            db.execute("INSERT OR REPLACE INTO checks VALUES(?,?,?,?,?,NULL)", (clean(str(comp)), str(comp), data["official_link"], score, verdict))
        except:
            pass
    db.commit()
    result_df = pd.DataFrame(rows)
    st.dataframe(result_df)
    st.download_button("Download Results", result_df.to_csv(index=False), "results.csv")

st.divider()
st.caption("Disclaimer: INTERSAFE public data ke aadhar par verification karta hai. Final decision lene se pehle MCA portal pe CIN verify karein. | Made for Internship Project - INTERSAFE Team")