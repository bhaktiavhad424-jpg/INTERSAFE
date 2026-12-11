import streamlit as st
import requests
import re
import urllib.parse

st.set_page_config(page_title="Job Safety Checker", page_icon="🛡️", layout="wide")

st.markdown("""
<style>
.stApp { background-color: #0B0B14; color: white; }
input, textarea { background-color: #2A2A2A !important; color: white !important; }
</style>
""", unsafe_allow_html=True)

# ===== LIVE CRAWLER - AB ISI FILE KE ANDAR HAI, ALAG FILE NAHI CHAHIYE =====
def live_collect(company_name, job_source="【entity-Naukri.com¦canonical_name=Naukri.com】", job_role="", salary_offer=""):
    q = company_name.strip()
    q_low = q.lower()
    headers = {"User-Agent": "Mozilla/5.0"}
    proof_points = 0
    red_flags = []
    official_links = []
    found_online = False

    try:
        url = f"https://html.duckduckgo.com/html/?q={q} company India MCA CIN official website"
        r = requests.get(url, headers=headers, timeout=12)
        html = r.text
        text_low = html.lower()
        mention_count = text_low.count(q_low)

        links = re.findall(r'result__a[^>]*href="([^"]+)"', html)
        clean = []
        for link in links:
            if "uddg=" in link:
                link = link.split("uddg=")[-1]
                link = urllib.parse.unquote(link)
            clean.append(link)

        for link in clean:
            if any(x in link for x in ["mca.gov.in", "zaubacorp.com", "linkedin.com/company", "naukri.com", "thecompanycheck", "crunchbase.com"]):
                if link not in official_links:
                    official_links.append(link)

        if mention_count >= 10:
            proof_points += 40
            found_online = True
        elif mention_count >= 4:
            proof_points += 25
            found_online = True
        elif mention_count >= 1:
            proof_points += 10
        else:
            red_flags.append("Company ka naam internet pe kahin nahi mila - ye sabse bada red flag hai")

        if any("mca.gov" in l for l in official_links):
            proof_points += 30
        if any("zaubacorp" in l or "thecompanycheck" in l for l in official_links):
            proof_points += 20
        if any("linkedin.com/company" in l for l in official_links):
            proof_points += 10
        if any("naukri.com" in l for l in official_links):
            proof_points += 5
        if not official_links:
            red_flags.append("Koi official MCA / Zauba / LinkedIn link nahi mila")

    except Exception as e:
        red_flags.append(f"Live check me error: {e}")
        proof_points = 0

    if job_source in [" 【entity-WhatsApp¦canonical_name=WhatsApp】 / Telegram", " Instagram / Facebook"]:
        proof_points -= 20
        red_flags.append(f"Offer {job_source} se aaya hai - isme scam ke chances zyada hote hai")
    elif job_source in [" 【entity-Naukri.com¦canonical_name=Naukri.com】", "LinkedIn", " 【entity-Indeed¦canonical_name=Indeed】", "Job Hai App"]:
        proof_points += 5
    elif job_source == "Other / Pata Nahi":
        proof_points -= 10
        red_flags.append("Job source pata nahi hai - verify kiye bina aage mat badho")

    if salary_offer:
        nums = re.findall(r'\d+', salary_offer.replace(",", ""))
        if nums:
            salary_num = int(nums[0])
            if job_role.lower() in ["data entry", "work from home", "typing", "part time"] and salary_num >= 40000:
                proof_points -= 25
                red_flags.append(f"Data Entry / Work From Home ke liye ₹{salary_num} salary bahut zyada hai - ye common scam pattern hai")

    proof_points = max(0, min(100, proof_points))
    safe_score = proof_points
    risk_score = 100 - safe_score

    if safe_score >= 70:
        status = "VERIFIED / SAFE LAG RAHI HAI"
        reason = f"{q} internet pe verified sources (MCA / Zauba / LinkedIn) me mili. Proof: {proof_points}/100. Fir bhi offer letter bina paise diye check karo."
    elif safe_score >= 40:
        status = "DOUBT HAI - SAVDHAN RAHO"
        reason = f"{q} internet pe thodi bahut mili, par pura proof nahi mila. Proof: {proof_points}/100. Paise / OTP / original document mat dena."
    else:
        status = "HIGH RISK / FAKE LAG RAHI HAI"
        reason = f"{q} internet pe verified company ke roop me nahi mili. Proof: {proof_points}/100. Ye ghost / fake company ho sakti hai. Paise mat dena."

    return {
        "company": q, "status": status, "safe_score": safe_score, "risk_score": risk_score,
        "proof_points": proof_points, "source": f"Live Web Crawler - {job_source}",
        "found_online": found_online, "official_links": official_links[:5],
        "red_flags": red_flags, "reason": reason
    }

# ===== UI - TUMHARA PURANA DESIGN SAME HAI =====
st.title("Job Safety Checker")
st.write("Job offer aaya hai? Company + Role daalo, hum batayenge safe hai ya scam.")

job_source = st.selectbox(
    "Job Kaha Se Mila? (Job Source)",
    [" 【entity-Naukri.com¦canonical_name=Naukri.com】", "Job Hai App", " 【entity-Indeed¦canonical_name=Indeed】", "LinkedIn", " 【entity-WhatsApp¦canonical_name=WhatsApp】 / Telegram", " Instagram / Facebook", "Company Website", "Other / Pata Nahi"],
    index=0
)

company_name = st.text_input("Company Name", placeholder="Company naam")
job_role = st.text_input("Job Role", placeholder="e.g. Data Entry, Work From Home")
salary_offer = st.text_input("Salary Offer (optional)", placeholder="e.g. 50,000 per month")

if st.button("Check Job Safety", use_container_width=True):
    if not company_name.strip():
        st.warning("Company naam daalo pehle")
        st.stop()

    with st.spinner(f"{company_name} ka live verification ho raha hai..."):
        result = live_collect(company_name.strip(), job_source, job_role, salary_offer)

    st.divider()
    st.subheader(f"Result: {result['company']}")

    if result['safe_score'] >= 70:
        st.success(f"✅ {result['status']} | Safe Score: {result['safe_score']}% | Risk: {result['risk_score']}%")
    elif result['safe_score'] >= 40:
        st.warning(f"⚠️ {result['status']} | Safe Score: {result['safe_score']}% | Risk: {result['risk_score']}%")
    else:
        st.error(f"🚨 {result['status']} | Safe Score: {result['safe_score']}% | Risk: {result['risk_score']}%")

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

# Recent Activity yahan tha - ab pura hata diya hai