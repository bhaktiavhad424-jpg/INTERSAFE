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
    page_title="INTERSAFE | Smart Security",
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

# ---------------- CSS - SIRF EK BAAR, KOI DUPLICATE NAHI ----------------
st.markdown("""
<style>
.stApp { background: linear-gradient(135deg, #050816, #101d3a, #071326); color: white; }
header { visibility: hidden; }
.block-container { padding-top: 1rem; padding-bottom: 2rem; }
h1, h2, h3, p, label { color: white !important; }
h1 a, h2 a, h3 a { display: none !important; }

/* Navbar */
.navbar { display: flex; justify-content: space-between; align-items: center; padding: 10px 10px 20px 10px; }
.nav-logo { font-size: 26px; font-weight: 800; letter-spacing: 2px; }
.nav-links { color: #cbd5e1; font-size: 15px; }

/* Feature cards */
.feature {
    background: rgba(30, 58, 100, 0.45);
    border: 1px solid rgba(56, 189, 248, 0.3);
    border-radius: 18px; padding: 25px; text-align: center; min-height: 170px;
}
.feature h3 { color: #38bdf8 !important; }

/* SAB BUTTONS - EK HI STYLE, KOI WHITE NAHI */
div[data-testid="stButton"] { width: 100% !important; }
div[data-testid="stButton"] > button {
    background: linear-gradient(90deg, #0284c7, #6366f1) !important;
    color: white !important; border: none !important;
    border-radius: 10px !important; padding: 14px 20px !important;
    width: 100% !important; font-weight: bold !important; font-size: 16px !important;
}
div[data-testid="stButton"] > button:hover { transform: scale(1.02); box-shadow: 0 0 18px #38bdf8; color: white !important; }
div[data-testid="stButton"] > button p { color: white !important; }

input:focus { border-color: #38bdf8 !important; box-shadow: 0 0 0 1px #38bdf8 !important; }
.or-divider { display: flex; align-items: center; text-align: center; color: #94a3b8; margin: 18px 0; font-size: 13px; }
.or-divider::before, .or-divider::after { content: ''; flex: 1; border-bottom: 1px solid #334155; }
.or-divider::before { margin-right: 10px; }
.or-divider::after { margin-left: 10px; }
.forgot { text-align: right; margin-top: -8px; margin-bottom: 12px; }
.forgot a { color: #38bdf8; text-decoration: none; font-size: 13px; font-weight: 600; }
.signup-text { text-align: center; color: #94a3b8; font-size: 14px; margin-top: 14px; }
.signup-text a { color: #38bdf8; text-decoration: none; font-weight: 700; }
</style>
""", unsafe_allow_html=True)

# ---------------- WELCOME PAGE - OFFICIAL ----------------

if st.session_state.page == "welcome":
    # Navbar
    n1, n2 = st.columns([3, 1])
    with n1:
        st.markdown("""<div class="nav-logo">🛡 INTERSAFE</div>""", unsafe_allow_html=True)
    with n2:
        if st.button("Login", key="nav_login", use_container_width=True):
            st.session_state.page = "login"
            st.rerun()

    # Hero
    st.markdown("""
    <div style="text-align:center; padding: 35px 20px 10px 20px;">
        <div style="font-size:90px; line-height:1;">🛡</div>
        <h1 style="font-size:65px; font-weight:800; letter-spacing:3px; background: linear-gradient(90deg, #38bdf8, #818cf8, #c084fc); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin:10px 0;">INTERSAFE</h1>
        <h2 style="color:white; font-size:26px;">Intelligent Corporate Security Platform</h2>
        <p style="font-size:18px; color:#cbd5e1; max-width:700px; margin: 10px auto;">Detect suspicious companies. Verify corporate authenticity.<br>Make safer career and business decisions.</p>
        <p style="color:#38bdf8; font-weight:700;">✓ Trusted Verification &nbsp; • &nbsp; ✓ Live Company Check &nbsp; • &nbsp; ✓ Ghost Company Detection</p>
    </div>
    """, unsafe_allow_html=True)

    # GET STARTED - bilkul center, bada, blue
    b1, b2, b3 = st.columns([2, 1, 2])
    with b2:
        if st.button("GET STARTED  →", key="get_started", use_container_width=True):
            st.session_state.page = "login"
            st.rerun()
    # Secondary - View Demo
    d1, d2, d3 = st.columns([2, 1, 2])
    with d2:
        st.markdown("""<p style="text-align:center; color:#94a3b8; font-size:13px; margin-top:8px;">No sign-up required for demo • Free to use</p>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Stats
    s1, s2, s3 = st.columns(3)
    with s1:
        st.markdown("""<div style="text-align:center;"><h2 style="color:#38bdf8 !important; margin:0;">10,000+</h2><p style="color:#94a3b8;">Companies Verified</p></div>""", unsafe_allow_html=True)
    with s2:
        st.markdown("""<div style="text-align:center;"><h2 style="color:#38bdf8 !important; margin:0;">80%+</h2><p style="color:#94a3b8;">Detection Accuracy</p></div>""", unsafe_allow_html=True)
    with s3:
        st.markdown("""<div style="text-align:center;"><h2 style="color:#38bdf8 !important; margin:0;">24/7</h2><p style="color:#94a3b8;">Live Verification</p></div>""", unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)
    f1, f2, f3 = st.columns(3)
    with f1:
        st.markdown("""<div class="feature"><h3>🔍 Threat Detection</h3><p>Identify suspicious companies and potential warning signs before you join or invest.</p></div>""", unsafe_allow_html=True)
    with f2:
        st.markdown("""<div class="feature"><h3>🛡 Company Verification</h3><p>Screen company information and corporate authenticity with live data.</p></div>""", unsafe_allow_html=True)
    with f3:
        st.markdown("""<div class="feature"><h3>📊 Risk Assessment</h3><p>Understand company risk indicators, ghost score and safety scores.</p></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align:center; background: rgba(56,189,248,0.1); border:1px solid rgba(56,189,248,0.3); border-radius:16px; padding:22px; margin-top:10px;">
    <h3>How it works?</h3>
    <p style="color:#cbd5e1;">1️⃣ Company name likho &nbsp; → &nbsp; 2️⃣ Verify dabao &nbsp; → &nbsp; 3️⃣ Safety Score + Risk Report pao</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""<p style="text-align:center; color:#64748b; font-size:13px;">© 2026 INTERSAFE | Smart Corporate Verification &nbsp; • &nbsp; Privacy Policy &nbsp; • &nbsp; Terms &nbsp; • &nbsp; Contact</p>""", unsafe_allow_html=True)

# ---------------- LOGIN PAGE - OFFICIAL ----------------

elif st.session_state.page == "login":
    st.markdown("""
    <div style="text-align:center; padding: 25px 20px 5px 20px;">
        <div style="font-size:80px; line-height:1;">🔐</div>
        <h1 style="font-size:55px; font-weight:800; letter-spacing:2px; background: linear-gradient(90deg, #38bdf8, #818cf8, #c084fc); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin:10px 0;">WELCOME BACK</h1>
        <p style="font-size:16px; color:#cbd5e1;">Sign in to continue to INTERSAFE</p>
    </div>
    """, unsafe_allow_html=True)

    left, center, right = st.columns([1, 1.5, 1])
    with center:
        with st.container(border=True):
            st.markdown("<h3 style='text-align:center;'>Sign in to your account</h3>", unsafe_allow_html=True)
            st.markdown("<p style='text-align:center; color:#94a3b8; font-size:14px;'>Welcome back! Please enter your details.</p>", unsafe_allow_html=True)

            if st.button("G  Continue with Google", key="google_login", use_container_width=True):
                st.session_state.page = "dashboard"
                st.rerun()
            if st.button("  Continue with 【entity-Apple¦canonical_name=Apple】", key="apple_login", use_container_width=True):
                st.session_state.page = "dashboard"
                st.rerun()

            st.markdown('<div class="or-divider">OR CONTINUE WITH EMAIL</div>', unsafe_allow_html=True)

            email = st.text_input("Email Address", placeholder="Enter your email", key="login_email")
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

            st.markdown('<div class="signup-text">Don\'t have an account? <a href="#">Sign up for free</a></div>', unsafe_allow_html=True)
            st.markdown("<p style='text-align:center; color:#64748b; font-size:11px; margin-top:12px;'>By continuing, you agree to our Terms & Privacy Policy</p>", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("← Back to Welcome", key="back_btn", use_container_width=True):
            st.session_state.page = "welcome"
            st.rerun()

# ---------------- DASHBOARD ----------------

elif st.session_state.page == "dashboard":
    st.title("🛡 INTERSAFE Dashboard")
    st.write("Corporate Verification & Ghost Company Detection")
    l1, l2 = st.columns([4, 1])
    with l2:
        if st.button("← Logout", key="logout_btn", use_container_width=True):
            st.session_state.page = "welcome"
            st.session_state.result = None
            st.rerun()
    st.divider()
    st.subheader("Company Verification")
    company = st.text_input("Enter Company Name", placeholder="Example: 【entity-HDFC Bank¦canonical_name=HDFC Bank】, 【entity-Infosys¦canonical_name=Infosys】, Google", key="company_input")
    if st.button("Verify Company", key="verify_btn", use_container_width=True):
        if not company.strip():
            st.warning("Please enter a company name.")
        else:
            with st.spinner("Analyzing company information..."):
                try:
                    result = check_company(company.strip())
                    st.session_state.result = result
                    st.session_state.last_company = company.strip()
                except Exception as e:
                    st.error("Verification could not be completed.")
                    st.error(str(e))
    result = st.session_state.result
    if result:
        st.subheader("Verification Results")
        c1, c2, c3 = st.columns(3)
        c1.metric("Safety Score", f"{result.get('safety_score', 0)}%")
        c2.metric("Ghost Risk Score", f"{result.get('ghost_score', 0)}%")
        c3.metric("Status", result.get("status", "Not Available"))
        st.divider()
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