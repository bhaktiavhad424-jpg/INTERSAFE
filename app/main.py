import streamlit as st
from app.live_collector import live_collect

st.set_page_config(page_title="Job Safety Checker", page_icon="🛡️", layout="wide")

# --- TUMHARA PURANA CSS / DESIGN SAME HAI, KUCH CHANGE NAHI KIYA ---
st.markdown("""
<style>
.stApp { background-color: #0B0B14; color: white; }
input, textarea { background-color: #2A2A2A !important; color: white !important; }
</style>
""", unsafe_allow_html=True)

st.title("Job Safety Checker")
st.write("Job offer aaya hai? Company + Role daalo, hum batayenge safe hai ya scam.")

# ===== 1. JOB SOURCE - MULTIPLE CHOICE (NEW) =====
job_source = st.selectbox(
    "Job Kaha Se Mila? (Job Source)",
    ["【entity-Naukri.com¦canonical_name=Naukri】", "Job Hai App", "【entity-Indeed¦canonical_name=Indeed】", "LinkedIn", "【entity-WhatsApp¦canonical_name=WhatsApp】 / Telegram", "【entity-Instagram¦canonical_name=Instagram】 / 【entity-Facebook¦canonical_name=Facebook】", "Company Website", "Other / Pata Nahi"],
    index=0
)

# ===== 2. TUMHARA PURANA FORM SAME HAI =====
company_name = st.text_input("Company Name", placeholder="Company naam")
job_role = st.text_input("Job Role", placeholder="e.g. Data Entry, Work From Home")
salary_offer = st.text_input("Salary Offer (optional)", placeholder="e.g. 50,000 per month")

# ===== 3. CHECK BUTTON =====
if st.button("Check Job Safety", use_container_width=True):
    if not company_name.strip():
        st.warning("Company naam daalo pehle")
        st.stop()

    with st.spinner(f"{company_name} ka live verification ho raha hai... internet se check kar rahe hai..."):
        # AB DATABASE PE DEPEND NAHI - SIDHA WEB CRAWLER
        result = live_collect(company_name.strip(), job_source, job_role, salary_offer)

    # ===== RESULT - SCORE AB HAR BAAR ALAG AAYEGA =====
    st.divider()
    st.subheader(f"Result: {result['company']}")

    # Score colour - real ke liye green, fake ke liye red, doubt ke liye yellow
    if result['safe_score'] >= 70:
        st.success(f"✅ {result['status']} | Safe Score: {result['safe_score']}% | Risk: {result['risk_score']}%")
    elif result['safe_score'] >= 40:
        st.warning(f"⚠️ {result['status']} | Safe Score: {result['safe_score']}% | Risk: {result['risk_score']}%")
    else:
        st.error(f"🚨 {result['status']} | Safe Score: {result['safe_score']}% | Risk: {result['risk_score']}%")

    # Details - 4 tabs tumhare purane wale same
    tab1, tab2, tab3, tab4 = st.tabs(["Company Details", "Risk Analysis", "Official Links", "Feedback"])

    with tab1:
        st.write(f"**Company:** {result['company']}")
        st.write(f"**Status:** {result['status']}")
        st.write(f"**Job Source:** {job_source}")
        st.write(f"**Job Role:** {job_role if job_role else 'Nahi diya'}")
        st.write(f"**Salary Offer:** {salary_offer if salary_offer else 'Nahi diya'}")
        st.write(f"**Source:** {result['source']}")
        st.write(f"**Found Online:** {'Haan' if result['found_online'] else 'Nahi'}")

    with tab2:
        st.write(result['reason'])
        st.write(f"**Proof Score:** {result['proof_points']} / 100")
        st.write("**Red Flags:**")
        if result['red_flags']:
            for f in result['red_flags']:
                st.write(f"- {f}")
        else:
            st.write("- Koi bada red flag nahi mila")

    with tab3:
        if result['official_links']:
            for link in result['official_links']:
                st.markdown(f"- [Official Link]({link})")
        else:
            st.write("Koi official link nahi mila. Iska matlab company verified nahi hai.")

    with tab4:
        st.write("Agar tumhe is company se call / paise ki maang aayi hai to yaha comment karo, dusro ko bachao.")
        st.text_area("Apna Experience Likho", placeholder="Mujhe 【entity-WhatsApp¦canonical_name=WhatsApp】 pe offer aaya tha...")

# ===== RECENT ACTIVITY YAHAN THA - AB PURA HATA DIYA HAI =====
# Iske neeche kuch bhi add mat karna, dashboard yahi khatam hota hai