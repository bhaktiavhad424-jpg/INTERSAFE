import streamlit as st
import sys, hashlib, sqlite3, re, io
from pathlib import Path
from datetime import datetime
import pandas as pd

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

try:
    from detector import check_company as old_check
except Exception as e:
    st.error(f"Backend Error: {e}")
    st.stop()

st.set_page_config(page_title="INTERSAFE", page_icon="🛡", layout="wide", initial_sidebar_state="expanded")

DB = Path(__file__).resolve().parent / "intersafe.db"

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
    c.commit()
    c.close()

init_db()

def hash_pw(p):
    return hashlib.sha256(p.encode()).hexdigest()

def norm(name):
    return re.sub(r'[^a-z0-9]', '', name.lower().strip())

def verdict_from(score, ghost, flags):
    if len(flags) >= 2 and ghost >= 50:
        return "High Risk"
    if ghost >= 30 or len(flags) == 1:
        return "Needs Checking"
    return "Safe Signs"

def analyze(company, website=""):
    try:
        r = old_check(company)
    except Exception as e:
        r = {"safety_score": 0, "ghost_score": 100, "status": "Error", "reasons": [str(e)]}
    score = int(r.get("safety_score", 0))
    ghost = int(r.get("ghost_score", 0))
    flags = []
    reasons = list(r.get("reasons", []) or [])
    if website:
        if not website.startswith("http"):
            website = "https://" + website
        if len(website) < 10:
            flags.append("Suspicious / very short domain")
        if re.search(r'(free|xyz|top|click|offer)', website.lower()):
            flags.append("Suspicious domain pattern")
    else:
        flags.append("No official website provided")
    if ghost >= 70:
        flags.append("Very high ghost risk score")
    if score < 30:
        flags.append("Very low safety score")
    verdict = verdict_from(score, ghost, flags)
    intern_link = f"{website.rstrip('/')}/careers" if website else ""
    return {"company": company, "website": website, "score": score, "ghost": ghost, "status": r.get("status", ""), "verdict": verdict, "flags": flags, "reasons": reasons, "intern_link": intern_link}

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

st.markdown("""
<style>
.stApp { background: #0a0a14; color: white; }
header { visibility: hidden; }
.block-container { padding-top: 0.5rem; max-width: 1400px; }
h1, h2, h3, p, label { color: white !important; }
h1 a, h2 a, h3 a { display: none !important; }
.kpi { background: #151522; border: 1px solid #2a2a3d; border-radius: 14px; padding: 16px; }
.kpi p { color: #9ca3af !important; font-size: 12px; margin: 0 !important; }
.kpi h2 { margin: 6px 0 !important; }
.card { background: #151522; border: 1px solid #2a2a3d; border-radius: 14px; padding: 18px; }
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
div[data-testid="stSidebar"] button { background: transparent !important; border: none !important; color: #cbd5e1 !important; text-align: left !important; justify-content: flex-start !important; padding: 12px 16px !important; font-size: 15px !important; font-weight: 500 !important; border-radius: 12px !important; box-shadow: none !important; }
div[data-testid="stSidebar"] button:hover { background: #1e293b !important; color: white !important; }
.sidebar-logo { text-align: center; padding: 14px 0 6px 0; }
.sidebar-logo-name { font-size: 20px; font-weight: 800; letter-spacing: 1px; color: white; }
.sidebar-user { background: #151522; border: 1px solid #2a2a3d; border-radius: 12px; padding: 12px; margin: 12px 6px; }
.sidebar-user-name { font-weight: 700; font-size: 14px; margin: 0; }
.sidebar-user-email { color: #94a3b8; font-size: 12px; margin: 2px 0 0 0; word-break: break-all; }
.login-wrap { max-width: 440px; margin: 0 auto; padding: 10px; }
.login-card { background: #151522; border: 1px solid #2a2a3d; border-radius: 16px; padding: 28px; box-shadow: 0 20px 50px rgba(0,0,0,0.5); }
.google-btn2 { display: flex; align-items: center; justify-content: center; gap: 10px; background: #fff; color: #3c4043 !important; border-radius: 10px; padding: 12px; width: 100%; text-decoration: none !important; font-weight: 500; margin-bottom: 10px; box-sizing: border-box; }
.apple-btn2 { display: flex; align-items: center; justify-content: center; gap: 10px; background: #000; color: #fff !important; border-radius: 10px; padding: 12px; width: 100%; text-decoration: none !important; font-weight: 500; margin-bottom: 6px; box-sizing: border-box; }
.or-line { display: flex; align-items: center; text-align: center; color: #6b7280; margin: 18px 0; font-size: 11px; letter-spacing: 1px; }
.or-line::before, .or-line::after { content: ''; flex: 1; border-bottom: 1px solid #2a2a3d; }
.or-line::before { margin-right: 10px; }
.or-line::after { margin-left: 10px; }
.forgot-link { text-align: right; margin-top: -6px; margin-bottom: 14px; }
.forgot-link a { color: #a78bfa; text-decoration: none; font-size: 13px; font-weight: 600; }
.profile-avatar { width: 84px; height: 84px; border-radius: 50%; background: linear-gradient(135deg, #7c3aed, #06b6d4); display: flex; align-items: center; justify-content: center; font-size: 36px; font-weight: 800; }
</style>
""", unsafe_allow_html=True)

if not st.session_state.user:
    st.markdown("""<div class="login-wrap"><div style="text-align:center; margin-bottom: 18px;"><div style="font-size:44px;">🛡</div><div style="font-size:32px; font-weight:800;">INTERSAFE</div><div style="color:#9ca3af; font-size:14px;">Verify Before You Trust</div></div>""", unsafe_allow_html=True)
    l1, l2, l3 = st.columns([1, 1.6, 1])
    with l2:
        st.markdown('<div class="login-card">', unsafe_allow_html=True)
        st.markdown("<h3 style='text-align:center; margin:0;'>Welcome back</h3><p style='text-align:center; color:#9ca3af; font-size:13px;'>Sign in to continue to INTERSAFE</p>", unsafe_allow_html=True)
        t1, t2 = st.tabs(["Login", "Sign Up"])
        with t1:
            st.markdown("""<a href="?auth=google" class="google-btn2"><span style="font-size:18px; font-weight:800;"><span style="color:#4285F4;">G</span><span style="color:#EA4335;">o</span><span style="color:#FBBC05;">o</span><span style="color:#4285F4;">g</span><span style="color:#34A853;">l</span><span style="color:#EA4335;">e</span></span><span>Continue with Google</span></a>""", unsafe_allow_html=True)
            st.markdown("""<a href="?auth=apple" class="apple-btn2"><span style="font-size:18px;">&#63743;</span><span>Continue with Apple</span></a>""", unsafe_allow_html=True)
            st.markdown('<div class="or-line">OR CONTINUE WITH EMAIL</div>', unsafe_allow_html=True)
            email = st.text_input("Email", placeholder="Enter your email", key="l_email")
            pw = st.text_input("Password", type="password", placeholder="Enter your password", key="l_pw")
            c1, c2 = st.columns([1, 1])
            with c1:
                st.checkbox("Remember me", key="remember_me")
            with c2:
                st.markdown('<div class="forgot-link"><a href="#">Forgot password?</a></div>', unsafe_allow_html=True)
            if st.button("Sign In", use_container_width=True):
                c = db()
                row = c.execute("SELECT * FROM users WHERE email=? AND password_hash=?", (email.strip().lower(), hash_pw(pw))).fetchone()
                c.close()
                if row:
                    st.session_state.user = dict(row)
                    st.session_state.page = "Dashboard"
                    st.rerun()
                else:
                    st.error("Invalid email or password.")
        with t2:
            name = st.text_input("Full Name", placeholder="Enter your full name", key="s_name")
            email2 = st.text_input("Email", placeholder="Enter your email", key="s_email")
            pw2 = st.text_input("Password", type="password", placeholder="Create a password", key="s_pw")
            if st.button("Create Account", use_container_width=True):
                if not name or not email2 or not pw2:
                    st.warning("Please fill all fields.")
                else:
                    try:
                        c = db()
                        c.execute("INSERT INTO users (name,email,password_hash,created_at) VALUES (?,?,?,?)", (name, email2.strip().lower(), hash_pw(pw2), datetime.now().strftime("%Y-%m-%d %H:%M")))
                        c.commit()
                        c.close()
                        st.success("Account created! Please go to Login tab and sign in.")
                    except Exception:
                        st.error("This email is already registered.")
        st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    st.stop()

user = st.session_state.user
user_email = user.get("email", "")

with st.sidebar:
    st.markdown("""<div class="sidebar-logo"><div style="font-size:42px;">🛡</div><div class="sidebar-logo-name">INTERSAFE</div><div style="color:#94a3b8; font-size:12px;">Verify Before You Trust</div></div>""", unsafe_allow_html=True)
    st.markdown(f"""<div class="sidebar-user"><p class="sidebar-user-name">👤 {user.get('name','User')}</p><p class="sidebar-user-email">{user.get('email','')}</p></div>""", unsafe_allow_html=True)
    MENU = [
        ("🏠", "Dashboard"),
        ("🔍", "Company Verification"),
        ("🕘", "Verification History"),
        ("💼", "Job Opportunities"),
        ("🎓", "Internship Opportunities"),
        ("📄", "CV Upload"),
        ("📦", "Bulk Verification"),
        ("💬", "Feedback"),
        ("👤", "My Profile"),
        ("⚙️", "Settings"),
    ]
    for icon, label in MENU:
        is_active = (st.session_state.page == label)
        if is_active:
            st.markdown(f"""<div style="background: linear-gradient(90deg, #3b82f6, #60a5fa); color: white; padding: 11px 16px; border-radius: 12px; font-weight: 700; font-size: 15px; margin: 2px 6px;">{icon} &nbsp; {label}</div>""", unsafe_allow_html=True)
        else:
            if st.button(f"{icon}  {label}", key=f"nav_{label}", use_container_width=True):
                st.session_state.page = label
                st.rerun()
    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
    if st.button("🚪  Logout", key="nav_logout", use_container_width=True):
        st.session_state.user = None
        st.session_state.result = None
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
    return '<span class="badge badge-red">High Risk</span>'

def show_result(res):
    color = "#14532d" if "Safe" in res["verdict"] else "#713f12" if "Needs" in res["verdict"] else "#7f1d1d"
    st.markdown(f"""<div class="card" style="border-left: 6px solid {color};"><div style="display:flex; justify-content:space-between;"><div><h3 style="margin:0;">{res['company']}</h3><p style="color:#9ca3af; margin:4px 0;">Website: {res['website'] or 'Not provided'} &nbsp;•&nbsp; Status: {res['status']}</p></div><div>{verdict_badge(res['verdict'])}</div></div></div>""", unsafe_allow_html=True)
    st.divider()
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""<div class="kpi"><p>🛡 SAFETY SCORE</p><h2>{res['score']}%</h2><p>Higher is safer</p></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="kpi"><p>👻 GHOST RISK</p><h2>{res['ghost']}%</h2><p>Lower is safer</p></div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="kpi"><p>✅ VERDICT</p><h2 style="font-size:20px">{res['verdict']}</h2><p>Final assessment</p></div>""", unsafe_allow_html=True)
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
    st.info("This is an indicative screening assessment. Final decision se pehle official sources se bhi verify karo.")
    st.divider()
    st.subheader("Was this result wrong?")
    st.caption("Tumhara feedback admin ko jayega. Rules auto-change nahi honge.")
    fb_type = st.selectbox("Feedback type", ["Incorrect Safe Result", "Incorrect High Risk Result", "Incorrect Company Information", "Other"], key=f"fb_{res['company']}")
    fb_msg = st.text_input("Detail (optional)", key=f"fbmsg_{res['company']}")
    if st.button("Submit Feedback", key=f"fb_btn_{res['company']}"):
        c = db()
        c.execute("INSERT INTO feedback (user_email,company,type,message,created_at) VALUES (?,?,?,?,?)", (user_email, res["company"], fb_type, fb_msg, datetime.now().strftime("%Y-%m-%d %H:%M")))
        c.commit()
        c.close()
        st.success("Feedback save ho gaya.")

def verify_flow(company, website=""):
    c = db()
    prev = c.execute("SELECT * FROM history WHERE user_email=? AND company_norm=? ORDER BY id DESC LIMIT 1", (user_email, norm(company))).fetchone()
    c.close()
    if prev:
        st.warning(f"This company has already been verified. Previous: Score {prev['score']}% | Verdict {prev['verdict']} | Date {prev['created_at']}")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Check Again?", key=f"again_{norm(company)}"):
                res = analyze(company, website)
                save_history(res)
                st.session_state.result = res
                st.rerun()
        with col2:
            if st.button("Show Previous Result", key=f"prev_{norm(company)}"):
                st.session_state.result = {"company": prev["company"], "website": prev["website"], "score": prev["score"], "ghost": prev["ghost"], "status": "", "verdict": prev["verdict"], "flags": [], "reasons": prev["reasons"].split(" | ") if prev["reasons"] else [], "intern_link": ""}
                st.rerun()
        return False
    res = analyze(company, website)
    save_history(res)
    st.session_state.result = res
    st.rerun()
    return True

if page == "Dashboard":
    hist = get_history()
    st.markdown(f"""<div class="card" style="background: linear-gradient(135deg, #1e1b4b, #0f172a);"><h2 style="margin:0;">Welcome back, {user.get('name','')}! 👋</h2><p style="color:#cbd5e1;">Verify Before You Trust — Aaj kis company ko verify karna hai?</p></div>""", unsafe_allow_html=True)
    st.divider()
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f"""<div class="kpi"><p>🏢 COMPANIES CHECKED</p><h2>{len(hist)}</h2><p>Total verifications</p></div>""", unsafe_allow_html=True)
    with k2:
        st.markdown(f"""<div class="kpi"><p>✅ SAFE</p><h2>{len([h for h in hist if 'Safe' in h['verdict']])}</h2><p>Safe Signs</p></div>""", unsafe_allow_html=True)
    with k3:
        st.markdown(f"""<div class="kpi"><p>⚠️ NEEDS CHECKING</p><h2>{len([h for h in hist if 'Needs' in h['verdict']])}</h2><p>Extra verification needed</p></div>""", unsafe_allow_html=True)
    with k4:
        st.markdown(f"""<div class="kpi"><p>🔴 HIGH RISK</p><h2>{len([h for h in hist if 'High' in h['verdict']])}</h2><p>Stay alert</p></div>""", unsafe_allow_html=True)
    st.divider()
    c1, c2 = st.columns([2, 1])
    with c1:
        st.subheader("Recent Activity")
        if hist:
            for h in hist[:5]:
                st.markdown(f"""<div class="card" style="padding:12px 16px; margin-bottom:8px;"><div style="display:flex; justify-content:space-between;"><b>{h['company']}</b><span>{verdict_badge(h['verdict'])}</span></div><p style="color:#9ca3af; font-size:12px; margin:4px 0 0 0;">Score {h['score']}% &nbsp;•&nbsp; Ghost {h['ghost']}% &nbsp;•&nbsp; {h['created_at']}</p></div>""", unsafe_allow_html=True)
        else:
            st.info("Abhi koi verification nahi hui. Pehli company check karo.")
    with c2:
        st.subheader("Quick Actions")
        if st.button("Verify Company →", use_container_width=True):
            st.session_state.page = "Company Verification"
            st.rerun()
        if st.button("Upload CV →", use_container_width=True):
            st.session_state.page = "CV Upload"
            st.rerun()
        if st.button("Browse Jobs →", use_container_width=True):
            st.session_state.page = "Job Opportunities"
            st.rerun()
        st.markdown("""<div class="card" style="margin-top:12px; background: linear-gradient(135deg, #312e81, #1e1b4b);"><h3 style="margin:0;">💡 Safety Tip</h3><p style="font-size:13px;">Apply karne se pehle hamesha company verify karo. Agar HR paise maange to turant High Risk samjho.</p></div>""", unsafe_allow_html=True)

elif page == "Company Verification":
    st.title("Company Verification")
    st.caption("Company ka naam + website / email daalo. Hum uski authenticity, website aur risk check karenge.")
    left, right = st.columns([1.2, 1])
    with left:
        st.markdown("""<div class="card"><h3>Verify a Company</h3><p style="color:#9ca3af; font-size:13px;">Official details bharo, zyada accurate result milega.</p></div>""", unsafe_allow_html=True)
        st.divider()
        comp = st.text_input("Company Name *", placeholder="Enter company name", value=st.session_state.pending_company)
        web = st.text_input("Company Website (optional)", placeholder="example.com")
        mail = st.text_input("Company Email (optional)", placeholder="hr@company.com")
        if st.button("Verify Company", use_container_width=True):
            if not comp.strip():
                st.warning("Company name likho.")
            else:
                if mail and "@" not in mail:
                    st.warning("Email sahi nahi lag raha.")
                else:
                    verify_flow(comp.strip(), web.strip())
    with right:
        st.markdown("""<div class="card"><h3>How it works?</h3><p>1. Company naam daalo<br>2. Hum Safety + Ghost Risk nikalte hai<br>3. Red Flags + Reasons dekhte hai<br>4. Verdict milta hai - Safe / Needs Checking / High Risk</p><p style="color:#9ca3af; font-size:12px;">High Risk ke liye minimum 2 red flags zaroori hai, taaki galat result na aaye.</p></div>""", unsafe_allow_html=True)
    st.divider()
    if st.session_state.result:
        show_result(st.session_state.result)

elif page == "Verification History":
    st.title("Verification History")
    st.caption("Sirf tumhari history — dusre user ko nahi dikhegi.")
    hist = get_history()
    if hist:
        f1, f2 = st.columns([2, 1])
        with f1:
            search = st.text_input("Search company", placeholder="Company naam se search karo")
        with f2:
            filt = st.selectbox("Filter by Verdict", ["All", "Safe Signs", "Needs Checking", "High Risk"])
        show = hist
        if search:
            show = [h for h in show if search.lower() in h["company"].lower()]
        if filt != "All":
            show = [h for h in show if filt in h["verdict"]]
        st.caption(f"{len(show)} results found")
        for h in show:
            st.markdown(f"""<div class="card" style="padding:14px 16px; margin-bottom:10px;"><div style="display:flex; justify-content:space-between; align-items:center;"><div><b style="font-size:16px;">{h['company']}</b><p style="color:#9ca3af; font-size:12px; margin:2px 0;">{h['website'] or 'Website not provided'} &nbsp;•&nbsp; {h['created_at']}</p></div><div style="text-align:right;"><div>{verdict_badge(h['verdict'])}</div><p style="font-size:13px; margin:4px 0;">Safety {h['score']}% &nbsp;•&nbsp; Ghost {h['ghost']}%</p></div></div></div>""", unsafe_allow_html=True)
        st.divider()
        if st.button("Clear My History"):
            c = db()
            c.execute("DELETE FROM history WHERE user_email=?", (user_email,))
            c.commit()
            c.close()
            st.session_state.result = None
            st.rerun()
    else:
        st.info("No history yet. Pehle ek company verify karo.")

if page in ["Job Opportunities", "Internship Opportunities"]:
    is_job = "Job" in page
    st.title(page)
    st.caption("Verified companies ke opportunities. Pehle company verify karo, fir apply karo — safe raho.")
    s1, s2, s3, s4 = st.columns([2, 1, 1, 1])
    with s1:
        q = st.text_input("Search", placeholder="Role, skill ya company search karo", key="job_search")
    with s2:
        mode_f = st.selectbox("Work Mode", ["All", "Remote", "Hybrid", "On-site"], key="mode_f")
    with s3:
        loc_f = st.selectbox("Location", ["All", "Remote", "Mumbai", "Pune", "Bangalore", "Delhi"], key="loc_f")
    with s4:
        src_f = st.selectbox("Platform", ["All Platforms", "Internshala", "【entity-Naukri¦canonical_name=Naukri】", "LinkedIn", "【entity-Coursera¦canonical_name=Coursera】"], key="src_f")
    st.divider()
    st.markdown("**Popular Categories:** &nbsp; Python &nbsp;•&nbsp; Data &nbsp;•&nbsp; Design &nbsp;•&nbsp; Marketing &nbsp;•&nbsp; HR", unsafe_allow_html=True)
    st.divider()
    all_jobs = [
        {"Company": "TechLearn Pvt Ltd", "Role": "Python Developer Intern" if not is_job else "Python Developer", "Skills": "Python, SQL, HTML", "Mode": "Remote", "Duration": "3 Months" if not is_job else "Full Time", "Location": "Remote", "Salary": "₹10,000 / month" if not is_job else "₹4-6 LPA", "Rating": "4.8", "Provider": "Internshala", "Color": "#0ea5e9", "Apply": "https://example.com/apply"},
        {"Company": "DesignHub Studio", "Role": "UI Design Intern" if not is_job else "UI Designer", "Skills": "Figma, HTML, CSS", "Mode": "Hybrid", "Duration": "2 Months" if not is_job else "Full Time", "Location": "Mumbai", "Salary": "₹8,000 / month" if not is_job else "₹3-5 LPA", "Rating": "4.7", "Provider": "Naukri", "Color": "#f59e0b", "Apply": "https://example.com/apply"},
        {"Company": "DataWise Labs", "Role": "Data Analyst Intern" if not is_job else "Data Analyst", "Skills": "Python, SQL, Excel", "Mode": "On-site", "Duration": "6 Months" if not is_job else "Full Time", "Location": "Pune", "Salary": "₹12,000 / month" if not is_job else "₹5-7 LPA", "Rating": "4.9", "Provider": "LinkedIn", "Color": "#2563eb", "Apply": "https://example.com/apply"},
        {"Company": "SkillUp Academy", "Role": "Digital Marketing Intern" if not is_job else "Digital Marketing Executive", "Skills": "SEO, Content, Analytics", "Mode": "Remote", "Duration": "2 Months" if not is_job else "Full Time", "Location": "Remote", "Salary": "₹7,000 / month" if not is_job else "₹3-4 LPA", "Rating": "4.6", "Provider": "Coursera", "Color": "#7c3aed", "Apply": "https://example.com/apply"},
        {"Company": "CloudNest", "Role": "HR Intern" if not is_job else "HR Executive", "Skills": "Communication, Excel", "Mode": "Hybrid", "Duration": "3 Months" if not is_job else "Full Time", "Location": "Bangalore", "Salary": "₹9,000 / month" if not is_job else "₹3-4 LPA", "Rating": "4.5", "Provider": "Internshala", "Color": "#10b981", "Apply": "https://example.com/apply"},
        {"Company": "FinTrust", "Role": "Finance Intern" if not is_job else "Finance Analyst", "Skills": "Excel, 【entity-Tally¦canonical_name=Tally】, GST", "Mode": "On-site", "Duration": "4 Months" if not is_job else "Full Time", "Location": "Delhi", "Salary": "₹11,000 / month" if not is_job else "₹4-6 LPA", "Rating": "4.7", "Provider": "【entity-Naukri¦canonical_name=Naukri】", "Color": "#ec4899", "Apply": "https://example.com/apply"},
    ]
    filtered = all_jobs
    if q:
        filtered = [j for j in filtered if q.lower() in (j["Role"] + j["Company"] + j["Skills"]).lower()]
    if mode_f != "All":
        filtered = [j for j in filtered if j["Mode"] == mode_f]
    if loc_f != "All":
        filtered = [j for j in filtered if j["Location"] == loc_f]
    if src_f != "All Platforms":
        filtered = [j for j in filtered if j["Provider"] == src_f]
    st.caption(f"{len(filtered)} opportunities found")
    cols = st.columns(3)
    for idx, j in enumerate(filtered):
        with cols[idx % 3]:
            st.markdown(f"""<div class="course-card"><div class="course-top" style="background:{j['Color']};">{j['Provider']} &nbsp;•&nbsp; ⭐ {j['Rating']}</div><div class="course-body"><h3 style="margin:0; font-size:17px;">{j['Role']}</h3><p style="color:#9ca3af; font-size:13px; margin:6px 0;">{j['Company']}</p><p style="font-size:12px;"><span class="badge badge-blue">{j['Mode']}</span> &nbsp; <span class="badge badge-blue">{j['Location']}</span></p><p style="font-size:13px;">Skills: {j['Skills']}</p><p style="font-size:13px;"><b>{j['Salary']}</b> &nbsp;•&nbsp; {j['Duration']}</p></div></div>""", unsafe_allow_html=True)
            b1, b2 = st.columns(2)
            with b1:
                if st.button("Verify", key=f"vj_{j['Company']}_{j['Role']}"):
                    st.session_state.pending_company = j['Company']
                    st.session_state.page = "Company Verification"
                    st.rerun()
            with b2:
                if st.button("Save", key=f"save_{j['Company']}_{j['Role']}"):
                    c = db()
                    c.execute("INSERT INTO saved (user_email,title,company,created_at) VALUES (?,?,?,?)", (user_email, j['Role'], j['Company'], datetime.now().strftime("%Y-%m-%d %H:%M")))
                    c.commit()
                    c.close()
                    st.success("Saved!")
            st.markdown(f"[Apply on {j['Provider']} →]({j['Apply']})", unsafe_allow_html=True)
            st.divider()

elif page == "CV Upload":
    st.title("CV Upload & Skill Matching")
    st.caption("Apna CV upload karo — hum skills nikal ke job se match karenge.")
    c1, c2 = st.columns([1.2, 1])
    with c1:
        st.markdown("""<div class="card" style="text-align:center; border: 2px dashed #4f46e5;"><div style="font-size:40px;">📄</div><h3>Drop your CV here</h3><p style="color:#9ca3af; font-size:13px;">PDF, DOCX, TXT — Max 200MB</p></div>""", unsafe_allow_html=True)
        st.divider()
        up = st.file_uploader("Choose CV file", type=["pdf", "docx", "txt"], label_visibility="collapsed")
        job_skills = st.text_input("Job Required Skills (comma se)", value="Python, SQL, HTML")
    with c2:
        st.markdown("""<div class="card"><h3>How Skill Matching Works?</h3><p>1. CV se skills extract hoti hai<br>2. Job ki required skills se compare hoti hai<br>3. Match % + Missing Skills dikhte hai<br>4. Missing skills seekh ke dobara try karo</p></div>""", unsafe_allow_html=True)
    st.divider()
    if up:
        try:
            txt = ""
            if up.name.endswith(".txt"):
                txt = up.read().decode(errors="ignore")
            if up.name.endswith(".pdf"):
                try:
                    import fitz
                    doc = fitz.open(stream=up.getvalue(), filetype="pdf")
                    txt = " ".join([p.get_text() for p in doc])
                except Exception:
                    txt = ""
            if up.name.endswith(".docx"):
                try:
                    import docx
                    d = docx.Document(io.BytesIO(up.getvalue()))
                    txt = " ".join([p.text for p in d.paragraphs])
                except Exception:
                    txt = ""
        except Exception:
            txt = ""
        all_skills = ["Python", "Java", "SQL", "React", "HTML", "CSS", "Figma", "Excel", "JavaScript", "C++", "SEO", "Communication"]
        found = [s for s in all_skills if s.lower() in txt.lower()]
        st.success(f"Detected Skills: {', '.join(found) if found else 'Koi skill detect nahi hui'}")
        st.divider()
        req = [s.strip() for s in job_skills.split(",") if s.strip()]
        rows = []
        for r in req:
            ok = r.lower() in [f.lower() for f in found]
            rows.append({"Required Skill": r, "Status": "Matched" if ok else "Missing"})
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        match = int(len([r for r in rows if r["Status"] == "Matched"]) / len(rows) * 100) if rows else 0
        st.progress(match / 100)
        st.metric("Skill Match", f"{match}%")
        missing = [r["Required Skill"] for r in rows if r["Status"] == "Missing"]
        if missing:
            st.warning(f"Missing Skills: {', '.join(missing)} — Inhe seekh ke apna match badhao.")
        else:
            st.success("Perfect Match! Tum is job ke liye ready ho.")

elif page == "Bulk Verification":
    st.title("Bulk Verification")
    st.caption("Ek saath bahut saari companies verify karo — CSV upload karo.")
    st.download_button("Download Sample CSV", "Company Name,Website\nSample Tech,https://example.com\nSample Labs,https://example.com\n", file_name="sample.csv")
    st.divider()
    f = st.file_uploader("Upload CSV", type=["csv"])
    if f:
        try:
            df = pd.read_csv(f)
        except Exception:
            df = None
            st.error("CSV read nahi hua.")
        if df is not None:
            st.dataframe(df, use_container_width=True)
            if st.button("Verify All"):
                out = []
                for _, row in df.iterrows():
                    comp = str(row.iloc[0])
                    web = str(row.iloc[1]) if len(row) > 1 else ""
                    res = analyze(comp, web)
                    save_history(res)
                    out.append({"Company": comp, "Website": web, "Score": res["score"], "Ghost": res["ghost"], "Verdict": res["verdict"]})
                odf = pd.DataFrame(out)
                st.dataframe(odf, use_container_width=True)
                st.download_button("Download Results CSV", odf.to_csv(index=False), file_name="bulk_results.csv")

elif page == "Feedback":
    st.title("Feedback")
    st.caption("Koi result galat laga? Batao, hum improve karenge. Rules auto-change nahi honge.")
    c1, c2 = st.columns([1, 1])
    with c1:
        comp2 = st.text_input("Company Name", key="fb_comp")
        typ = st.selectbox("Type", ["Incorrect Safe Result", "Incorrect High Risk Result", "Incorrect Company Information", "Other"])
        msg = st.text_area("Detail")
        if st.button("Submit Feedback"):
            c = db()
            c.execute("INSERT INTO feedback (user_email,company,type,message,created_at) VALUES (?,?,?,?,?)", (user_email, comp2, typ, msg, datetime.now().strftime("%Y-%m-%d %H:%M")))
            c.commit()
            c.close()
            st.success("Feedback save ho gaya. Thank you!")
    with c2:
        st.markdown("""<div class="card"><h3>Why Feedback Matters?</h3><p>Tumhare feedback se humara system aur accurate banta hai. Har feedback ko admin manually review karta hai.</p><p style="color:#9ca3af; font-size:12px;">Please fake feedback mat bhejo.</p></div>""", unsafe_allow_html=True)

elif page == "My Profile":
    hist = get_history()
    st.title("My Profile")
    initial = user.get('name','U')[0].upper() if user.get('name') else "U"
    st.markdown(f"""<div class="card"><div style="display:flex; gap:18px; align-items:center;"><div class="profile-avatar">{initial}</div><div><h2 style="margin:0;">{user.get('name','')}</h2><p style="color:#9ca3af; margin:4px 0;">{user.get('email','')}</p><span class="badge badge-green">Verified Student</span> &nbsp; <span class="badge badge-blue">Member since {user.get('created_at','')}</span></div></div></div>""", unsafe_allow_html=True)
    st.divider()
    p1, p2, p3, p4 = st.columns(4)
    with p1:
        st.markdown(f"""<div class="kpi"><p>VERIFICATIONS</p><h2>{len(hist)}</h2></div>""", unsafe_allow_html=True)
    with p2:
        st.markdown(f"""<div class="kpi"><p>SAFE COMPANIES</p><h2>{len([h for h in hist if 'Safe' in h['verdict']])}</h2></div>""", unsafe_allow_html=True)
    with p3:
        st.markdown(f"""<div class="kpi"><p>SAVED JOBS</p><h2>0</h2></div>""", unsafe_allow_html=True)
    with p4:
        st.markdown(f"""<div class="kpi"><p>SKILLS</p><h2>{len([s for s in st.session_state.profile_skills.split(',') if s.strip()])}</h2></div>""", unsafe_allow_html=True)
    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Edit Profile")
        new_name = st.text_input("Full Name", value=user.get('name',''))
        new_skills = st.text_input("My Skills (comma se)", value=st.session_state.profile_skills)
        new_bio = st.text_area("Bio", value="Student | Aspiring Developer | Learning new skills", height=80)
        if st.button("Save Profile"):
            c = db()
            c.execute("UPDATE users SET name=? WHERE email=?", (new_name, user_email))
            c.commit()
            c.close()
            st.session_state.user["name"] = new_name
            st.session_state.profile_skills = new_skills
            st.success("Profile update ho gaya!")
            st.rerun()
        st.caption(f"Bio: {new_bio}")
    with c2:
        st.subheader("My Skills")
        for s in [x.strip() for x in st.session_state.profile_skills.split(",") if x.strip()]:
            st.markdown(f"""<span class="badge badge-blue" style="margin:2px;">{s}</span>""", unsafe_allow_html=True)
        st.divider()
        st.subheader("Recent Verifications")
        if hist:
            for h in hist[:4]:
                st.write(f"• {h['company']} — {h['verdict']} ({h['created_at']})")
        else:
            st.write("Abhi koi verification nahi hui.")

elif page == "Settings":
    st.title("Settings")
    st.caption("Jaise local apps me hota hai — Account, Privacy, Notifications sab yahi se control karo.")
    st.subheader("Account")
    st.markdown("""<div class="card"><p><b>👤 Account Info</b> &nbsp;•&nbsp; Name aur Email dekho / badlo</p></div>""", unsafe_allow_html=True)
    st.divider()
    npw = st.text_input("New Password", type="password", placeholder="Naya password likho")
    cpw = st.text_input("Confirm New Password", type="password", placeholder="Dobara likho")
    if st.button("Change Password"):
        if not npw or npw != cpw:
            st.error("Password match nahi ho raha.")
        else:
            c = db()
            c.execute("UPDATE users SET password_hash=? WHERE email=?", (hash_pw(npw), user_email))
            c.commit()
            c.close()
            st.success("Password change ho gaya.")
    st.divider()
    st.subheader("Notifications")
    n1 = st.toggle("Verification alerts", value=st.session_state.notif)
    n2 = st.toggle("New job / internship alerts", value=True)
    n3 = st.toggle("Weekly safety tips", value=False)
    if st.button("Save Notification Settings"):
        st.session_state.notif = n1
        st.success("Notification settings save ho gayi.")
    st.divider()
    st.subheader("Privacy & Security")
    st.toggle("Show my profile to recruiters", value=False)
    st.toggle("Two-factor authentication (coming soon)", value=False, disabled=True)
    st.caption("Tumhara data sirf tumhe dikhta hai. Dusre user ko tumhari history nahi dikhegi.")
    st.divider()
    st.subheader("Appearance & Language")
    st.selectbox("Language", ["English", "Hindi", "Hinglish"], index=2)
    st.selectbox("Theme", ["Dark", "Light"], index=0)
    st.divider()
    st.subheader("About & Help")
    st.write("Version: 2.4.1 • Help Center • Privacy Policy • Terms • Contact Support")
    st.info("Google login ko properly configure karne ke liye Google Cloud Console me Client ID banana hoga. Abhi button demo mode me hai.")
    st.divider()
    if st.button("Logout", key="settings_logout"):
        st.session_state.user = None
        st.rerun()