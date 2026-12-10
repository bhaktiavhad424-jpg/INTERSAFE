import streamlit as st
import sys
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

try:
    from detector import check_company
except Exception as e:
    st.error(f"Backend Error: Detector load nahi hua - {e}")
    st.stop()

st.set_page_config(page_title="INTERSAFE", page_icon="🛡", layout="wide", initial_sidebar_state="expanded")

if "page" not in st.session_state:
    st.session_state.page = "welcome"
if "result" not in st.session_state:
    st.session_state.result = None
if "last_company" not in st.session_state:
    st.session_state.last_company = ""
if "history" not in st.session_state:
    st.session_state.history = []

auth = st.query_params.get("auth", "")
if auth in ["google", "apple"]:
    st.query_params.clear()
    st.session_state.page = "dashboard"
    st.rerun()

st.markdown("""
<style>
.stApp { background: #0a0a14; color: white; }
header { visibility: hidden; }
.block-container { padding-top: 0.5rem; max-width: 1400px; }
h1, h2, h3, p, label { color: white !important; }
h1 a, h2 a, h3 a { display: none !important; }
.kpi { background: #151522; border: 1px solid #2a2a3d; border-radius: 14px; padding: 16px; }
.kpi p { color: #9ca3af !important; font-size: 12px; margin: 0 !important; }
.kpi h2 { margin: 6px 0 !important; font-size: 32px !important; }
.chart-box { background: #151522; border: 1px solid #2a2a3d; border-radius: 14px; padding: 18px; }
.chart-box h3 { margin: 0 !important; font-size: 17px !important; }
.chart-box p { color: #9ca3af !important; font-size: 12px !important; margin: 2px 0 10px 0 !important; }
.main-box { background: linear-gradient(135deg, #0a0f4a, #04082e, #1a0b4a); border: 2px solid #2e2a8a; border-radius: 24px; padding: 18px 26px 10px 26px; }
.nav-logo { font-size: 24px; font-weight: 800; }
.nav-logo span { color: #38bdf8; }
.hero-gradient { background: linear-gradient(90deg, #e879f9, #818cf8, #38bdf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-size: 58px; line-height: 1.05; font-weight: 800; margin: 0; }
div[data-testid="stButton"] { width: 100% !important; }
div[data-testid="stButton"] > button { border-radius: 10px !important; padding: 10px 16px !important; width: 100% !important; font-weight: 700 !important; color: white !important; border: 1px solid #4f46e5 !important; background: linear-gradient(90deg, #7c3aed, #6366f1) !important; }
div[data-testid="stButton"] > button p { color: white !important; }
div[data-testid="stSidebar"] { background: #0d0d1a !important; border-right: 1px solid #23233a; }
.google-btn { display:flex; align-items:center; justify-content:center; gap:10px; background:#fff; color:#3c4043 !important; border:1px solid #dadce0; border-radius:10px; padding:12px 20px; width:100%; text-decoration:none !important; font-size:15px; font-weight:500; margin-bottom:12px; box-sizing:border-box; }
.ios-btn { display:flex; align-items:center; justify-content:center; gap:10px; background:#000; color:#fff !important; border:1px solid #333; border-radius:10px; padding:12px 20px; width:100%; text-decoration:none !important; font-size:15px; font-weight:500; margin-bottom:6px; box-sizing:border-box; }
.or-divider { display:flex; align-items:center; text-align:center; color:#94a3b8; margin:18px 0; font-size:12px; }
.or-divider::before, .or-divider::after { content:''; flex:1; border-bottom:1px solid #334155; }
.or-divider::before { margin-right:10px; } .or-divider::after { margin-left:10px; }
.forgot { text-align:right; margin-top:-8px; margin-bottom:12px; } .forgot a { color:#38bdf8; text-decoration:none; font-size:13px; font-weight:600; }
.signup-text { text-align:center; color:#94a3b8; font-size:14px; margin-top:14px; } .signup-text a { color:#38bdf8; text-decoration:none; font-weight:700; }
@media (max-width: 768px) {
  .hero-gradient { font-size: 38px !important; }
  .block-container { padding-left: 12px; padding-right: 12px; }
}
</style>
""", unsafe_allow_html=True)

if st.session_state.page == "welcome":
    st.markdown('<div class="main-box">', unsafe_allow_html=True)
    n1, n2, n3, n4 = st.columns([1.6, 2.2, 0.7, 0.7])
    with n1:
        st.markdown("""<div class="nav-logo">🛡 INTER<span>SAFE</span></div>""", unsafe_allow_html=True)
    with n2:
        st.markdown("""<div style="color:#e0e7ff; font-size:14px; text-align:center; padding-top:10px;"><b>Home</b> &nbsp;&nbsp; About &nbsp;&nbsp; Features &nbsp;&nbsp; Contact</div>""", unsafe_allow_html=True)
    with n3:
        if st.button("Login", key="nav_login", use_container_width=True):
            st.session_state.page = "login"; st.rerun()
    with n4:
        if st.button("Sign Up", key="nav_signup", use_container_width=True):
            st.session_state.page = "login"; st.rerun()
    h1, h2 = st.columns([1.15, 1])
    with h1:
        st.markdown("""
        <div style="padding:28px 8px 8px 8px;">
            <p style="font-size:28px; font-weight:700; margin:0;">Welcome to</p>
            <p class="hero-gradient">INTERSAFE</p>
            <p style="font-size:26px; font-weight:700; margin:8px 0 0 0;">Check. Verify. Stay Safe.</p>
            <p style="font-size:14px; color:#cbd5e1; line-height:1.6; margin-top:18px;">Your trusted platform to verify jobs,<br>check companies and browse the web<br>safely in the digital world.</p>
        </div>
        """, unsafe_allow_html=True)
        b1, b2, b3 = st.columns(3)
        with b1:
            if st.button("Get Started  →", key="get_started", use_container_width=True):
                st.session_state.page = "login"; st.rerun()
        with b2:
            if st.button("Login", key="hero_login", use_container_width=True):
                st.session_state.page = "login"; st.rerun()
        with b3:
            if st.button("Sign Up", key="hero_signup", use_container_width=True):
                st.session_state.page = "login"; st.rerun()
    with h2:
        st.markdown("""<div style="text-align:center;"><div style="font-size:170px; line-height:1; filter: drop-shadow(0 0 30px #38bdf8);">🛡</div><div style="font-size:36px;">🔐</div></div>""", unsafe_allow_html=True)
    st.markdown("""<p style="text-align:center; color:#cbd5e1; margin:18px 0 12px 0;">— &nbsp; Our Key Features &nbsp; —</p>""", unsafe_allow_html=True)
    f1, f2, f3 = st.columns(3)
    with f1:
        st.markdown("""<div class="chart-box" style="text-align:center;"><div style="font-size:34px;">💼</div><h3>Job Safety Checker</h3><p>Detect fake job offers and avoid scams.</p></div>""", unsafe_allow_html=True)
    with f2:
        st.markdown("""<div class="chart-box" style="text-align:center;"><div style="font-size:34px;">🏢</div><h3>Company Verification</h3><p>Know if a company is trustworthy.</p></div>""", unsafe_allow_html=True)
    with f3:
        st.markdown("""<div class="chart-box" style="text-align:center;"><div style="font-size:34px;">🌐</div><h3>Website Safety Checker</h3><p>Check website risk & stay protected.</p></div>""", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""<p style="text-align:center; color:#64748b; font-size:12px;">© 2026 INTERSAFE &nbsp; • &nbsp; About Us &nbsp; • &nbsp; Contact Us &nbsp; • &nbsp; Privacy Policy</p>""", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

elif st.session_state.page == "login":
    st.markdown("""<div style="text-align:center; padding:30px 20px 5px 20px;"><h1 style="font-size:36px; margin:0;">Welcome back</h1><p style="color:#94a3b8;">Sign in to continue to INTERSAFE</p></div>""", unsafe_allow_html=True)
    left, center, right = st.columns([1, 1.4, 1])
    with center:
        with st.container(border=True):
            st.markdown("""
            <a href="?auth=google" target="_self" class="google-btn">
                <span style="font-size:19px; font-weight:800;"><span style="color:#4285F4;">G</span><span style="color:#EA4335;">o</span><span style="color:#FBBC05;">o</span><span style="color:#4285F4;">g</span><span style="color:#34A853;">l</span><span style="color:#EA4335;">e</span></span>
                <span>Continue with Google</span>
            </a>
            """, unsafe_allow_html=True)
            st.markdown("""<a href="?auth=apple" target="_self" class="ios-btn"><span style="font-size:19px;">&#63743;</span><span>Continue with Apple</span></a>""", unsafe_allow_html=True)
            st.markdown('<div class="or-divider">OR CONTINUE WITH EMAIL</div>', unsafe_allow_html=True)
            email = st.text_input("Email", placeholder="Enter your email", key="login_email")
            password = st.text_input("Password", type="password", placeholder="Enter your password", key="login_pass")
            rc1, rc2 = st.columns([1, 1])
            with rc1:
                remember = st.checkbox("Remember me", key="remember_me")
            with rc2:
                st.markdown('<div class="forgot"><a href="#">Forgot password?</a></div>', unsafe_allow_html=True)
            if st.button("Sign In", key="login_btn", use_container_width=True):
                if not email.strip() or not password.strip():
                    st.warning("Please enter email and password.")
                else:
                    st.session_state.page = "dashboard"; st.rerun()
            st.markdown('<div class="signup-text">Don\'t have an account? <a href="#">Sign up</a></div>', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("← Back", key="back_btn", use_container_width=True):
            st.session_state.page = "welcome"; st.rerun()

elif st.session_state.page == "dashboard":
    with st.sidebar:
        st.markdown("""<h2>🛡 INTERSAFE</h2><p style="color:#64748b; font-size:12px;">v2.4.1</p>""", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Dashboard", key="side_dash"): st.rerun()
        if st.button("Discovery", key="side_disc"): st.rerun()
        if st.button("Company Verification", key="side_comp"): st.rerun()
        if st.button("Assessments", key="side_assess"): st.rerun()
        if st.button("Reports", key="side_rep"): st.rerun()
        if st.button("Settings", key="side_set"): st.rerun()
        st.markdown("<br><br>", unsafe_allow_html=True)
        if st.button("Logout", key="side_logout"):
            st.session_state.page = "welcome"; st.session_state.result = None; st.rerun()
    top1, top2 = st.columns([3, 1])
    with top1:
        st.markdown("""<h1 style="margin:0; font-size:36px;">Dashboard</h1><p style="color:#94a3b8; font-size:13px; margin:0;">Overview &nbsp; • &nbsp; Security &nbsp; • &nbsp; All Environments</p>""", unsafe_allow_html=True)
    with top2:
        if st.button("+ New Assessment", key="new_assess"):
            st.rerun()
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""<div class="chart-box"><h3>Company Verification</h3><p>Enter a company name to verify its authenticity.</p></div>""", unsafe_allow_html=True)
    company = st.text_input("Company Name", placeholder="Enter company name", key="company_input", label_visibility="collapsed")
    if st.button("Verify Company", key="verify_btn", use_container_width=True):
        if not company.strip():
            st.warning("Please enter a company name.")
        else:
            with st.spinner("Analyzing company information..."):
                try:
                    result = check_company(company.strip())
                    st.session_state.result = result
                    st.session_state.last_company = company.strip()
                    st.session_state.history.insert(0, {"company": company.strip(), "safety": result.get("safety_score", 0), "ghost": result.get("ghost_score", 0), "status": result.get("status", "Not Available")})
                    st.session_state.history = st.session_state.history[:10]
                    st.rerun()
                except Exception as e:
                    st.error("Verification could not be completed."); st.error(str(e))
    hist = st.session_state.history
    total_checked = len(hist)
    avg_safety = int(sum([h["safety"] for h in hist]) / total_checked) if total_checked else 0
    avg_ghost = int(sum([h["ghost"] for h in hist]) / total_checked) if total_checked else 0
    high_risk = len([h for h in hist if h["ghost"] >= 50])
    st.markdown("<br>", unsafe_allow_html=True)
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f"""<div class="kpi"><p>⚠️ &nbsp; HIGH RISK COMPANIES</p><h2>{high_risk}</h2><p style="color:#f87171 !important;">Ghost Risk 50 percent or more</p></div>""", unsafe_allow_html=True)
    with k2:
        st.markdown(f"""<div class="kpi"><p>🏢 &nbsp; COMPANIES CHECKED</p><h2>{total_checked}</h2><p>Verified in this session</p></div>""", unsafe_allow_html=True)
    with k3:
        st.markdown(f"""<div class="kpi"><p>🛡 &nbsp; AVG SAFETY SCORE</p><h2>{avg_safety}/100</h2><p>Average of checked</p></div>""", unsafe_allow_html=True)
    with k4:
        st.markdown(f"""<div class="kpi"><p>👻 &nbsp; AVG GHOST RISK</p><h2>{avg_ghost}%</h2><p>Average risk</p></div>""", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    m1, m2 = st.columns(2)
    with m1:
        st.markdown("""<div class="chart-box"><h3>Findings Status</h3><p>Safety vs Risk breakdown</p></div>""", unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(4, 2.8))
        fig.patch.set_facecolor("#151522"); ax.set_facecolor("#151522")
        if total_checked:
            vals = [avg_safety, 100 - avg_safety]
        else:
            vals = [1, 1]
        ax.pie(vals, colors=["#22c55e", "#a855f7"], startangle=90, wedgeprops=dict(width=0.45, edgecolor="#151522"))
        ax.text(0, 0, f"{avg_safety}%\nSafe", ha="center", va="center", color="white", fontsize=12, weight="bold")
        ax.axis("equal")
        st.pyplot(fig)
        st.markdown(f"""<p style="text-align:center; color:#9ca3b8; font-size:12px;">Safe {avg_safety}% &nbsp;&nbsp; Risk {100-avg_safety}%</p>""", unsafe_allow_html=True)
    with m2:
        st.markdown("""<div class="chart-box"><h3>Safety Trend</h3><p>Safety score of checked companies</p></div>""", unsafe_allow_html=True)
        if hist:
            df = pd.DataFrame({"Company": [h["company"] for h in reversed(hist)], "Safety Score": [h["safety"] for h in reversed(hist)], "Ghost Risk": [h["ghost"] for h in reversed(hist)]})
            st.line_chart(df.set_index("Company"))
        else:
            st.info("Koi company abhi check nahi hui. Upar se ek company verify karo, yaha uska graph ban jayega.")
    st.markdown("<br>", unsafe_allow_html=True)
    b1, b2 = st.columns([1.5, 1])
    with b1:
        st.markdown("""<div class="chart-box"><h3>Riskiest Companies</h3><p>Top by ghost risk score - only checked companies</p></div>""", unsafe_allow_html=True)
        if hist:
            sorted_hist = sorted(hist, key=lambda x: x["ghost"], reverse=True)
            df2 = pd.DataFrame([{"Company": h["company"], "Safety": h["safety"], "Ghost Risk": h["ghost"], "Status": h["status"]} for h in sorted_hist])
            st.dataframe(df2, use_container_width=True, hide_index=True)
        else:
            st.info("Abhi koi history nahi hai. Pehle ek company verify karo.")
    with b2:
        st.markdown("""<div class="chart-box"><h3>Alerts by Severity</h3><p>Based on ghost risk</p></div>""", unsafe_allow_html=True)
        high = len([h for h in hist if h["ghost"] >= 70])
        med = len([h for h in hist if 30 <= h["ghost"] < 70])
        low = len([h for h in hist if h["ghost"] < 30])
        fig2, ax2 = plt.subplots(figsize=(3.5, 2.8))
        fig2.patch.set_facecolor("#151522"); ax2.set_facecolor("#151522")
        if total_checked:
            vals2 = [high, med, low]
            if sum(vals2) == 0:
                vals2 = [1, 1, 1]
        else:
            vals2 = [1, 1, 1]
        ax2.pie(vals2, colors=["#ef4444", "#f59e0b", "#22c55e"], startangle=90, wedgeprops=dict(width=0.45, edgecolor="#151522"))
        ax2.text(0, 0, f"{total_checked}\nTotal", ha="center", va="center", color="white", fontsize=12, weight="bold")
        ax2.axis("equal")
        st.pyplot(fig2)
        st.markdown(f"""<p style="text-align:center; font-size:12px;">High {high} &nbsp; Medium {med} &nbsp; Low {low}</p>""", unsafe_allow_html=True)
    result = st.session_state.result
    if result:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(f"""<div class="chart-box"><h3>Latest Report - {result.get("company", st.session_state.last_company)}</h3><p>Assessment: {result.get("assessment_type", "Not Available")} &nbsp; • &nbsp; Status: {result.get("status", "Not Available")}</p></div>""", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        st.subheader("Verification Reasons")
        reasons = result.get("reasons", [])
        if reasons:
            for reason in reasons:
                st.write("•", reason)
        else:
            st.info("No additional reasons available.")
        st.info(result.get("disclaimer", "This result is an indicative screening assessment."))
