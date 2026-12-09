import streamlit as st
from detector import check_company

st.set_page_config(
    page_title="INTERSAFE",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CUSTOM CSS
st.markdown("""
<style>

.stApp {
    background-color: #0B1120;
    color: white;
}

[data-testid="stSidebar"] {
    background-color: #111827;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

.main-title {
    font-size: 36px;
    font-weight: bold;
    color: #00BFA6;
}

.subtitle {
    color: #94A3B8;
    font-size: 15px;
}

.card {
    background-color: #172338;
    padding: 22px;
    border-radius: 12px;
    border: 1px solid #26364F;
}

.card h3 {
    color: #94A3B8;
    font-size: 15px;
}

.card h1 {
    color: #00BFA6;
}

.stButton > button {
    background-color: #00BFA6;
    color: white;
    border-radius: 8px;
    border: none;
    font-weight: bold;
}

</style>
""", unsafe_allow_html=True)


# SIDEBAR
with st.sidebar:

    st.markdown("# 🛡️ INTERSAFE")
    st.caption("Smart Company Verification Platform")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "🏠 Dashboard",
            "🔍 Company Verification",
            "👻 Ghost Detection",
            "💼 Job Opportunities",
            "📄 Upload CV",
            "📋 My Applications",
            "👤 My Profile",
            "⚙️ Settings"
        ]
    )

    st.divider()

    st.caption("INTERSAFE v2.0")


# HEADER
st.markdown(
    '<div class="main-title">INTERSAFE</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">AI-Based Ghost Company Detection & Job Platform</div>',
    unsafe_allow_html=True
)

st.divider()


# DASHBOARD
if page == "🏠 Dashboard":

    st.subheader("Welcome to INTERSAFE 👋")

    st.write("Your cybersecurity and career opportunity dashboard.")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric("Companies Checked", "0")

    with c2:
        st.metric("Genuine Companies", "0")

    with c3:
        st.metric("Suspicious Companies", "0")

    with c4:
        st.metric("Job Opportunities", "0")

    st.divider()

    st.subheader("Quick Actions")

    col1, col2 = st.columns(2)

    with col1:
        st.info("🔍 Verify a company")

    with col2:
        st.info("💼 Explore job opportunities")

    st.success("INTERSAFE dashboard is ready.")


# COMPANY VERIFICATION
elif page == "🔍 Company Verification":

    st.subheader("🔍 Company Verification")

    name = st.text_input(
        "Company Name or CIN",
        placeholder="Enter company name or CIN"
    )

    if st.button("Verify Company"):

        if not name.strip():
            st.error("Please enter company details.")

        else:
            try:
                result = check_company(name)

                st.subheader("Verification Result")

                st.write("Company:", result.get("company", name))

                st.write("Status:", result.get("status"))

                score = result.get(
                    "ghost_score",
                    result.get("score")
                )

                if score is not None:
                    st.metric("Ghost Risk Score", score)
                else:
                    st.warning("Risk score is not available.")

                for reason in result.get("reasons", []):
                    st.write("•", reason)

            except Exception as e:
                st.error(f"Verification error: {e}")


# GHOST DETECTION
elif page == "👻 Ghost Detection":

    st.subheader("👻 Ghost Company Detection")

    st.write(
        "Analyze company information to identify "
        "potentially suspicious business patterns."
    )

    st.warning(
        "Detection results are preliminary until "
        "actual company records and evidence are verified."
    )

    company = st.text_input("Enter Company Name")

    if st.button("Analyze Company"):

        if company.strip():

            try:
                result = check_company(company)

                st.json(result)

            except Exception as e:
                st.error(str(e))

        else:
            st.error("Enter a company name.")


# JOB OPPORTUNITIES
elif page == "💼 Job Opportunities":

    st.subheader("💼 Job Opportunities")

    st.write("Find internships and career opportunities.")

    search = st.text_input(
        "Search Jobs",
        placeholder="Cybersecurity, Python, SOC Analyst..."
    )

    category = st.selectbox(
        "Job Category",
        [
            "All Categories",
            "Cybersecurity",
            "Python Developer",
            "Data Analyst",
            "AI / ML",
            "Web Developer"
        ]
    )

    job_type = st.selectbox(
        "Job Type",
        [
            "All",
            "Internship",
            "Full Time",
            "Part Time",
            "Remote"
        ]
    )

    st.info(
        "Job listings will appear here after connecting "
        "a verified job database or job API."
    )


# CV UPLOAD
elif page == "📄 Upload CV":

    st.subheader("📄 Upload Your Resume")

    st.write("Upload your resume for future job applications.")

    uploaded_file = st.file_uploader(
        "Choose your CV",
        type=["pdf", "docx"]
    )

    if uploaded_file:

        st.success(
            f"Selected file: {uploaded_file.name}"
        )

        st.write(
            "File size:",
            round(uploaded_file.size / 1024, 2),
            "KB"
        )

        st.warning(
            "Permanent CV storage will be enabled "
            "after database integration."
        )


# APPLICATIONS
elif page == "📋 My Applications":

    st.subheader("📋 My Job Applications")

    st.info(
        "Your applied jobs and application statuses "
        "will appear here after database integration."
    )


# PROFILE
elif page == "👤 My Profile":

    st.subheader("👤 My Profile")

    name = st.text_input("Full Name")

    email = st.text_input("Email Address")

    skills = st.text_area("Your Skills")

    education = st.text_input("Education")

    if st.button("Save Profile"):

        st.warning(
            "Profile database integration is pending."
        )


# SETTINGS
elif page == "⚙️ Settings":

    st.subheader("⚙️ Settings")

    st.write("Application Settings")

    st.selectbox(
        "Theme",
        ["Dark Cybersecurity Theme"]
    )

    st.info("More settings will be added later.")


# FOOTER
st.divider()

st.caption(
    "© 2026 INTERSAFE | AI-Based Company Verification Platform"
)