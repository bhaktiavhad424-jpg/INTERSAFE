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
div[data-testid="stButton"] > button { border-radius: 10px !important; background: linear-gradient(90deg, #7c3aed, #6366f1) !important; color: white !important; border: 1px solid #4f46e5 !important; font-weight: 700 !important; }
div[data-testid="stSidebar"] { background: #0d0d1a !important; border-right: 1px solid #23233a; }
.login-wrap { max-width: 440px; margin: 0 auto; padding: 10px 10px 20px 10px; }
.login-card { background: #151522; border: 1px solid #2a2a3d; border-radius: 16px; padding: 28px 28px 22px 28px; box-shadow: 0 20px 50px rgba(0,0,0,0.5); }
.login-title { font-size: 32px; font-weight: 800; text-align: center; margin: 0; }
.login-sub { color: #9ca3af; font-size: 14px; text-align: center; margin: 8px 0 22px 0; }
.google-btn2 { display: flex; align-items: center; justify-content: center; gap: 10px; background: #ffffff; color: #3c4043 !important; border: 1px solid #dadce0; border-radius: 10px; padding: 12px; width: 100%; text-decoration: none !important; font-size: 14px; font-weight: 500; margin-bottom: 10px; box-sizing: border-box; }
.apple-btn2 { display: flex; align-items: center; justify-content: center; gap: 10px; background: #000000; color: #ffffff !important; border: 1px solid #333333; border-radius: 10px; padding: 12px; width: 100%; text-decoration: none !important; font-size: 14px; font-weight: 500; margin-bottom: 6px; box-sizing: border-box; }
.or-line { display: flex; align-items: center; text-align: center; color: #6b7280; margin: 18px 0; font-size: 11px; letter-spacing: 1px; }
.or-line::before, .or-line::after { content: ''; flex: 1; border-bottom: 1px solid #2a2a3d; }
.or-line::before { margin-right: 10px; }
.or-line::after { margin-left: 10px; }
.forgot-link { text-align: right; margin-top: -6px; margin-bottom: 14px; }
.forgot-link a { color: #a78bfa; text-decoration: none; font-size: 13px; font-weight: 600; }
.signup-line { text-align: center; color: #9ca3af; font-size: 13px; margin-top: 16px; }
.signup-line a { color: #a78bfa; text-decoration: none; font-weight: 700; }
</style>
""", unsafe_allow_html=True)

if not st.session_state.user:
    st.markdown("""<div class="login-wrap"><div style="text-align:center; margin-bottom: 18px;"><div style="font-size:44px;">🛡</div><div class="login-title">INTERSAFE</div><div class="login-sub">Verify Before You Trust</div></div>""", unsafe_allow_html=True)
    l1, l2, l3 = st.columns([1, 1.6, 1])
    with l2:
        st.markdown('<div class="login-card">', unsafe_allow_html=True)
        st.markdown("<h3 style='text-align:center; margin:0; font-size:20px;'>Welcome back</h3>", unsafe_allow_html=True)
        st.markdown("<p style='text-align:center; color:#9ca3af; font-size:13px; margin:6px 0 18px 0;'>Sign in to continue to INTERSAFE</p>", unsafe_allow_html=True)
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
            st.markdown('<div class="signup-line">Don\'t have an account? <a href="#">Sign up</a></div>', unsafe_allow_html=True)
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
    st.markdown(f"### INTERSAFE\n**{user.get('name','User')}**\n{user.get('email','')}")
    st.markdown("---")
    menu = st.radio("Menu", ["Dashboard", "Company Verification", "Verification History", "Job Opportunities", "Internship Opportunities", "CV Upload", "Bulk Verification", "Feedback", "My Profile", "Settings"], key="menu_radio")
    st.session_state.page = menu
    st.markdown("---")
    if st.button("Logout", use_container_width=True):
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

def show_result(res):
    st.markdown(f"""<div class="card"><h3>{res['verdict']} - {res['company']}</h3><p>Website: {res['website'] or 'Not provided'} | Safety: {res['score']}% | Ghost: {res['ghost']}%</p></div>""", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""<div class="kpi"><p>SAFETY SCORE</p><h2>{res['score']}%</h2></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="kpi"><p>GHOST RISK</p><h2>{res['ghost']}%</h2></div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="kpi"><p>VERDICT</p><h2 style="font-size:20px">{res['verdict']}</h2></div>""", unsafe_allow_html=True)
    st.markdown("<br><b>Red Flags:</b>")
    if res["flags"]:
        for f in res["flags"]:
            st.write("Red Flag:", f)
    else:
        st.write("No major red flags detected")
    st.markdown("<br><b>Verification Reasons:</b>")
    for r in res["reasons"]:
        st.write("-", r)
    if res["intern_link"]:
        st.success(f"Internship Opportunity Available - {res['intern_link']}")
    st.info("This is an indicative screening assessment.")
    st.markdown("---")
    st.markdown("**Was this result wrong?**")
    fb_type = st.selectbox("Feedback type", ["Incorrect Safe Result", "Incorrect High Risk Result", "Incorrect Company Information", "Other"], key=f"fb_{res['company']}")
    fb_msg = st.text_input("Detail (optional)", key=f"fbmsg_{res['company']}")
    if st.button("Submit Feedback", key=f"fb_btn_{res['company']}"):
        c = db()
        c.execute("INSERT INTO feedback (user_email,company,type,message,created_at) VALUES (?,?,?,?,?)", (user_email, res["company"], fb_type, fb_msg, datetime.now().strftime("%Y-%m-%d %H:%M")))
        c.commit()
        c.close()
        st.success("Feedback save ho gaya. Admin review karega.")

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
    st.title("Dashboard")
    st.write(f"Welcome back, {user.get('name','')}!")
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f"""<div class="kpi"><p>COMPANIES CHECKED</p><h2>{len(hist)}</h2></div>""", unsafe_allow_html=True)
    with k2:
        st.markdown(f"""<div class="kpi"><p>SAFE</p><h2>{len([h for h in hist if 'Safe' in h['verdict']])}</h2></div>""", unsafe_allow_html=True)
    with k3:
        st.markdown(f"""<div class="kpi"><p>NEEDS CHECKING</p><h2>{len([h for h in hist if 'Needs' in h['verdict']])}</h2></div>""", unsafe_allow_html=True)
    with k4:
        st.markdown(f"""<div class="kpi"><p>HIGH RISK</p><h2>{len([h for h in hist if 'High' in h['verdict']])}</h2></div>""", unsafe_allow_html=True)
    st.markdown("<br><h3>Recent Activity</h3>")
    if hist:
        st.dataframe(pd.DataFrame([{"Company": h["company"], "Score": h["score"], "Verdict": h["verdict"], "Date": h["created_at"]} for h in hist[:10]]), use_container_width=True, hide_index=True)
    else:
        st.info("Abhi koi verification nahi hui.")
    if st.button("Go to Company Verification"):
        st.session_state.page = "Company Verification"
        st.rerun()

elif page == "Company Verification":
    st.title("Company Verification")
    comp = st.text_input("Company Name", placeholder="Enter company name", value=st.session_state.pending_company)
    web = st.text_input("Company Website (optional)", placeholder="Enter website link")
    mail = st.text_input("Company Email (optional)", placeholder="Enter official email")
    if st.button("Verify Company", use_container_width=True):
        if not comp.strip():
            st.warning("Company name likho.")
        else:
            if mail and "@" not in mail:
                st.warning("Email sahi nahi lag raha.")
            else:
                verify_flow(comp.strip(), web.strip())
    if st.session_state.result:
        show_result(st.session_state.result)

elif page == "Verification History":
    st.title("Verification History")
    hist = get_history()
    if hist:
        st.dataframe(pd.DataFrame(hist)[["company", "website", "score", "ghost", "verdict", "created_at"]], use_container_width=True, hide_index=True)
    else:
        st.info("No history yet.")
    if st.button("Clear My History"):
        c = db()
        c.execute("DELETE FROM history WHERE user_email=?", (user_email,))
        c.commit()
        c.close()
        st.session_state.result = None
        st.rerun()

if page in ["Job Opportunities", "Internship Opportunities"]:
    is_job = "Job" in page
    st.title(page)
    jobs = [
        {"Company": "Sample Tech Pvt Ltd", "Role": "Python Developer Intern" if not is_job else "Python Developer", "Skills": "Python, SQL, HTML", "Mode": "Remote", "Duration": "3 Months" if not is_job else "Full Time", "Location": "Remote", "Apply": "https://example.com/apply"},
        {"Company": "Sample Design Studio", "Role": "UI Design Intern" if not is_job else "UI Designer", "Skills": "Figma, HTML, CSS", "Mode": "Hybrid", "Duration": "2 Months" if not is_job else "Full Time", "Location": "Mumbai", "Apply": "https://example.com/apply"},
        {"Company": "Sample Data Labs", "Role": "Data Analyst Intern" if not is_job else "Data Analyst", "Skills": "Python, SQL, Excel", "Mode": "On-site", "Duration": "6 Months" if not is_job else "Full Time", "Location": "Pune", "Apply": "https://example.com/apply"},
    ]
    st.caption("Sample listings - real listings ko baad me Supabase se replace karenge.")
    for j in jobs:
        st.markdown(f"""<div class="card"><h3>{j['Role']} - {j['Company']}</h3><p>Skills: {j['Skills']} | Mode: {j['Mode']} | Duration: {j['Duration']} | Location: {j['Location']}</p></div>""", unsafe_allow_html=True)
        cc1, cc2 = st.columns(2)
        with cc1:
            if st.button(f"Verify {j['Company']}", key=f"vj_{j['Company']}_{j['Role']}"):
                st.session_state.pending_company = j['Company']
                st.session_state.page = "Company Verification"
                st.rerun()
        with cc2:
            st.markdown(f"[Apply Link]({j['Apply']})")
        st.markdown("<br>")

elif page == "CV Upload":
    st.title("CV Upload & Skill Matching")
    up = st.file_uploader("Upload CV (PDF / DOCX / TXT)", type=["pdf", "docx", "txt"])
    job_skills = st.text_input("Job Required Skills (comma se)", value="Python, SQL, HTML")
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
        all_skills = ["Python", "Java", "SQL", "React", "HTML", "CSS", "Figma", "Excel", "JavaScript", "C++"]
        found = [s for s in all_skills if s.lower() in txt.lower()]
        st.success(f"Detected Skills: {', '.join(found) if found else 'Koi skill detect nahi hui'}")
        req = [s.strip() for s in job_skills.split(",") if s.strip()]
        rows = []
        for r in req:
            ok = r.lower() in [f.lower() for f in found]
            rows.append({"Required Skill": r, "Status": "Yes" if ok else "Missing"})
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        match = int(len([r for r in rows if r["Status"] == "Yes"]) / len(rows) * 100) if rows else 0
        st.metric("Skill Match", f"{match}%")
        missing = [r["Required Skill"] for r in rows if r["Status"] == "Missing"]
        if missing:
            st.warning(f"Missing Skills: {', '.join(missing)}")

elif page == "Bulk Verification":
    st.title("Bulk Verification")
    st.write("CSV upload karo - columns: Company Name, Website")
    st.download_button("Download Sample CSV", "Company Name,Website\nSample Tech,https://example.com\nSample Labs,https://example.com\n", file_name="sample.csv")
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
    comp2 = st.text_input("Company Name", key="fb_comp")
    typ = st.selectbox("Type", ["Incorrect Safe Result", "Incorrect High Risk Result", "Incorrect Company Information", "Other"])
    msg = st.text_area("Detail")
    if st.button("Submit Feedback"):
        c = db()
        c.execute("INSERT INTO feedback (user_email,company,type,message,created_at) VALUES (?,?,?,?,?)", (user_email, comp2, typ, msg, datetime.now().strftime("%Y-%m-%d %H:%M")))
        c.commit()
        c.close()
        st.success("Feedback save ho gaya.")

elif page == "My Profile":
    st.title("My Profile")
    st.write(f"Name: {user.get('name','')}")
    st.write(f"Email: {user.get('email','')}")
    st.write(f"Member Since: {user.get('created_at','')}")
    hist = get_history()
    st.metric("Total Verifications", len(hist))

elif page == "Settings":
    st.title("Settings")
    npw = st.text_input("New Password", type="password")
    if st.button("Change Password"):
        c = db()
        c.execute("UPDATE users SET password_hash=? WHERE email=?", (hash_pw(npw), user_email))
        c.commit()
        c.close()
        st.success("Password change ho gaya.")
    st.info("Google OAuth ko properly configure karne ke liye Google Cloud Console me Client ID banana hoga. Uske baad Supabase Auth se connect karenge. Abhi button demo mode me hai.")