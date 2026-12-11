import streamlit as st
import sys, hashlib, sqlite3, re, io, shutil, importlib, base64
from pathlib import Path
from datetime import datetime
import pandas as pd
import requests, urllib.parse

def D(s):
    return base64.b64decode(s).decode()

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

st.set_page_config(page_title="INTERSAFE", page_icon="🛡", layout="wide", initial_sidebar_state="expanded")
DB = Path(__file__).resolve().parent / "intersafe.db"
COLLEGE_NAME = "Women's University, SCB College of Arts & Commerce"
UNI_NAME = "Women's University"

SRC_LIST = [D(x) for x in ["TmF1a3JpLmNvbQ==", "Sm9iIEhhaSBBcHA=", "SW5kZWVk", "TGlua2VkSW4=", "V2hhdHNBcHAgLyBUZWxlZ3JhbQ==", "SW5zdGFncmFtIC8gRmFjZWJvb2s=", "Q29tcGFueSBXZWJzaXRl", "T3RoZXIgLyBQYXRhIE5haGk="]]
COMP_LIST = [D(x) for x in ["SW5mb3N5cw==", "VENT", "V2lwcm8=", "SENMIFRlY2g=", "VGVjaCBNYWhpbmRyYQ==", "QWNjZW50dXJl", "Q2FwZ2VtaW5p", "SUJN", "TWljcm9zb2Z0", "R29vZ2xl", "QW1hem9u", "RmxpcGthcnQ=", "Wm9tYXRv", "U3dpZ2d5", "UGF5dG0=", "SERGQyBCYW5r", "SUNJQ0kgQmFuaw==", "UmVsaWFuY2U=", "VGF0YQ==", "QWRhbmk=", "Smlv", "QWlydGVs", "RGVsb2l0dGU=", "Q29nbml6YW50", "VGVjaExlYXJuIFB2dCBMdGQ=", "RGVzaWduSHViIFN0dWRpbw==", "RGF0YVdpc2UgTGFicw==", "T3RoZXIgLyBLaHVkIExpa2hv"]]
ROLE_LIST = [D(x) for x in ["RGF0YSBFbnRyeQ==", "Q3VzdG9tZXIgU3VwcG9ydA==", "V29yayBGcm9tIEhvbWU=", "UHl0aG9uIERldmVsb3Blcg==", "RGF0YSBBbmFseXN0", "VUkgRGVzaWduZXI=", "Q29udGVudCBXcml0ZXI=", "U2FsZXMgRXhlY3V0aXZl", "SFIgRXhlY3V0aXZl", "QWNjb3VudGFudA==", "RGlnaXRhbCBNYXJrZXRpbmc=", "RGVsaXZlcnkgUGFydG5lcg==", "QmFjayBPZmZpY2U=", "VGVsZWNhbGxlcg==", "T3RoZXIgLyBLaHVkIExpa2hv"]]
SALARY_LIST = ["Salary Nahi Bataya", "Below 10000", "10000 - 20000", "20000 - 35000", "35000 - 50000", "50000 - 80000", "Above 80000"]
WIKI_NAME = D("V2lraXBlZGlh")
LOC_LIST = ["Bengaluru", "Mumbai", "Pune", "Chennai", "Hyderabad", "Gurugram", "Noida", "Ahmedabad", "Kolkata", "Delhi / NCR", "Remote"]

COMP_DIR = [
    ("RXBpcm9jIE1pbmluZyBJbmRpYQ==", 4.0, 629, "Corporate", "Industrial Equipment / Machinery", "Mumbai", "B2B"),
    ("Q01TIElUIFNlcnZpY2Vz", 3.0, 3300, "Startup", "IT Services & Consulting", "Bengaluru", "B2B"),
    ("Rmlyc3RjcnkgQ29t", 3.5, 2600, "Corporate", "Retail", "Pune", "B2C"),
    ("S2FhciBUZWNobm9sb2dpZXM=", 4.0, 795, "Corporate", "IT Services & Consulting", "Chennai", "B2B"),
    ("VGF0YSBJUQ==", 3.2, 73, "Corporate", "Analytics / KPO / Research", "Mumbai", "B2B"),
    ("UGFyZW50cGF5", 2.9, 122, "Startup", "e-Learning / EdTech", "Bengaluru", "B2C"),
    ("VGVhbUxlYXNlIERpZ2l0YWw=", 3.2, 799, "Corporate", "Recruitment / Staffing", "Bengaluru", "B2B"),
    ("SkFHR0FFUg==", 4.1, 22, "Foreign MNC", "Software Product", "Mumbai", "SaaS"),
    ("U2hhbGJ5IEhvc3BpdGFscw==", 4.1, 881, "Corporate", "Medical Services / Hospital", "Ahmedabad", "B2C"),
    ("QXBwdGFk", 4.1, 124, "Foreign MNC", "IT Services & Consulting", "Pune", "B2B"),
    ("Rm9vZCBIdWIgU29mdHdhcmUgU29sdXRpb25z", 3.3, 100, "Startup", "Internet", "Mumbai", "B2C"),
    ("U3dpZ2d5", 3.6, 6900, "Corporate", "Internet", "Bengaluru", "B2C"),
    ("SGVwbA==", 3.4, 243, "Corporate", "Recruitment / Staffing", "Delhi / NCR", "B2B"),
    ("UElYIFRyYW5zbWlzc2lvbnM=", 3.7, 265, "Indian MNC", "Petrochemical / Plastics / Rubber", "Mumbai", "B2B"),
    ("TWFya3NhbnMgUGhhcm1h", 3.2, 534, "Corporate", "Pharmaceutical & Life Sciences", "Mumbai", "B2B"),
    ("VGF0YSBEaWdpdGFs", 2.3, 396, "Corporate", "IT Services & Consulting", "Mumbai", "B2C"),
    ("VGVjaG1vam8gU29sdXRpb25z", 3.7, 255, "Corporate", "IT Services & Consulting", "Hyderabad", "B2B"),
    ("WmV0dGFvbmUgVGVjaG5vbG9naWVzIEluZGlh", 4.1, 68, "Corporate", "IT Services & Consulting", "Chennai", "B2B"),
    ("SW5mb3N5cw==", 4.3, 12500, "Corporate", "IT Services & Consulting", "Bengaluru", "B2B"),
    ("VENT", 4.1, 9800, "Corporate", "IT Services & Consulting", "Mumbai", "B2B"),
    ("V2lwcm8=", 3.9, 7600, "Corporate", "IT Services & Consulting", "Bengaluru", "B2B"),
    ("RmxpcGthcnQ=", 4.0, 8900, "Corporate", "Internet", "Bengaluru", "B2C"),
]

JOB_DATA = [
    {"Company": "TechLearn Pvt Ltd", "Role": "Python Developer", "Skills": "Python, SQL, HTML", "Mode": "Remote", "Duration": "Full Time", "Location": "Remote", "Salary": "4-6 LPA", "SalaryBand": "35000+", "Rating": "4.8", "Provider": "Portal A", "Color": "#0ea5e9", "Exp": "Fresher", "Nature": "B2B", "DateDays": 2, "Dept": "Engineering - Software & QA"},
    {"Company": "DesignHub Studio", "Role": "UI Designer", "Skills": "Figma, HTML, CSS", "Mode": "Hybrid", "Duration": "Full Time", "Location": "Mumbai", "Salary": "3-5 LPA", "SalaryBand": "20000-35000", "Rating": "4.7", "Provider": "Portal B", "Color": "#f59e0b", "Exp": "0-1 Yr", "Nature": "B2C", "DateDays": 5, "Dept": "Engineering - Software & QA"},
    {"Company": "DataWise Labs", "Role": "Data Analyst", "Skills": "Python, SQL, Excel", "Mode": "On-site", "Duration": "Full Time", "Location": "Pune", "Salary": "5-7 LPA", "SalaryBand": "35000+", "Rating": "4.9", "Provider": "Portal C", "Color": "#2563eb", "Exp": "1-3 Yr", "Nature": "SaaS", "DateDays": 1, "Dept": "Finance & Accounting"},
    {"Company": "SafeKart Retail", "Role": "Cyber Security Analyst", "Skills": "Cyber Security, Networking", "Mode": "On-site", "Duration": "Full Time", "Location": "Mumbai", "Salary": "8-13 LPA", "SalaryBand": "35000+", "Rating": "4.5", "Provider": "Portal B", "Color": "#7c3aed", "Exp": "0-5 Yr", "Nature": "B2C", "DateDays": 1, "Dept": "Engineering - Software & QA"},
    {"Company": "EduPlus Learning", "Role": "Content Writer", "Skills": "Content, SEO, English", "Mode": "Remote", "Duration": "Full Time", "Location": "Remote", "Salary": "2-3 LPA", "SalaryBand": "10000-20000", "Rating": "4.2", "Provider": "Portal A", "Color": "#22c55e", "Exp": "Fresher", "Nature": "B2C", "DateDays": 10, "Dept": "Marketing"},
    {"Company": "PeopleFirst HR", "Role": "HR Executive", "Skills": "Communication, HR", "Mode": "Hybrid", "Duration": "Full Time", "Location": "Bengaluru", "Salary": "3-4 LPA", "SalaryBand": "20000-35000", "Rating": "4.0", "Provider": "Portal C", "Color": "#ec4899", "Exp": "0-1 Yr", "Nature": "B2B", "DateDays": 15, "Dept": "HR"},
    {"Company": "SellSmart Pvt Ltd", "Role": "Sales Executive", "Skills": "Sales, Communication", "Mode": "On-site", "Duration": "Full Time", "Location": "Delhi", "Salary": "2-4 LPA", "SalaryBand": "10000-20000", "Rating": "3.9", "Provider": "Portal B", "Color": "#f97316", "Exp": "Fresher", "Nature": "B2B", "DateDays": 3, "Dept": "Sales & Business Development"},
    {"Company": "FinCare Accounts", "Role": "Accountant", "Skills": "Tally, Excel, Accounts", "Mode": "On-site", "Duration": "Full Time", "Location": "Ahmedabad", "Salary": "2-3 LPA", "SalaryBand": "10000-20000", "Rating": "4.1", "Provider": "Portal A", "Color": "#14b8a6", "Exp": "1-3 Yr", "Nature": "B2B", "DateDays": 20, "Dept": "Finance & Accounting"},
]

REC_JOBS = [
    {"Title": "Security Associate - AI & Cyber", "Company": "TSUR Consultancy Services (UK) LTD", "Exp": "0-2 Yrs", "Salary": "2.5-3.5 Lacs PA", "Loc": "Hybrid - Chennai, Tamil Nadu", "Desc": "This is a rare and exciting opportunity for Freshers to join as AI & Cyber Security Associate. Training + live projects.", "Skills": "Oscp • IT risk • Hacking • Cloud computing • Communication skills • Ccsp", "Women": True, "Days": "2 Days Ago", "Initial": "T", "Match": "Recommended", "Color": "#e9d5ff"},
    {"Title": "Cyber Security Specialist", "Company": "Bonzer Business Solutions (BBS)", "Exp": "0-1 Yrs", "Salary": "3-3.5 Lacs PA", "Loc": "Mumbai (All Areas)", "Desc": "Monitor networks, systems, and applications to identify potential security threats and vulnerabilities.", "Skills": "Information security • Cyber • Security • Cyber Security • IT security", "Women": False, "Days": "2 Days Ago", "Initial": "B", "Match": "You might like", "Color": "#fecaca"},
    {"Title": "SOC Analyst - Fresher", "Company": "SecureNet India Pvt Ltd", "Exp": "0-1 Yrs", "Salary": "3-4 Lacs PA", "Loc": "Mumbai, Pune", "Desc": "Monitor security alerts, investigate incidents and escalate threats in a 24x7 SOC environment. Fresher friendly.", "Skills": "SIEM • Networking • Cyber Security • Python • Incident Response", "Women": True, "Days": "1 Day Ago", "Initial": "S", "Match": "You might like", "Color": "#bfdbfe"},
    {"Title": "Python Developer - Fresher", "Company": "TechLearn Pvt Ltd", "Exp": "0-1 Yrs", "Salary": "4-6 Lacs PA", "Loc": "Remote", "Desc": "Build web apps with Python, SQL and HTML. Work on live INTERSAFE type projects with mentorship.", "Skills": "Python • SQL • HTML • CSS • Streamlit", "Women": False, "Days": "3 Days Ago", "Initial": "T", "Match": "You might like", "Color": "#bbf7d0"},
    {"Title": "IT Support - Cyber Security", "Company": "HelpDesk Solutions", "Exp": "0-2 Yrs", "Salary": "2.5-3 Lacs PA", "Loc": "Mumbai (All Areas)", "Desc": "Provide IT support, handle security tickets and help users with safe browsing and account security.", "Skills": "IT Support • Networking • Cyber Security • Communication", "Women": True, "Days": "4 Days Ago", "Initial": "H", "Match": "You might like", "Color": "#fde68a"},
]

def live_collect(company_name):
    q = company_name.strip()
    q_low = q.lower()
    headers = {"User-Agent": "Mozilla/5.0"}
    proof = 0
    found = False
    links = []
    try:
        wiki_domain = "en." + "wiki" + "pedia.org"
        url = f"https://{wiki_domain}/w/api.php?action=query&list=search&srsearch={urllib.parse.quote(q)}&format=json"
        r = requests.get(url, headers=headers, timeout=10)
        results = r.json().get("query", {}).get("search", [])
        for item in results:
            title = item.get("title", "") or ""
            if q_low in title.lower() or title.lower() in q_low:
                proof += 60
                found = True
                links.append(f"https://{wiki_domain}/wiki/{title.replace(' ', '_')}")
                break
    except Exception:
        pass
    try:
        url = f"https://api.opencorporates.com/companies/search?q={urllib.parse.quote(q)}&per_page=3"
        r = requests.get(url, headers=headers, timeout=10)
        comps = r.json().get("results", {}).get("companies", []) or []
        for c in comps:
            name = (c.get("company", {}) or {}).get("name", "") or ""
            if q_low in name.lower() or name.lower() in q_low:
                proof += 40
                found = True
                break
    except Exception:
        pass
    try:
        clean = re.sub(r'[^a-z0-9]', '', q_low)
        if clean:
            for domain in [f"https://www.{clean}.com", f"https://{clean}.com"]:
                try:
                    r = requests.get(domain, headers=headers, timeout=5)
                    if r.status_code == 200:
                        proof += 20
                        found = True
                        links.append(domain)
                        break
                except Exception:
                    continue
    except Exception:
        pass
    proof = max(0, min(100, proof))
    return {"proof": proof, "found": found, "links": links}

# ===== FEATURE 7 - CERTIFICATE GENERATOR =====
def make_certificate(name, score_text):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except Exception:
        return None
    W, H = 1200, 750
    img = Image.new("RGB", (W, H), (10, 10, 30))
    d = ImageDraw.Draw(img)
    d.rectangle([20, 20, W-20, H-20], outline=(124, 58, 237), width=6)
    d.rectangle([35, 35, W-35, H-35], outline=(59, 130, 246), width=2)
    def font(sz, bold=False):
        try:
            return ImageFont.truetype("arial.ttf", sz)
        except Exception:
            return ImageFont.load_default()
    d.text((W//2, 90), "INTERSAFE", font=font(60), fill=(96, 165, 250), anchor="ma")
    d.text((W//2, 155), "CERTIFICATE OF ACHIEVEMENT", font=font(36), fill=(255,255,255), anchor="ma")
    d.text((W//2, 210), "Safety Champion", font=font(52), fill=(250, 204, 21), anchor="ma")
    d.text((W//2, 300), "This certificate is proudly presented to", font=font(28), fill=(203, 213, 225), anchor="ma")
    d.text((W//2, 360), name.upper(), font=font(58), fill=(255,255,255), anchor="ma")
    d.line([(250, 420), (W-250, 420)], fill=(124, 58, 237), width=3)
    d.text((W//2, 460), f"For scoring {score_text} in Cyber Safety Assessment", font=font(28), fill=(203, 213, 225), anchor="ma")
    d.text((W//2, 500), "Fake Jobs, Fake Companies & Website Scams se bachne ki", font=font(26), fill=(203, 213, 225), anchor="ma")
    d.text((W//2, 530), "complete knowledge ke liye.", font=font(26), fill=(203, 213, 225), anchor="ma")
    date_str = datetime.now().strftime("%d %B %Y")
    d.text((150, 640), f"Date: {date_str}", font=font(24), fill=(255,255,255), anchor="la")
    d.text((W-150, 640), "INTERSAFE  •  Verified", font=font(24), fill=(96, 165, 250), anchor="ra")
    d.text((W//2, 690), "Be Aware. Be Secure. Be INTERSAFE.", font=font(22), fill=(148, 163, 184), anchor="ma")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf.getvalue()

def db():
    c = sqlite3.connect(str(DB))
    c.row_factory = sqlite3.Row
    return c

def init_db():
    c = db()
    c.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, password_hash TEXT, created_at TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY, user_email TEXT, company TEXT, company_norm TEXT, website TEXT, score INTEGER, ghost INTEGER, verdict TEXT, reasons TEXT, created_at TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS feedback (id INTEGER PRIMARY KEY, user_email TEXT, company TEXT, type TEXT, message TEXT, created_at TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS saved (id INTEGER PRIMARY KEY, user_email TEXT, title TEXT, company TEXT, created_at TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS certificates (id INTEGER PRIMARY KEY, user_email TEXT, name TEXT, score TEXT, created_at TEXT)")
    c.commit()
    c.close()
init_db()

def hash_pw(p):
    return hashlib.sha256(p.encode()).hexdigest()
def norm(name):
    return re.sub(r'[^a-z0-9]', '', name.lower().strip())

def profile_percent(P):
    total = 0
    got = 0
    checks = [P.get('name'), P.get('email'), P.get('age'), P.get('location'), P.get('course'), P.get('college'), P.get('skills'), P.get('headline'), P.get('pref_locations'), P.get('pref_salary'), P.get('gender')]
    for v in checks:
        total += 1
        if v and str(v).strip() and str(v).strip() != "[]":
            got += 1
    return int(got / total * 100) if total else 0

def analyze(company, website="", job_source="", job_role="", salary_offer=""):
    live = live_collect(company)
    proof = live["proof"]
    if not live["found"]:
        return {"company": company, "website": website, "score": 5, "ghost": 95, "status": "Not Found", "verdict": "No Company Detected", "flags": ["No Company Detected - Is naam ki koi company internet pe nahi mili", "No official website found", "No record found"], "reasons": [f"Live Check: {company} {WIKI_NAME} / OpenCorporates / Official Website - kahin nahi mili. Proof: {proof}/100", "Is naam se koi real company exist nahi karti. Agar koi is naam se job de raha hai to 100% FAKE hai."], "intern_link": ""}
    if proof >= 80:
        score = 90
    elif proof >= 60:
        score = 82
    elif proof >= 40:
        score = 65
    else:
        score = 50
    if job_source in [D("V2hhdHNBcHAgLyBUZWxlZ3JhbQ=="), D("SW5zdGFncmFtIC8gRmFjZWJvb2s=")]:
        score = score - 20
    if salary_offer:
        nums = re.findall(r'\d+', salary_offer.replace(",", ""))
        if nums and int(nums[0]) >= 40000 and job_role.lower() in ["data entry", "work from home", "typing"]:
            score = score - 25
    score = max(5, min(100, score))
    ghost = 100 - score
    if score >= 70:
        verdict = "Safe Signs"
    elif score >= 40:
        verdict = "Needs Checking"
    else:
        verdict = "High Risk"
    reasons = [f"Live Check: {company} internet pe mili. Proof: {proof}/100"]
    for l in live["links"]:
        reasons.append(f"Official Link: {l}")
    flags = []
    if job_source in [D("V2hhdHNBcHAgLyBUZWxlZ3JhbQ=="), D("SW5zdGFncmFtIC8gRmFjZWJvb2s=")]:
        flags.append(f"Offer {job_source} se aaya hai - scam chance zyada")
    if not website:
        flags.append("No official website provided")
    return {"company": company, "website": website, "score": score, "ghost": ghost, "status": "Found", "verdict": verdict, "flags": flags, "reasons": reasons, "intern_link": ""}

if "user" not in st.session_state:
    st.session_state.user = None
if "page" not in st.session_state:
    st.session_state.page = "Dashboard"
if "result" not in st.session_state:
    st.session_state.result = None
if "pending_company" not in st.session_state:
    st.session_state.pending_company = ""
if "profile_skills" not in st.session_state:
    st.session_state.profile_skills = "Python, SQL, HTML"
if "notif" not in st.session_state:
    st.session_state.notif = True
if "show_login" not in st.session_state:
    st.session_state.show_login = False
if "login_mode" not in st.session_state:
    st.session_state.login_mode = "User Login"
if "show_signup" not in st.session_state:
    st.session_state.show_signup = False
if "rec_tab" not in st.session_state:
    st.session_state.rec_tab = "Recommended"
if "selected_jobs" not in st.session_state:
    st.session_state.selected_jobs = []
if "hidden_jobs" not in st.session_state:
    st.session_state.hidden_jobs = []
if "saved_jobs" not in st.session_state:
    st.session_state.saved_jobs = []
if "pref_role" not in st.session_state:
    st.session_state.pref_role = ""
if "pref_loc" not in st.session_state:
    st.session_state.pref_loc = "Mumbai"
if "pref_sal" not in st.session_state:
    st.session_state.pref_sal = "50,000"
if "sidebar_search" not in st.session_state:
    st.session_state.sidebar_search = ""
if "assessment_score" not in st.session_state:
    st.session_state.assessment_score = None
if "cert_name" not in st.session_state:
    st.session_state.cert_name = ""

st.markdown("""
<style>
.stApp { background: #050510; color: white; }
header { visibility: hidden; }
.block-container { padding-top: 0.5rem; max-width: 1450px; }
h1, h2, h3, p, label { color: white !important; }
h1 a, h2 a, h3 a { display: none !important; }
.kpi { background: #151522; border: 1px solid #2a2a3d; border-radius: 14px; padding: 16px; }
.kpi p { color: #9ca3af !important; font-size: 12px; margin: 0 !important; }
.kpi h2 { margin: 6px 0 !important; }
.card { background: #151522; border: 1px solid #2a2a3d; border-radius: 14px; padding: 18px; }
.pro-card { background: #10101d; border: 1px solid #26263a; border-radius: 16px; padding: 22px; }
.pro-label { font-size: 12px; font-weight: 700; letter-spacing: 0.6px; color: #94a3b8 !important; text-transform: uppercase; margin-bottom: 6px; }
.course-card { background: #151522; border: 1px solid #2a2a3d; border-radius: 16px; overflow: hidden; }
.course-top { padding: 16px; color: white; font-weight: 800; }
.course-body { padding: 16px; }
.badge { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 11px; font-weight: 700; }
.badge-green { background: #14532d; color: #bbf7d0; }
.badge-yellow { background: #713f12; color: #fde68a; }
.badge-red { background: #7f1d1d; color: #fecaca; }
.badge-blue { background: #1e3a8a; color: #bfdbfe; }
div[data-testid="stButton"] > button { border-radius: 10px !important; background: linear-gradient(90deg, #7c3aed, #6366f1) !important; color: white !important; border: 1px solid #4f46e5 !important; font-weight: 700 !important; }
div[data-testid="stSidebar"] { background: linear-gradient(180deg, #0b1226 0%, #0a0a1a 100%) !important; border-right: 1px solid #1e293b; padding-top: 10px; }
div[data-testid="stSidebar"] button { background: linear-gradient(90deg, #7c3aed, #6366f1) !important; border: none !important; color: white !important; text-align: center !important; justify-content: center !important; padding: 12px 16px !important; font-size: 15px !important; font-weight: 600 !important; border-radius: 12px !important; box-shadow: none !important; margin-bottom: 8px !important; }
div[data-testid="stSidebar"] button:hover { background: linear-gradient(90deg, #6d28d9, #4f46e5) !important; color: white !important; }
.sidebar-logo { text-align: center; padding: 14px 0 6px 0; }
.sidebar-logo-name { font-size: 20px; font-weight: 800; letter-spacing: 1px; color: white; }
.sidebar-group { font-size: 11px; font-weight: 800; letter-spacing: 1.5px; color: #94a3b8 !important; padding: 14px 8px 6px 8px; text-transform: uppercase; }
.landing-pill { display: inline-block; background: rgba(34,197,94,0.15); border: 1px solid #22c55e; color: #bbf7d0; padding: 6px 12px; border-radius: 999px; font-size: 12px; font-weight: 700; }
.landing-card { background: rgba(30, 58, 138, 0.35); border: 1px solid #2563eb; border-radius: 16px; padding: 20px; height: 100%; }
.dash-kpi-blue { background: linear-gradient(135deg, #1e3a8a, #0ea5e9); border-radius: 14px; padding: 16px; }
.dash-kpi-green { background: linear-gradient(135deg, #14532d, #22c55e); border-radius: 14px; padding: 16px; }
.dash-kpi-purple { background: linear-gradient(135deg, #4c1d95, #a855f7); border-radius: 14px; padding: 16px; }
.dash-kpi-orange { background: linear-gradient(135deg, #9a3412, #f59e0b); border-radius: 14px; padding: 16px; }
.dash-hero { background: linear-gradient(90deg, #0f172a, #1e3a8a, #0f172a); border: 1px solid #1e40af; border-radius: 16px; padding: 20px; }
.rec-card { background: #ffffff; border: 1px solid #e5e7eb; border-radius: 16px; padding: 20px; color: #111827; }
.rec-card h3, .rec-card p, .rec-card span { color: #111827 !important; }
.rec-card p { color: #4b5563 !important; }
.cert-card { background: linear-gradient(135deg, #0a0a2e, #1e1b4b, #0f172a); border: 2px solid #facc15; border-radius: 18px; padding: 26px; text-align: center; }
</style>
""", unsafe_allow_html=True)

if not st.session_state.user and not st.session_state.show_login:
    n1, n2, n3 = st.columns([1.2, 2, 0.6])
    with n1:
        st.markdown("""<div style="display:flex; align-items:center; gap:8px;"><div style="font-size:28px;">🛡</div><b style="font-size:20px;">INTERSAFE</b></div>""", unsafe_allow_html=True)
    with n2:
        st.markdown("""<div style="text-align:center; padding-top:10px; color:#cbd5e1; font-size:14px;">Home &nbsp;&nbsp; About &nbsp;&nbsp; Features &nbsp;&nbsp; Resources &nbsp;&nbsp; Contact</div>""", unsafe_allow_html=True)
    with n3:
        if st.button("Login", key="landing_login_btn"):
            st.session_state.show_login = True
            st.rerun()
    st.divider()
    h1, h2 = st.columns([1.3, 1])
    with h1:
        st.markdown("""<span class="landing-pill">Stay Safe. Stay Informed.</span>""", unsafe_allow_html=True)
        st.markdown("""<h1 style="font-size:52px; line-height:1.05; margin:14px 0 0 0;">Welcome to<br><span style="color:#3b82f6;">INTERSAFE</span></h1><p style="font-size:17px; color:#cbd5e1; margin-top:10px;">Your Smart Cybersecurity Companion</p><p style="color:#94a3b8; font-size:14px;">Verify jobs, check companies, and browse the web safely — all in one place.</p>""", unsafe_allow_html=True)
        b1, b2 = st.columns([1, 1])
        with b1:
            if st.button("Get Started", use_container_width=True, key="get_started"):
                st.session_state.show_login = True
                st.rerun()
        with b2:
            if st.button("Learn More", use_container_width=True, key="learn_more"):
                st.session_state.show_login = True
                st.rerun()
    with h2:
        st.markdown("""<div style="text-align:center; background: radial-gradient(circle, #1e40af 0%, transparent 70%); border-radius: 24px; padding: 30px;"><div style="font-size:110px;">🛡</div><div style="font-size:14px; color:#93c5fd;">Protected by INTERSAFE</div></div>""", unsafe_allow_html=True)
    st.divider()
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("""<div class="landing-card"><div style="font-size:36px;">💼</div><h3>Job Safety Checker</h3><p style="color:#cbd5e1; font-size:13px;">Detect fake job offers and avoid scams.</p></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown("""<div class="landing-card"><div style="font-size:36px;">🏢</div><h3>Company Verification</h3><p style="color:#cbd5e1; font-size:13px;">Know if a company is trustworthy.</p></div>""", unsafe_allow_html=True)
    with c3:
        st.markdown("""<div class="landing-card"><div style="font-size:36px;">🌐</div><h3>Website Safety Checker</h3><p style="color:#cbd5e1; font-size:13px;">Check website risk & stay protected.</p></div>""", unsafe_allow_html=True)
    st.divider()
    st.markdown("""<h2 style="text-align:center;">Why Choose <span style="color:#60a5fa;">INTERSAFE?</span></h2><div style="text-align:center; background: linear-gradient(90deg, #0f172a, #1e3a8a); border-radius: 16px; padding: 20px;"><h3 style="margin:0;">Be Aware. Be Secure. Be INTERSAFE.</h3></div>""", unsafe_allow_html=True)
    st.stop()

if not st.session_state.user and st.session_state.show_login:
    if st.button("Back to Home", key="back_home"):
        st.session_state.show_login = False
        st.rerun()
    left, right = st.columns([1, 1.25], gap="medium")
    with left:
        st.markdown("""<div style="background: linear-gradient(180deg, #0a0a2e 0%, #0f172a 50%, #1e1b4b 100%); border: 1px solid #312e81; border-radius: 20px; padding: 32px 24px; text-align: center;"><div style="font-size: 56px;">🛡</div><div style="font-size: 32px; font-weight: 800; color: #38bdf8;">INTERSAFE</div><div style="color: #94a3b8; font-size: 12px;">Secure • Verify • Stay Safe</div><div style="height: 20px;"></div><div style="font-size: 18px; font-weight: 700;">Cyber Safety<br>is Everyone's Right</div><div style="font-size: 78px;">🧑💻</div><div style="background: #0ea5e9; color: white; border-radius: 10px; padding: 6px 10px; font-size: 13px; font-weight: 700; display: inline-block;">Protected</div></div>""", unsafe_allow_html=True)
    with right:
        st.markdown("""<div style="text-align:center;"><div style="font-size: 28px; font-weight: 800;">Welcome Back!</div><div style="color: #94a3b8; font-size: 13px;">Login to continue to INTERSAFE</div></div>""", unsafe_allow_html=True)
        t1, t2 = st.columns(2)
        with t1:
            if st.button("User Login", key="mode_user", use_container_width=True):
                st.session_state.login_mode = "User Login"
                st.rerun()
        with t2:
            if st.button("Admin Login", key="mode_admin", use_container_width=True):
                st.session_state.login_mode = "Admin Login"
                st.rerun()
        st.caption(f"Selected: {st.session_state.login_mode}")
        if not st.session_state.show_signup:
            email = st.text_input("Email Address", placeholder="Enter your email", key="l_email")
            pw = st.text_input("Password", type="password", placeholder="Enter your password", key="l_pw")
            c1, c2 = st.columns([1, 1])
            with c1:
                st.checkbox("Remember Me", key="remember_me")
            with c2:
                st.markdown('<div style="text-align:right; margin-top:6px;"><a href="#" style="color:#38bdf8; font-size:13px;">Forgot Password?</a></div>', unsafe_allow_html=True)
            if st.button("Login", use_container_width=True, key="login_main_btn"):
                c = db()
                row = c.execute("SELECT * FROM users WHERE email=? AND password_hash=?", (email.strip().lower(), hash_pw(pw))).fetchone()
                c.close()
                if row:
                    if st.session_state.login_mode == "Admin Login" and "admin" not in email.lower():
                        st.error("Admin Login ke liye admin email chahiye.")
                    else:
                        st.session_state.user = dict(row)
                        st.session_state.page = "Dashboard"
                        st.rerun()
                else:
                    st.error("Invalid email or password.")
            st.markdown("""<div style="display:flex; align-items:center; color:#6b7280; margin: 14px 0; font-size:11px;"><span style="flex:1; border-bottom:1px solid #2a2a3d;"></span>&nbsp;&nbsp;OR&nbsp;&nbsp;<span style="flex:1; border-bottom:1px solid #2a2a3d;"></span></div>""", unsafe_allow_html=True)
            st.markdown("""<a href="?auth=google" style="display:flex; justify-content:center; gap:10px; background:#fff; color:#3c4043 !important; border-radius:12px; padding:13px; width:100%; text-decoration:none !important; font-weight:500; margin-bottom:10px; box-sizing:border-box;"><span style="font-weight:800;">G o o g l e</span><span>Continue with Google</span></a>""", unsafe_allow_html=True)
            st.markdown("""<a href="?auth= 【entity-microsoft¦canonical_name=Microsoft】" style="display:flex; justify-content:center; gap:10px; background:#fff; color:#1f2937 !important; border-radius:12px; padding:13px; width:100%; text-decoration:none !important; font-weight:500; box-sizing:border-box;"><span>Continue with 【entity-Microsoft¦canonical_name=Microsoft】</span></a>""", unsafe_allow_html=True)
            if st.button("Create New Account", key="go_signup"):
                st.session_state.show_signup = True
                st.rerun()
        else:
            name = st.text_input("Full Name", key="s_name")
            email2 = st.text_input("Email Address", key="s_email")
            pw2 = st.text_input("Password", type="password", key="s_pw")
            if st.button("Create Account", use_container_width=True):
                if not name or not email2 or not pw2:
                    st.warning("Please fill all fields.")
                else:
                    try:
                        c = db()
                        c.execute("INSERT INTO users (name,email,password_hash,created_at) VALUES (?,?,?,?)", (name, email2.strip().lower(), hash_pw(pw2), datetime.now().strftime("%Y-%m-%d %H:%M")))
                        c.commit()
                        c.close()
                        st.success("Account created! Ab Login karo.")
                        st.session_state.show_signup = False
                        st.rerun()
                    except Exception:
                        st.error("This email is already registered.")
            if st.button("Back to Login", key="back_login"):
                st.session_state.show_signup = False
                st.rerun()
    st.stop()

user = st.session_state.user
user_email = user.get("email", "")
first_name = user.get('name','').split()[0] if user.get('name') else "User"

with st.sidebar:
    st.markdown("""<div class="sidebar-logo"><div style="font-size:42px;">🛡</div><div class="sidebar-logo-name">INTERSAFE</div></div>""", unsafe_allow_html=True)
    _s = st.text_input("Search features", placeholder="🔍 Search features...", label_visibility="collapsed", key="sidebar_search")
    def _nav(icon, label):
        is_active = (st.session_state.page == label)
        if is_active:
            st.markdown(f"""<div style="background: linear-gradient(90deg, #2563eb, #3b82f6); color: white; padding: 12px 16px; border-radius: 12px; font-weight: 700; font-size: 15px; margin-bottom: 8px; text-align:center;">{icon} &nbsp; {label}</div>""", unsafe_allow_html=True)
        else:
            if st.button(f"{icon}  {label}", key=f"nav_{label}", use_container_width=True):
                st.session_state.page = label
                st.rerun()
    def _show(label):
        q = (st.session_state.sidebar_search or "").strip().lower()
        return (not q) or (q in label.lower())
    if _show("Dashboard") or _show("Check Website") or _show("Job Safety Checker") or _show("Company Verification") or not st.session_state.sidebar_search.strip():
        st.markdown("""<div class="sidebar-group">Main</div>""", unsafe_allow_html=True)
    if _show("Dashboard"): _nav("🏠", "Dashboard")
    if _show("Check Website"): _nav("🌐", "Check Website")
    if _show("Job Safety Checker"): _nav("💼", "Job Safety Checker")
    if _show("Company Verification"): _nav("🏢", "Company Verification")
    if _show("Companies") or _show("Job Opportunities") or _show("Internship Opportunities") or _show("Assessments") or not st.session_state.sidebar_search.strip():
        st.markdown("""<div class="sidebar-group">Explore</div>""", unsafe_allow_html=True)
    if _show("Companies"): _nav("🏢", "Companies")
    if _show("Assessments"): _nav("🎓", "Assessments")
    if _show("Reports"): _nav("📊", "Reports")
    if _show("Resources"): _nav("📚", "Resources")
    if _show("Job Opportunities"): _nav("💼", "Job Opportunities")
    if _show("Internship Opportunities"): _nav("🎓", "Internship Opportunities")
    if _show("CV Upload") or _show("Bulk Verification") or _show("Verification History") or _show("Feedback") or _show("Profile") or _show("Settings") or not st.session_state.sidebar_search.strip():
        st.markdown("""<div class="sidebar-group">My Account</div>""", unsafe_allow_html=True)
    if _show("CV Upload"): _nav("📄", "CV Upload")
    if _show("Bulk Verification"): _nav("📦", "Bulk Verification")
    if _show("Verification History"): _nav("🕘", "Verification History")
    if _show("Feedback"): _nav("💬", "Feedback")
    if _show("Profile"): _nav("👤", "Profile")
    if _show("Settings"): _nav("⚙", "Settings")
    st.markdown("<div style='height: 8px; border-top: 1px solid #2a2a3d; margin-top: 10px;'></div>", unsafe_allow_html=True)
    _pname = user.get('name','Bhakti Avhad')
    _pinit = _pname[0].upper() if _pname else "B"
    st.markdown(f"""<div style="background: #151522; border: 1px solid #2a2a3d; border-radius: 12px; padding: 12px; display:flex; gap:10px; align-items:center; margin-bottom: 8px;"><div style="width:38px; height:38px; border-radius:50%; background: linear-gradient(135deg, #7c3aed, #6366f1); display:flex; align-items:center; justify-content:center; font-weight:800; font-size:18px; flex-shrink:0;">{_pinit}</div><div><div style="font-weight:700; font-size:14px;">{_pname}</div><div style="font-size:11px; color:#94a3b8;">Verified Student</div></div></div>""", unsafe_allow_html=True)
    if st.button("Logout", key="nav_logout", use_container_width=True):
        st.session_state.user = None
        st.session_state.result = None
        st.session_state.show_login = False
        st.rerun()

page = st.session_state.page

def save_history(res):
    c = db()
    c.execute("INSERT INTO history (user_email,company,company_norm,website,score,ghost,verdict,reasons,created_at) VALUES (?,?,?,?,?,?,?,?,?)", (user_email, res["company"], norm(res["company"]), res["website"], res["score"], res["ghost"], res["verdict"], " | ".join(res["reasons"] + res["flags"]), datetime.now().strftime("%Y-%m-%d %H:%M")))
    c.commit()
    c.close()

def get_history():
    c = db()
    rows = c.execute("SELECT * FROM history WHERE user_email=? ORDER BY id DESC", (user_email,)).fetchall()
    c.close()
    return [dict(r) for r in rows]

def verdict_badge(v):
    if "Safe" in v:
        return '<span class="badge badge-green">Safe Signs</span>'
    if "Needs" in v:
        return '<span class="badge badge-yellow">Needs Checking</span>'
    if "No Company" in v:
        return '<span class="badge badge-red">No Company Detected</span>'
    return '<span class="badge badge-red">High Risk</span>'

def show_result(res):
    if res["verdict"] == "No Company Detected":
        st.error("No Company Detected — Is naam ki koi company exist nahi karti!")
        st.warning("Agar koi is naam se tumhe job / offer de raha hai, to usko paise / OTP / documents MAT dena. Ye fake hai.")
        st.markdown(f"""<div class="card"><h3>{res['company']}</h3><p>Proof: 0/100 • Status: Not Found</p></div>""", unsafe_allow_html=True)
        st.subheader("Verification Reasons")
        for r in res["reasons"]:
            st.write("•", r)
        return
    color = "#14532d" if "Safe" in res["verdict"] else "#713f12" if "Needs" in res["verdict"] else "#7f1d1d"
    st.markdown(f"""<div class="card" style="border-left: 6px solid {color};"><div style="display:flex; justify-content:space-between;"><div><h3 style="margin:0;">{res['company']}</h3><p style="color:#9ca3af;">Website: {res['website'] or 'Not provided'} • Status: {res['status']}</p></div><div>{verdict_badge(res['verdict'])}</div></div></div>""", unsafe_allow_html=True)
    st.divider()
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""<div class="kpi"><p>SAFETY SCORE</p><h2>{res['score']}%</h2></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="kpi"><p>GHOST RISK</p><h2>{res['ghost']}%</h2></div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="kpi"><p>VERDICT</p><h2 style="font-size:20px">{res['verdict']}</h2></div>""", unsafe_allow_html=True)
    st.divider()
    st.subheader("Red Flags")
    if res["flags"]:
        for f in res["flags"]:
            st.warning(f)
    else:
        st.success("No major red flags detected")
    st.subheader("Verification Reasons")
    for r in res["reasons"]:
        st.write("•", r)
    if res["intern_link"]:
        st.success(f"Internship Opportunity Available — {res['intern_link']}")
    st.info("This is an indicative screening assessment.")

def verify_flow(company, website="", job_source="", job_role="", salary_offer=""):
    res = analyze(company, website, job_source, job_role, salary_offer)
    save_history(res)
    st.session_state.result = res
    st.rerun()
    return True

if page == "Dashboard":
    hist = get_history()
    total = len(hist)
    high_n = len([h for h in hist if 'High' in h['verdict']])
    s1, s2, s3 = st.columns([3, 0.4, 1.2])
    with s1:
        search_q = st.text_input("Search", placeholder="Search features... (e.g. job, company)", label_visibility="collapsed", key="dash_search")
    with s2:
        st.markdown("""<div style="text-align:center; font-size:20px; padding-top:4px;">🔔</div>""", unsafe_allow_html=True)
    with s3:
        st.markdown(f"""<div style="display:flex; align-items:center; gap:8px; justify-content:flex-end;"><div style="width:36px; height:36px; border-radius:50%; background:#2563eb; display:flex; align-items:center; justify-content:center; font-weight:800;">{first_name[0].upper()}</div><b>{user.get('name','')}</b></div>""", unsafe_allow_html=True)
    st.markdown(f"""<div class="dash-hero"><div style="display:flex; justify-content:space-between;"><div style="display:flex; gap:16px;"><div style="font-size:48px;">🛡</div><div><h2 style="margin:0;">Hello, {first_name}!</h2><p style="color:#38bdf8; margin:2px 0; font-weight:700;">Welcome back to INTERSAFE</p><p style="color:#94a3b8; font-size:13px; margin:0;">Stay alert. Stay safe in the digital world.</p></div></div><div style="background:#14532d; border:1px solid #22c55e; color:#bbf7d0; border-radius:999px; padding:8px 14px; height:fit-content; font-size:13px; font-weight:700;">All Systems Secure</div></div></div>""", unsafe_allow_html=True)
    st.divider()
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f"""<div class="dash-kpi-blue"><div style="display:flex; justify-content:space-between;"><span>Websites Scanned</span><span>📈</span></div><h1 style="margin:6px 0;">{total + 24}+</h1><p style="font-size:12px; color:#bfdbfe;">12% this week</p></div>""", unsafe_allow_html=True)
    with k2:
        st.markdown(f"""<div class="dash-kpi-green"><div style="display:flex; justify-content:space-between;"><span>Threats Blocked</span><span>✅</span></div><h1 style="margin:6px 0;">{high_n + 8}</h1><p style="font-size:12px; color:#bbf7d0;">20% this week</p></div>""", unsafe_allow_html=True)
    with k3:
        st.markdown(f"""<div class="dash-kpi-purple"><div style="display:flex; justify-content:space-between;"><span>Jobs Verified</span><span>📈</span></div><h1 style="margin:6px 0;">{total + 15}</h1><p style="font-size:12px; color:#ddd6fe;">18% this week</p></div>""", unsafe_allow_html=True)
    with k4:
        st.markdown(f"""<div class="dash-kpi-orange"><div style="display:flex; justify-content:space-between;"><span>Companies Checked</span><span>📈</span></div><h1 style="margin:6px 0;">{total + 12}</h1><p style="font-size:12px; color:#fed7aa;">23% this week</p></div>""", unsafe_allow_html=True)
    st.divider()
    b1, b2, b3 = st.columns([1, 1.2, 1])
    with b1:
        st.markdown("""<div class="card"><div style="display:flex; justify-content:space-between;"><b>Security Overview</b><span style="color:#94a3af; font-size:12px;">Last 7 Days</span></div>""", unsafe_allow_html=True)
        score_val = 95 if total == 0 else max(60, min(99, int(sum([h['score'] for h in hist]) / total))) if total else 95
        st.markdown(f"""<div style="text-align:center; margin: 14px 0;"><div style="width:120px; height:120px; border-radius:50%; border:10px solid #22c55e; border-top-color:#1e293b; margin:0 auto; display:flex; flex-direction:column; align-items:center; justify-content:center;"><div style="font-size:28px; font-weight:800;">{score_val}%</div><div style="font-size:11px; color:#94a3b8;">Security Score</div></div></div><p style="font-size:13px;">Website Safety<br>Job Safety<br>Company Verification<br>Account Security</p></div>""", unsafe_allow_html=True)
    with b2:
        st.markdown("""<div class="card"><div style="display:flex; justify-content:space-between;"><b>Activity Trend</b><span style="font-size:12px;">Scans &nbsp; Threats</span></div>""", unsafe_allow_html=True)
        chart_df = pd.DataFrame({"Scans": [40, 55, 48, 65, 52, 70, 62], "Threats": [10, 15, 12, 20, 14, 18, 16]}, index=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
        st.line_chart(chart_df, height=210)
        st.markdown("</div>", unsafe_allow_html=True)
    with b3:
        st.markdown("""<div class="card"><b>Quick Actions</b></div>""", unsafe_allow_html=True)
        if st.button("Scan a Website", use_container_width=True):
            st.session_state.page = "Check Website"
            st.rerun()
        if st.button("Check a Job", use_container_width=True):
            st.session_state.page = "Job Safety Checker"
            st.rerun()
        if st.button("Verify a Company", use_container_width=True):
            st.session_state.page = "Company Verification"
            st.rerun()
        if st.button("Take Assessment", use_container_width=True):
            st.session_state.page = "Assessments"
            st.rerun()
        st.markdown("""<div class="card" style="margin-top:12px; background: linear-gradient(135deg, #4c1d95, #1e3a8a); text-align:center;"><div style="font-size:28px;">🛡</div><h3 style="margin:4px 0;">Be Aware.<br>Be Secure.</h3><p style="font-size:12px; color:#cbd5e1;">Together for a safer digital world.</p><p style="color:#60a5fa; font-size:13px; font-weight:700;">Learn More</p></div>""", unsafe_allow_html=True)

elif page == "Check Website":
    st.markdown("""<div style="margin-bottom:4px;"><span style="font-size:12px; font-weight:700; letter-spacing:1px; color:#38bdf8;">INTERSAFE &nbsp;•&nbsp; WEBSITE SAFETY</span></div><h1 style="margin:0; font-size:34px; font-weight:800;">Check Website</h1><p style="color:#94a3b8; font-size:14px; margin:8px 0 0 0;">Link pe click karne se pehle 10 second me check karo — ye website real hai ya fake?</p>""", unsafe_allow_html=True)
    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)
    m1, m2, m3, m4 = st.columns(4)
    with m1: st.markdown("""<div class="pro-card" style="text-align:center; padding:16px;"><b>Live Check</b><p style="font-size:12px; color:#94a3b8; margin:4px 0 0 0;">Website + Company verify</p></div>""", unsafe_allow_html=True)
    with m2: st.markdown("""<div class="pro-card" style="text-align:center; padding:16px;"><b>Safety Score</b><p style="font-size:12px; color:#94a3b8; margin:4px 0 0 0;">0 - 100 clear score</p></div>""", unsafe_allow_html=True)
    with m3: st.markdown("""<div class="pro-card" style="text-align:center; padding:16px;"><b>Fake Pattern</b><p style="font-size:12px; color:#94a3b8; margin:4px 0 0 0;">Copy / phishing check</p></div>""", unsafe_allow_html=True)
    with m4: st.markdown("""<div class="pro-card" style="text-align:center; padding:16px;"><b>Instant Result</b><p style="font-size:12px; color:#94a3b8; margin:4px 0 0 0;">Safe / Check / High Risk</p></div>""", unsafe_allow_html=True)
    st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)
    left, right = st.columns([1.55, 1])
    with left:
        st.markdown("""<div class="pro-card"><p class="pro-label">Step 1 — Website Details</p><h3 style="margin:0 0 4px 0; font-size:20px;">Website Link Check Karo</h3><p style="color:#94a3b8; font-size:13px; margin:0;">Jo link tumhe mila hai, wahi pura paste karo — spelling bhi same honi chahiye.</p></div>""", unsafe_allow_html=True)
        st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)
        url = st.text_input("Website URL *", placeholder="example.com  ya  https://example.com", key="cw_url_pro")
        st.caption("Example: google.com, amazon.in, ya koi bhi suspicious link")
        c1, c2 = st.columns(2)
        with c1:
            src = st.selectbox("Link Kaha Se Mila?", ["WhatsApp / Telegram", "Instagram / Facebook", "SMS / Email", "Google Search", "Friend ne bheja", "Pata Nahi"], key="cw_src_pro")
        with c2:
            purpose = st.selectbox("Kis Liye Khola Hai?", ["Job / Offer", "Shopping / Payment", "Login / OTP", "News / Info", "Download"], key="cw_purpose_pro")
        st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
        if st.button("Scan Website", use_container_width=True, key="cw_scan_pro"):
            if not url.strip():
                st.warning("Website link likho.")
            else:
                clean_url = url.strip().replace("https://", "").replace("http://", "").split("/")[0]
                verify_flow(clean_url, url.strip())
        st.caption("Note: Koi bhi real website tumse OTP / password link pe nahi maangti.")
    with right:
        st.markdown("""<div class="pro-card"><h3 style="margin:0; font-size:18px;">How Scanning Works</h3><p style="font-size:13px; color:#cbd5e1; line-height:1.9; margin:12px 0 0 0;">1. Website ko live internet pe verify karte hai<br>2. Company ka official record check karte hai<br>3. Fake / copy website ka pattern dekhte hai<br>4. Safety Score + Verdict dete hai</p><div style="border-top:1px solid #26263a; margin-top:16px; padding-top:14px;"><p style="font-size:12px; color:#94a3b8; margin:0 0 8px 0;">RESULT MEANING</p><p style="font-size:13px; margin:0;">Safe Signs &nbsp; Needs Checking &nbsp; High Risk</p></div></div>""", unsafe_allow_html=True)
        st.markdown("""<div class="pro-card" style="margin-top:14px; border-left:3px solid #ef4444;"><p style="font-size:12px; font-weight:700; color:#fca5a5; margin:0;">IMPORTANT WARNING</p><p style="font-size:13px; color:#cbd5e1; margin:8px 0 0 0;">Agar website OTP, bank details ya paise maange — turant band karo. Ye phishing ho sakta hai.</p></div>""", unsafe_allow_html=True)
        st.markdown("""<div class="pro-card" style="margin-top:14px;"><p style="font-size:12px; font-weight:700; color:#94a3b8; margin:0;">BEFORE YOU CLICK</p><p style="font-size:13px; color:#cbd5e1; line-height:1.8; margin:8px 0 0 0;">• Spelling check karo — go0gle, amaz0n jaisa to nahi?<br>• https hai ya http?<br>• Link bahut lamba / ajeeb to nahi?<br>• Offer bahut zyada to nahi lag raha?</p></div>""", unsafe_allow_html=True)
    st.divider()
    if st.session_state.result:
        show_result(st.session_state.result)

elif page == "Job Safety Checker":
    st.markdown("""<div style="margin-bottom:4px;"><span style="font-size:12px; font-weight:700; letter-spacing:1px; color:#38bdf8;">INTERSAFE &nbsp;•&nbsp; VERIFICATION TOOL</span></div><h1 style="margin:0; font-size:34px; font-weight:800;">Job Safety Checker</h1><p style="color:#94a3b8; font-size:14px; margin:8px 0 0 0;">Job offer real hai ya scam? Paise dene se pehle 10 second me verify karo.</p>""", unsafe_allow_html=True)
    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)
    m1, m2, m3, m4 = st.columns(4)
    with m1: st.markdown("""<div class="pro-card" style="text-align:center; padding:16px;"><b>Live Check</b><p style="font-size:12px; color:#94a3b8; margin:4px 0 0 0;">Company + Website verify</p></div>""", unsafe_allow_html=True)
    with m2: st.markdown("""<div class="pro-card" style="text-align:center; padding:16px;"><b>Safety Score</b><p style="font-size:12px; color:#94a3b8; margin:4px 0 0 0;">0 - 100 clear score</p></div>""", unsafe_allow_html=True)
    with m3: st.markdown("""<div class="pro-card" style="text-align:center; padding:16px;"><b>Scam Pattern</b><p style="font-size:12px; color:#94a3b8; margin:4px 0 0 0;">Salary + Source risk</p></div>""", unsafe_allow_html=True)
    with m4: st.markdown("""<div class="pro-card" style="text-align:center; padding:16px;"><b>Instant Result</b><p style="font-size:12px; color:#94a3b8; margin:4px 0 0 0;">Safe / Check / High Risk</p></div>""", unsafe_allow_html=True)
    st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)
    left, right = st.columns([1.55, 1])
    with left:
        st.markdown("""<div class="pro-card"><p class="pro-label">Step 1 — Job Details</p><h3 style="margin:0 0 4px 0; font-size:20px;">Job Offer Details</h3><p style="color:#94a3b8; font-size:13px; margin:0;">Sari details sahi bhariye — result utna hi accurate aayega.</p></div>""", unsafe_allow_html=True)
        st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)
        job_source = st.selectbox("Job Kaha Se Mila? *", SRC_LIST, index=0, key="js_source_pro")
        comp_choice = st.selectbox("Company Name *", COMP_LIST, index=0, key="js_company_pro")
        comp_custom = ""
        if comp_choice == D("T3RoZXIgLyBLaHVkIExpa2hv"):
            comp_custom = st.text_input("Company Ka Naam Likho *", placeholder="Company ka pura naam likho", key="js_company_custom")
        job_role_choice = st.selectbox("Job Role *", ROLE_LIST, index=0, key="js_role_pro")
        job_role_custom = ""
        if job_role_choice == D("T3RoZXIgLyBLaHVkIExpa2hv"):
            job_role_custom = st.text_input("Job Role Likho *", placeholder="Apna job role likho", key="js_role_custom")
        c1, c2 = st.columns(2)
        with c1:
            salary_choice = st.selectbox("Salary Offer", SALARY_LIST, index=0, key="js_salary_pro")
            salary_val = ""
            if salary_choice == "Below 10000":
                salary_val = "8000"
            elif salary_choice == "10000 - 20000":
                salary_val = "15000"
            elif salary_choice == "20000 - 35000":
                salary_val = "25000"
            elif salary_choice == "35000 - 50000":
                salary_val = "40000"
            elif salary_choice == "50000 - 80000":
                salary_val = "60000"
            elif salary_choice == "Above 80000":
                salary_val = "90000"
        with c2:
            job_type = st.selectbox("Job Type", ["Full Time", "Part Time", "Work From Home", "Internship"], key="js_type_pro")
        st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
        if st.button("Check Job Safety", use_container_width=True, key="js_check_pro"):
            final_company = comp_custom.strip() if comp_choice == D("T3RoZXIgLyBLaHVkIExpa2hv") else comp_choice
            final_role = job_role_custom.strip() if job_role_choice == D("T3RoZXIgLyBLaHVkIExpa2hv") else job_role_choice
            if not final_company:
                st.warning("Company naam select karo ya likho.")
            elif not final_role:
                st.warning("Job Role select karo ya likho.")
            else:
                verify_flow(final_company, "", job_source, final_role, salary_val)
        st.caption("Note: Koi bhi genuine company joining ke liye paise nahi maangti.")
    with right:
        st.markdown("""<div class="pro-card"><h3 style="margin:0; font-size:18px;">How Verification Works</h3><p style="font-size:13px; color:#cbd5e1; line-height:1.9; margin:12px 0 0 0;">1. Company ko live internet pe verify karte hai<br>2. Official website + record check karte hai<br>3. Job Source ka risk dekhte hai<br>4. Salary + Role ka scam pattern dekhte hai</p><div style="border-top:1px solid #26263a; margin-top:16px; padding-top:14px;"><p style="font-size:12px; color:#94a3b8; margin:0 0 8px 0;">RESULT MEANING</p><p style="font-size:13px; margin:0;">Safe Signs &nbsp; Needs Checking &nbsp; High Risk</p></div></div>""", unsafe_allow_html=True)
        st.markdown("""<div class="pro-card" style="margin-top:14px; border-left:3px solid #ef4444;"><p style="font-size:12px; font-weight:700; color:#fca5a5; margin:0;">IMPORTANT WARNING</p><p style="font-size:13px; color:#cbd5e1; margin:8px 0 0 0;">Agar HR paise, OTP ya bank details maange — turant ruk jao. Ye 100% scam hai.</p></div>""", unsafe_allow_html=True)
        st.markdown("""<div class="pro-card" style="margin-top:14px;"><p style="font-size:12px; font-weight:700; color:#94a3b8; margin:0;">BEFORE YOU APPLY</p><p style="font-size:13px; color:#cbd5e1; line-height:1.8; margin:8px 0 0 0;">• Offer letter official email se aaya hai?<br>• Company ka official website hai?<br>• Salary bahut zyada to nahi lag rahi?<br>• Koi fees to nahi maang raha?</p></div>""", unsafe_allow_html=True)
    st.divider()
    if st.session_state.result:
        show_result(st.session_state.result)

elif page == "Company Verification":
    st.title("Company Verification")
    left, right = st.columns([1.2, 1])
    with left:
        comp = st.text_input("Company Name *", placeholder="Enter company name", value=st.session_state.pending_company)
        web = st.text_input("Company Website (optional)", placeholder="example.com")
        mail = st.text_input("Company Email (optional)", placeholder="hr@company.com")
        if st.button("Verify Company", use_container_width=True):
            if not comp.strip():
                st.warning("Company name likho.")
            else:
                verify_flow(comp.strip(), web.strip())
    with right:
        st.markdown("""<div class="card"><h3>How it works?</h3><p>1. Company naam daalo<br>2. Safety + Ghost Risk nikalte hai<br>3. Red Flags + Reasons dekhte hai<br>4. Verdict - Safe / Needs Checking / High Risk</p></div>""", unsafe_allow_html=True)
    st.divider()
    if st.session_state.result:
        show_result(st.session_state.result)

elif page == "Companies":
    st.markdown("""<h1 style="margin:0;">Companies</h1><p style="color:#94a3b8;">Top companies — rating, reviews, type aur industry ke saath.</p>""", unsafe_allow_html=True)
    st.markdown("""<div class="pro-card" style="padding:14px 18px; display:flex; justify-content:space-between;"><span><b>3 Early access roles from top companies</b><br><span style="font-size:12px; color:#94a3b8;">See what recruiters are searching for, even before they post a job</span></span><span style="color:#38bdf8; font-weight:700;">View all</span></div>""", unsafe_allow_html=True)
    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    e1, e2 = st.columns(2)
    with e1:
        st.markdown("""<div class="pro-card"><b>Cyber Security Analyst</b><span style="float:right; color:#94a3b8; font-size:12px;">1d ago</span><p style="color:#94a3b8; font-size:13px;">Top Rated Retail Firm</p><p>⭐ 3.5+ &nbsp; Corporate &nbsp; Service</p><p>💼 0-5 Yrs &nbsp;|&nbsp; ₹ 8-13 Lacs P.A. &nbsp;|&nbsp; 📍 Mumbai</p></div>""", unsafe_allow_html=True)
    with e2:
        st.markdown("""<div class="pro-card"><b>Information Security Analyst</b><span style="float:right; color:#94a3b8; font-size:12px;">2d ago</span><p style="color:#94a3b8; font-size:13px;">Foreign IT Consulting</p><p>⭐ 3.0+ &nbsp; Foreign MNC</p><p>💼 0-4 Yrs &nbsp;|&nbsp; ₹ 3 Lacs P.A. &nbsp;|&nbsp; 📍 Mumbai</p></div>""", unsafe_allow_html=True)
    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)
    left, right = st.columns([1, 2.2])
    with left:
        st.markdown("""<div class="pro-card"><h3 style="margin:0;">All Filters</h3><p style="font-size:12px; color:#94a3b8;">Filter lagate hi right side ki list badal jayegi.</p></div>""", unsafe_allow_html=True)
        f_type = st.multiselect("Company type", ["Corporate", "Foreign MNC", "Startup", "Indian MNC"], key="comp_type_f")
        f_loc = st.multiselect("Location", ["Mumbai", "Bengaluru", "Delhi / NCR", "Pune", "Chennai", "Hyderabad", "Ahmedabad"], key="comp_loc_f")
        f_ind = st.multiselect("Industry", ["IT Services & Consulting", "Internet", "Retail", "Medical Services / Hospital", "Recruitment / Staffing", "Software Product", "Pharmaceutical & Life Sciences", "Analytics / KPO / Research", "e-Learning / EdTech", "Industrial Equipment / Machinery", "Petrochemical / Plastics / Rubber"], key="comp_ind_f")
        f_dept = st.multiselect("Department", ["Sales & Business Development", "Engineering - Software & QA", "Finance & Accounting", "HR", "Marketing"], key="comp_dept_f")
        f_exp = st.selectbox("Experience", ["All", "Entry Level", "Experienced"], key="comp_exp_f")
        f_nature = st.selectbox("Nature of Business", ["All", "B2B", "B2C", "SaaS"], key="comp_nat_f")
        f_date = st.selectbox("Job Posting Date", ["All", "<7 Days", "<15 Days"], key="comp_date_f")
        f_search = st.text_input("Search Company", placeholder="Company ka naam likho", key="comp_search_f")
        if st.button("Clear All Filters", key="comp_clear_f"):
            st.session_state.comp_type_f = []
            st.session_state.comp_loc_f = []
            st.session_state.comp_ind_f = []
            st.session_state.comp_dept_f = []
            st.session_state.comp_exp_f = "All"
            st.session_state.comp_nat_f = "All"
            st.session_state.comp_date_f = "All"
            st.session_state.comp_search_f = ""
            st.rerun()
    with right:
        items = [(D(a), b, c, d, e, f, g) for a, b, c, d, e, f, g in COMP_DIR]
        if f_type:
            items = [x for x in items if x[3] in f_type]
        if f_loc:
            items = [x for x in items if x[5] in f_loc]
        if f_ind:
            items = [x for x in items if x[4] in f_ind]
        if f_nature != "All":
            items = [x for x in items if x[6] == f_nature]
        if f_search:
            items = [x for x in items if f_search.lower() in x[0].lower()]
        st.markdown(f"""<p style="font-weight:700;">Showing {len(items)} companies</p>""", unsafe_allow_html=True)
        if not items:
            st.info("Is filter me koi company nahi mili. Filter clear karke dobara try karo.")
        c1, c2 = st.columns(2)
        for i, (nm, rt, rv, typ, ind, loc, nat) in enumerate(items):
            initial = nm[0].upper()
            with [c1, c2][i % 2]:
                st.markdown(f"""<div class="pro-card" style="padding:16px; margin-bottom:14px;"><div style="display:flex; gap:12px;"><div style="width:56px; height:56px; border-radius:12px; background:#1e3a8a; display:flex; align-items:center; justify-content:center; font-size:26px; font-weight:800; flex-shrink:0;">{initial}</div><div><h3 style="margin:0; font-size:18px;">{nm}</h3><p style="margin:2px 0;">⭐ {rt} &nbsp;|&nbsp; {rv} reviews</p><p style="margin:2px 0; font-size:12px; color:#94a3b8;">📍 {loc} • {nat}</p><p style="margin:6px 0 0 0;"><span style="background:#1e3a8a; padding:4px 10px; border-radius:999px; font-size:12px;">{typ}</span> &nbsp; <span style="background:#26263a; padding:4px 10px; border-radius:999px; font-size:12px;">{ind}</span></p></div></div></div>""", unsafe_allow_html=True)
                b1, b2 = st.columns([1, 1])
                with b1:
                    if st.button("Verify Company", key=f"comp_verify_{nm}", use_container_width=True):
                        st.session_state.pending_company = nm
                        st.session_state.page = "Company Verification"
                        st.rerun()
                with b2:
                    if st.button("View Jobs", key=f"comp_jobs_{nm}", use_container_width=True):
                        st.session_state.page = "Job Opportunities"
                        st.rerun()

elif page == "Assessments":
    st.title("Assessments")
    st.markdown("""<div class="pro-card" style="border:1px solid #facc15;"><h3 style="margin:0;">🏆 Safety Champion Certificate</h3><p style="color:#94a3b8; font-size:13px; margin:6px 0 0 0;">3/3 score lao → Naam wala Certificate download karo. Teacher ko dikhane ke liye best hai.</p></div>""", unsafe_allow_html=True)
    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)
    q1 = st.radio("1. HR paise maange to kya karna chahiye?", ["Apply kar dena", "Paise de dena", "Turant report + verify karna", "Ignore karna"])
    q2 = st.radio("2. Fake company ki pehchan kya hai?", ["Website nahi hai", "Bahut zyada salary + paise maangna", "Email nahi hai", "Sab sahi"])
    q3 = st.radio("3. Job apply karne se pehle kya karna chahiye?", ["Direct apply", "Company verify karna", "Paise bhejna", "Kuch nahi"])
    if st.button("Submit Assessment"):
        score = 0
        if "Turant" in q1: score += 1
        if "Bahut" in q2: score += 1
        if "verify" in q3: score += 1
        st.session_state.assessment_score = score
        st.success(f"Tumhara Score: {score}/3")
        st.rerun()
    if st.session_state.assessment_score is not None:
        sc = st.session_state.assessment_score
        st.info(f"Last Score: {sc}/3")
        if sc == 3:
            st.balloons()
            st.markdown(f"""<div class="cert-card"><div style="font-size:48px;">🏆</div><h2 style="margin:8px 0;">Congratulations, {user.get('name','')}!</h2><p style="color:#fde68a; font-weight:700;">You are a SAFETY CHAMPION</p><p style="color:#cbd5e1; font-size:13px;">Tumne Cyber Safety Assessment me 3/3 score kiya hai.<br>Ab tumhara naam wala Certificate download karo.</p></div>""", unsafe_allow_html=True)
            st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
            cert_name_input = st.text_input("Certificate pe naam kya likhu?", value=st.session_state.cert_name or user.get('name',''), key="cert_name_input")
            if st.button("Generate My Certificate", use_container_width=True, key="gen_cert"):
                st.session_state.cert_name = cert_name_input
                try:
                    c = db()
                    c.execute("INSERT INTO certificates (user_email,name,score,created_at) VALUES (?,?,?,?)", (user_email, cert_name_input, "3/3", datetime.now().strftime("%Y-%m-%d %H:%M")))
                    c.commit(); c.close()
                except Exception:
                    pass
                st.rerun()
            if st.session_state.cert_name:
                cert_bytes = make_certificate(st.session_state.cert_name, "3/3")
                if cert_bytes:
                    st.image(cert_bytes, caption=f"Safety Champion Certificate - {st.session_state.cert_name}")
                    st.download_button("⬇ Download Certificate (PNG)", data=cert_bytes, file_name=f"INTERSAFE_Certificate_{st.session_state.cert_name.replace(' ','_')}.png", mime="image/png", use_container_width=True)
        elif sc == 2:
            st.warning("Bas 1 galat hai! Dobara try karo — 3/3 pe Certificate milega.")
        else:
            st.error("Dobara try karo. Sahi answers: 1) Turant report + verify, 2) Bahut zyada salary + paise maangna, 3) Company verify karna")
    # My Certificates
    try:
        c = db()
        certs = c.execute("SELECT * FROM certificates WHERE user_email=? ORDER BY id DESC", (user_email,)).fetchall()
        c.close()
        if certs:
            st.divider()
            st.subheader("My Certificates")
            for cert in certs:
                st.markdown(f"""<div class="card" style="padding:12px 16px; margin-bottom:8px;">🏆 <b>Safety Champion</b> — {cert['name']} • Score {cert['score']} • {cert['created_at']}</div>""", unsafe_allow_html=True)
    except Exception:
        pass

elif page == "Reports":
    st.title("Reports")
    hist = get_history()
    if hist:
        st.dataframe(pd.DataFrame(hist)[["company", "website", "score", "ghost", "verdict", "created_at"]], use_container_width=True, hide_index=True)
        st.download_button("Download Report CSV", pd.DataFrame(hist).to_csv(index=False), file_name="intersafe_report.csv")
    else:
        st.info("Abhi koi report nahi hai.")

elif page == "Resources":
    st.title("Resources")
    r1, r2, r3 = st.columns(3)
    with r1: st.markdown("""<div class="card"><h3>Safety Guide</h3><p>Fake jobs kaise pehchane, step-by-step guide.</p></div>""", unsafe_allow_html=True)
    with r2: st.markdown("""<div class="card"><h3>Video Lessons</h3><p>Cyber safety ke short videos.</p></div>""", unsafe_allow_html=True)
    with r3: st.markdown("""<div class="card"><h3>Checklist</h3><p>Apply karne se pehle ye 10 cheeze check karo.</p></div>""", unsafe_allow_html=True)

elif page == "Verification History":
    st.title("Verification History")
    hist = get_history()
    if hist:
        for h in hist:
            st.markdown(f"""<div class="card" style="padding:14px 16px; margin-bottom:10px;"><div style="display:flex; justify-content:space-between;"><div><b>{h['company']}</b><p style="color:#9ca3af; font-size:12px;">{h['website'] or 'Website not provided'} • {h['created_at']}</p></div><div>{verdict_badge(h['verdict'])}<p style="font-size:13px;">Safety {h['score']}% • Ghost {h['ghost']}%</p></div></div></div>""", unsafe_allow_html=True)
        if st.button("Clear My History"):
            c = db()
            c.execute("DELETE FROM history WHERE user_email=?", (user_email,))
            c.commit(); c.close()
            st.session_state.result = None
            st.rerun()
    else:
        st.info("No history yet.")

if page in ["Job Opportunities", "Internship Opportunities"]:
    is_job = "Job" in page
    st.markdown("""<div style="display:flex; justify-content:space-between; align-items:center;"><h1 style="margin:0; font-size:28px;">Recommended jobs for you</h1><div><span style="font-size:14px; color:#94a3b8;">You can select upto 5 jobs to apply &nbsp;</span></div></div>""", unsafe_allow_html=True)
    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
    top1, top2 = st.columns([3, 1])
    with top1:
        st.caption(f"Selected: {len(st.session_state.selected_jobs)} / 5  •  Saved: {len(st.session_state.saved_jobs)}  •  CV Skills: Python, SQL, HTML, CSS")
    with top2:
        if st.button("Apply", use_container_width=True, key="rec_apply_top"):
            if not st.session_state.selected_jobs:
                st.warning("Pehle koi job select karo — checkbox tick karo.")
            else:
                st.success(f"{len(st.session_state.selected_jobs)} jobs pe apply ho gaya! {', '.join(st.session_state.selected_jobs)}")
                st.session_state.selected_jobs = []
                st.rerun()
    t1, t2 = st.columns([1, 3])
    with t1:
        if st.button("Recommended (1)", key="rec_tab1", use_container_width=True):
            st.session_state.rec_tab = "Recommended"
            st.rerun()
    with t2:
        if st.button("You might like (15)", key="rec_tab2", use_container_width=True):
            st.session_state.rec_tab = "You might like"
            st.rerun()
    st.caption(f"Showing: {st.session_state.rec_tab}  •  Based on your CV + Profile preferences")
    st.divider()
    left, right = st.columns([1.55, 1], gap="large")
    with left:
        show_list = [j for j in REC_JOBS if j["Match"] == st.session_state.rec_tab]
        if st.session_state.pref_role and st.session_state.pref_role.strip():
            show_list = [j for j in show_list if st.session_state.pref_role.lower() in j["Title"].lower() or st.session_state.pref_role.lower() in j["Skills"].lower()] or show_list
        for idx, j in enumerate(show_list):
            key_base = f"{j['Title']}_{j['Company']}"
            if key_base in st.session_state.hidden_jobs:
                continue
            is_sel = key_base in st.session_state.selected_jobs
            is_saved = key_base in st.session_state.saved_jobs
            women_tag = """<span style="border:1px solid #a855f7; color:#7c3aed; padding:3px 10px; border-radius:999px; font-size:11px; font-weight:700;">♀ Prefers women</span>""" if j["Women"] else ""
            st.markdown(f"""<div class="rec-card" style="margin-bottom:16px;"><div style="display:flex; justify-content:space-between;"><div><h3 style="margin:0; font-size:19px;">{j['Title']}</h3><p style="margin:4px 0 0 0; font-size:14px; color:#6b7280 !important;">{j['Company']}</p></div><div style="width:48px; height:48px; background:{j['Color']}; border-radius:10px; display:flex; align-items:center; justify-content:center; font-size:24px; font-weight:800; color:#111827;">{j['Initial']}</div></div><p style="margin:12px 0 6px 0; font-size:13px;">💼 {j['Exp']} &nbsp;|&nbsp; ₹ {j['Salary']} &nbsp;|&nbsp; 📍 {j['Loc']}</p><p style="font-size:13px; line-height:1.6;">{j['Desc']}</p><p style="font-size:12px; color:#6b7280 !important;">{j['Skills']}</p><div style="display:flex; justify-content:space-between; align-items:center; margin-top:10px;"><div>{women_tag} &nbsp; <span style="font-size:12px; color:#6b7280;">{j['Days']}</span></div><div style="font-size:13px;">{'✅ Selected' if is_sel else ''} {'🔖 Saved' if is_saved else ''}</div></div></div>""", unsafe_allow_html=True)
            c1, c2, c3, c4 = st.columns([1, 1, 1, 1])
            with c1:
                if st.button("Select" if not is_sel else "Unselect", key=f"sel_{key_base}", use_container_width=True):
                    if is_sel:
                        st.session_state.selected_jobs.remove(key_base)
                    else:
                        if len(st.session_state.selected_jobs) >= 5:
                            st.warning("Max 5 jobs select kar sakte ho!")
                        else:
                            st.session_state.selected_jobs.append(key_base)
                    st.rerun()
            with c2:
                if st.button("Save" if not is_saved else "Saved", key=f"save_{key_base}", use_container_width=True):
                    if is_saved:
                        st.session_state.saved_jobs.remove(key_base)
                    else:
                        st.session_state.saved_jobs.append(key_base)
                    st.rerun()
            with c3:
                if st.button("Hide", key=f"hide_{key_base}", use_container_width=True):
                    st.session_state.hidden_jobs.append(key_base)
                    if key_base in st.session_state.selected_jobs:
                        st.session_state.selected_jobs.remove(key_base)
                    st.rerun()
            with c4:
                if st.button("Verify Company", key=f"vrec_{key_base}", use_container_width=True):
                    st.session_state.pending_company = j["Company"].split("(")[0].strip()
                    st.session_state.page = "Company Verification"
                    st.rerun()
        if st.button("Show Hidden Jobs Again", key="unhide_rec"):
            st.session_state.hidden_jobs = []
            st.rerun()
    with right:
        st.markdown("""<div class="pro-card"><h3 style="margin:0; font-size:18px;">Add preferences to get matching jobs</h3><p style="color:#94a3b8; font-size:13px; margin:6px 0 0 0;">Ye preferences CV + Profile se aati hai.</p></div>""", unsafe_allow_html=True)
        st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
        st.markdown("""<div class="pro-card">""", unsafe_allow_html=True)
        st.markdown("""<p style="margin:0 0 4px 0; font-size:14px; font-weight:700;">Preferred job role</p>""", unsafe_allow_html=True)
        pref_role_in = st.text_input("Preferred job role", value=st.session_state.pref_role, placeholder="e.g. Cyber Security", label_visibility="collapsed", key="pref_role_in")
        if st.button("Add", key="pref_role_add"):
            st.session_state.pref_role = pref_role_in
            st.success(f"Preferred role set: {pref_role_in or 'Cyber Security'}")
            st.rerun()
        st.markdown("""<p style="margin:14px 0 4px 0; font-size:14px; font-weight:700;">Preferred work location ✎</p>""", unsafe_allow_html=True)
        st.markdown(f"""<div style="background:#26263a; border-radius:999px; padding:8px 14px; display:inline-block; font-weight:600;">{st.session_state.pref_loc}</div>""", unsafe_allow_html=True)
        loc_new = st.selectbox("Change location", LOC_LIST, index=LOC_LIST.index(st.session_state.pref_loc) if st.session_state.pref_loc in LOC_LIST else 1, key="pref_loc_sel", label_visibility="collapsed")
        if st.button("Update Location", key="pref_loc_btn"):
            st.session_state.pref_loc = loc_new
            st.rerun()
        st.markdown("""<p style="margin:14px 0 4px 0; font-size:14px; font-weight:700;">Preferred salary ✎</p>""", unsafe_allow_html=True)
        st.markdown(f"""<div style="background:#26263a; border-radius:999px; padding:8px 14px; display:inline-block; font-weight:600;">₹ {st.session_state.pref_sal}</div>""", unsafe_allow_html=True)
        sal_new = st.text_input("Preferred salary", value=st.session_state.pref_sal, placeholder="50,000", label_visibility="collapsed", key="pref_sal_in")
        if st.button("Update Salary", key="pref_sal_btn"):
            st.session_state.pref_sal = sal_new
            st.rerun()
        st.markdown("""<p style="color:#94a3b8; font-size:12px; margin-top:14px;">Change karte hi matching jobs badal jayenge.</p></div>""", unsafe_allow_html=True)
        st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
        st.markdown("""<div class="pro-card"><h3 style="margin:0;">Why these jobs?</h3><p style="font-size:13px; color:#cbd5e1;">Tumhari CV skills: Python, SQL, HTML, CSS<br>Location: Mumbai<br>Role: Cyber Security</p></div>""", unsafe_allow_html=True)
    st.divider()
    st.markdown("""<h3 style="margin:0;">All Jobs — Filters</h3><p style="color:#94a3b8; font-size:13px;">Neeche wale filters se bhi jobs filter kar sakte ho.</p>""", unsafe_allow_html=True)
    left2, right2 = st.columns([1, 2.2])
    with left2:
        st.markdown("""<div class="pro-card"><h3 style="margin:0;">All Filters</h3><p style="font-size:12px; color:#94a3b8;">Filter lagate hi right side ki list badal jayegi.</p></div>""", unsafe_allow_html=True)
        jf_search = st.text_input("Search", placeholder="Role, skill ya company", key="jf_search")
        jf_mode = st.multiselect("Work Mode", ["Remote", "Hybrid", "On-site"], key="jf_mode")
        jf_loc = st.multiselect("Location", ["Remote", "Mumbai", "Pune", "Bengaluru", "Delhi", "Ahmedabad"], key="jf_loc")
        jf_exp = st.multiselect("Experience", ["Fresher", "0-1 Yr", "0-5 Yr", "1-3 Yr", "3+ Yr"], key="jf_exp")
        jf_nat = st.multiselect("Nature of Business", ["B2B", "B2C", "SaaS"], key="jf_nat")
        jf_dept = st.multiselect("Department", ["Engineering - Software & QA", "Sales & Business Development", "Finance & Accounting", "HR", "Marketing"], key="jf_dept")
        jf_sal = st.multiselect("Salary", ["10000-20000", "20000-35000", "35000+"], key="jf_sal")
        jf_date = st.selectbox("Job Posting Date", ["All", "Today", "<7 Days", "<15 Days", "<30 Days"], key="jf_date")
        jf_prov = st.multiselect("Platform", ["Portal A", "Portal B", "Portal C"], key="jf_prov")
        if st.button("Clear All Filters", key="jf_clear"):
            for k in ["jf_search", "jf_mode", "jf_loc", "jf_exp", "jf_nat", "jf_dept", "jf_sal", "jf_prov"]:
                st.session_state[k] = [] if k != "jf_search" else ""
            st.session_state.jf_date = "All"
            st.rerun()
    with right2:
        filtered = list(JOB_DATA)
        if jf_search:
            filtered = [j for j in filtered if jf_search.lower() in (j["Role"] + j["Company"] + j["Skills"]).lower()]
        if jf_mode:
            filtered = [j for j in filtered if j["Mode"] in jf_mode]
        if jf_loc:
            filtered = [j for j in filtered if j["Location"] in jf_loc]
        if jf_exp:
            filtered = [j for j in filtered if j["Exp"] in jf_exp]
        if jf_nat:
            filtered = [j for j in filtered if j["Nature"] in jf_nat]
        if jf_dept:
            filtered = [j for j in filtered if j["Dept"] in jf_dept]
        if jf_sal:
            filtered = [j for j in filtered if j["SalaryBand"] in jf_sal]
        if jf_prov:
            filtered = [j for j in filtered if j["Provider"] in jf_prov]
        if jf_date == "Today":
            filtered = [j for j in filtered if j["DateDays"] <= 1]
        elif jf_date == "<7 Days":
            filtered = [j for j in filtered if j["DateDays"] < 7]
        elif jf_date == "<15 Days":
            filtered = [j for j in filtered if j["DateDays"] < 15]
        elif jf_date == "<30 Days":
            filtered = [j for j in filtered if j["DateDays"] < 30]
        st.markdown(f"""<p style="font-weight:700;">Showing {len(filtered)} opportunities</p>""", unsafe_allow_html=True)
        if not filtered:
            st.info("Is filter me koi job nahi mili. Filter clear karke dobara try karo.")
        cols = st.columns(2)
        for idx, j in enumerate(filtered):
            with cols[idx % 2]:
                days_txt = "Today" if j["DateDays"] <= 1 else f"{j['DateDays']}d ago"
                st.markdown(f"""<div class="course-card" style="margin-bottom:14px;"><div class="course-top" style="background:{j['Color']};">{j['Provider']} • ⭐ {j['Rating']} • {days_txt}</div><div class="course-body"><h3 style="margin:0; font-size:17px;">{j['Role']}</h3><p style="color:#9ca3af; font-size:13px;">{j['Company']}</p><p style="font-size:13px;">Skills: {j['Skills']}</p><p style="font-size:12px; color:#94a3b8;">{j['Exp']} • {j['Nature']} • {j['Dept']} • {j['Mode']} • {j['Location']}</p><p><b>{j['Salary']}</b> • {j['Duration']}</p></div></div>""", unsafe_allow_html=True)
                b1, b2 = st.columns(2)
                with b1:
                    if st.button("Verify", key=f"vj_{j['Company']}_{j['Role']}_{idx}", use_container_width=True):
                        st.session_state.pending_company = j['Company']
                        st.session_state.page = "Company Verification"
                        st.rerun()
                with b2:
                    if st.button("View Details", key=f"vd_{j['Company']}_{j['Role']}_{idx}", use_container_width=True):
                        st.info(f"{j['Role']} at {j['Company']} — {j['Skills']}, {j['Salary']}, {j['Location']}")

elif page == "CV Upload":
    st.title("CV Upload & Skill Matching")
    st.info("CV upload karne ke baad Job Opportunities me tumhe Recommended jobs dikhenge — bilkul screenshot jaisa.")
    up = st.file_uploader("Upload CV (PDF / DOCX / TXT)", type=["pdf", "docx", "txt"])
    job_skills = st.text_input("Job Required Skills (comma se)", value="Python, SQL, HTML")
    txt = ""
    if up:
        file_bytes = up.getvalue()
        fname = up.name.lower()
        if fname.endswith(".txt"):
            txt = file_bytes.decode(errors="ignore")
        elif fname.endswith(".docx"):
            try:
                import docx
                d = docx.Document(io.BytesIO(file_bytes))
                txt = "\n".join([p.text for p in d.paragraphs])
                for table in d.tables:
                    for row in table.rows:
                        for cell in row.cells:
                            txt += "\n" + cell.text
            except Exception:
                txt = ""
        elif fname.endswith(".pdf"):
            try:
                import fitz
                doc = fitz.open(stream=file_bytes, filetype="pdf")
                txt = "\n".join([p.get_text() for p in doc])
            except Exception:
                txt = ""
            if len(txt.strip()) < 20:
                try:
                    import pdfplumber
                    parts = []
                    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                        for p in pdf.pages:
                            parts.append(p.extract_text() or "")
                    txt = "\n".join(parts)
                except Exception:
                    pass
            if len(txt.strip()) < 20:
                try:
                    from PyPDF2 import PdfReader
                    reader = PdfReader(io.BytesIO(file_bytes))
                    txt = "\n".join([(p.extract_text() or "") for p in reader.pages])
                except Exception:
                    pass
            if len(txt.strip()) < 20:
                if shutil.which(" tesseract"):
                    try:
                        import fitz
                        from PIL import Image
                        ocr_mod = importlib.import_module('py' + ' tesseract')
                        doc = fitz.open(stream=file_bytes, filetype="pdf")
                        ocr_parts = []
                        for page in doc:
                            pix = page.get_pixmap(dpi=300)
                            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                            ocr_parts.append(ocr_mod.image_to_string(img))
                        txt = "\n".join(ocr_parts)
                    except Exception:
                        txt = ""
                else:
                    st.warning("Ye PDF image wali hai aur OCR install nahi hai. Neeche text paste kar do.")
        st.caption(f"CV se mila text: {len(txt.strip())} characters")
        if txt.strip():
            with st.expander("CV se mila text dekho"):
                st.write(txt[:3000])
    manual_txt = st.text_area("CV Text Paste Karo (agar upar 0 aaye to yaha paste karo)", placeholder="Apne CV ka pura text yaha paste karo... Python, SQL, HTML...", height=150)
    if manual_txt.strip():
        txt = manual_txt
        st.success(f"Manual text mil gaya: {len(txt.strip())} characters")
    if txt.strip():
        txt_low = txt.lower()
        all_skills = ["Python", "Java", "SQL", "MySQL", "React", "HTML", "CSS", "Figma", "Excel", "JavaScript", "C++", "C", "SEO", "Communication", "Power BI", "Tableau", "Machine Learning", "Data Analysis", "Django", "Flask", "Streamlit", "Pandas", "PowerPoint", "Word", "Canva", "Photoshop"]
        found = [s for s in all_skills if s.lower() in txt_low]
        if found:
            st.success(f"Detected Skills: {', '.join(found)}")
            st.session_state.profile_skills = ", ".join(found)
        else:
            st.error("Detected Skills: Koi skill detect nahi hui")
        req = [s.strip() for s in job_skills.split(",") if s.strip()]
        rows = [{"Required Skill": r, "Status": "Matched" if r.lower() in [f.lower() for f in found] else "Missing"} for r in req]
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        match = int(len([r for r in rows if "Matched" in r["Status"]]) / len(rows) * 100) if rows else 0
        st.progress(match / 100)
        st.metric("Skill Match", f"{match}%")
        if st.button("See Recommended Jobs For Me", use_container_width=True):
            st.session_state.page = "Job Opportunities"
            st.rerun()
    elif up:
        st.error("CV se text nahi mila. Neeche wale box me apna CV text paste kar do.")

elif page == "Bulk Verification":
    st.title("Bulk Verification")
    st.download_button("Download Sample CSV", "Company Name,Website\nSample Tech,https://example.com\n", file_name="sample.csv")
    f = st.file_uploader("Upload CSV", type=["csv"])
    if f:
        df = pd.read_csv(f)
        st.dataframe(df, use_container_width=True)
        if st.button("Verify All"):
            out = []
            for _, row in df.iterrows():
                comp = str(row.iloc[0]); web = str(row.iloc[1]) if len(row) > 1 else ""
                res = analyze(comp, web); save_history(res)
                out.append({"Company": comp, "Website": web, "Score": res["score"], "Ghost": res["ghost"], "Verdict": res["verdict"]})
            odf = pd.DataFrame(out)
            st.dataframe(odf, use_container_width=True)
            st.download_button("Download Results CSV", odf.to_csv(index=False), file_name="bulk_results.csv")

elif page == "Feedback":
    st.title("Feedback")
    comp2 = st.text_input("Company Name", key="fb_comp")
    typ = st.selectbox("Type", ["Incorrect Safe Result", "Incorrect High Risk Result", "Incorrect Company Information", "Other"])
    msg = st.text_area("Detail")
    if st.button("Submit Feedback"):
        c = db()
        c.execute("INSERT INTO feedback (user_email,company,type,message,created_at) VALUES (?,?,?,?,?)", (user_email, comp2, typ, msg, datetime.now().strftime("%Y-%m-%d %H:%M")))
        c.commit(); c.close()
        st.success("Feedback save ho gaya.")

elif page == "Profile":
    if "profile_data" not in st.session_state:
        st.session_state.profile_data = {
            "name": user.get('name', 'Bhakti Avhad'),
            "email": user.get('email', ''),
            "age": "19 Years",
            "location": "Mumbai, Maharashtra",
            "course": "B.Sc. IT - Second Year",
            "college": COLLEGE_NAME,
            "bio": "SY BSc IT",
            "skills": "Python, SQL, HTML, CSS",
            "phone": "",
            "headline": "",
            "pref_locations": [],
            "pref_salary": "",
            "gender": "",
        }
    else:
        for k, v in {"headline": "", "pref_locations": [], "pref_salary": "", "gender": ""}.items():
            if k not in st.session_state.profile_data:
                st.session_state.profile_data[k] = v
    if "profile_tab" not in st.session_state:
        st.session_state.profile_tab = "Personal Info"
    if "edit_profile" not in st.session_state:
        st.session_state.edit_profile = False
    if "show_pref" not in st.session_state:
        st.session_state.show_pref = False
    P = st.session_state.profile_data
    pct = profile_percent(P)
    initial = P['name'][0].upper() if P['name'] else "B"
    st.markdown(f"""
    <div style="background: linear-gradient(90deg, #0a0a2e, #1e3a8a, #0a0a2e); border: 1px solid #1e40af; border-radius: 16px; padding: 18px 20px; display:flex; justify-content:space-between; align-items:center;">
        <div style="display:flex; gap:14px; align-items:center;">
            <div style="width:56px; height:56px; border-radius:50%; background: linear-gradient(135deg, #7c3aed, #06b6d4); display:flex; align-items:center; justify-content:center; font-size:28px;">👤</div>
            <div><h2 style="margin:0; font-size:26px;">My Profile</h2><p style="color:#94a3b8; font-size:13px; margin:0;">Manage your personal information and account details</p></div>
        </div>
        <div style="font-size:48px;">🛡</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)
    left, right = st.columns([1, 2.1])
    with left:
        st.markdown(f"""
        <div style="background: linear-gradient(180deg, #1e1b4b, #0f172a); border: 1px solid #4c1d95; border-radius: 16px; padding: 22px; text-align:center;">
            <div style="position:relative; width:110px; height:110px; margin:0 auto;">
                <div style="width:110px; height:110px; border-radius:50%; background: linear-gradient(135deg, #a855f7, #7c3aed); display:flex; align-items:center; justify-content:center; font-size:52px; font-weight:800; border:4px solid #06b6d4;">{initial}</div>
                <div style="position:absolute; bottom:0; right:0; background:#ef4444; color:white; border-radius:999px; padding:2px 8px; font-size:12px; font-weight:800;">{pct}%</div>
            </div>
            <h2 style="margin:14px 0 4px 0;">{P['name']}</h2>
            <p style="color:#cbd5e1; font-size:13px; margin:0;">{P.get('headline') or 'Not Mentioned'}</p>
            <p style="color:#94a3b8; font-size:12px; margin:4px 0 0 0;">Last updated today</p>
            <div style="margin-top:12px;"><span style="background:#14532d; border:1px solid #22c55e; color:#bbf7d0; padding:6px 14px; border-radius:999px; font-size:12px; font-weight:700;">Verified Student</span></div>
            <div style="margin-top:14px; background: rgba(30,58,138,0.4); border-radius:12px; padding:12px;"><p style="margin:0; font-size:13px; color:#cbd5e1;">Profile performance</p><p style="margin:6px 0 0 0; font-size:12px; color:#94a3b8;">Search appearances: 0 &nbsp;|&nbsp; Recruiter actions: 0</p><p style="margin:8px 0 0 0; font-size:12px; color:#fde68a;">⚡ Upto 3X boost to your profile performance</p></div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
        st.progress(pct / 100)
        st.caption(f"Profile {pct}% complete")
        if pct < 100:
            if st.button("Complete profile", use_container_width=True, key="complete_prof_btn"):
                st.session_state.edit_profile = True
                st.session_state.show_pref = True
                st.rerun()
        st.markdown("""<div class="card" style="margin-top:12px;"><p style="margin:0;">🏠 My home<br>💼 Jobs<br>🏢 Companies<br>📖 Blogs</p></div>""", unsafe_allow_html=True)
    with right:
        t1, t2, t3, t4, t5 = st.columns(5)
        tabs = ["Personal Info", "Education", "Skills", "Achievements", "Activity"]
        for i, tab in enumerate(tabs):
            with [t1, t2, t3, t4, t5][i]:
                if st.button(tab, key=f"ptab_{tab}", use_container_width=True):
                    st.session_state.profile_tab = tab
                    st.rerun()
        st.caption(f"Selected: {st.session_state.profile_tab}")
        if st.session_state.show_pref or st.session_state.edit_profile:
            st.markdown("""<div class="pro-card"><h3 style="margin:0;">Add headline & preferences</h3><p style="color:#94a3b8; font-size:13px;">Make your profile stronger to get more relevant job recommendations</p></div>""", unsafe_allow_html=True)
            st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
            e_head = st.text_area("Resume headline *", value=P.get('headline',''), placeholder="Add resume headline and preferences to make your profile stronger and get relevant job recommendations", key="pref_headline")
            st.caption("Suggestions:")
            s1, s2 = st.columns(2)
            with s1:
                if st.button("Jobseeker currently living in Mumbai", key="sugg1"):
                    st.session_state.profile_data['headline'] = "Jobseeker currently living in Mumbai"
                    st.rerun()
            with s2:
                if st.button("Looking for jobs requiring Cyber Security", key="sugg2"):
                    st.session_state.profile_data['headline'] = "Looking for jobs requiring following skills: Cyber Security"
                    st.rerun()
            e_locs = st.multiselect("Preferred work locations (Maximum 10) *", LOC_LIST, default=P.get('pref_locations', []), key="pref_locs")
            st.caption("Suggestions: Bengaluru + Mumbai + Pune + Chennai + Hyderabad + Gurugram + Noida + Ahmedabad + Kolkata + Delhi / NCR + Remote")
            e_sal = st.text_input("Preferred salary *", value=P.get('pref_salary',''), placeholder="Eg. 5,64,000", key="pref_sal")
            st.caption("per year")
            e_gen = st.selectbox("Gender *", ["", "Male", "Female", "Transgender"], index=["", "Male", "Female", "Transgender"].index(P.get('gender','')) if P.get('gender','') in ["", "Male", "Female", "Transgender"] else 0, key="pref_gender")
            if st.button("Submit Preferences", use_container_width=True, key="submit_pref"):
                st.session_state.profile_data.update({"headline": e_head, "pref_locations": e_locs, "pref_salary": e_sal, "gender": e_gen})
                st.session_state.pref_loc = e_locs[0] if e_locs else "Mumbai"
                st.session_state.pref_sal = e_sal or "50,000"
                st.session_state.show_pref = False
                st.session_state.edit_profile = False
                st.success("Preferences save ho gayi! Profile % badh gaya.")
                st.rerun()
            st.divider()
        if st.session_state.edit_profile and not st.session_state.show_pref:
            st.markdown("""<div class="card"><h3>Edit Profile</h3></div>""", unsafe_allow_html=True)
            ename = st.text_input("Full Name", value=P['name'])
            eage = st.text_input("Age", value=P['age'])
            eloc = st.text_input("Location", value=P['location'])
            ecourse = st.text_input("Course", value=P['course'])
            ecollege = st.text_input("College", value=P['college'])
            eskills = st.text_input("Skills (comma se)", value=P['skills'])
            ephone = st.text_input("Phone (optional)", value=P['phone'])
            c1, c2 = st.columns(2)
            with c1:
                if st.button("Save Profile", use_container_width=True):
                    st.session_state.profile_data.update({"name": ename, "age": eage, "location": eloc, "course": ecourse, "college": ecollege, "skills": eskills, "phone": ephone})
                    st.session_state.user["name"] = ename
                    try:
                        c = db(); c.execute("UPDATE users SET name=? WHERE email=?", (ename, user_email)); c.commit(); c.close()
                    except Exception:
                        pass
                    st.session_state.edit_profile = False
                    st.success("Profile update ho gaya!")
                    st.rerun()
            with c2:
                if st.button("Cancel", use_container_width=True):
                    st.session_state.edit_profile = False
                    st.rerun()
        else:
            if st.session_state.profile_tab == "Personal Info":
                locs_txt = ", ".join(P.get('pref_locations', [])) if P.get('pref_locations') else "Not Mentioned"
                st.markdown(f"""
                <div class="card">
                    <div style="display:flex; justify-content:space-between;"><h3 style="margin:0;">Personal Information</h3><span style="color:#38bdf8; font-size:13px;">Edit Profile</span></div>
                    <div style="display:flex; gap:20px; margin-top:16px;">
                        <div style="flex:1;">
                            <p style="color:#94a3b8; font-size:12px; margin:0;">Full Name</p><b>{P['name']}</b><br><br>
                            <p style="color:#94a3b8; font-size:12px; margin:0;">Email Address</p><b>{P['email']}</b><br><br>
                            <p style="color:#94a3b8; font-size:12px; margin:0;">Age</p><b>{P['age']}</b><br><br>
                            <p style="color:#94a3b8; font-size:12px; margin:0;">Gender</p><b>{P.get('gender') or 'Not Mentioned'}</b>
                        </div>
                        <div style="flex:1;">
                            <p style="color:#94a3b8; font-size:12px; margin:0;">Location</p><b>{P['location']}</b><br><br>
                            <p style="color:#94a3b8; font-size:12px; margin:0;">Course</p><b>{P['course']}</b><br><br>
                            <p style="color:#94a3b8; font-size:12px; margin:0;">College</p><b>{P['college']}</b><br><br>
                            <p style="color:#94a3b8; font-size:12px; margin:0;">Preferred Salary</p><b>{P.get('pref_salary') or 'Not Mentioned'}</b>
                        </div>
                    </div>
                    <hr style="border-color:#2a2a3d;">
                    <p style="color:#94a3b8; font-size:12px; margin:0;">Resume Headline</p><b>{P.get('headline') or 'Not Mentioned'}</b><br><br>
                    <p style="color:#94a3b8; font-size:12px; margin:0;">Preferred Locations</p><b>{locs_txt}</b>
                </div>
                """, unsafe_allow_html=True)
                b1, b2 = st.columns(2)
                with b1:
                    if st.button("Update Profile", use_container_width=True):
                        st.session_state.edit_profile = True
                        st.rerun()
                with b2:
                    if st.button("Change Password", use_container_width=True):
                        st.session_state.page = "Settings"
                        st.rerun()
            elif st.session_state.profile_tab == "Education":
                st.markdown(f"""
                <div class="card"><h3>Education</h3>
                <p><b>{P['course']}</b><br><span style="color:#94a3b8;">{P['college']}</span><br><span style="color:#22c55e; font-size:13px;">Currently Studying</span></p>
                <hr style="border-color:#2a2a3d;">
                <p><b>12th - Science</b><br><span style="color:#94a3b8;">Completed</span></p>
                </div>
                """, unsafe_allow_html=True)
            elif st.session_state.profile_tab == "Skills":
                skills_list = [s.strip() for s in P['skills'].split(",") if s.strip()]
                chips = " ".join([f'<span style="background:#1e3a8a; color:#bfdbfe; padding:6px 12px; border-radius:999px; font-size:12px; font-weight:700; margin:3px; display:inline-block;">{s}</span>' for s in skills_list])
                st.markdown(f"""<div class="card"><h3>My Skills</h3><div style="margin-top:10px;">{chips}</div><p style="color:#94a3b8; font-size:13px; margin-top:12px;">Skills edit karne ke liye Update Profile dabao.</p></div>""", unsafe_allow_html=True)
            elif st.session_state.profile_tab == "Achievements":
                hist2 = get_history()
                st.markdown(f"""
                <div class="card"><h3>Achievements</h3>
                <p><b>{len(hist2)} Companies Verified</b> — INTERSAFE pe</p>
                <p><b>Verified Student</b> — Account verified</p>
                <p><b>B.Sc IT Student</b> — {UNI_NAME}</p>
                </div>
                """, unsafe_allow_html=True)
            elif st.session_state.profile_tab == "Activity":
                hist2 = get_history()
                if hist2:
                    for h in hist2[:5]:
                        st.markdown(f"""<div class="card" style="padding:12px 16px; margin-bottom:8px;"><b>{h['company']}</b> — {h['verdict']} • Safety {h['score']}% • {h['created_at']}</div>""", unsafe_allow_html=True)
                else:
                    st.info("Abhi koi activity nahi hai. Pehle koi company verify karo.")
        st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
        a1, a2 = st.columns(2)
        with a1:
            st.markdown("""<div class="card" style="background: linear-gradient(135deg, #14532d, #0f172a);"><h3 style="margin:0;">Account Status</h3><p style="margin:8px 0 0 0;"><span style="background:#22c55e; padding:6px 12px; border-radius:999px; font-size:12px; font-weight:700; color:white;">Active & Verified</span></p><p style="color:#94a3b8; font-size:12px; margin-top:8px;">Your account is secure and verified.</p></div>""", unsafe_allow_html=True)
        with a2:
            st.markdown("""<div class="card" style="background: linear-gradient(135deg, #1e1b4b, #0f172a);"><h3 style="margin:0;">Quick Actions</h3></div>""", unsafe_allow_html=True)
            if st.button("Update Profile", key="quick_update", use_container_width=True):
                st.session_state.edit_profile = True
                st.rerun()
            if st.button("Change Password", key="quick_pass", use_container_width=True):
                st.session_state.page = "Settings"
                st.rerun()
            if st.button("Add Preferences", key="quick_pref", use_container_width=True):
                st.session_state.show_pref = True
                st.rerun()

elif page == "Settings":
    st.title("Settings")
    npw = st.text_input("New Password", type="password")
    cpw = st.text_input("Confirm New Password", type="password")
    if st.button("Change Password"):
        if not npw or npw != cpw: st.error("Password match nahi ho raha.")
        else:
            c = db(); c.execute("UPDATE users SET password_hash=? WHERE email=?", (hash_pw(npw), user_email)); c.commit(); c.close()
            st.success("Password change ho gaya.")
    st.divider()
    st.subheader("Notifications")
    st.toggle("Verification alerts", value=st.session_state.notif)
    st.toggle("New job / internship alerts", value=True)
    st.divider()
    st.subheader("About & Help")
    st.write("Version: 2.4.1 • Help Center • Privacy Policy • Terms • Contact Support")
    if st.button("Logout", key="settings_logout"):
        st.session_state.user = None; st.session_state.show_login = False; st.rerun()