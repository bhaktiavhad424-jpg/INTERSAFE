
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="GhostGuard AI",
    page_icon="🛡️",
    layout="wide"
)

# ---------------- THEME ----------------

if "theme" not in st.session_state:
    st.session_state.theme = "Dark"

with st.sidebar:
    st.title("🛡️ GhostGuard AI")
    st.caption("Internship Safety Platform")

    st.session_state.theme = st.radio(
        "Choose Theme",
        ["Dark", "Light"],
        horizontal=True,
        index=0 if st.session_state.theme == "Dark" else 1
    )

    st.divider()
    page = st.radio(
        "NAVIGATION",
        ["Home", "Company Checker", "Dashboard", "About"]
    )

dark = st.session_state.theme == "Dark"

# ---------------- CSS ----------------

bg = "#0b1020" if dark else "#f1f4ff"
panel = "rgba(255,255,255,0.08)" if dark else "rgba(255,255,255,0.65)"
text = "#f8f9ff" if dark else "#20243a"
muted = "#a8b0c8" if dark else "#69718a"
border = "rgba(255,255,255,0.15)" if dark else "rgba(100,110,180,0.15)"

st.markdown(f"""
<style>
.stApp {{
    background:
    radial-gradient(circle at 10% 10%, #7661d455, transparent 35%),
    radial-gradient(circle at 90% 80%, #358de944, transparent 35%),
    {bg};
    color: {text};
}}

[data-testid="stSidebar"] {{
    background: {panel};
    backdrop-filter: blur(20px);
    border-right: 1px solid {border};
}}

h1, h2, h3, p, label, span {{
    color: {text};
}}

.glass {{
    background: {panel};
    backdrop-filter: blur(20px);
    border: 1px solid {border};
    border-radius: 22px;
    padding: 26px;
    margin-bottom: 20px;
    box-shadow: 0 8px 35px rgba(0,0,0,0.12);
}}

.hero-title {{
    font-size: 54px;
    font-weight: 800;
    line-height: 1.15;
    background: linear-gradient(90deg,#a78bfa,#60a5fa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}}

.small-text {{
    color: {muted};
    font-size: 15px;
}}

.stButton > button {{
    border: 0;
    border-radius: 12px;
    background: linear-gradient(90deg,#8065ee,#4b8df5);
    color: white;
    font-weight: 700;
    padding: 12px 22px;
    width: 100%;
}}

.stTextInput input, .stTextArea textarea {{
    border-radius: 12px;
}}

div[data-testid="stMetric"] {{
    background: {panel};
    border: 1px solid {border};
    padding: 20px;
    border-radius: 18px;
}}
</style>
""", unsafe_allow_html=True)

# ---------------- HOME ----------------

if page == "Home":

    st.markdown(
        '<div class="glass">'
        '<div class="hero-title">Stop falling for<br>fake internships.</div>'
        '<p class="small-text">Your intelligent internship safety companion. '
        'Evaluate companies before investing your time.</p>'
        '</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown(
            '<div class="glass"><h2>🔍</h2>'
            '<h3>Company Analysis</h3>'
            '<p>Review company information.</p></div>',
            unsafe_allow_html=True
        )

    with c2:
        st.markdown(
            '<div class="glass"><h2>🤖</h2>'
            '<h3>Risk Detection</h3>'
            '<p>Identify potential warning signs.</p></div>',
            unsafe_allow_html=True
        )

    with c3:
        st.markdown(
            '<div class="glass"><h2>🛡️</h2>'
            '<h3>Student Protection</h3>'
            '<p>Make informed internship decisions.</p></div>',
            unsafe_allow_html=True
        )

    st.markdown("### Ready to check an internship?")
    if st.button("Check a Company →"):
        st.session_state.page = "Company Checker"
        st.rerun()

# ---------------- COMPANY CHECKER ----------------

elif page == "Company Checker":

    st.title("🔎 Company Risk Checker")
    st.write("Enter the internship details to evaluate the opportunity.")

    with st.form("company_form"):

        company = st.text_input("Company Name")
        instagram = st.text_input("Instagram Handle")
        website = st.text_input("Company Website")
        stipend = st.selectbox(
            "Internship Stipend",
            ["Paid", "Unpaid", "Performance Based", "Not Mentioned"]
        )
        hours = st.selectbox(
            "Daily Working Hours",
            ["2-4 Hours", "4-6 Hours", "6-8 Hours", "More than 8 Hours"]
        )
        fees = st.selectbox(
            "Registration Fees",
            ["No Fees", "Fees Required", "Not Mentioned"]
        )
        description = st.text_area("Job Description")

        submitted = st.form_submit_button("Analyze Internship")

    if submitted:

        if not company.strip():
            st.error("Please enter a company name.")

        else:
            st.session_state.last_company = company

            # Demo only: replace with your actual Python detector.
            st.warning(
                "Demo interface only. Connect your existing detection "
                "algorithm before displaying a real risk assessment."
            )

            st.info(
                "Company details received. Your existing analysis "
                "function should process these inputs here."
            )

# ---------------- DASHBOARD ----------------

elif page == "Dashboard":

    st.title("📊 Analytics Dashboard")
    st.write("Your internship safety overview.")

    c1, c2, c3 = st.columns(3)

    c1.metric("Companies Checked", "0")
    c2.metric("High Risk", "0")
    c3.metric("Low Risk", "0")

    st.markdown(
        '<div class="glass"><h3>Recent Activity</h3>'
        '<p class="small-text">Your company analysis history '
        'will appear here after connecting the database.</p></div>',
        unsafe_allow_html=True
    )

# ---------------- ABOUT ----------------

elif page == "About":

    st.title("About GhostGuard AI")

    st.markdown("""
    <div class="glass">
    <h2>Protecting students from internship exploitation.</h2>
    <p>GhostGuard AI is a student-focused project designed to
    help evaluate internship opportunities and identify
    potentially suspicious company practices.</p>
    <h3>Our Mission</h3>
    <p>Help students make safer and more informed career decisions.</p>
    </div>
    """, unsafe_allow_html=True)

st.divider()
st.caption("GhostGuard AI | Internship Safety & Awareness Platform")
