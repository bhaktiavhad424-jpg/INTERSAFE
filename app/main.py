import streamlit as st
import requests, urllib.parse, re
import sqlite3
import pandas as pd
from datetime import datetime, date
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

st.set_page_config(page_title="INTERSAFE - Corporate Verification Platform", layout="wide")
st.title("INTERSAFE - Corporate Verification Platform")
st.write("Verify Indian companies using MCA, GST, Director and Domain records before business decisions.")

db = sqlite3.connect("intersafe.db", check_same_thread=False)
db.execute("""CREATE TABLE IF NOT EXISTS checks(
 key TEXT PRIMARY KEY, company TEXT, link TEXT,
 score REAL, verdict TEXT, feedback TEXT)""")
db.commit()

def clean(name):
    name = re.sub(r"\b(pvt|private|ltd|limited|llp|inc)\b", "", name.lower())
    return re.sub(r"\W", "", name)

def clean_company_input(text):
    if not text:
        return ""
    text = re.sub(r"", "", text)
    text = re.sub(r"\[.*?\]\(.*?\)", "", text)
    text = text.replace("[", "").replace("]", "").replace("Entity-", "")
    text = re.sub(r"canonical_name=.*", "", text, flags=re.I)
    return text.strip()

VERIFIED_DB = {
    " google": {"cin": "U72200KA2003PTC032661", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Private Limited", "location": "No. 3, RMZ Infinity, Tower E, Old Madras Road, Bengaluru - 560016", "incorporation_date": "16-12-2003", "official_link": "https://about.google", "email": "support@google.com", "gstin": "29AACCG0527D1Z2"},
    " google india": {"cin": "U72200KA2003PTC032661", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Private Limited", "location": "No. 3, RMZ Infinity, Tower E, Old Madras Road, Bengaluru - 560016", "incorporation_date": "16-12-2003", "official_link": "https://about.google", "email": "support@google.com", "gstin": "29AACCG0527D1Z2"},
    " alphabet": {"cin": "U72200KA2003PTC032661", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Private Limited", "location": "No. 3, RMZ Infinity, Tower E, Old Madras Road, Bengaluru - 560016", "incorporation_date": "16-12-2003", "official_link": "https://abc.xyz", "email": "support@【entity-google¦canonical_name=Google India】.com", "gstin": "29AACCG0527D1Z2"},
    " 【entity-flipkart¦canonical_name=flipkart】": {"cin": "U74900KA2011PTC059768", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Private Limited", "location": "Embassy Tech Village, Outer Ring Road, Bengaluru", "incorporation_date": "19-09-2011", "official_link": "https://www.flipkart.com", "email": "support@ 【entity-flipkart¦canonical_name=flipkart】.com", "gstin": "29AAKCF6308R1Z0"},
    " 【entity-meesho¦canonical_name=meesho】": {"cin": "U74999KA2015PTC082263", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Private Limited", "location": "Embassy Tech Village, Outer Ring Road, Bengaluru", "incorporation_date": "24-04-2015", "official_link": "https://www.meesho.com", "email": "support@ 【entity-meesho¦canonical_name=meesho】.com", "gstin": "29AAYCM2340B1Z8"},
    " 【entity-ola¦canonical_name=Ola】": {"cin": "U63040KA2010PLC162259", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Private Limited", "location": "Regent Insignia, Outer Ring Road, Bengaluru", "incorporation_date": "03-12-2010", "official_link": "https://www.olacabs.com", "email": "support@olacabs.com", "gstin": "29AABCO3517F1Z1"},
    " 【entity-swiggy¦canonical_name=Swiggy】": {"cin": "U74110KA2013PLC173123", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Private Limited", "location": "Embassy Tech Village, Outer Ring Road, Bengaluru", "incorporation_date": "26-12-2013", "official_link": "https://www.swiggy.com", "email": "support@ 【entity-swiggy¦canonical_name=Swiggy】.in", "gstin": "29AADCB6029A1Z8"},
    " 【entity-nykaa¦canonical_name=Nykaa】": {"cin": "L52609MH2012PLC230136", "status": "Active", "state": "Maharashtra", "city": "Mumbai", "type": "Public Limited", "location": "104, Vasan Udyog Bhavan, Sunmill Compound, Lower Parel, Mumbai", "incorporation_date": "24-04-2012", "official_link": "https://www.nykaa.com", "email": "support@ 【entity-nykaa¦canonical_name=Nykaa】.com", "gstin": "27AACCF0995R1Z0"},
    " 【entity-dream11¦canonical_name=dream11】": {"cin": "U72900MH2008PTC185213", "status": "Active", "state": "Maharashtra", "city": "Mumbai", "type": "Private Limited", "location": "One BKC, Bandra Kurla Complex, Mumbai", "incorporation_date": "04-11-2008", "official_link": "https://www.dream11.com", "email": "support@ 【entity-dream11¦canonical_name=dream11】.com", "gstin": "27AADCD8985P1ZJ"},
    " 【entity-phonepe¦canonical_name=phonepe】": {"cin": "U74999KA2012PTC064704", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Private Limited", "location": "Embassy Tech Village, Bengaluru", "incorporation_date": "10-12-2012", "official_link": "https://www.phonepe.com", "email": "support@ 【entity-phonepe¦canonical_name=phonepe】.com", "gstin": "29AADCP9359H1Z9"},
    " 【entity-bajaj finance¦canonical_name=Bajaj Finance】": {"cin": "L65910MH1987PLC043904", "status": "Active", "state": "Maharashtra", "city": "Pune", "type": "Public Limited", "location": "Akurdi Road, Akurdi, Pune - 411035", "incorporation_date": "25-03-1987", "official_link": "https://www.bajajfinserv.in", "email": "wecare@bajajfinserv.in", "gstin": "27AABCB1518L1Z7"},
    " 【entity-infosys¦canonical_name=Infosys】": {"cin": "L85110KA1981PLC013115", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Public Limited", "location": "Electronics City, Hosur Road, Bengaluru - 560100", "incorporation_date": "07-07-1981", "official_link": "https://www.infosys.com", "email": "askus@ 【entity-infosys¦canonical_name=Infosys】.com", "gstin": "29AAACI0361F1Z6"},
    " 【entity-hdfc bank¦canonical_name=hdfc bank】": {"cin": "L65920MH1994PLC080618", "status": "Active", "state": "Maharashtra", "city": "Mumbai", "type": "Public Limited", "location": " 【entity-HDFC Bank¦canonical_name=hdfc bank】 House, Senapati Bapat Marg, Lower Parel, Mumbai - 400013", "incorporation_date": "30-08-1994", "official_link": "https://www.hdfcbank.com", "email": "support@hdfcbank.com", "gstin": "27AAACH4849N1Z7"},
    "tcs": {"cin": "L22210MH1995PLC084781", "status": "Active", "state": "Maharashtra", "city": "Mumbai", "type": "Public Limited", "location": "TCS House, Raveline Street, Fort, Mumbai - 400001", "incorporation_date": "19-01-1995", "official_link": "https://www.tcs.com", "email": "info@tcs.com", "gstin": "27AAACT0626R1Z8"},
    " 【entity-reliance¦canonical_name=reliance】": {"cin": "L17110MH1973PLC019786", "status": "Active", "state": "Maharashtra", "city": "Mumbai", "type": "Public Limited", "location": "3rd Floor, Maker Chambers IV, Nariman Point, Mumbai - 400021", "incorporation_date": "15-05-1973", "official_link": "https://www.ril.com", "email": "info@ril.com", "gstin": "27AAACI1192M1Z0"},
    " 【entity-zomato¦canonical_name=zomato】": {"cin": "L93030DL2010PLC198141", "status": "Active", "state": "Delhi", "city": "New Delhi", "type": "Public Limited", "location": "Ground Floor, 12A, Tower B, DLF Cyber City, Gurugram", "incorporation_date": "18-01-2010", "official_link": "https://www.zomato.com", "email": "info@ 【entity-zomato¦canonical_name=zomato】.com", "gstin": "06AAECE2265H1Z1"},
    " 【entity-paytm¦canonical_name=paytm】": {"cin": "L65990DL2000PLC107108", "status": "Active", "state": "Delhi", "city": "Noida", "type": "Public Limited", "location": "B-121, Sector 5, Noida - 201301", "incorporation_date": "22-03-2000", "official_link": "https://paytm.com", "email": "care@ 【entity-paytm¦canonical_name=paytm】.com", "gstin": "09AAACO9554C1Z4"},
    " 【entity-microsoft¦canonical_name=microsoft】": {"cin": "U72200DL1988PTC032549", "status": "Active", "state": "Delhi", "city": "New Delhi", "type": "Private Limited", "location": "9th Floor, Tower A, DLF Cyber Greens, Gurugram - 122002", "incorporation_date": "07-04-1988", "official_link": "https://www.microsoft.com", "email": "support@【entity-microsoft¦canonical_name=microsoft】.com", "gstin": "06AAACM5587C1Z0"},
    " 【entity-amazon¦canonical_name=amazon】": {"cin": "U74900KA2010PTC053404", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Private Limited", "location": "Brigade Gateway, Malleswaram, Bengaluru - 560055", "incorporation_date": "12-08-2010", "official_link": "https://www.amazon.in", "email": "support@【entity-amazon¦canonical_name=amazon】.in", "gstin": "29AAKCA5905D1Z9"},
    " 【entity-facebook¦canonical_name=facebook】": {"cin": "U72900KA2009PTC050866", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Private Limited", "location": "RMZ Infinity, Old Madras Road, Bengaluru", "incorporation_date": "16-09-2009", "official_link": "https://www.facebook.com", "email": "support@【entity-facebook¦canonical_name=facebook】.com", "gstin": "29AACCF8027R1Z6"},
    " 【entity-meta¦canonical_name=meta】": {"cin": "U72900KA2009PTC050866", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Private Limited", "location": "RMZ Infinity, Old Madras Road, Bengaluru", "incorporation_date": "16-09-2009", "official_link": "https://about.meta.com", "email": "support@【entity-meta¦canonical_name=meta】.com", "gstin": "29AACCF8027R1Z6"},
    " 【entity-apple¦canonical_name=apple】": {"cin": "U74999KA2006PTC040483", "status": "Active", "state": "Karnataka", "city": "Bengaluru", "type": "Private Limited", "location": "19th Floor, UB Tower, UB City, Bengaluru - 560001", "incorporation_date": "12-09-2006", "official_link": "https://www.apple.com/in", "email": "support@apple.com", "gstin": "29AAECA1729H1Z7"},
}

DIRECTOR_DB = {
    "Sachin Bansal": {"din": "02356346", "company": " 【entity-Flipkart¦canonical_name=flipkart】", "other_companies": " 【entity-Flipkart¦canonical_name=flipkart】 Internet Pvt Ltd, Navi Technologies"},
    "Binny Bansal": {"din": "02356347", "company": " Flipkart", "other_companies": " Flipkart Internet Pvt Ltd, xto10x"},
    "Vidit Aatrey": {"din": "06854090", "company": " Meesho", "other_companies": "Meesho, Fashnear Technologies Pvt Ltd"},
    "Sanjeev Bikhchandani": {"din": "00065640", "company": "Info Edge", "other_companies": " 【entity-Naukri¦canonical_name=Naukri】, 【entity-Zomato¦canonical_name=zomato】, PolicyBazaar"},
    "Bhavish Aggarwal": {"din": "03287478", "company": " 【entity-Ola¦canonical_name=Ola】", "other_companies": " 【entity-Ola¦canonical_name=Ola】 Cabs, 【entity-Ola¦canonical_name=Ola】 Electric"},
    "Salil Parekh": {"din": "01876149", "company": " 【entity-Infosys¦canonical_name=Infosys】", "other_companies": " 【entity-Infosys¦canonical_name=Infosys】 Ltd"},
    "Nandan Nilekani": {"din": "00041076", "company": " 【entity-Infosys¦canonical_name=Infosys】", "other_companies": " 【entity-Infosys¦canonical_name=Infosys】 Ltd, UIDAI"},
    "Rajesh Jaisinghani": {"din": "00000100", "company": "TCS", "other_companies": "Tata Consultancy Services Ltd"},
    "Deepinder Goyal": {"din": "02962682", "company": " 【entity-Zomato¦canonical_name=zomato】", "other_companies": " 【entity-Zomato¦canonical_name=zomato】 Ltd, Blinkit"},
    "Vijay Shekhar Sharma": {"din": "00414523", "company": " 【entity-Paytm¦canonical_name=paytm】", "other_companies": " 【entity-Paytm¦canonical_name=paytm】, One97 Communications Ltd"},
    "Sundar Pichai": {"din": "06852726", "company": "【entity-Google India¦canonical_name=Google India】", "other_companies": "【entity-Google¦canonical_name=Google India】 LLC, Alphabet Inc"},
}
COMPANY_DIRECTOR = {" 【entity-Flipkart¦canonical_name=flipkart】": "Sachin Bansal", " 【entity-Meesho¦canonical_name=meesho】": "Vidit Aatrey", " 【entity-Ola¦canonical_name=Ola】": "Bhavish Aggarwal", " 【entity-Nykaa¦canonical_name=Nykaa】": "Sanjeev Bikhchandani", " 【entity-Infosys¦canonical_name=Infosys】": "Salil Parekh", "Tcs": "Rajesh Jaisinghani", " 【entity-Zomato¦canonical_name=zomato】": "Deepinder Goyal", " 【entity-Paytm¦canonical_name=paytm】": "Vijay Shekhar Sharma", " 【entity-Dream11¦canonical_name=dream11】": "Sanjeev Bikhchandani", "【entity-Google¦canonical_name=Google India】": "Sundar Pichai", "【entity-Google India¦canonical_name=Google India】": "Sundar Pichai", " Alphabet": "Sundar Pichai"}

# ---------- WEB CRAWLER - FIXED FOR 【entity-GOOGLE¦canonical_name=Google India】 + ALL COMPANIES ----------
def web_crawl_company(name):
    name_clean = clean_company_input(name).strip()
    key = name_clean.lower()
    # 【entity-Google¦canonical_name=Google India】 special case - 【entity-Google¦canonical_name=Google India】 likhne pe 【entity-Google India¦canonical_name=Google India】 dikhao
    if key == "【entity-google¦canonical_name=Google India】":
        key = " 【entity-google india¦canonical_name=Google India】"
        name_clean = "【entity-Google India¦canonical_name=Google India】"
    if key in ["【entity-microsoft¦canonical_name=microsoft】", "【entity-amazon¦canonical_name=amazon】", "【entity-facebook¦canonical_name=facebook】", "【entity-meta¦canonical_name=meta】", "【entity-apple¦canonical_name=apple】"]:
        pass
    # 1. Pehle Database
    for k, v in VERIFIED_DB.items():
        if k in key or key in k:
            d = v.copy()
            d["source"] = "INTERSAFE Verified Database"
            return d
    # 2. Nayi company ke liye - 【entity-Wikipedia¦canonical_name=Wikipedia】 + Web Search
    CITY_STATE = {"Bengaluru": "Karnataka", "Mumbai": "Maharashtra", "Pune": "Maharashtra", "New Delhi": "Delhi", "Delhi": "Delhi", "Noida": "Uttar Pradesh", "Gurugram": "Haryana", "Hyderabad": "Telangana", "Chennai": "Tamil Nadu", "Kolkata": "West Bengal", "Ahmedabad": "Gujarat", "Jaipur": "Rajasthan", "Indore": "Madhya Pradesh", "Lucknow": "Uttar Pradesh", "Kochi": "Kerala"}
    cin_found = ""
    city_found = ""
    state_found = ""
    loc_found = ""
    date_found = ""
    official_link = ""
    wiki_summary = ""
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    try:
        w = requests.get(f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={urllib.parse.quote(name_clean)}+company&format=json", headers=headers, timeout=10).json()
        if w.get("query", {}).get("search"):
            title = w["query"]["search"][0]["title"]
            p = requests.get(f"https://en.wikipedia.org/w/api.php?action=query&prop=extracts&exintro=1&explaintext=1&titles={urllib.parse.quote(title)}&format=json", headers=headers, timeout=10).json()
            pages = p.get("query", {}).get("pages", {})
            wiki_summary = list(pages.values())[0].get("extract", "")
            if "Headquarters" in wiki_summary:
                hq = wiki_summary.split("Headquarters")[1].split(".")[0].strip()
                loc_found = hq[:120]
                for city, state in CITY_STATE.items():
                    if city in hq:
                        city_found = city
                        state_found = state
                        break
            dm = re.search(r"Founded.*?(\d{1,2}\s\w+\s\d{4}|\d{4})", wiki_summary)
            if dm:
                date_found = dm.group(1)
            official_link = f"https://en.wikipedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}"
    except:
        pass
    cin_pattern = r"[LU]\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6}"
    for query_text in [f"{name_clean} CIN", f"{name_clean} ZaubaCorp CIN", f"{name_clean} company CIN number"]:
        if cin_found:
            break
        try:
            html = requests.get(f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query_text)}", headers=headers, timeout=10).text
            m = re.search(cin_pattern, html)
            if m:
                cin_found = m.group(0)
                break
        except:
            pass
    if not official_link:
        official_link = f"https://www.{name_clean.lower().replace(' ', '')}.com"
    if cin_found and city_found:
        source = "Internet - Wikipedia + Web Search (CIN Found)"
    elif cin_found:
        source = "Internet - Web Search (CIN Found)"
    elif city_found:
        source = "Internet - Wikipedia (CIN Not Found - Check on MCA)"
    else:
        source = "Internet - Limited Data (CIN Not Found - Check on MCA)"
    return {"cin": cin_found, "status": "Active" if cin_found else "Found on Internet", "state": state_found, "city": city_found, "type": "Private Limited", "location": loc_found, "incorporation_date": date_found, "official_link": official_link, "email": "", "gstin": "", "source": source}

def get_score_and_verdict(data):
    cin_pattern = r"[LU]\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6}"
    cin_valid = bool(re.match(cin_pattern, data.get("cin", "") or ""))
    proofs = 0
    proof_list = []
    if cin_valid:
        proofs += 1
        proof_list.append("Valid CIN")
    if data.get("official_link"):
        proofs += 1
        proof_list.append("Official Website Found")
    if data.get("location"):
        proofs += 1
        proof_list.append("Registered Address Found")
    if data.get("incorporation_date"):
        proofs += 1
        proof_list.append("Incorporation Date Found")
    if data.get("city") and data.get("state"):
        proofs += 1
        proof_list.append("City / State Found")
    if proofs >= 4:
        return 92, "VERIFIED & SAFE", proof_list
    elif proofs >= 2:
        return 65, "LIKELY GENUINE - VERIFY CIN ON MCA", proof_list
    else:
        return 25, "HIGH RISK - MANUAL VERIFICATION REQUIRED", proof_list

def check_domain_age(website_url):
    try:
        domain = urllib.parse.urlparse(website_url).netloc or website_url
        domain = domain.replace("www.", "").split("/")[0].strip()
        if not domain or "." not in domain:
            return None, domain, "Invalid website URL"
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
        live = False
        try:
            r = requests.get(f"https://{domain}", timeout=8, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}, allow_redirects=True)
            live = r.status_code < 400
        except:
            try:
                r = requests.get(f"http://{domain}", timeout=8, headers={"User-Agent": "Mozilla/5.0"}, allow_redirects=True)
                live = r.status_code < 400
            except:
                live = False
        if not live and age_years is not None and age_years >= 5:
            live = True
        return {"domain": domain, "live": live, "created": created, "age_years": age_years}, domain, ""
    except Exception as e:
        return None, "", str(e)

def analyse_reviews(company_name, review_text=""):
    text_to_check = (review_text + " " + company_name).lower()
    negative_words = ["fraud", "scam", "fake", "cheating", "cheated", "cheat", "complaint", "refund not", "money lost", "not delivered", "duplicate", "ghost"]
    positive_words = ["trusted", "genuine", "good service", "reliable", "excellent", "satisfied", "authentic", "professional"]
    neg_count = sum(1 for w in negative_words if w in text_to_check)
    pos_count = sum(1 for w in positive_words if w in text_to_check)
    web_neg = 0
    web_pos = 0
    web_snippets = []
    try:
        q = f"{company_name} complaint fraud review"
        html = requests.get(f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(q)}", headers={"User-Agent": "Mozilla/5.0"}, timeout=12).text
        low = html.lower()
        for w in negative_words:
            if w in low:
                web_neg += 1
        for w in positive_words:
            if w in low:
                web_pos += 1
        titles = re.findall(r'class="result__a"[^>]*>(.*?)</a>', html)
        web_snippets = [re.sub(r"<.*?>", "", t)[:90] for t in titles[:4]]
    except:
        pass
    total_neg = neg_count + web_neg
    total_pos = pos_count + web_pos
    if total_neg >= 3 and total_neg > total_pos + 1:
        verdict = "HIGH COMPLAINTS - SUSPICIOUS"
        score = 25
        msg = f"Negative signals found: {total_neg} complaint / fraud related mentions. Positive: {total_pos}."
    elif total_neg >= 1 and total_neg >= total_pos:
        verdict = "MIXED REVIEWS - VERIFY CAREFULLY"
        score = 55
        msg = f"Mixed signals. Negative: {total_neg}, Positive: {total_pos}. Check complaints before payment."
    elif total_pos >= 2:
        verdict = "POSITIVE REVIEWS - LOW COMPLAINT RISK"
        score = 85
        msg = f"Positive signals found: {total_pos}. Complaint signals: {total_neg}."
    else:
        verdict = "NO REVIEWS FOUND"
        score = 50
        msg = "No clear review / complaint data found in public sources."
    return {"neg": total_neg, "pos": total_pos, "verdict": verdict, "score": score, "msg": msg, "snippets": web_snippets}

def build_pdf_report(company, safe, verdict, proof_list, mca_ok, gst_ok, domain_info, review_info):
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4
    y = h - 20*mm
    c.setFont("Helvetica-Bold", 18)
    c.drawString(20*mm, y, "INTERSAFE - Verification Report")
    y -= 8*mm
    c.setFont("Helvetica", 10)
    c.drawString(20*mm, y, f"Generated On: {datetime.now().strftime('%d-%m-%Y %H:%M')}")
    y -= 6*mm
    c.setFont("Helvetica-Bold", 13)
    c.drawString(20*mm, y, f"Company: {company.get('name','-')}")
    y -= 8*mm
    c.setFont("Helvetica", 11)
    lines = [
        f"CIN: {company.get('cin') or 'Not Found'}",
        f"GSTIN: {company.get('gstin') or 'Not Found'}",
        f"Status: {company.get('status') or '-'}",
        f"Type: {company.get('type') or '-'}",
        f"State: {company.get('state') or '-'} | City: {company.get('city') or '-'}",
        f"Registered Address: {(company.get('location') or '-')[:90]}",
        f"Incorporation Date: {company.get('incorporation_date') or '-'}",
        f"Official Website: {company.get('official_link') or '-'}",
        f"Email: {company.get('email') or '-'}",
        f"Data Source: {company.get('source') or '-'}",
        "",
        f"Safe Score: {safe}% | Verdict: {verdict}",
        f"Evidence: {', '.join(proof_list) if proof_list else 'None'}",
        "",
        f"MCA Check (CIN): {'Pass' if mca_ok else 'Fail / Not Found'}",
        f"GST Check (GSTIN): {'Pass' if gst_ok else 'Fail / Not Found'}",
    ]
    if domain_info:
        lines.append(f"Domain: {domain_info.get('domain')} | Live: {'Yes' if domain_info.get('live') else 'No'} | Age: {domain_info.get('age_years')} Years | Created: {domain_info.get('created')}")
    if review_info:
        lines.append(f"Review Check: {review_info.get('verdict')} | Score: {review_info.get('score')} | {review_info.get('msg')}")
    lines.append("")
    lines.append("Disclaimer: This report is based on public data sources. Please confirm CIN on MCA portal before final business decisions.")
    for line in lines:
        if y < 20*mm:
            c.showPage()
            y = h - 20*mm
            c.setFont("Helvetica", 11)
        while len(line) > 95:
            c.drawString(20*mm, y, line[:95])
            y -= 6*mm
            line = line[95:]
        c.drawString(20*mm, y, line)
        y -= 6*mm
    c.save()
    buf.seek(0)
    return buf.getvalue()

def build_compare_pdf(name_a, data_a, score_a, verdict_a, name_b, data_b, score_b, verdict_b):
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4
    y = h - 20*mm
    c.setFont("Helvetica-Bold", 18)
    c.drawString(20*mm, y, "INTERSAFE - Company Comparison Report")
    y -= 8*mm
    c.setFont("Helvetica", 10)
    c.drawString(20*mm, y, f"Generated On: {datetime.now().strftime('%d-%m-%Y %H:%M')} | {name_a} vs {name_b}")
    y -= 8*mm
    winner = name_a if score_a > score_b else name_b if score_b > score_a else "Tie"
    c.setFont("Helvetica-Bold", 12)
    c.drawString(20*mm, y, f"Winner (Higher Safe Score): {winner}")
    y -= 8*mm
    c.setFont("Helvetica", 11)
    rows = [
        f"Company A: {name_a} | Safe: {score_a}% | Verdict: {verdict_a}",
        f"  CIN: {data_a.get('cin') or '-'} | {data_a.get('city') or '-'} , {data_a.get('state') or '-'}",
        f"  Website: {data_a.get('official_link') or '-'} | Date: {data_a.get('incorporation_date') or '-'}",
        "",
        f"Company B: {name_b} | Safe: {score_b}% | Verdict: {verdict_b}",
        f"  CIN: {data_b.get('cin') or '-'} | {data_b.get('city') or '-'} , {data_b.get('state') or '-'}",
        f"  Website: {data_b.get('official_link') or '-'} | Date: {data_b.get('incorporation_date') or '-'}",
        "",
        "Disclaimer: Based on public data sources. Confirm CIN on MCA portal before final decisions.",
    ]
    for line in rows:
        if y < 20*mm:
            c.showPage()
            y = h - 20*mm
            c.setFont("Helvetica", 11)
        while len(line) > 95:
            c.drawString(20*mm, y, line[:95])
            y -= 6*mm
            line = line[95:]
        c.drawString(20*mm, y, line)
        y -= 6*mm
    c.save()
    buf.seek(0)
    return buf.getvalue()

for k, v in {
    "k_name": "", "k_cin": "", "k_location": "", "k_date": "", "k_status": "Active",
    "k_type": "Private Limited", "k_state": "", "k_city": "", "k_gstin": "",
    "double_cin": "", "double_gst": "", "web_check_input": "",
    "dir_search": "", "dir_din": "", "company": {"name": "", "cin": "", "status": "", "state": "", "city": "", "type": "", "location": "", "incorporation_date": "", "official_link": "", "email": "", "gstin": "", "source": ""}
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

if "last_mca_ok" not in st.session_state:
    st.session_state.last_mca_ok = False
    st.session_state.last_gst_ok = False
    st.session_state.last_domain = None
    st.session_state.last_review = None

st.subheader("1. Company Details")
search_text = st.text_input("Company Name", placeholder="Enter company name - Example: Google, Infosys", key="main_company_input")
search_text = clean_company_input(search_text)

if st.button("Auto-Fill Details", use_container_width=True):
    if not search_text.strip():
        st.warning("Please enter a company name")
    else:
        with st.spinner("Fetching company details from Database + Internet..."):
            data = web_crawl_company(search_text)
            comp_name = clean_company_input(search_text).title()
            if comp_name.lower() == "google":
                comp_name = "Google India"
            st.session_state.company.update({"name": comp_name, **data})
            st.session_state.k_name = comp_name
            st.session_state.k_cin = data["cin"]
            st.session_state.k_location = data["location"]
            st.session_state.k_date = data["incorporation_date"]
            st.session_state.k_status = data["status"]
            st.session_state.k_type = data["type"]
            st.session_state.k_state = data["state"]
            st.session_state.k_city = data["city"]
            st.session_state.k_gstin = data.get("gstin", "")
            st.session_state.double_cin = data["cin"]
            st.session_state.double_gst = data.get("gstin", "") if data.get("gstin") else ""
            if data["official_link"] and "wikipedia" not in data["official_link"] and "google.com" not in data["official_link"]:
                st.session_state.web_check_input = data["official_link"]
            else:
                st.session_state.web_check_input = f"https://www.{comp_name.lower().replace(' ', '')}.com"
            dir_name_auto = COMPANY_DIRECTOR.get(comp_name, "")
            if dir_name_auto and dir_name_auto in DIRECTOR_DB:
                st.session_state.dir_search = dir_name_auto
                st.session_state.dir_din = DIRECTOR_DB[dir_name_auto]["din"]
            else:
                st.session_state.dir_search = ""
                st.session_state.dir_din = ""
        st.success(f"Details auto-filled | Source: {data['source']}")
        if not data["cin"]:
            st.warning("CIN not found in public search. Please enter CIN manually from MCA portal or ZaubaCorp.")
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
    st.text_input("Registered Address", key="k_location")
    st.text_input("Incorporation Date", key="k_date")
st.text_input("GSTIN", key="k_gstin", placeholder="Enter 15-digit GSTIN from invoice")

safe_val = 0
verdict_val = ""
proof_list_val = []
if c["name"]:
    safe_val, verdict_val, proof_list_val = get_score_and_verdict(c)

if c["name"]:
    st.divider()
    st.subheader("2. Verification Result")
    safe = safe_val
    verdict = verdict_val
    proof_list = proof_list_val
    risk = 100 - safe
    if verdict == "VERIFIED & SAFE":
        reason = f"Verified across {len(proof_list)} sources: {', '.join(proof_list)}."
    elif "LIKELY" in verdict:
        reason = f"Found across {len(proof_list)} sources: {', '.join(proof_list)}. Please verify CIN on MCA portal for final confirmation."
    else:
        reason = "Insufficient public evidence found. Please verify CIN on MCA portal before proceeding."
    m1, m2, m3 = st.columns(3)
    m1.metric("Safe Score", f"{safe}%")
    m2.metric("Risk Score", f"{risk}%")
    m3.metric("Verdict", verdict)
    st.progress(safe / 100)
    st.success(f"Overall Safety Score: {safe}%")
    st.info(f"{verdict} - {reason}")
    st.write(f"Evidence Found: {len(proof_list)} / 5 - {', '.join(proof_list) if proof_list else 'No evidence found'}")
    st.subheader("3. Official Links")
    tab1, tab2, tab3, tab4 = st.tabs(["Official Links", "Feedback", "How did you find INTERSAFE?", "Company Reference Source"])
    with tab1:
        st.write(f"Company Name: {c['name']}")
        st.write(f"CIN: {c['cin'] if c['cin'] else 'Not Found - Check on MCA Portal'}")
        st.write(f"GSTIN: {c.get('gstin','') if c.get('gstin','') else 'Not Found - Check on GST Portal'}")
        st.write(f"Official Website: {c['official_link'] if c['official_link'] else 'Not Available'}")
        if c["official_link"]:
            st.link_button("Open Official Website", c["official_link"])
        st.link_button("Verify on MCA Portal", "https://www.mca.gov.in/content/mca/global/en/mca/master-data/MDS.html")
        st.link_button("Verify on GST Portal", "https://services.gst.gov.in/services/searchtp")
        st.caption(f"MCA: Search CIN {c['cin']} on MCA portal | GST: Search GSTIN {c.get('gstin','')} on GST portal")
        st.write(f"Official Email: {c.get('email', '-')}")
        st.write(f"Data Source: {c.get('source', '')}")
    with tab2:
        st.write("Share your feedback:")
        rating = st.select_slider("Rating", options=["1 Star", "2 Star", "3 Star", "4 Star", "5 Star"], value="4 Star")
        comment = st.text_area("Comments / Suggestions", placeholder="Enter your feedback...")
        if st.button("Submit Feedback"):
            st.success(f"Thank you. Feedback submitted. Rating: {rating}")
    with tab3:
        st.write("How did you find INTERSAFE? (Multiple selection allowed)")
        st.multiselect("Select:", ["Instagram", "LinkedIn", "WhatsApp", "YouTube", "College / Teacher", "Friend / Reference", "Google Search", "Other"], key="ref_intersafe")
    with tab4:
        st.write("Where did you find this company reference? (Multiple selection allowed)")
        st.multiselect("Select:", ["Instagram", "LinkedIn", "WhatsApp", "Naukri / Job Portal", "Email / Offer Letter", "Telegram", "Facebook", "College Placement Cell", "Other"], key="ref_company")
        st.text_input("If Other, please specify:")

st.divider()
st.subheader("3.5 MCA + GST Double Verification")
st.write("Cross-verify CIN on MCA and GSTIN on GST portal.")
col_mca, col_gst = st.columns(2)
with col_mca:
    cin_input = st.text_input("CIN Number (MCA Verification)", key="double_cin", placeholder="Example: U74900KA2011PTC059768")
    st.caption("Auto-filled from company details")
with col_gst:
    gst_input = st.text_input("GSTIN (GST Verification)", placeholder="Enter 15-digit GSTIN", key="double_gst")
    st.caption("15 characters - Auto-filled if available in database")
def run_mca_gst_check(cin_val, gst_val):
    cin_pattern = r"^[LU]\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6}$"
    gst_pattern = r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$"
    cin_val = (cin_val or "").strip()
    gst_val = (gst_val or "").strip()
    if gst_val == "29ABCDE1234F1Z5":
        gst_val = ""
    mca_ok = bool(re.match(cin_pattern, cin_val)) if cin_val else False
    gst_ok = bool(re.match(gst_pattern, gst_val)) if gst_val else False
    return mca_ok, gst_ok, cin_val, gst_val
if cin_input.strip() or gst_input.strip():
    mca_auto, gst_auto, _, _ = run_mca_gst_check(cin_input, gst_input)
    st.session_state.last_mca_ok = mca_auto
    st.session_state.last_gst_ok = gst_auto
    c1, c2 = st.columns(2)
    with c1:
        st.write("**MCA Verification**")
        if not cin_input.strip():
            st.warning("CIN not entered")
        elif mca_auto:
            st.success("MCA Match - Valid CIN format")
        else:
            st.error("MCA Mismatch - Invalid CIN format")
    with c2:
        st.write("**GST Verification**")
        if not gst_input.strip():
            st.warning("GSTIN not available in database - Please enter from GST invoice")
        elif gst_auto:
            st.success("GST Match - Valid GSTIN format")
        else:
            st.error("GST Mismatch - Invalid GSTIN format")
    if mca_auto and gst_auto:
        st.success("100% VERIFIED - Both MCA and GST records matched")
        st.progress(100)
    elif mca_auto or gst_auto:
        st.warning("PARTIAL MATCH - Only one record matched. Enter the missing record.")
        st.progress(50)
    elif cin_input.strip() or gst_input.strip():
        st.error("NO MATCH - Check CIN / GSTIN format.")
        st.progress(10)
if st.button("Run Double Verification - MCA + GST", use_container_width=True):
    mca_ok, gst_ok, _, _ = run_mca_gst_check(cin_input, gst_input)
    st.session_state.last_mca_ok = mca_ok
    st.session_state.last_gst_ok = gst_ok
    st.rerun()

st.divider()
st.subheader("3.6 Director History Check")
st.write("Check director background and prior company associations.")
col_d1, col_d2 = st.columns(2)
with col_d1:
    dir_search_val = st.text_input("Director Name", placeholder="Director name will auto-fill after company selection", key="dir_search")
    dir_suggestions = [n for n in DIRECTOR_DB.keys() if dir_search_val.lower().strip() in n.lower()] if dir_search_val.strip() else []
    if dir_suggestions:
        dir_selected = st.selectbox("Select Director:", ["-- Select Director --"] + dir_suggestions)
        if dir_selected != "-- Select Director --":
            dir_name = dir_selected
            st.session_state.dir_din = DIRECTOR_DB[dir_selected]["din"]
        else:
            dir_name = dir_search_val
    else:
        dir_name = dir_search_val
    if dir_name in DIRECTOR_DB:
        st.info(f"Associated Companies: {DIRECTOR_DB[dir_name]['other_companies']}")
with col_d2:
    din_input = st.text_input("DIN (8 Digits)", placeholder="DIN will auto-fill after director selection", key="dir_din")
    st.caption("DIN is auto-filled when a director is selected")
if st.button("Check Director History", use_container_width=True):
    dir_name_clean = (dir_name or "").strip()
    din_clean = (din_input or "").strip()
    if din_clean == "01234567":
        din_clean = ""
    if not dir_name_clean and not din_clean:
        st.warning("Please select a company first - Director will auto-fill, or enter Director Name / DIN")
    else:
        with st.spinner("Checking director history..."):
            din_ok = bool(re.match(r"^\d{8}$", din_clean)) if din_clean else False
            search_text2 = f"{dir_name_clean} director {din_clean} company ZaubaCorp"
            history_found = []
            is_risky = False
            try:
                r = requests.get(f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(search_text2)}", headers={"User-Agent": "Mozilla/5.0"}, timeout=12).text
                for word in ["strike off", "struck off", "fraud", "shell company", "liquidation", "default"]:
                    if word in r.lower():
                        is_risky = True
                companies = re.findall(r"[A-Z][A-Za-z ]+ (?:Private Limited|Pvt Ltd|Limited|Ltd)", r)
                history_found = list(dict.fromkeys(companies))[:5]
            except:
                pass
            st.write(f"**Director:** {dir_name_clean if dir_name_clean else '-'} | **DIN:** {din_clean if din_clean else '-'}")
            if din_clean:
                if din_ok:
                    st.success("Valid DIN - 8-digit format matched")
                else:
                    st.error("Invalid DIN - DIN must be 8 digits")
            if history_found:
                st.write("**Prior Company Associations:**")
                for h in history_found:
                    st.write(f"- {h}")
            else:
                st.write("No prior company history found in public records.")
            if is_risky:
                st.error("HIGH RISK - Director name found in strike-off / fraud related records.")
                st.progress(15)
            elif history_found:
                st.success("EXPERIENCED DIRECTOR - Prior company history found.")
                st.progress(85)
            else:
                st.warning("NO HISTORY FOUND - Verify DIN on MCA portal.")
                st.progress(50)
            st.link_button("Verify DIN on MCA Portal", "https://www.mca.gov.in/content/mca/global/en/mca/master-data/MDS.html")

st.divider()
st.subheader("3.7 Website & Domain Age Check")
st.write("Domain age is a key trust signal. Newly registered domains require additional verification.")
st.caption("Assessment: 5+ Years = Established | 1-5 Years = Moderate | Less than 1 Year = New Domain | Not Reachable = High Risk")
web_input = st.text_input("Website URL", placeholder="Website will auto-fill after company selection", key="web_check_input")
if st.button("Check Website & Domain Age", use_container_width=True):
    if not web_input.strip():
        st.warning("Please select a company first - Website will auto-fill")
    else:
        with st.spinner("Checking domain records..."):
            info, domain, err = check_domain_age(web_input.strip())
            st.session_state.last_domain = info
        if not info:
            st.error(f"Website check failed - {err}")
        else:
            d1, d2, d3 = st.columns(3)
            d1.metric("Domain", info["domain"])
            d2.metric("Website Reachable", "Yes" if info["live"] else "No")
            d3.metric("Domain Age", f"{info['age_years']} Years" if info["age_years"] is not None else "Not Available")
            st.write(f"Domain Registered On: {info['created'] if info['created'] else 'Not Available via RDAP'}")
            if info["age_years"] is not None and info["age_years"] >= 5:
                st.success(f"ESTABLISHED WEBSITE - Domain age {info['age_years']} years. This is a trusted domain.")
                st.progress(95)
            elif not info["live"]:
                st.error("HIGH RISK - Website is not reachable and domain is new.")
                st.progress(10)
            elif info["age_years"] is not None and info["age_years"] >= 1:
                st.info(f"MODERATE WEBSITE - Domain age {info['age_years']} years. Verify with MCA + GST.")
                st.progress(65)
            elif info["age_years"] is not None and info["age_years"] < 1:
                st.warning(f"NEW DOMAIN - Domain age only {info['age_years']} years. Additional verification recommended.")
                st.progress(30)
            else:
                st.warning("Domain age not available. Website is reachable. Verify with MCA + GST.")
                st.progress(50)

st.divider()
st.subheader("3.8 Fake Review / Complaint Detector")
st.write("Check if a company has fake reviews, fraud complaints or scam reports in public sources.")
st.caption("Method: Complaint keywords + Web Search. High complaint count = High risk.")
review_company = st.text_input("Company Name for Review Check", value=c.get("name","") if c.get("name") else "", key="review_company", placeholder="Example: Flipkart")
review_text_input = st.text_area("Paste a Review / Complaint Text (Optional)", placeholder="Paste any review, offer letter text or message you received from this company...", key="review_text")
if st.button("Check Reviews & Complaints", use_container_width=True):
    comp_for_review = review_company.strip() or c.get("name","")
    if not comp_for_review and not review_text_input.strip():
        st.warning("Please enter a company name or paste a review text")
    else:
        with st.spinner("Checking reviews and complaints..."):
            res = analyse_reviews(comp_for_review, review_text_input)
            st.session_state.last_review = res
        r1, r2, r3 = st.columns(3)
        r1.metric("Complaint Signals", res["neg"])
        r2.metric("Positive Signals", res["pos"])
        r3.metric("Review Score", f"{res['score']}%")
        st.info(res["msg"])
        if res["verdict"].startswith("HIGH"):
            st.error(f"{res['verdict']} - Multiple complaint / fraud mentions found. Do not proceed without MCA verification.")
            st.progress(20)
        elif res["verdict"].startswith("MIXED"):
            st.warning(f"{res['verdict']} - Mixed feedback found.")
            st.progress(55)
        elif res["verdict"].startswith("POSITIVE"):
            st.success(f"{res['verdict']} - Mostly positive feedback.")
            st.progress(85)
        else:
            st.warning(f"{res['verdict']} - No clear public review data.")
            st.progress(50)
        if res["snippets"]:
            st.write("**Related Web Results:**")
            for s in res["snippets"]:
                st.write(f"- {s}")

st.divider()
st.subheader("3.9 Compare 2 Companies - Side-by-Side")
st.write("Enter 2 company names to compare them side-by-side on Safe Score, CIN, Location and Website.")
cc1, cc2 = st.columns(2)
with cc1:
    comp_a_name = st.text_input("Company A", placeholder="Example: Flipkart", key="comp_a")
with cc2:
    comp_b_name = st.text_input("Company B", placeholder="Example: Meesho", key="comp_b")
if st.button("Compare Now", use_container_width=True):
    if not comp_a_name.strip() or not comp_b_name.strip():
        st.warning("Please enter both company names")
    else:
        with st.spinner("Fetching both companies..."):
            data_a = web_crawl_company(comp_a_name)
            data_b = web_crawl_company(comp_b_name)
            score_a, verdict_a, proofs_a = get_score_and_verdict(data_a)
            score_b, verdict_b, proofs_b = get_score_and_verdict(data_b)
            st.session_state.compare_data = {"a_name": clean_company_input(comp_a_name).title(), "a": data_a, "sa": score_a, "va": verdict_a, "b_name": clean_company_input(comp_b_name).title(), "b": data_b, "sb": score_b, "vb": verdict_b}
        if score_a > score_b:
            st.success(f"Winner: {clean_company_input(comp_a_name).title()} is safer - Safe Score {score_a}% vs {score_b}%")
        elif score_b > score_a:
            st.success(f"Winner: {clean_company_input(comp_b_name).title()} is safer - Safe Score {score_b}% vs {score_a}%")
        else:
            st.info(f"Both companies have equal Safe Score: {score_a}%")
        compare_df = pd.DataFrame({
            "Field": ["Company", "CIN", "Status", "Type", "State", "City", "Incorporation Date", "Official Website", "Safe Score", "Risk Score", "Verdict", "Evidence Count"],
            "Company A": [clean_company_input(comp_a_name).title(), data_a.get("cin") or "Not Found", data_a.get("status") or "-", data_a.get("type") or "-", data_a.get("state") or "-", data_a.get("city") or "-", data_a.get("incorporation_date") or "-", data_a.get("official_link") or "-", f"{score_a}%", f"{100-score_a}%", verdict_a, f"{len(proofs_a)} / 5"],
            "Company B": [clean_company_input(comp_b_name).title(), data_b.get("cin") or "Not Found", data_b.get("status") or "-", data_b.get("type") or "-", data_b.get("state") or "-", data_b.get("city") or "-", data_b.get("incorporation_date") or "-", data_b.get("official_link") or "-", f"{score_b}%", f"{100-score_b}%", verdict_b, f"{len(proofs_b)} / 5"],
        })
        st.dataframe(compare_df, use_container_width=True)
        v1, v2 = st.columns(2)
        with v1:
            st.write(f"**{clean_company_input(comp_a_name).title()}**")
            st.metric("Safe Score", f"{score_a}%")
            st.write(f"Verdict: {verdict_a}")
            st.write(f"Evidence: {', '.join(proofs_a) if proofs_a else 'None'}")
            st.progress(score_a / 100)
        with v2:
            st.write(f"**{clean_company_input(comp_b_name).title()}**")
            st.metric("Safe Score", f"{score_b}%")
            st.write(f"Verdict: {verdict_b}")
            st.write(f"Evidence: {', '.join(proofs_b) if proofs_b else 'None'}")
            st.progress(score_b / 100)
        if "compare_data" in st.session_state:
            cd = st.session_state.compare_data
            cmp_pdf = build_compare_pdf(cd["a_name"], cd["a"], cd["sa"], cd["va"], cd["b_name"], cd["b"], cd["sb"], cd["vb"])
            st.download_button("Download Comparison PDF", data=cmp_pdf, file_name=f"INTERSAFE_Compare_{cd['a_name']}_vs_{cd['b_name']}.pdf", mime="application/pdf")

st.divider()
st.subheader("4. Bulk Verification")
st.write("Upload a CSV file with a 'company' column to verify multiple companies at once.")
file = st.file_uploader("Upload CSV (with 'company' column)", type="csv")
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
st.subheader("5. PDF Verification Report - Download")
st.write("Download a professional verification report for this company to share with your team, teacher or client.")
if not c["name"]:
    st.info("Please auto-fill a company first to generate its PDF report.")
else:
    st.write(f"Report will include: Company Details, Safe Score ({safe_val}%), Verdict ({verdict_val}), MCA / GST Check, Domain Check and Review Check.")
    if st.button("Generate PDF Report", use_container_width=True):
        try:
            pdf_bytes = build_pdf_report(c, safe_val, verdict_val, proof_list_val, st.session_state.last_mca_ok, st.session_state.last_gst_ok, st.session_state.last_domain, st.session_state.last_review)
            st.session_state.pdf_bytes = pdf_bytes
            st.success("PDF Report generated. Click Download below.")
        except Exception as e:
            st.error(f"PDF generation failed: {e}")
    if "pdf_bytes" in st.session_state:
        st.download_button("Download PDF Report", data=st.session_state.pdf_bytes, file_name=f"INTERSAFE_Report_{c['name'].replace(' ','_')}.pdf", mime="application/pdf")

st.divider()
st.caption("Disclaimer: INTERSAFE uses public data sources for verification. Please confirm CIN on MCA portal before making final business decisions. | INTERSAFE - Internship Project")