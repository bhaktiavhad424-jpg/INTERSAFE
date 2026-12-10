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
    initial_sidebar_state="collapsed"
)

if "page" not in st.session_state:
    st.session_state.page = "welcome"
if "result" not in st.session_state:
    st.session_state.result = None
if "last_company" not in st.session_state:
    st.session_state.last_company = ""

auth = st.query_params.get("auth", "")
if auth in ["google", "【entity-apple¦canonical_name=Apple】"]:
    st.query_params.clear()
    st.session_state.page = "dashboard"
    st.rerun()

# ---------------- CSS - EXACT PIC JAISA ----------------
st.markdown("""
<style>
.stApp { background: #04082e; color: white; }
header { visibility: hidden; }
.block-container { padding-top: 0.5rem; padding-bottom: 1rem; max-width: 1250px; }
h1, h2, h3, p, label { color: white !important; }
h1 a, h2 a, h3 a { display: none !important; }

/* Main outer border like pic */
.main-box {
    background: linear-gradient(135deg, #0a0f4a, #04082e, #1a0b4a);
    border: 2px solid #2e2a8a; border-radius: 24px;
    padding: 18px 26px 10px 26px;
    box-shadow: 0 0 40px rgba(80, 70, 255, 0.35);
}
.nav-logo { font-size: 24px; font-weight: 800; letter-spacing: 0.5px; }
.nav-logo span { color: #38bdf8; }
.nav-links { color: #e0e7ff; font-size: 14px; text-align: center; padding-top: 10px; }
.nav-links b { color: white; border-bottom: 2px solid #a855f7; padding-bottom: 3px; }

.hero-title { font-size: 52px; line-height: 1.05; font-weight: 800; margin: 0; }
.hero-gradient {
    background: linear-gradient(90deg, #e879f9, #818cf8, #38bdf8);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    font-size: 58px; line-height: 1.05; font-weight: 800; margin: 0;
}
.hero-sub { font-size: 26px; font-weight: 700; margin: 8px 0 0 0; }

/* Buttons - Pic jaisa */
div[data-testid="stButton"] { width: 100% !important; }
div[data-testid="stButton"] > button {
    border-radius: 999px !important; padding: 10px 18px !important;
    width: 100% !important; font-weight: 700 !important; font-size: 14px !important;
    color: white !important; border: 1px solid #4f46e5 !important;
    background: linear-gradient(90deg, #a855f7, #6366f1) !important;
}
div[data-testid="stButton"] > button:hover { box-shadow: 0 0 18px rgba(168,85,247,0.7) !important; color: white !important; transform: none !important; }
div[data-testid="stButton"] > button p { color: white !important; }

/* Login / SignUp small in navbar - outline */
.outline-btn div[data-testid="stButton"] > button {
    background: transparent !important; border: 1px solid #818cf8 !important;
}

.feature-card {
    background: linear-gradient(180deg, #0f1a5e, #0a0f3d);
    border: 1px solid #2e4bd7; border-radius: 16px; padding: 22px 14px;
    text-align: center; min-height: 155px;
    box-shadow: inset 0 0 20px rgba(56,189,248,0.15), 0 0 18px rgba(37,99,235,0.35);
}
.feature-card h3 { font-size: 16px !important; margin: 10px 0 6px 0 !important; }
.feature-card p { color: #cbd5e1 !important; font-size: 13px !important; margin: 0 !important; }

.why-box {
    background: linear-gradient(135deg, #0a1248, #0d0a3d);
    border: 1px solid #2e4bd7; border-radius: 16px; padding: 20px 22px;
}
.footer-bar {
    background: #02041a; border-top: 1px solid #1e293b;
    border-radius: 0 0 20px 20px; padding: 12px 16px; margin-top: 18px;
}
.google-btn {
    display: flex; align-items: center; justify-content: center; gap: 10px;
    background: #ffffff; color: #3c4043 !important; border: 1px solid #dadce0; border-radius: 10px;
    padding: 12px 20px; width: 100%; text-decoration: none !important; font-size: 15px; font-weight: 500; margin-bottom: 12px; box-sizing: border-box;
}
.【entity-apple¦canonical_name=Apple】-btn {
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

    # Navbar - Home About Features Contact Login Sign Up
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

    # Hero - Left text + Right shield
    h1, h2 = st.columns([1.15, 1])
    with h1:
        st.markdown("""
        <div style="padding: 28px 8px 8px 8px;">
            <p style="font-size:28px; font-weight:700; margin:0;">Welcome to</p>
            <p class="hero-gradient">INTERSAFE</p>
            <p class="hero-sub">Check. Verify. Stay Safe.</p>
            <p style="font-size:14px; color:#cbd5e1; line-height:1.6; margin-top:18px;">Your trusted platform to verify jobs,<br>check companies and browse the web<br>safely in the digital world.</p>
        </div>
        """, unsafe_allow_html=True)
        b1, b2, b3 = st.columns(3)
        with b1:
            if st.button("Get Started  →", key="get_started", use_container_width=True):
                st.session_state.page = "login"
                st.rerun()
        with b2:
            if st.button("👤 Login", key="hero_login", use_container_width=True):
                st.session_state.page = "login"
                st.rerun()
        with b3:
            if st.button("+ Sign Up", key="hero_signup", use_container_width=True):
                st.session_state.page = "login"
                st.rerun()
    with h2:
        st.markdown("""
        <div style="text-align:center; padding: 10px;">
            <div style="font-size:170px; line-height:1; filter: drop-shadow(0 0 30px #38bdf8) drop-shadow(0 0 50px #7c3aed);">🛡</div>
            <div style="margin-top:-8px; font-size:36px; font-weight:800;">🔐</div>
        </div>
        """, unsafe_allow_html=True)

    # Our Key Features
    st.markdown("""<p style="text-align:center; color:#cbd5e1; font-size:16px; margin: 18px 0 12px 0;">— &nbsp; Our Key Features &nbsp; —</p>""", unsafe_allow_html=True)
    f1, f2, f3 = st.columns(3)
    with f1:
        st.markdown("""<div class="feature-card"><div style="font-size:34px;">💼</div><h3>Job Safety Checker</h3><p>Detect fake job offers<br>and avoid scams.</p></div>""", unsafe_allow_html=True)
    with f2:
        st.markdown("""<div class="feature-card"><div style="font-size:34px;">🏢</div><h3>Company Verification</h3><p>Know if a company<br>is trustworthy.</p></div>""", unsafe_allow_html=True)
    with f3:
        st.markdown("""<div class="feature-card"><div style="font-size:34px;">🌐</div><h3>Website Safety Checker</h3><p>Check website risk &<br>stay protected.</p></div>""", unsafe_allow_html=True)

    # Why Choose + Stay Alert - Pic jaisa side by side
    st.markdown("<br>", unsafe_allow_html=True)
    w1, w2 = st.columns([1.5, 1])
    with w1:
        st.markdown("""
        <div class="why-box">
            <h3 style="margin:0 0 12px 0;">Why Choose <span style="color:#a855f7;">INTERSAFE?</span></h3>
            <p style="font-size:13px; line-height:2; margin:0;">
            ✅ &nbsp; Real-Time Verification &nbsp;&nbsp;&nbsp;&nbsp; ✅ &nbsp; Reliable Information<br>
            ✅ &nbsp; Cybersecurity Awareness &nbsp; ✅ &nbsp; Secure & Private<br>
            ✅ &nbsp; Easy & User-Friendly &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; ✅ &nbsp; Build a Safer Online World
            </p>
        </div>
        """, unsafe_allow_html=True)
    with w2:
        st.markdown("""
        <div style="text-align:right; padding: 10px 10px 0 0;">
            <h2 style="font-style:italic; font-size:32px; line-height:1.1; margin:0;">Stay Alert,<br><span style="color:#38bdf8; text-decoration: underline;">Stay Safe!</span></h2>
        </div>
        """, unsafe_allow_html=True)

    # Footer
    st.markdown("""
    <div class="footer-bar">
        <div style="display:flex; justify-content:space-between; align-items:center;">
            <div><b>🛡 INTERSAFE</b> <span style="color:#64748b; font-size:11px;">Detect • Verify • Protect</span></div>
            <div style="color:#94a3b8; font-size:12px;">About Us &nbsp; | &nbsp; Contact Us &nbsp; | &nbsp; Privacy Policy</div>
            <div style="font-size:16px;">ⓕ &nbsp; in &nbsp; ▶ &nbsp; ✉</div>
        </div>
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

# ---------------- DASHBOARD - BACKEND SAME ----------------

elif st.session_state.page == "dashboard":
    with st.sidebar:
        st.markdown("""<h3>🛡 INTERSAFE</h3>""", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Dashboard", key="side_dash"):
            st.rerun()
        if st.button("Company Verification", key="side_company"):
            st.rerun()
        if st.button("Settings", key="side_settings"):
            st.rerun()
        st.markdown("<br><br>", unsafe_allow_html=True)
        if st.button("Logout", key="side_logout"):
            st.session_state.page = "welcome"
            st.session_state.result = None
            st.rerun()
    st.markdown("""<h2 style="margin:0;">Dashboard</h2><p style="color:#94a3b8;">Verify a company to see its safety report.</p>""", unsafe_allow_html=True)
    st.divider()
    company = st.text_input("Company Name", placeholder="Example: 【entity-HDFC Bank¦canonical_name=HDFC Bank】, 【entity-Infosys¦canonical_name=Infosys】, Google", key="company_input")
    if st.button("Verify Company", key="verify_btn", use_container_width=True):
        if not company.strip():
            st.warning("Please enter a company name.")
        else:
            with st.spinner("Analyzing company information..."):
                try:
                    result = check_company(company.strip())
                    st.session_state.result = result
                    st.session_state.last_company = company.strip()
                    st.rerun()
                except Exception as e:
                    st.error("Verification could not be completed.")
                    st.error(str(e))
    result = st.session_state.result
    if result:
        st.markdown("<br>", unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(f"""<div style="background:#0b1226; border:1px solid #1e293b; border-radius:12px; padding:18px;"><p style="color:#94a3b8; font-size:13px; margin:0;">SAFETY SCORE</p><h2 style="margin:5px 0;">{result.get("safety_score", 0)}%</h2></div>""", unsafe_allow_html=True)
        with c2:
            st.markdown(f"""<div style="background:#0b1226; border:1px solid #1e293b; border-radius:12px; padding:18px;"><p style="color:#94a3b8; font-size:13px; margin:0;">GHOST RISK</p><h2 style="margin:5px 0;">{result.get("ghost_score", 0)}%</h2></div>""", unsafe_allow_html=True)
        with c3:
            st.markdown(f"""<div style="background:#0b1226; border:1px solid #1e293b; border-radius:12px; padding:18px;"><p style="color:#94a3b8; font-size:13px; margin:0;">STATUS</p><h2 style="margin:5px 0; font-size:22px;">{result.get("status", "Not Available")}</h2></div>""", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        st.write("**Company:**", result.get("company", st.session_state.last_company))
        st.write("**Assessment Type:**", result.get("assessment_type", "Not Available"))
        st.subheader("Verification Reasons")
        reasons = result.get("reasons", [])
        if reasons:
            for reason in reasons:
                st.write("•", reason)
        else:
            st.info("No additional reasons available.")
        st.info(result.get("disclaimer", "This result is an indicative screening assessment."))