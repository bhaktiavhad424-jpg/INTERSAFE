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
if "dash_menu" not in st.session_state:
    st.session_state.dash_menu = "Dashboard"

# Google / 【entity-Apple¦canonical_name=Apple】 click handle
auth = st.query_params.get("auth", "")
if auth in ["google", "【entity-apple¦canonical_name=Apple】"]:
    st.query_params.clear()
    st.session_state.page = "dashboard"
    st.rerun()

# ---------------- CSS - NEON GLASS ----------------
st.markdown("""
<style>
.stApp { background: radial-gradient(circle at 20% 20%, #1e1b4b 0%, #050816 45%, #020617 100%); color: white; }
header { visibility: hidden; }
.block-container { padding-top: 1rem; padding-bottom: 2rem; }
h1, h2, h3, p, label { color: white !important; }
h1 a, h2 a, h3 a { display: none !important; }

.glass {
    background: rgba(255,255,255,0.06);
    backdrop-filter: blur(14px);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 18px; padding: 22px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.35);
}
.glass-small {
    background: rgba(255,255,255,0.06);
    backdrop-filter: blur(14px);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 16px; padding: 18px; text-align: center;
}
.feature {
    background: rgba(255,255,255,0.06);
    backdrop-filter: blur(14px);
    border: 1px solid rgba(56,189,248,0.25);
    border-radius: 18px; padding: 22px; text-align: center; min-height: 165px;
}
.feature h3 { color: #38bdf8 !important; }
.nav-logo { font-size: 26px; font-weight: 800; letter-spacing: 1px; }
.nav-logo span { color: #38bdf8; }

/* Buttons - Blue / Purple gradient */
div[data-testid="stButton"] { width: 100% !important; }
div[data-testid="stButton"] > button {
    background: linear-gradient(90deg, #7c3aed, #2563eb, #06b6d4) !important;
    color: white !important; border: none !important;
    border-radius: 12px !important; padding: 13px 20px !important;
    width: 100% !important; font-weight: 700 !important; font-size: 15px !important;
}
div[data-testid="stButton"] > button:hover { transform: scale(1.02); box-shadow: 0 0 22px rgba(56,189,248,0.6); color: white !important; }
div[data-testid="stButton"] > button p { color: white !important; }

/* Sidebar buttons - plain glass */
div[data-testid="stSidebar"] { background: #070b1f !important; border-right: 1px solid rgba(255,255,255,0.1); }
div[data-testid="stSidebar"] div[data-testid="stButton"] > button {
    background: transparent !important; border: 1px solid transparent !important;
    text-align: left !important; box-shadow: none !important; font-weight: 600 !important;
}
div[data-testid="stSidebar"] div[data-testid="stButton"] > button:hover { background: rgba(124,58,237,0.35) !important; }

input:focus { border-color: #38bdf8 !important; box-shadow: 0 0 0 1px #38bdf8 !important; }

/* Google / 【entity-Apple¦canonical_name=Apple】 */
.google-btn {
    display: flex; align-items: center; justify-content: center; gap: 10px;
    background: #ffffff; color: #3c4043 !important; border: 1px solid #dadce0; border-radius: 10px;
    padding: 13px 20px; width: 100%; text-decoration: none !important;
    font-size: 15px; font-weight: 500; margin-bottom: 12px; box-sizing: border-box;
}
.【entity-apple¦canonical_name=Apple】-btn {
    display: flex; align-items: center; justify-content: center; gap: 10px;
    background: #000000; color: #ffffff !important; border: 1px solid #000000; border-radius: 10px;
    padding: 13px 20px; width: 100%; text-decoration: none !important;
    font-size: 15px; font-weight: 500; margin-bottom: 6px; box-sizing: border-box;
}
.or-divider { display: flex; align-items: center; text-align: center; color: #94a3b8; margin: 18px 0; font-size: 13px; }
.or-divider::before, .or-divider::after { content: ''; flex: 1; border-bottom: 1px solid #334155; }
.or-divider::before { margin-right: 10px; }
.or-divider::after { margin-left: 10px; }
.forgot { text-align: right; margin-top: -8px; margin-bottom: 12px; }
.forgot a { color: #38bdf8; text-decoration: none; font-size: 13px; font-weight: 600; }
.signup-text { text-align: center; color: #94a3b8; font-size: 14px; margin-top: 14px; }
.signup-text a { color: #38bdf8; text-decoration: none; font-weight: 700; }
.stat-blue { background: linear-gradient(135deg, #2563eb, #06b6d4); border-radius: 16px; padding: 18px; text-align: center; }
.stat-green { background: linear-gradient(135deg, #059669, #10b981); border-radius: 16px; padding: 18px; text-align: center; }
.stat-purple { background: linear-gradient(135deg, #7c3aed, #a855f7); border-radius: 16px; padding: 18px; text-align: center; }
.stat-orange { background: linear-gradient(135deg, #ea580c, #f59e0b); border-radius: 16px; padding: 18px; text-align: center; }
</style>
""", unsafe_allow_html=True)

# ---------------- WELCOME PAGE - PIC JAISA ----------------

if st.session_state.page == "welcome":
    n1, n2, n3 = st.columns([2, 2, 1])
    with n1:
        st.markdown("""<div class="nav-logo">🛡 INTER<span>SAFE</span></div>""", unsafe_allow_html=True)
    with n2:
        st.markdown("""<p style="text-align:center; color:#cbd5e1; padding-top:8px;">Home &nbsp;&nbsp; About &nbsp;&nbsp; Features &nbsp;&nbsp; Contact</p>""", unsafe_allow_html=True)
    with n3:
        if st.button("Login", key="nav_login", use_container_width=True):
            st.session_state.page = "login"
            st.rerun()

    h1, h2 = st.columns([1.2, 1])
    with h1:
        st.markdown("""
        <div style="padding: 30px 10px 10px 10px;">
            <p style="font-size:22px; margin:0;">Welcome to</p>
            <h1 style="font-size:62px; line-height:1; margin:5px 0; background: linear-gradient(90deg, #c084fc, #818cf8, #38bdf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">INTERSAFE</h1>
            <h2 style="font-size:28px; margin:5px 0;">Check. Verify. Stay Safe.</h2>
            <p style="font-size:16px; color:#cbd5e1; margin-top:14px;">Your trusted platform to verify companies,<br>check corporate authenticity and stay safe<br>in the digital world.</p>
        </div>
        """, unsafe_allow_html=True)
        b1, b2 = st.columns(2)
        with b1:
            if st.button("Get Started  →", key="get_started", use_container_width=True):
                st.session_state.page = "login"
                st.rerun()
        with b2:
            if st.button("Login", key="hero_login", use_container_width=True):
                st.session_state.page = "login"
                st.rerun()
    with h2:
        st.markdown("""
        <div style="text-align:center; padding: 20px; background: rgba(56,189,248,0.08); border: 1px solid rgba(56,189,248,0.3); border-radius: 24px; box-shadow: 0 0 45px rgba(56,189,248,0.35);">
            <div style="font-size:130px; line-height:1; filter: drop-shadow(0 0 25px #38bdf8);">🛡</div>
            <p style="color:#38bdf8; font-weight:700; letter-spacing:1px;">SECURE • VERIFIED • TRUSTED</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""<h3 style="text-align:center; margin-top:25px;">— Our Key Features —</h3>""", unsafe_allow_html=True)
    f1, f2, f3 = st.columns(3)
    with f1:
        st.markdown("""<div class="feature"><div style="font-size:38px;">💼</div><h3>Job Safety Checker</h3><p>Detect fake job offers<br>and avoid scams.</p></div>""", unsafe_allow_html=True)
    with f2:
        st.markdown("""<div class="feature"><div style="font-size:38px;">🏢</div><h3>Company Verification</h3><p>Know if a company<br>is trustworthy.</p></div>""", unsafe_allow_html=True)
    with f3:
        st.markdown("""<div class="feature"><div style="font-size:38px;">🌐</div><h3>Website Safety Checker</h3><p>Check company risk &<br>stay protected.</p></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    w1, w2 = st.columns([1.4, 1])
    with w1:
        st.markdown("""
        <div class="glass">
            <h3>Why Choose <span style="color:#38bdf8;">INTERSAFE?</span></h3>
            <p>✅ &nbsp; Real-Time Verification &nbsp;&nbsp;&nbsp; ✅ &nbsp; Reliable Information<br><br>✅ &nbsp; Secure & Private &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; ✅ &nbsp; Easy & User-Friendly<br><br>✅ &nbsp; Ghost Company Detection</p>
        </div>
        """, unsafe_allow_html=True)
    with w2:
        st.markdown("""
        <div class="glass" style="text-align:center; background: linear-gradient(135deg, rgba(124,58,237,0.35), rgba(37,99,235,0.35));">
            <h2 style="font-style:italic;">Stay Alert,<br><span style="color:#38bdf8;">Stay Safe!</span></h2>
            <p style="color:#cbd5e1; font-size:14px;">Together for a safer digital world.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""<p style="text-align:center; color:#64748b; font-size:13px;">© 2026 INTERSAFE &nbsp; • &nbsp; About Us &nbsp; • &nbsp; Contact Us &nbsp; • &nbsp; Privacy Policy</p>""", unsafe_allow_html=True)

# ---------------- LOGIN PAGE ----------------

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
            st.markdown("""
            <a href="?auth=google" target="_self" class="google-btn">
                <span style="font-size:20px; font-weight:800;"><span style="color:#4285F4;">G</span><span style="color:#EA4335;">o</span><span style="color:#FBBC05;">o</span><span style="color:#4285F4;">g</span><span style="color:#34A853;">l</span><span style="color:#EA4335;">e</span></span>
                <span>Continue with Google</span>
            </a>
            """, unsafe_allow_html=True)
            st.markdown("""
            <a href="?auth=apple" target="_self" class="apple-btn">
                <span style="font-size:20px;">&#63743;</span><span>Continue with Apple</span>
            </a>
            """, unsafe_allow_html=True)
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
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("← Back to Welcome", key="back_btn", use_container_width=True):
            st.session_state.page = "welcome"
            st.rerun()

# ---------------- DASHBOARD - PIC JAISA + BACKEND SAME ----------------

elif st.session_state.page == "dashboard":
    # Sidebar - Pic jaisa menu
    with st.sidebar:
        st.markdown("""<h2 style="text-align:center;">🛡 INTERSAFE</h2>""", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🏠  Dashboard", key="side_dash"):
            st.session_state.dash_menu = "Dashboard"
            st.rerun()
        if st.button("🏢  Company Verification", key="side_company"):
            st.session_state.dash_menu = "Company Verification"
            st.rerun()
        if st.button("📊  Reports", key="side_reports"):
            st.session_state.dash_menu = "Reports"
            st.rerun()
        if st.button("⚙️  Settings", key="side_settings"):
            st.session_state.dash_menu = "Settings"
            st.rerun()
        st.markdown("<br><br>", unsafe_allow_html=True)
        if st.button("←  Logout", key="side_logout"):
            st.session_state.page = "welcome"
            st.session_state.result = None
            st.rerun()
        st.markdown("""
        <div class="glass" style="text-align:center; margin-top:20px;">
            <div style="font-size:36px;">🛡</div>
            <p style="font-size:13px; color:#cbd5e1;"><b>Be Aware...<br>Be Secure...</b></p>
        </div>
        """, unsafe_allow_html=True)

    # Top bar
    t1, t2 = st.columns([3, 1])
    with t1:
        st.markdown("""<h2 style="margin:0;">Welcome back,</h2><h2 style="margin:0; color:#c084fc !important;">Welcome to INTERSAFE!</h2><p style="color:#cbd5e1;">Let's keep your online world safe with INTERSAFE.</p>""", unsafe_allow_html=True)
    with t2:
        st.markdown("""<div style="text-align:right;"><p style="font-size:28px; margin:0;">🛡</p><p style="color:#94a3b8; font-size:12px;">Secure Session</p></div>""", unsafe_allow_html=True)

    # 4 Colour cards - Real values, fake numbers nahi
    # Ye cards tabhi real dikhenge jab result aayega, usse pehle 0 dikhenge
    res = st.session_state.result
    safe_val = res.get("safety_score", 0) if res else 0
    ghost_val = res.get("ghost_score", 0) if res else 0

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""<div class="stat-blue"><p style="margin:0; font-size:14px;">🌐 Company Checked</p><h2 style="margin:5px 0;">{st.session_state.last_company if st.session_state.last_company else "-"}</h2><p style="margin:0; font-size:12px; color:#e0e7ff;">Last Verified Company</p></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="stat-green"><p style="margin:0; font-size:14px;">🛡 Safety Score</p><h2 style="margin:5px 0;">{safe_val}%</h2><p style="margin:0; font-size:12px; color:#d1fae5;">From Verification</p></div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="stat-purple"><p style="margin:0; font-size:14px;">⚠️ Ghost Risk</p><h2 style="margin:5px 0;">{ghost_val}%</h2><p style="margin:0; font-size:12px; color:#ede9fe;">Risk Indicator</p></div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div class="stat-orange"><p style="margin:0; font-size:14px;">📋 Status</p><h2 style="margin:5px 0; font-size:20px;">{res.get("status", "Not Checked") if res else "Not Checked"}</h2><p style="margin:0; font-size:12px; color:#ffedd5;">Current Result</p></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Company Verification - MAIN, backend same
    st.markdown("""<div class="glass"><h3>🏢 Company Verification</h3><p style="color:#cbd5e1;">Enter a company name to verify its authenticity.</p></div>""", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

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
                    st.rerun()
                except Exception as e:
                    st.error("Verification could not be completed.")
                    st.error(str(e))

    # Result - 2 columns: Security Overview + Quick Links jaisa
    result = st.session_state.result
    if result:
        st.markdown("<br>", unsafe_allow_html=True)
        r1, r2 = st.columns([1.4, 1])
        with r1:
            st.markdown(f"""
            <div class="glass">
                <h3>Your Security Overview</h3>
                <div style="display:flex; gap:20px; align-items:center;">
                    <div style="text-align:center; border: 4px solid #22c55e; border-radius:50%; width:110px; height:110px; display:flex; flex-direction:column; justify-content:center;">
                        <span style="font-size:26px; font-weight:800;">{result.get("safety_score", 0)}%</span>
                        <span style="font-size:11px; color:#cbd5e1;">Safety Score</span>
                    </div>
                    <div>
                        <p>✅ &nbsp; Company: <b>{result.get("company", st.session_state.last_company)}</b></p>
                        <p>✅ &nbsp; Status: <b>{result.get("status", "Not Available")}</b></p>
                        <p>✅ &nbsp; Assessment: <b>{result.get("assessment_type", "Not Available")}</b></p>
                    </div>
                </div>
                <br>
                <h4>Verification Reasons</h4>
            </div>
            """, unsafe_allow_html=True)
            reasons = result.get("reasons", [])
            if reasons:
                for reason in reasons:
                    st.write("•", reason)
            else:
                st.info("No additional reasons available.")
            st.info(result.get("disclaimer", "This result is an indicative screening assessment."))
        with r2:
            st.markdown("""
            <div class="glass">
                <h3>⚡ Quick Links</h3>
                <p>✔ &nbsp; Company Verification</p>
                <p>✔ &nbsp; Ghost Company Detection</p>
                <p>✔ &nbsp; Risk Assessment</p>
                <p>✔ &nbsp; Safety Score Report</p>
                <br>
                <div style="background: linear-gradient(135deg, #7c3aed, #2563eb); border-radius:14px; padding:16px; text-align:center;">
                    <h3 style="margin:0;">Stay Alert,<br>Stay Safe!</h3>
                    <p style="font-size:13px; color:#e0e7ff;">Together for a safer digital world.</p>
                </div>
            </div>
            """, unsafe_allow_html=True)