import streamlit as st
import sys
from pathlib import Path

# Backend import - existing backend unchanged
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

# Session state
if "page" not in st.session_state:
    st.session_state.page = "welcome"
if "result" not in st.session_state:
    st.session_state.result = None
if "last_company" not in st.session_state:
    st.session_state.last_company = ""

# ---------------- CSS DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #050816, #101d3a, #071326);
    color: white;
}
header { visibility: hidden; }
.block-container { padding-top: 2rem; padding-bottom: 3rem; }
h1, h2, h3, p, label { color: white !important; }

/* Title ke bagal wala link icon hatane ke liye */
h1 a, h2 a, h3 a { display: none !important; }

.hero { text-align: center; padding: 40px 20px 20px 20px; }
.hero h1 {
    font-size: 60px; font-weight: 800; letter-spacing: 3px;
    background: linear-gradient(90deg, #38bdf8, #818cf8, #c084fc);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.hero p { font-size: 19px; color: #cbd5e1 !important; }
.shield { font-size: 80px; display: block; text-align: center; line-height: 1; }

.feature {
    background: rgba(30, 58, 100, 0.45);
    border: 1px solid rgba(56, 189, 248, 0.3);
    border-radius: 18px; padding: 25px; text-align: center; min-height: 170px;
}
.feature h3 { color: #38bdf8 !important; }

/* BUTTON FIX */
div[data-testid="stButton"] { width: 100% !important; }
div[data-testid="stButton"] > button {
    background: linear-gradient(90deg, #0284c7, #6366f1) !important;
    color: white !important; border: none !important;
    border-radius: 10px !important; padding: 14px 20px !important;
    width: 100% !important; font-weight: bold !important;
}
div[data-testid="stButton"] > button:hover {
    transform: scale(1.02);
    box-shadow: 0 0 18px #38bdf8;
    color: white !important;
}

/* INPUT FIX - RED BORDER HATANE KE LIYE */
input:focus {
    border-color: #38bdf8 !important;
    box-shadow: 0 0 0 1px #38bdf8 !important;
}
hr { border-color: #334155; }
</style>
""", unsafe_allow_html=True)

# ---------------- WELCOME PAGE ----------------

if st.session_state.page == "welcome":
    st.markdown("""
    <div style="text-align:center; padding: 30px 20px 10px 20px;">
        <div style="font-size:90px; line-height:1;">🛡</div>
        <h1 style="font-size:65px; font-weight:800; letter-spacing:3px; background: linear-gradient(90deg, #38bdf8, #818cf8, #c084fc); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin:10px 0;">INTERSAFE</h1>
        <h2 style="color:white;">Intelligent Corporate Security Platform</h2>
        <p style="font-size:19px; color:#cbd5e1;">Detect suspicious companies. Verify corporate authenticity. Make safer career and business decisions.</p>
    </div>
    """, unsafe_allow_html=True)

    # Button bilkul center me
    b1, b2, b3 = st.columns([2, 1, 2])
    with b2:
        if st.button("GET STARTED  →", key="get_started", use_container_width=True):
            st.session_state.page = "login"
            st.rerun()

    st.markdown("<br><br>", unsafe_allow_html=True)
    f1, f2, f3 = st.columns(3)
    with f1:
        st.markdown("""<div class="feature"><h3>🔍 Threat Detection</h3><p>Identify suspicious companies and potential warning signs.</p></div>""", unsafe_allow_html=True)
    with f2:
        st.markdown("""<div class="feature"><h3>🛡 Company Verification</h3><p>Screen company information and corporate authenticity.</p></div>""", unsafe_allow_html=True)
    with f3:
        st.markdown("""<div class="feature"><h3>📊 Risk Assessment</h3><p>Understand company risk indicators and safety scores.</p></div>""", unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("""<p style="text-align:center; color:#94a3b8;">© 2026 INTERSAFE | Smart Corporate Verification</p>""", unsafe_allow_html=True)

# ---------------- LOGIN PAGE ----------------

elif st.session_state.page == "login":
    st.markdown("""
    <div style="text-align:center; padding: 30px 20px 10px 20px;">
        <div style="font-size:80px; line-height:1;">🔐</div>
        <h1 style="font-size:55px; font-weight:800; letter-spacing:2px; background: linear-gradient(90deg, #38bdf8, #818cf8, #c084fc); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin:10px 0;">WELCOME BACK</h1>
        <p style="font-size:19px; color:#cbd5e1;">Sign in to continue to INTERSAFE</p>
    </div>
    """, unsafe_allow_html=True)

    left, center, right = st.columns([1, 1.5, 1])
    with center:
        with st.container(border=True):
            st.subheader("Sign In")
            email = st.text_input("Email Address", placeholder="Enter your email", key="login_email")
            password = st.text_input("Password", type="password", placeholder="Enter your password", key="login_pass")
            st.divider()
            if st.button("Continue to Dashboard (Demo)", key="login_btn", use_container_width=True):
                st.session_state.page = "dashboard"
                st.rerun()
            if st.button("← Back to Welcome", key="back_btn", use_container_width=True):
                st.session_state.page = "welcome"
                st.rerun()

# ---------------- DASHBOARD ----------------

elif st.session_state.page == "dashboard":
    st.title("🛡 INTERSAFE Dashboard")
    st.write("Corporate Verification & Ghost Company Detection")

    # Logout ko upar right me, chhota button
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

    # Saved result dikhao - taaki rerun par gayab na ho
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