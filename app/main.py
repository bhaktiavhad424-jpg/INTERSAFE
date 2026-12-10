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

# ---------------- CSS - CLEAN PROFESSIONAL ----------------
st.markdown("""
<style>
.stApp { background: #050816; color: white; }
header { visibility: hidden; }
.block-container { padding-top: 1rem; padding-bottom: 2rem; max-width: 1100px; }
h1, h2, h3, p, label { color: white !important; }
h1 a, h2 a, h3 a { display: none !important; }
.nav-logo { font-size: 24px; font-weight: 800; letter-spacing: 1px; }
.nav-logo span { color: #38bdf8; }

div[data-testid="stButton"] { width: 100% !important; }
div[data-testid="stButton"] > button {
    background: #2563eb !important; color: white !important; border: none !important;
    border-radius: 8px !important; padding: 12px 20px !important;
    width: 100% !important; font-weight: 600 !important; font-size: 15px !important;
}
div[data-testid="stButton"] > button:hover { background: #1d4ed8 !important; box-shadow: none !important; color: white !important; transform: none !important; }
div[data-testid="stButton"] > button p { color: white !important; }

div[data-testid="stSidebar"] { background: #0a0f24 !important; border-right: 1px solid rgba(255,255,255,0.08); }
input:focus { border-color: #38bdf8 !important; box-shadow: 0 0 0 1px #38bdf8 !important; }

.google-btn {
    display: flex; align-items: center; justify-content: center; gap: 10px;
    background: #ffffff; color: #3c4043 !important; border: 1px solid #dadce0; border-radius: 8px;
    padding: 12px 20px; width: 100%; text-decoration: none !important;
    font-size: 15px; font-weight: 500; margin-bottom: 12px; box-sizing: border-box;
}
.【entity-apple¦canonical_name=Apple】-btn {
    display: flex; align-items: center; justify-content: center; gap: 10px;
    background: #000000; color: #ffffff !important; border: 1px solid #333333; border-radius: 8px;
    padding: 12px 20px; width: 100%; text-decoration: none !important;
    font-size: 15px; font-weight: 500; margin-bottom: 6px; box-sizing: border-box;
}
.or-divider { display: flex; align-items: center; text-align: center; color: #94a3b8; margin: 18px 0; font-size: 12px; letter-spacing: 1px; }
.or-divider::before, .or-divider::after { content: ''; flex: 1; border-bottom: 1px solid #334155; }
.or-divider::before { margin-right: 10px; }
.or-divider::after { margin-left: 10px; }
.forgot { text-align: right; margin-top: -8px; margin-bottom: 12px; }
.forgot a { color: #38bdf8; text-decoration: none; font-size: 13px; font-weight: 600; }
.signup-text { text-align: center; color: #94a3b8; font-size: 14px; margin-top: 14px; }
.signup-text a { color: #38bdf8; text-decoration: none; font-weight: 700; }
.card {
    background: #0b1226; border: 1px solid #1e293b; border-radius: 12px; padding: 20px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- WELCOME PAGE - CLEAN ----------------

if st.session_state.page == "welcome":
    n1, n2 = st.columns([3, 1])
    with n1:
        st.markdown("""<div class="nav-logo">🛡 INTER<span>SAFE</span></div>""", unsafe_allow_html=True)
    with n2:
        if st.button("Login", key="nav_login", use_container_width=True):
            st.session_state.page = "login"
            st.rerun()

    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align:center; padding: 20px 20px 10px 20px;">
        <h1 style="font-size:58px; font-weight:800; letter-spacing:-1px; margin:0;">Corporate Verification,<br><span style="color:#38bdf8;">Made Simple.</span></h1>
        <p style="font-size:17px; color:#94a3b8; max-width:620px; margin: 18px auto;">Verify company authenticity and detect ghost companies before you trust, join or invest.</p>
    </div>
    """, unsafe_allow_html=True)

    b1, b2, b3 = st.columns([2, 1, 2])
    with b2:
        if st.button("Get Started  →", key="get_started", use_container_width=True):
            st.session_state.page = "login"
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""<p style="text-align:center; color:#64748b; font-size:13px;">Free to use &nbsp; • &nbsp; No credit card required</p>""", unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)
    f1, f2, f3 = st.columns(3)
    with f1:
        st.markdown("""<div class="card"><h3 style="font-size:17px; margin:0 0 8px 0;">Company Verification</h3><p style="color:#94a3b8; font-size:14px; margin:0;">Check if a company is authentic and registered.</p></div>""", unsafe_allow_html=True)
    with f2:
        st.markdown("""<div class="card"><h3 style="font-size:17px; margin:0 0 8px 0;">Ghost Company Detection</h3><p style="color:#94a3b8; font-size:14px; margin:0;">Identify suspicious and high-risk companies.</p></div>""", unsafe_allow_html=True)
    with f3:
        st.markdown("""<div class="card"><h3 style="font-size:17px; margin:0 0 8px 0;">Risk Assessment</h3><p style="color:#94a3b8; font-size:14px; margin:0;">Understand safety score and risk indicators.</p></div>""", unsafe_allow_html=True)

    st.markdown("<br><br><br>", unsafe_allow_html=True)
    st.markdown("""<p style="text-align:center; color:#475569; font-size:12px;">© 2026 INTERSAFE &nbsp; • &nbsp; Privacy &nbsp; • &nbsp; Terms</p>""", unsafe_allow_html=True)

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

# ---------------- DASHBOARD - CLEAN ----------------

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

    company = st.text_input("Company Name", placeholder="Example: 【entity-HDFC¦canonical_name=HDFC】 Bank, 【entity-Infosys¦canonical_name=Infosys】, Google", key="company_input")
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
            st.markdown(f"""<div class="card"><p style="color:#94a3b8; font-size:13px; margin:0;">SAFETY SCORE</p><h2 style="margin:5px 0;">{result.get("safety_score", 0)}%</h2></div>""", unsafe_allow_html=True)
        with c2:
            st.markdown(f"""<div class="card"><p style="color:#94a3b8; font-size:13px; margin:0;">GHOST RISK</p><h2 style="margin:5px 0;">{result.get("ghost_score", 0)}%</h2></div>""", unsafe_allow_html=True)
        with c3:
            st.markdown(f"""<div class="card"><p style="color:#94a3b8; font-size:13px; margin:0;">STATUS</p><h2 style="margin:5px 0; font-size:22px;">{result.get("status", "Not Available")}</h2></div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(f"""<div class="card"><h3 style="margin:0 0 10px 0;">{result.get("company", st.session_state.last_company)}</h3><p style="color:#94a3b8; font-size:14px; margin:0;">Assessment: {result.get("assessment_type", "Not Available")}</p></div>""", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        st.subheader("Verification Reasons")
        reasons = result.get("reasons", [])
        if reasons:
            for reason in reasons:
                st.write("•", reason)
        else:
            st.info("No additional reasons available.")
        st.info(result.get("disclaimer", "This result is an indicative screening assessment."))