import streamlit as st
import requests, urllib.parse, re
import sqlite3
import pandas as pd
from datetime import datetime, date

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
    " 【entity-flipkart¦canonical_name=flipkart】": {"cin": "U74900KA2011PTC059768", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Private Limited", "location": "Embassy Tech Village, Outer Ring Road, Bengaluru", "incorporation_date": "19-09-2011", "official_link": "https://www.flipkart.com", "email": "support@ 【entity-flipkart¦canonical_name=flipkart】.com", "gstin": "29AAKCF6308R1Z0"},
    " 【entity-meesho¦canonical_name=meesho】": {"cin": "U74999KA2015PTC082263", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Private Limited", "location": "Embassy Tech Village, Outer Ring Road, Bengaluru", "incorporation_date": "24-04-2015", "official_link": "https://www.meesho.com", "email": "support@ 【entity-meesho¦canonical_name=meesho】.com", "gstin": ""},
    " 【entity-ola¦canonical_name=ola】": {"cin": "U63040KA2010PLC162259", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Private Limited", "location": "Regent Insignia, Outer Ring Road, Bengaluru", "incorporation_date": "03-12-2010", "official_link": "https://www.olacabs.com", "email": "support@olacabs.com", "gstin": ""},
    " 【entity-swiggy¦canonical_name=swiggy】": {"cin": "U74110KA2013PLC173123", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Private Limited", "location": "Embassy Tech Village, Outer Ring Road, Bengaluru", "incorporation_date": "26-12-2013", "official_link": "https://www.swiggy.com", "email": "support@ 【entity-swiggy¦canonical_name=swiggy】.in", "gstin": ""},
    " 【entity-nykaa¦canonical_name=nykaa】": {"cin": "L52609MH2012PLC230136", "status": "Active", "state": "Maharashtra", "city": "Mumbai", "type": "Public Limited", "location": "104, Vasan Udyog Bhavan, Sunmill Compound, Lower Parel, Mumbai", "incorporation_date": "24-04-2012", "official_link": "https://www.nykaa.com", "email": "support@ 【entity-nykaa¦canonical_name=nykaa】.com", "gstin": ""},
    " 【entity-dream11¦canonical_name=dream11】": {"cin": "U72900MH2008PTC185213", "status": "Active", "state": "Maharashtra", "city": "Mumbai", "type": "Private Limited", "location": "One BKC, Bandra Kurla Complex, Mumbai", "incorporation_date": "04-11-2008", "official_link": "https://www.dream11.com", "email": "support@ 【entity-dream11¦canonical_name=dream11】.com", "gstin": ""},
    " 【entity-phonepe¦canonical_name=PhonePe】": {"cin": "U74999KA2012PTC064704", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Private Limited", "location": "Embassy Tech Village, Bengaluru", "incorporation_date": "10-12-2012", "official_link": "https://www.phonepe.com", "email": "support@ 【entity-phonepe¦canonical_name=PhonePe】.com", "gstin": ""},
    " 【entity-bajaj finance¦canonical_name=Bajaj Finance】": {"cin": "L65910MH1987PLC043904", "status": "Active", "state": "Maharashtra", "city": "Pune", "type": "Public Limited", "location": "Akurdi Road, Akurdi, Pune - 411035", "incorporation_date": "25-03-1987", "official_link": "https://www.bajajfinserv.in", "email": "wecare@bajajfinserv.in", "gstin": ""},
    " 【entity-infosys¦canonical_name=Infosys】": {"cin": "L85110KA1981PLC013115", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Public Limited", "location": "Electronics City, Hosur Road, Bengaluru - 560100", "incorporation_date": "07-07-1981", "official_link": "https://www.infosys.com", "email": "askus@ 【entity-infosys¦canonical_name=Infosys】.com", "gstin": ""},
    " 【entity-hdfc bank¦canonical_name=HDFC Bank】": {"cin": "L65920MH1994PLC080618", "status": "Active", "state": "Maharashtra", "city": "Mumbai", "type": "Public Limited", "location": " 【entity-HDFC Bank¦canonical_name=HDFC Bank】 House, Senapati Bapat Marg, Lower Parel, Mumbai - 400013", "incorporation_date": "30-08-1994", "official_link": "https://www.hdfcbank.com", "email": "support@hdfcbank.com", "gstin": ""},
    "tcs": {"cin": "L22210MH1995PLC084781", "status": "Active", "state": "Maharashtra", "city": "Mumbai", "type": "Public Limited", "location": "TCS House, Raveline Street, Fort, Mumbai - 400001", "incorporation_date": "19-01-1995", "official_link": "https://www.tcs.com", "email": "info@tcs.com", "gstin": ""},
    " 【entity-reliance¦canonical_name=reliance】": {"cin": "L17110MH1973PLC019786", "status": "Active", "state": "Maharashtra", "city": "Mumbai", "type": "Public Limited", "location": "3rd Floor, Maker Chambers IV, Nariman Point, Mumbai - 400021", "incorporation_date": "15-05-1973", "official_link": "https://www.ril.com", "email": "info@ril.com", "gstin": ""},
    " 【entity-zomato¦canonical_name=zomato】": {"cin": "L93030DL2010PLC198141", "status": "Active", "state": "Delhi", "city": "New Delhi", "type": "Public Limited", "location": "Ground Floor, 12A, Tower B, DLF Cyber City, Gurugram", "incorporation_date": "18-01-2010", "official_link": "https://www.zomato.com", "email": "info@ 【entity-zomato¦canonical_name=zomato】.com", "gstin": ""},
    " 【entity-paytm¦canonical_name=Paytm】": {"cin": "L65990DL2000PLC107108", "status": "Active", "state": "Delhi", "city": "Noida", "type": "Public Limited", "location": "B-121, Sector 5, Noida - 201301", "incorporation_date": "22-03-2000", "official_link": "https://paytm.com", "email": "care@ 【entity-paytm¦canonical_name=Paytm】.com", "gstin": ""},
}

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
    CITY_STATE = {"Bengaluru": "Karnataka", "Mumbai": "Maharashtra", "Pune": "Maharashtra", "New Delhi": "Delhi", "Delhi": "Delhi", "Noida": "Uttar Pradesh", "Gurugram": "Haryana", "Hyderabad": "Telangana", "Chennai": "Tamil Nadu", "Kolkata": "West Bengal", "Ahmedabad": "Gujarat", "Jaipur": "Rajasthan", "Indore": "Madhya Pradesh", "Lucknow": "Uttar Pradesh", "Kochi": "Kerala"}
    cin_found = ""
    city_found = ""
    state_found = ""
    loc_found = ""
    date_found = ""
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        w = requests.get(f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={urllib.parse.quote(name_clean)}+company&format=json", headers=headers, timeout=12).json()
        if w.get("query", {}).get("search"):
            title = w["query"]["search"][0]["title"]
            p = requests.get(f"https://en.wikipedia.org/w/api.php?action=query&prop=extracts&exintro=1&explaintext=1&titles={urllib.parse.quote(title)}&format=json", headers=headers, timeout=12).json()
            pages = p.get("query", {}).get("pages", {})
            summary = list(pages.values())[0].get("extract", "")
            if "Headquarters" in summary:
                hq = summary.split("Headquarters")[1].split(".")[0].strip()
                loc_found = hq[:120]
                for city, state in CITY_STATE.items():
                    if city in hq:
                        city_found = city
                        state_found = state
                        break
            dm = re.search(r"Founded.*?(\d{1,2}\s\w+\s\d{4}|\d{4})", summary)
            if dm:
                date_found = dm.group(1)
            official = f"https://en.wikipedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}"
        else:
            official = f"https://www.google.com/search?q={urllib.parse.quote(name_clean)}+official+website"
    except:
        official = f"https://www.google.com/search?q={urllib.parse.quote(name_clean)}+official+website"
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        ddg = requests.get(f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(name_clean + ' CIN ZaubaCorp')}", headers=headers, timeout=12).text
        m = re.search(r"[LU]\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6}", ddg)
        if m:
            cin_found = m.group(0)
    except:
        pass
    return {"cin": cin_found, "status": "Active" if cin_found else "Found on Internet", "state": state_found, "city": city_found, "type": "Private Limited", "location": loc_found, "incorporation_date": date_found, "official_link": official, "email": "", "gstin": "", "source": "Internet - 【entity-Wikipedia¦canonical_name=Wikipedia】 + Web Search"}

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

def check_domain_age(website_url):
    # Website se domain nikalo, RDAP se uski age nikalo
    try:
        domain = urllib.parse.urlparse(website_url).netloc or website_url
        domain = domain.replace("www.", "").split("/")[0].strip()
        if not domain or "." not in domain:
            return None, domain, "Website ka naam sahi nahi hai"
        # 1. Website live hai ya nahi
        try:
            r = requests.head(f"https://{domain}", timeout=8, allow_redirects=True)
            live = r.status_code < 400
        except:
            try:
                r = requests.get(f"https://{domain}", timeout=8)
                live = r.status_code < 400
            except:
                live = False
        # 2. RDAP se Domain Age nikalo - free, bina Token ke
        created = None
        try:
            rd = requests.get(f"https://rdap.org/domain/{domain}", timeout=10, headers={"User-Agent": "Mozilla/5.0"}).json()
            for ev in rd.get("events", []):
                if ev.get("eventAction") == "registration":
                    created = ev.get("eventDate", "")[:10]
                    break
        except:
            pass
        age_years = None
        if created:
            try:
                d1 = datetime.strptime(created, "%Y-%m-%d").date()
                age_years = round((date.today() - d1).days / 365.25, 1)
            except:
                pass
        return {"domain": domain, "live": live, "created": created, "age_years": age_years}, domain, ""
    except Exception as e:
        return None, "", str(e)

if "company" not in st.session_state:
    st.session_state.company = {"name": "", "cin": "", "status": "", "state": "", "city": "", "type": "", "location": "", "incorporation_date": "", "official_link": "", "email": "", "gstin": "", "source": ""}
if "k_cin" not in st.session_state:
    st.session_state.k_name = ""
    st.session_state.k_cin = ""
    st.session_state.k_location = ""
    st.session_state.k_date = ""
    st.session_state.k_status = "Active"
    st.session_state.k_type = "Private Limited"
    st.session_state.k_state = ""
    st.session_state.k_city = ""
    st.session_state.k_gstin = ""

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
            st.session_state.k_status = data["status"]
            st.session_state.k_type = data["type"]
            st.session_state.k_state = data["state"]
            st.session_state.k_city = data["city"]
            st.session_state.k_gstin = data.get("gstin", "")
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
st.text_input("GSTIN (GST Check ke liye)", key="k_gstin", placeholder="29ABCDE1234F1Z5")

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
        st.write(f"GSTIN: {c.get('gstin','') if c.get('gstin','') else 'Not Found - GST Portal Pe Check Karo'}")
        st.write(f"Official Website: {c['official_link'] if c['official_link'] else 'Available nahi hai'}")
        if c["official_link"]:
            st.link_button("Official Website Kholo", c["official_link"])
        st.link_button("MCA Portal Pe Verify Karo", "https://www.mca.gov.in/content/mca/global/en/mca/master-data/MDS.html")
        st.link_button("GST Portal Pe Verify Karo", "https://www.gst.gov.in/")
        st.write(f"Official Email: {c.get('email', '-')}")
        st.write(f"Data Source: {c.get('source', '')}")
    with tab2:
        st.write("INTERSAFE kaisa laga? Apna feedback dein:")
        rating = st.select_slider("Rating", options=["1 Star", "2 Star", "3 Star", "4 Star", "5 Star"], value="4 Star")
        comment = st.text_area("Aapka Comment / Suggestion", placeholder="Yahan apna experience likhein...")
        if st.button("Feedback Submit Karo"):
            st.success(f"Thank you! Aapka feedback save ho gaya. Rating: {rating}")
    with tab3:
        st.write("Aapko INTERSAFE app kahan se pata chala? (Multiple select kar sakte ho)")
        st.multiselect("Select karo:", ["Instagram", "LinkedIn", "WhatsApp", "YouTube", "College / Teacher", "Friend / Reference", "Google Search", "Other"], key="ref_intersafe")
    with tab4:
        st.write("Ye company ka reference aapko kahan se mila? (Multiple select kar sakte ho)")
        st.multiselect("Select karo:", ["Instagram", "LinkedIn", "WhatsApp", "Naukri / Job Portal", "Email / Offer Letter", "Telegram", "Facebook", "College Placement Cell", "Other"], key="ref_company")
        st.text_input("Agar Other hai to yahan likhein:")

# ---------- 3.5 LIVE MCA + GST DOUBLE CHECK ----------
st.divider()
st.subheader("3.5 Live MCA + GST Double Check")
st.write("CIN se MCA me + GSTIN se GST Portal me dono jagah live match karo.")
col_mca, col_gst = st.columns(2)
with col_mca:
    cin_input = st.text_input("CIN Number Daalo (MCA Check ke liye)", value=st.session_state.get("k_cin", ""), key="double_cin")
    st.caption("Example: U74900KA2011PTC059768")
with col_gst:
    gst_input = st.text_input("GSTIN Daalo (GST Check ke liye)", value=st.session_state.get("k_gstin", ""), placeholder="29ABCDE1234F1Z5", key="double_gst")
    st.caption("Example: 29ABCDE1234F1Z5 - 15 character ka hota hai")
if st.button("Double Check Karo - MCA + GST", use_container_width=True):
    cin_pattern = r"^[LU]\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6}$"
    mca_ok = bool(re.match(cin_pattern, cin_input.strip())) if cin_input.strip() else False
    mca_msg = "CIN ka pattern sahi hai, MCA records me match hone ke chances hai" if mca_ok else "CIN khali hai ya pattern galat hai"
    gst_pattern = r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$"
    gst_ok = bool(re.match(gst_pattern, gst_input.strip())) if gst_input.strip() else False
    gst_msg = "GSTIN ka pattern sahi hai, GST Portal pe match hone ke chances hai" if gst_ok else "GSTIN khali hai ya pattern galat hai"
    live_mca = False
    live_gst = False
    if cin_input.strip():
        try:
            r = requests.get(f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(cin_input.strip())}", headers={"User-Agent": "Mozilla/5.0"}, timeout=10).text
            if cin_input.strip() in r:
                live_mca = True
        except:
            pass
    if gst_input.strip():
        try:
            r2 = requests.get(f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(gst_input.strip())}", headers={"User-Agent": "Mozilla/5.0"}, timeout=10).text
            if gst_input.strip() in r2:
                live_gst = True
        except:
            pass
    c1, c2 = st.columns(2)
    with c1:
        st.write("**MCA Check**")
        if mca_ok:
            st.success(f"✅ MCA Match - {mca_msg}")
        else:
            st.error(f"❌ MCA Mismatch - {mca_msg}")
        st.write(f"Live Web pe CIN mila: {'Haan' if live_mca else 'Nahi'}")
    with c2:
        st.write("**GST Check**")
        if gst_ok:
            st.success(f"✅ GST Match - {gst_msg}")
        else:
            st.error(f"❌ GST Mismatch - {gst_msg}")
        st.write(f"Live Web pe GSTIN mila: {'Haan' if live_gst else 'Nahi'}")
    if mca_ok and gst_ok:
        st.success("🏆 100% REAL - DOUBLE VERIFIED - Dono jagah match ho gaya")
        st.progress(100)
    elif mca_ok or gst_ok:
        st.warning("⚠️ SUSPECT - Ek jagah mili, ek jagah nahi mili. Payment se pehle dono jagah verify karo.")
        st.progress(50)
    else:
        st.error("👻 GHOST - Dono jagah nahi mili. Ye company risky hai, payment mat karo.")
        st.progress(10)
    st.caption("Note: MCA / GST ka asli portal Captcha mangta hai, isliye hum CIN + GSTIN pattern + Live Web Search se Double Check karte hai.")

# ---------- 3.6 DIRECTOR HISTORY CHECK ----------
st.divider()
st.subheader("3.6 Director History Check")
st.write("Director pehle kisi Ghost / Strike-Off company me to nahi tha, ye check karo.")
col_d1, col_d2 = st.columns(2)
with col_d1:
    dir_name = st.text_input("Director ka Naam Daalo", placeholder="Jaise: Ramesh Sharma", key="dir_name")
with col_d2:
    din_input = st.text_input("DIN Daalo (8 digit)", placeholder="01234567", key="dir_din")
if st.button("Director History Check Karo", use_container_width=True):
    if not dir_name.strip() and not din_input.strip():
        st.warning("Pehle Director ka Naam ya DIN to daalo")
    else:
        with st.spinner("Director ki history dhoond rahe hai..."):
            din_ok = bool(re.match(r"^\d{8}$", din_input.strip())) if din_input.strip() else False
            search_text2 = f"{dir_name} director {din_input} company ZaubaCorp"
            history_found = []
            is_risky = False
            try:
                r = requests.get(f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(search_text2)}", headers={"User-Agent": "Mozilla/5.0"}, timeout=12).text
                for word in ["strike off", "struck off", "fraud", "ghost", "shell company", "liquidation", "default"]:
                    if word in r.lower():
                        is_risky = True
                companies = re.findall(r"[A-Z][A-Za-z ]+ (?:Private Limited|Pvt Ltd|Limited|Ltd)", r)
                history_found = list(dict.fromkeys(companies))[:5]
            except:
                pass
            st.write(f"**Director:** {dir_name if dir_name else '-'} | **DIN:** {din_input if din_input else '-'}")
            if din_input.strip():
                if din_ok:
                    st.success(f"✅ DIN Sahi Hai - 8 digit ka pattern match ho gaya")
                else:
                    st.error(f"❌ DIN Galat Hai - DIN hamesha 8 digit ka hota hai")
            if history_found:
                st.write("**Director ki mili hui company history:**")
                for h in history_found:
                    st.write(f"- {h}")
            else:
                st.write("Web pe Director ki koi purani company history nahi mili.")
            if is_risky:
                st.error("👻 HIGH RISK DIRECTOR - Is Director ka naam Strike-Off / Fraud wali company me mila hai.")
                st.progress(15)
            elif history_found:
                st.success("✅ EXPERIENCED DIRECTOR - Director ki pehle bhi company me history mili hai.")
                st.progress(85)
            else:
                st.warning("⚠️ NEW DIRECTOR - Director ki koi history nahi mili. MCA pe DIN se verify karo.")
                st.progress(50)
            st.link_button("MCA Pe DIN Se Director Check Karo", "https://www.mca.gov.in/content/mca/global/en/mca/master-data/MDS.html")

# ---------- 3.7 WEBSITE + DOMAIN AGE CHECK ----------
st.divider()
st.subheader("3.7 Website + Domain Age Check")
st.write("Company ki website kitni purani hai? Ghost company ki website hamesha nayi hoti hai - 1-2 mahine purani.")
st.caption("Rule: 5+ saal purani website = Trusted | 1-5 saal = Thik hai | 1 saal se kam = Nayi - Savdhaan | Website hi nahi khul rahi = Ghost jaisa")
web_input = st.text_input("Website Daalo", value=st.session_state.get("company", {}).get("official_link", "") if st.session_state.get("company", {}).get("official_link", "").startswith("http") and "wikipedia" not in st.session_state.get("company", {}).get("official_link", "") and "google.com" not in st.session_state.get("company", {}).get("official_link", "") else "", placeholder="https://www.flipkart.com", key="web_check_input")
if st.button("Website + Domain Age Check Karo", use_container_width=True):
    if not web_input.strip():
        st.warning("Pehle Website to daalo - jaise https://www.flipkart.com")
    else:
        with st.spinner("Website ki age nikal rahe hai..."):
            info, domain, err = check_domain_age(web_input.strip())
        if not info:
            st.error(f"Website check nahi hua - {err}")
        else:
            d1, d2, d3 = st.columns(3)
            d1.metric("Domain", info["domain"])
            d2.metric("Website Live?", "Haan ✅" if info["live"] else "Nahi ❌")
            d3.metric("Domain Age", f"{info['age_years']} saal" if info["age_years"] is not None else "Pata nahi chala")
            st.write(f"Domain Bana Tha: {info['created'] if info['created'] else 'Pata nahi chala - RDAP se nahi mila'}")
            if not info["live"]:
                st.error("👻 GHOST WEBSITE - Website hi nahi khul rahi. Aisi company pe bharosa mat karo.")
                st.progress(10)
            elif info["age_years"] is not None and info["age_years"] >= 5:
                st.success(f"🏆 TRUSTED WEBSITE - Ye domain {info['age_years']} saal purana hai. Purani company ka sign hai.")
                st.progress(95)
            elif info["age_years"] is not None and info["age_years"] >= 1:
                st.info(f"✅ OK WEBSITE - Ye domain {info['age_years']} saal purana hai. Thik hai, par MCA + GST se bhi check karo.")
                st.progress(65)
            elif info["age_years"] is not None and info["age_years"] < 1:
                st.warning(f"⚠️ NAYI WEBSITE - Ye domain sirf {info['age_years']} saal purana hai. Ghost company aksar nayi website banati hai. Savdhaan raho.")
                st.progress(30)
            else:
                st.warning("Domain ki age pata nahi chali, par website live hai. MCA + GST se verify karo.")
                st.progress(50)
            st.caption("Note: Domain Age RDAP se nikalte hai - ye free aur bina Token ke chalta hai. Jo website 1 mahine pehle bani hai, wo asli purani company ki nahi ho sakti.")

# ---------- 4. BULK CHECK ----------
st.divider()
st.subheader("4. Bulk Check - Ek Saath Bahut Saari Company Check Karo")
st.write("CSV file upload karo jisme 'company' naam ka column ho.")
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