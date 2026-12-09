import streamlit as st

# ---------- PAGE CONFIG ----------
st.set_page_config(
    page_title="INTERSAFE | Ghost Company Detection",
    page_icon="🛡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- STEP 1 : PROFESSIONAL UI THEME ----------
st.markdown("""
<style>
    /* Main Background */
    .stApp {
        background: linear-gradient(180deg, #020617 0%, #0F172A 45%, #000000 100%);
        color: white;
    }
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #020617;
        border-right: 1px solid #1E293B;
    }
    [data-testid="stSidebar"] * {
        color: #E2E8F0 !important;
    }
    /* Top Header Card */
    .top-header {
        background: linear-gradient(90deg, #0EA5E9 0%, #1E3A8A 60%, #020617 100%);
        padding: 22px 26px;
        border-radius: 16px;
        border: 1px solid #38BDF8;
        margin-bottom: 18px;
    }
    .top-header h1 {
        font-size: 34px;
        margin: 0;
        letter-spacing: 1px;
    }
    .top-header p {
        margin: 4px 0 0 0;
        color: #E0F2FE;
        font-size: 15px;
    }
    /* Dashboard Cards */
    .metric-card {
        background: #0F172A;
        border: 1px solid #1E293B;
        border-radius: 14px;
        padding: 18px;
        text-align: center;
    }
    .metric-card h3 {
        font-size: 14px;
        color: #94A3B8;
        margin: 0;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .metric-card h2 {
        font-size: 32px;
        margin: 8px 0 0 0;
    }
    .green { color: #22C55E; }
    .yellow { color: #EAB308; }
    .red { color: #EF4444; }
    .blue { color: #38BDF8; }
    /* Buttons */
    .stButton > button {
        background: linear-gradient(90deg, #0284C7, #1D4ED8);
        color: white !important;
        border: none;
        border-radius: 10px;
        padding: 10px 22px;
        font-weight: 700;
        width: 100%;
    }
    .stButton > button:hover {
        background: linear-gradient(90deg, #0369A1, #1E40AF);
        color: white !important;
    }
    /* Input */
    .stTextInput > div > div > input {
        background: #020617 !important;
        color: white !important;
        border: 1px solid #334155 !important;
        border-radius: 10px !important;
    }
    /* Success / Error Box */
    .success-box {
        background: #052E16;
        border: 1px solid #22C55E;
        padding: 14px;
        border-radius: 12px;
    }
    .error-box {
        background: #450A0A;
        border: 1px solid #EF4444;
        padding: 14px;
        border-radius: 12px;
    }
    .info-box {
        background: #082F49;
        border: 1px solid #38BDF8;
        padding: 14px;
        border-radius: 12px;
    }
</style>
""", unsafe_allow_html=True)

# ---------- SIDEBAR NAVIGATION ----------
with st.sidebar:
    st.markdown("## 🛡 INTERSAFE")
    st.markdown("**AI-Based Ghost Company Detection**")
    st.markdown("---")
    menu = st.radio(
        "Navigation",
        ["🏠 Dashboard", "🔍 Company Search", "⚠️ Ghost Detection", "📄 Reports", "ℹ️ About"],
        label_visibility="collapsed"
    )
    st.markdown("---")
    st.markdown("**System Status**")
    st.success("● Live Verification Active")
    st.caption("Version: Pro 2.0 | Secure Mode ON")

# ---------- HEADER ----------
st.markdown("""
<div class="top-header">
    <h1>🛡 INTERSAFE</h1>
    <p>Corporate Verification & Ghost Company Detection Platform | Trusted • Verified • Secure</p>
</div>
""", unsafe_allow_html=True)

# ---------- DASHBOARD ----------
if menu == "🏠 Dashboard":
    st.subheader("📊 Verification Dashboard")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown('<div class="metric-card"><h3>Total Checked</h3><h2 class="blue">0</h2></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="metric-card"><h3>Genuine</h3><h2 class="green">0</h2></div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="metric-card"><h3>Suspicious</h3><h2 class="yellow">0</h2></div>', unsafe_allow_html=True)
    with c4:
        st.markdown('<div class="metric-card"><h3>High Risk</h3><h2 class="red">0</h2></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="info-box">👋 <b>Welcome to INTERSAFE Pro</b><br>Company ka naam likho, verify karo, aur evidence-based Risk Score pao. Fake result nahi dikhaya jayega.</div>', unsafe_allow_html=True)

    st.markdown("### 🕒 Recent Searches")
    st.info("Abhi koi search history nahi hai. Pehli company search karo, yaha history aayegi. - STEP 2 me isko database se connect karenge.")

# ---------- COMPANY SEARCH (UI ONLY - STEP 3 me engine lagega) ----------
elif menu == "🔍 Company Search":
    st.subheader("🔍 Company Search & Verification")
    company = st.text_input("Company Name", placeholder="Example: 【entity-HDFC Bank¦canonical_name=HDFC Bank】, Reliance Industries...")
    cin = st.text_input("CIN Number (Optional)", placeholder="Example: U65990MH1994PLC080618")

    if st.button("Verify Company →"):
        if not company.strip():
            st.markdown('<div class="error-box">❌ Pehle Company Name likho.</div>', unsafe_allow_html=True)
        else:
            with st.spinner("🔍 Live verification ho rahi hai... Please wait..."):
                import time
                time.sleep(1.5)
            st.markdown('<div class="info-box">ℹ️ STEP 1 complete hai. STEP 3 me yaha actual verification engine connect karenge.</div>', unsafe_allow_html=True)

elif menu == "⚠️ Ghost Detection":
    st.subheader("⚠️ Ghost Company Detection")
    st.markdown('<div class="info-box">STEP 4 me yaha Risk Score 0-100 + Evidence-based reasons aayenge.<br><b>0-30 Low | 31-60 Medium | 61-80 High | 81-100 Critical</b></div>', unsafe_allow_html=True)

elif menu == "📄 Reports":
    st.subheader("📄 Download Reports")
    st.markdown('<div class="info-box">STEP 8 me yaha PDF + CSV download button aayega.</div>', unsafe_allow_html=True)

else:
    st.subheader("ℹ️ About INTERSAFE")
    st.write("INTERSAFE ek AI-based platform hai jo company ko verify karta hai aur ghost / fake company ko evidence ke saath detect karta hai.")
    st.write("**Features:** MCA Verification • Risk Score • Ghost Detection • Reports • Admin Panel")

st.markdown("<br><center><small>© 2026 INTERSAFE | Secure Corporate Verification Platform</small></center>", unsafe_allow_html=True)