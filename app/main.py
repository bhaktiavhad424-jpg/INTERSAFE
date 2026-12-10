import streamlit as st
import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

try:
    from detector import check_company
except Exception as e:
    st.error(f"Backend Error: Detector load nahi hua - {e}")
    st.stop()

st.set_page_config(
    page_title="INTERSAFE",
    page_icon="🛡",
    layout="wide",
    initial_sidebar_state="expanded"
)

if "page" not in st.session_state:
    st.session_state.page = "welcome"
if "result" not in st.session_state:
    st.session_state.result = None
if "last_company" not in st.session_state:
    st.session_state.last_company = ""
if "history" not in st.session_state:
    st.session_state.history = []

auth = st.query_params.get("auth", "")
if auth in ["google", " 【entity-apple¦canonical_name=Apple】"]:
    st.query_params.clear()
    st.session_state.page = "dashboard"
    st.rerun()

# ---------------- CSS ----------------
st.markdown("""
<style>
.stApp { background: #04082e; color: white; }
header { visibility: hidden; }
.block-container { padding-top: 0.8rem; padding-bottom: 1rem; max-width: 1250px; }
h1, h2, h3, p, label { color: white !important; }
h1 a, h2 a, h3 a { display: none !important; }
.main-box {
    background: linear-gradient(135deg, #0a0f4a, #04082e, #1a0b4a);
    border: 2px solid #2e2a8a; border-radius: 24px;
    padding: 18px 26px 10px 26px;
    box-shadow: 0 0 40px rgba(80, 70, 255, 0.35);
}
.nav-logo { font-size: 24px; font-weight: 800; }
.nav-logo span { color: #38bdf8; }
.nav-links { color: #e0e7ff; font-size: 14px; text-align: center; padding-top: 10px; }
.nav-links b { color: white; border-bottom: 2px solid #a855f7; padding-bottom: 3px; }
.hero-gradient {
    background: linear-gradient(90deg, #e879f9, #818cf8, #38bdf8);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    font-size: 58px; line-height: 1.05; font-weight: 800; margin: 0;
}
div[data-testid="stButton"] { width: 100% !important; }
div[data-testid="stButton"] > button {
    border-radius: 999px !important; padding: 10px 18px !important;
    width: 100% !important; font-weight: 700 !important; font-size: 14px !important;
    color: white !important; border: 1px solid #4f46e5 !important;
    background: linear-gradient(90deg, #a855f7, #6366f1) !important;
}
div[data-testid="stButton"] > button:hover { box-shadow: 0 0 18px rgba(168,85,247,0.7) !important; color: white !important; }
div[data-testid="stButton"] > button p { color: white !important; }

/* Dashboard cards */
.dash-card {
    background: linear-gradient(180deg, #0f1a5e, #0a0f3d);
    border: 1px solid #2e4bd7; border-radius: 16px; padding: 18px;
}
.dash-card h3 { margin: 0 0 8px 0 !important; font-size: 16px !important; }
.dash-card p { color: #cbd5e1 !important; font-size: 13px !important; margin: 0 !important; }
.stat-blue { background: linear-gradient(135deg, #2563eb, #06b6d4); border-radius: 14px; padding: 16px; text-align: center; }
.stat-green { background: linear-gradient(135deg, #059669, #10b981); border-radius: 14px; padding: 16px; text-align: center; }
.stat-purple { background: linear-gradient(135deg, #7c3aed, #a855f7); border-radius: 14px; padding: 16px; text-align: center; }
.stat-orange { background: linear-gradient(135deg, #ea580c, #f59e0b); border-radius: 14px; padding: 16px; text-align: center; }
div[data-testid="stSidebar"] { background: #070b1f !important; border-right: 1px solid rgba(255,255,255,0.1); }
.google-btn {
    display: flex; align-items: center; justify-content: center; gap: 10px;
    background: #ffffff; color: #3c4043 !important; border: 1px solid #dadce0; border-radius: 10px;
    padding: 12px 20px; width: 100%; text-decoration: none !important; font-size: 15px; font-weight: 500; margin-bottom: 12px; box-sizing: border-box;
}
. 【entity-apple¦canonical_name=Apple】-btn {
    display: flex; align-items: center; justify-content: center; gap: 10px;
    background: #000000; color: #ffffff !important; border: 1px solid #333333; border-radius: 10px;
    padding: 12px 20px; width: 100%; text-decoration: none !important; font-size: 15px; font-weight: 500; margin-bottom: 6px; box-sizing: border-box;
}
.or-divider { display: flex; align-items: center; text-align: center; color: #94a3b8; margin: 18px 0; font-size: 12px; letter-spacing: 1px; }
.or-divider::before, .or-divider::after { content: ''; flex: 1; border-bottom: 1px solid #334155; }
.or-divider::before { margin-right: 10px; }
.or-divider::after { margin-left: 10px; }
.forgot { text-align: right; margin-top: -8px; margin-bottom: 12px; }
.forgot a { color: #38bdf8; text-decoration: none; font-size: 13px; font-weight: 600; }
.signup-text { text-align: center; color: #94a3b8; font-size: 14px; margin-top: 14px; }
.signup-text a { color: #38bdf8; text-decoration: none; font-weight: 700; }
input:focus { border-color: #38bdf8 !important; box-shadow: 0 0 0 1px #38bdf8 !important; }
</style>
""", unsafe_allow_html=True)

# ---------------- WELCOME PAGE - EXACT PIC ----------------

if st.session_state.page == "welcome":
    st.markdown('<div class="main-box">', unsafe_allow_html=True)
    n1, n2, n3, n4 = st.columns([1.6, 2.2, 0.7, 0.7])
    with n1:
        st.markdown("""<div class="nav-logo">🛡 INTER<span>SAFE</span></div>""", unsafe_allow_html=True)
    with n2:
        st.markdown("""<div class="nav-links"><b>Home</b> &nbsp;&nbsp; About &nbsp;&nbsp; Features &nbsp;&nbsp; Contact</div>""", unsafe_allow_html=True)
    with n3:
        if st.button("Login", key="nav_login", use_container_width=True):
            st.session_state.page = "login"
            st.rerun()
    with n4:
        if st.button("Sign Up", key="nav_signup", use_container_width=True):
            st.session_state.page = "login"
            st.rerun()
    h1, h2 = st.columns([1.15, 1])
    with h1:
        st.markdown("""
        <div style="padding: 28px 8px 8px 8px;">
            <p style="font-size:28px; font-weight:700; margin:0;">Welcome to</p>
            <p class="hero-gradient">INTERSAFE</p>
            <p style="font-size:26px; font-weight:700; margin:8px 0 0 0;">Check. Verify. Stay Safe.</p>
            <p style="font-size:14px; color:#cbd5e1; line-height:1.6; margin-top:18px;">Your trusted platform to verify jobs,<br>check companies and browse the web<br>safely in the digital world.</p>
        </div>
        """, unsafe_allow_html=True)
        b1, b2, b3 = st.columns(3)
        with b1:
            if st.button("Get Started  →", key="get_started", use_container_width=True):
                st.session_state.page = "login"
                st.rerun()
        with b2:
            if st.button("Login", key="hero_login", use_container_width=True):
                st.session_state.page = "login"
                st.rerun()
        with b3:
            if st.button("Sign Up", key="hero_signup", use_container_width=True):
                st.session_state.page = "login"
                st.rerun()
    with h2:
        st.markdown("""
        <div style="text-align:center; padding: 10px;">
            <div style="font-size:170px; line-height:1; filter: drop-shadow(0 0 30px #38bdf8) drop-shadow(0 0 50px #7c3aed);">🛡</div>
            <div style="margin-top:-8px; font-size:36px;">🔐</div>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("""<p style="text-align:center; color:#cbd5e1; font-size:16px; margin: 18px 0 12px 0;">— &nbsp; Our Key Features &nbsp; —</p>""", unsafe_allow_html=True)
    f1, f2, f3 = st.columns(3)
    with f1:
        st.markdown("""<div class="dash-card" style="text-align:center;"><div style="font-size:34px;">💼</div><h3>Job Safety Checker</h3><p>Detect fake job offers<br>and avoid scams.</p></div>""", unsafe_allow_html=True)
    with f2:
        st.markdown("""<div class="dash-card" style="text-align:center;"><div style="font-size:34px;">🏢</div><h3>Company Verification</h3><p>Know if a company<br>is trustworthy.</p></div>""", unsafe_allow_html=True)
    with f3:
        st.markdown("""<div class="dash-card" style="text-align:center;"><div style="font-size:34px;">🌐</div><h3>Website Safety Checker</h3><p>Check website risk &<br>stay protected.</p></div>""", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    w1, w2 = st.columns([1.5, 1])
    with w1:
        st.markdown("""
        <div class="dash-card">
            <h3>Why Choose <span style="color:#a855f7;">INTERSAFE?</span></h3>
            <p style="line-height:2;">✅ Real-Time Verification &nbsp;&nbsp; ✅ Reliable Information<br>✅ Cybersecurity Awareness &nbsp; ✅ Secure & Private<br>✅ Easy & User-Friendly &nbsp;&nbsp; ✅ Build a Safer Online World</p>
        </div>
        """, unsafe_allow_html=True)
    with w2:
        st.markdown("""
        <div style="text-align:right; padding: 10px 10px 0 0;">
            <h2 style="font-style:italic; font-size:32px; line-height:1.1; margin:0;">Stay Alert,<br><span style="color:#38bdf8; text-decoration: underline;">Stay Safe!</span></h2>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("""
    <div style="background:#02041a; border-top:1px solid #1e293b; border-radius:0 0 20px 20px; padding:12px 16px; margin-top:18px;">
        <div style="display:flex; justify-content:space-between;"><div><b>🛡 INTERSAFE</b></div><div style="color:#94a3b8; font-size:12px;">About Us &nbsp; | &nbsp; Contact Us &nbsp; | &nbsp; Privacy Policy</div></div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- LOGIN PAGE ----------------

elif st.session_state.page == "login":
    st.markdown("""
    <div style="text-align:center; padding: 30px 20px 5px 20px;">
        <h1 style="font-size:36px; font-weight:700; margin:0;">Welcome back</h1>
        <p style="font-size:15px; color:#94a3b8;">Sign in to continue to INTERSAFE</p>
    </div>
    """, unsafe_allow_html=True)
    left, center, right = st.columns([1, 1.4, 1])
    with center:
        with st.container(border=True):
            st.markdown("""
            <a href="?auth=google" target="_self" class="google-btn">
                <span style="font-size:19px; font-weight:800;"><span style="color:#4285F4;">G</span><span style="color:#EA4335;">o</span><span style="color:#FBBC05;">o</span><span style="color:#4285F4;">g</span><span style="color:#34A853;">l</span><span style="color:#EA4335;">e</span></span>
                <span>Continue with Google</span>
            </a>
            """, unsafe_allow_html=True)
            st.markdown("""
            <a href="?auth=apple" target="_self" class="apple-btn">
                <span style="font-size:19px;">&#63743;</span><span>Continue with Apple</span>
            </a>
            """, unsafe_allow_html=True)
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
                    st.session_state.page = "dashboard"
                    st.rerun()
            st.markdown('<div class="signup-text">Don\'t have an account? <a href="#">Sign up</a></div>', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("← Back", key="back_btn", use_container_width=True):
            st.session_state.page = "welcome"
            st.rerun()

# ---------------- DASHBOARD - PROFESSIONAL, PIC JAISA ----------------

elif st.session_state.page == "dashboard":
    with st.sidebar:
        st.markdown("""<h2 style="text-align:center;">🛡 INTERSAFE</h2>""", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Dashboard", key="side_dash"):
            st.rerun()
        if st.button("Company Verification", key="side_company"):
            st.rerun()
        if st.button("Reports", key="side_reports"):
            st.rerun()
        if st.button("Settings", key="side_settings"):
            st.rerun()
        st.markdown("<br><br>", unsafe_allow_html=True)
        if st.button("Logout", key="side_logout"):
            st.session_state.page = "welcome"
            st.session_state.result = None
            st.rerun()
        st.markdown("""
        <div class="dash-card" style="text-align:center; margin-top:20px;">
            <div style="font-size:36px;">🛡</div>
            <p><b>Be Aware...<br>Be Secure...</b></p>
        </div>
        """, unsafe_allow_html=True)

    # Top - Welcome + Secure
    t1, t2 = st.columns([3, 1])
    with t1:
        st.markdown("""<h2 style="margin:0;">Welcome back,</h2><h2 style="margin:0; color:#c084fc !important;">Welcome to INTERSAFE!</h2><p style="color:#cbd5e1;">Let's keep your online world safe with INTERSAFE.</p>""", unsafe_allow_html=True)
    with t2:
        st.markdown("""<div style="text-align:right;"><p style="font-size:28px; margin:0;">🔔</p><p style="color:#94a3b8; font-size:12px;">Secure Session</p></div>""", unsafe_allow_html=True)

    # 4 Colour Cards - Real data se
    res = st.session_state.result
    safe_val = res.get("safety_score", 0) if res else 0
    ghost_val = res.get("ghost_score", 0) if res else 0
    status_val = res.get("status", "Not Checked") if res else "Not Checked"
    last_name = st.session_state.last_company if st.session_state.last_company else "—"

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""<div class="stat-blue"><p style="margin:0; font-size:13px;">COMPANY CHECKED</p><h2 style="margin:6px 0; font-size:20px;">{last_name}</h2><p style="margin:0; font-size:11px;">Last Verified</p></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="stat-green"><p style="margin:0; font-size:13px;">SAFETY SCORE</p><h2 style="margin:6px 0;">{safe_val}%</h2><p style="margin:0; font-size:11px;">From Verification</p></div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="stat-purple"><p style="margin:0; font-size:13px;">GHOST RISK</p><h2 style="margin:6px 0;">{ghost_val}%</h2><p style="margin:0; font-size:11px;">Risk Indicator</p></div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div class="stat-orange"><p style="margin:0; font-size:13px;">STATUS</p><h2 style="margin:6px 0; font-size:19px;">{status_val}</h2><p style="margin:0; font-size:11px;">Current Result</p></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Verification + Security Overview side by side
    v1, v2 = st.columns([1.3, 1])
    with v1:
        st.markdown("""<div class="dash-card"><h3>Company Verification</h3><p>Enter a company name to verify its authenticity and safety.</p></div>""", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        # FIX: Placeholder me ab koi company ka naam nahi hai, taaki ganda tag na aaye
        company = st.text_input("Company Name", placeholder="Enter company name", key="company_input")
        if st.button("Verify Company", key="verify_btn", use_container_width=True):
            if not company.strip():
                st.warning("Please enter a company name.")
            else:
                with st.spinner("Analyzing company information..."):
                    try:
                        result = check_company(company.strip())
                        st.session_state.result = result
                        st.session_state.last_company = company.strip()
                        # History me add karo - sirf asli checked wali
                        if company.strip() not in st.session_state.history:
                            st.session_state.history.insert(0, company.strip())
                        st.rerun()
                    except Exception as e:
                        st.error("Verification could not be completed.")
                        st.error(str(e))
    with v2:
        st.markdown(f"""
        <div class="dash-card">
            <h3>Your Security Overview</h3>
            <div style="display:flex; gap:16px; align-items:center;">
                <div style="text-align:center; border: 4px solid #22c55e; border-radius:50%; width:105px; height:105px; display:flex; flex-direction:column; justify-content:center; flex-shrink:0;">
                    <span style="font-size:24px; font-weight:800;">{safe_val}%</span>
                    <span style="font-size:10px; color:#cbd5e1;">Safety</span>
                </div>
                <div>
                    <p>Company: <b>{last_name}</b></p>
                    <p>Status: <b>{status_val}</b></p>
                    <p>Ghost Risk: <b>{ghost_val}%</b></p>
                </div>
            </div>
            <br>
            <p style="color:#22c55e !important;"><b>✔ &nbsp; Checked & Verified</b></p>
            <p style="color:#22c55e !important;"><b>✔ &nbsp; Risk Analysed</b></p>
        </div>
        """, unsafe_allow_html=True)

    # Result Details + Quick Links + Recent Activity
    result = st.session_state.result
    if result:
        st.markdown("<br>", unsafe_allow_html=True)
        r1, r2 = st.columns([1.5, 1])
        with r1:
            st.markdown(f"""<div class="dash-card"><h3>Verification Report — {result.get("company", st.session_state.last_company)}</h3><p>Assessment: {result.get("assessment_type", "Not Available")}</p></div>""", unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
            st.subheader("Verification Reasons")
            reasons = result.get("reasons", [])
            if reasons:
                for reason in reasons:
                    st.write("•", reason)
            else:
                st.info("No additional reasons available.")
            st.info(result.get("disclaimer", "This result is an indicative screening assessment."))
        with r2:
            st.markdown("""
            <div class="dash-card">
                <h3>Quick Links</h3>
                <p>✔ &nbsp; Company Verification</p>
                <p>✔ &nbsp; Ghost Company Detection</p>
                <p>✔ &nbsp; Risk Assessment</p>
                <p>✔ &nbsp; Safety Score Report</p>
            </div>
            """, unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("""<div class="dash-card"><h3>Recent Activity</h3></div>""", unsafe_allow_html=True)
            if st.session_state.history:
                for h in st.session_state.history[:5]:
                    st.markdown(f"""<div style="background:#0a0f3d; border:1px solid #1e293b; border-radius:10px; padding:10px 12px; margin-top:8px;"><p style="margin:0; font-size:13px;">🏢 {h} &nbsp; • &nbsp; <span style="color:#22c55e;">Checked</span></p></div>""", unsafe_allow_html=True)
            else:
                st.write("No company checked yet.")