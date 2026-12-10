import streamlit as st
import sys
from pathlib import Path

# Backend import - existing backend unchanged
APP_DIR = Path(__file__).resolve().parent

if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from detector import check_company

st.set_page_config(
    page_title="INTERSAFE | Smart Security",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ---------------- SESSION STATE ----------------

if "page" not in st.session_state:
    st.session_state.page = "welcome"


# ---------------- GOOGLE AUTHENTICATION ----------------

is_logged_in = getattr(st.user, "is_logged_in", False)

# Automatically open dashboard after successful Google login
if is_logged_in:
    st.session_state.page = "dashboard"

# Prevent dashboard access without authentication
elif st.session_state.page == "dashboard":
    st.session_state.page = "login"


# ---------------- CSS DESIGN ----------------

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #050816, #101d3a, #071326);
    color: white;
}

header {
    visibility: hidden;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3, p, label {
    color: white !important;
}

.hero {
    text-align: center;
    padding: 65px 20px 45px 20px;
}

.hero h1 {
    font-size: 65px;
    font-weight: 800;
    letter-spacing: 3px;
    background: linear-gradient(90deg, #38bdf8, #818cf8, #c084fc);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero p {
    font-size: 19px;
    color: #cbd5e1 !important;
}

.shield {
    font-size: 100px;
    animation: float 3s ease-in-out infinite;
    filter: drop-shadow(0 0 25px #38bdf8);
}

@keyframes float {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-18px); }
}

.feature {
    background: rgba(30, 58, 100, 0.45);
    border: 1px solid rgba(56, 189, 248, 0.3);
    border-radius: 18px;
    padding: 25px;
    text-align: center;
    min-height: 190px;
    transition: 0.3s;
}

.feature:hover {
    transform: translateY(-8px);
    border-color: #38bdf8;
    box-shadow: 0 0 25px rgba(56,189,248,0.3);
}

.feature h3 {
    color: #38bdf8 !important;
}

.stButton > button {
    background: linear-gradient(90deg, #0284c7, #6366f1);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 12px 20px;
    width: 100%;
    font-weight: bold;
    transition: 0.3s;
}

.stButton > button:hover {
    transform: scale(1.03);
    box-shadow: 0 0 18px #38bdf8;
    color: white;
}

.login-card {
    background: rgba(15, 35, 65, 0.8);
    border: 1px solid #2563eb;
    border-radius: 20px;
    padding: 30px;
    text-align: center;
}

hr {
    border-color: #334155;
}

</style>
""", unsafe_allow_html=True)


# ---------------- WELCOME PAGE ----------------

if st.session_state.page == "welcome":

    st.markdown("""
    <div class="hero">
        <div class="shield">🛡️</div>
        <h1>INTERSAFE</h1>
        <h2>Intelligent Corporate Security Platform</h2>
        <p>
        Detect suspicious companies. Verify corporate authenticity.
        Make safer career and business decisions.
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        if st.button("GET STARTED  →"):
            st.session_state.page = "login"
            st.rerun()

    st.markdown("<br><br>", unsafe_allow_html=True)

    f1, f2, f3 = st.columns(3)

    with f1:
        st.markdown("""
        <div class="feature">
        <h3>🔍 Threat Detection</h3>
        <p>Identify suspicious companies and potential warning signs.</p>
        </div>
        """, unsafe_allow_html=True)

    with f2:
        st.markdown("""
        <div class="feature">
        <h3>🛡️ Company Verification</h3>
        <p>Screen company information and corporate authenticity.</p>
        </div>
        """, unsafe_allow_html=True)

    with f3:
        st.markdown("""
        <div class="feature">
        <h3>📊 Risk Assessment</h3>
        <p>Understand company risk indicators and safety scores.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)

    st.caption("© 2026 INTERSAFE | Smart Corporate Verification")


# ---------------- LOGIN PAGE ----------------

elif st.session_state.page == "login":

    st.markdown("""
    <div class="hero">
        <div class="shield">🔐</div>
        <h1>WELCOME BACK</h1>
        <p>Sign in to continue to INTERSAFE</p>
    </div>
    """, unsafe_allow_html=True)

    left, center, right = st.columns([1, 1.5, 1])

    with center:

        st.markdown(
            '<div class="login-card">',
            unsafe_allow_html=True
        )

        st.subheader("Sign In")

        st.write("Securely access INTERSAFE using your Google account.")

        # REAL GOOGLE AUTHENTICATION
        st.button(
            "Continue with Google  G",
            on_click=st.login,
            use_container_width=True
        )

        st.divider()

        if st.button("← Back to Welcome"):
            st.session_state.page = "welcome"
            st.rerun()

        st.markdown(
            '</div>',
            unsafe_allow_html=True
        )

    st.caption("Secure authentication powered by Google.")


# ---------------- DASHBOARD ----------------

elif st.session_state.page == "dashboard":

    # Additional authentication protection
    if not getattr(st.user, "is_logged_in", False):

        st.session_state.page = "login"
        st.warning("Please sign in with Google to access INTERSAFE.")
        st.rerun()

    else:

        st.title("🛡️ INTERSAFE Dashboard")

        st.write("Corporate Verification & Ghost Company Detection")

        # GOOGLE LOGOUT
        if st.button("← Logout"):

            st.logout()

        st.divider()

        st.subheader("Company Verification")

        company = st.text_input(
            "Enter Company Name",
            placeholder="Example: HDFC Bank, Infosys, Google"
        )

        if st.button("Verify Company"):

            if not company.strip():

                st.warning("Please enter a company name.")

            else:

                with st.spinner("Analyzing company information..."):

                    try:

                        result = check_company(company.strip())

                        st.subheader("Verification Results")

                        c1, c2, c3 = st.columns(3)

                        c1.metric(
                            "Safety Score",
                            f"{result.get('safety_score', 0)}%"
                        )

                        c2.metric(
                            "Ghost Risk Score",
                            f"{result.get('ghost_score', 0)}%"
                        )

                        c3.metric(
                            "Status",
                            result.get("status", "Not Available")
                        )

                        st.divider()

                        st.write(
                            "**Company:**",
                            result.get("company", company)
                        )

                        st.write(
                            "**Assessment Type:**",
                            result.get(
                                "assessment_type",
                                "Not Available"
                            )
                        )

                        st.subheader("Verification Reasons")

                        reasons = result.get("reasons", [])

                        if reasons:

                            for reason in reasons:
                                st.write("•", reason)

                        else:

                            st.info("No additional reasons available.")

                        st.info(
                            result.get(
                                "disclaimer",
                                "This result is an indicative screening assessment."
                            )
                        )

                    except Exception as e:

                        st.error("Verification could not be completed.")
                        st.error(str(e))