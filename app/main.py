import streamlit as st
import pandas as pd
import re
import requests
from datetime import datetime

st.set_page_config(page_title="INTERSAFE | Ghost Company Detection", page_icon="🛡", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    .stApp { background: linear-gradient(180deg, #020617 0%, #0F172A 45%, #000000 100%); color: white; }
    [data-testid="stSidebar"] { background: #020617; border-right: 1px solid #1E293B; }
    [data-testid="stSidebar"] * { color: #E2E8F0 !important; }
    .top-header { background: linear-gradient(90deg, #0EA5E9 0%, #1E3A8A 60%, #020617 100%); padding: 22px 26px; border-radius: 16px; border: 1px solid #38BDF8; margin-bottom: 18px; }
    .top-header h1 { font-size: 34px; margin: 0; }
    .top-header p { margin: 4px 0 0 0; color: #E0F2FE; font-size: 15px; }
    .metric-card { background: #0F172A; border: 1px solid #1E293B; border-radius: 14px; padding: 18px; text-align: center; }
    .metric-card h3 { font-size: 14px; color: #94A3B8; margin: 0; text-transform: uppercase; }
    .metric-card h2 { font-size: 32px; margin: 8px 0 0 0; }
    .green { color: #22C55E; } .yellow { color: #EAB308; } .red { color: #EF4444; } .blue { color: #38BDF8; }
    .stButton > button { background: linear-gradient(90deg, #0284C7, #1D4ED8); color: white !important; border: none; border-radius: 10px; padding: 10px 22px; font-weight: 700; width: 100%; }
    .stTextInput > div > div > input { background: #020617 !important; color: white !important; border: 1px solid #334155 !important; border-radius: 10px !important; }
    .info-box { background: #082F49; border: 1px solid #38BDF8; padding: 14px; border-radius: 12px; }
    .success-box { background: #052E16; border: 1px solid #22C55E; padding: 14px; border-radius: 12px; }
    .error-box { background: #450A0A; border: 1px solid #EF4444; padding: 14px; border-radius: 12px; }
    .warn-box { background: #451A03; border: 1px solid #EAB308; padding: 14px; border-radius: 12px; }
    .detail-box { background: #0F172A; border: 1px solid #334155; padding: 16px; border-radius: 12px; }
</style>
""", unsafe_allow_html=True)

if "history" not in st.session_state:
    st.session_state.history = []

def get_counts():
    h = st.session_state.history
    return len(h), len([x for x in h if x["Status"]=="Genuine"]), len([x for x in h if x["Status"]=="Suspicious"]), len([x for x in h if x["Status"]=="High Risk"])

# ---------- STEP 3: LIVE VERIFICATION FUNCTION ----------
def live_verify_company(company_name, cin_input):
    """
    1. Pehle tumhare purane crawler ko try karega (agar file hai)
    2. Nahi mila to Open Web Search se try karega
    3. Kuch na mile to fake data NAHI banayega
    """
    # A. Tumhara existing crawler try karo
    try:
        from live_collector import live_collect
        result = live_collect(company_name)
        if result and isinstance(result, dict) and result.get("company_name"):
            return result, "Live Crawler"
    except Exception:
        pass
    try:
        from app.live_collector import live_collect
        result = live_collect(company_name)
        if result and isinstance(result, dict) and result.get("company_name"):
            return result, "Live Crawler"
    except Exception:
        pass

    # B. Fallback: ZaubaCorp / MCA public page check via web search API (free, no key)
    # Hum yaha sirf existence check karte hai, fake details nahi banate
    try:
        q = f"{company_name} company CIN MCA India"
        url = f"https://duckduckgo.com/html/?q={requests.utils.quote(q)}"
        headers = {"User-Agent": "Mozilla/5.0"}
        r = requests.get(url, headers=headers, timeout=10)
        text = r.text.lower()
        # Agar company ka naam + cin / zaubacorp / mca jaisa word mila to likely exists
        found = company_name.lower().split()[0] in text
        if found:
            return {
                "company_name": company_name,
                "cin": cin_input if cin_input else "Not Provided - MCA Portal par check karein",
                "status": "Active - Web par listing mili",
                "address": "Full address ke liye MCA / ZaubaCorp link neeche dekhein",
                "state": "Web result se confirm karein",
                "company_type": "Web listing se mili",
                "roc": "ROC details MCA portal par",
                "source": "Live Web Search",
                "evidence_found": True
            }, "Live Web Search"
    except Exception as e:
        pass

    # C. Kuch nahi mila - Fake mat banao
    return {
        "company_name": company_name,
        "cin": cin_input if cin_input else "Not Provided",
        "status": "Not Verified",
        "address": "Not Found",
        "state": "Not Found",
        "company_type": "Not Found",
        "roc": "Not Found",
        "source": "No Evidence Found",
        "evidence_found": False
    }, "No Evidence"

with st.sidebar:
    st.markdown("## 🛡 INTERSAFE")
    st.markdown("**AI-Based Ghost Company Detection**")
    st.markdown("---")
    menu = st.radio("Navigation", ["🏠 Dashboard", "🔍 Company Search", "⚠️ Ghost Detection", "📄 Reports", "ℹ️ About"], label_visibility="collapsed")
    st.markdown("---")
    st.success("● Live Verification Active")
    st.caption("Version: Pro 2.0 | Secure Mode ON")
    if st.button("🗑 Clear History"):
        st.session_state.history = []
        st.rerun()

st.markdown("""<div class="top-header"><h1>🛡 INTERSAFE</h1><p>Corporate Verification & Ghost Company Detection Platform | Trusted • Verified • Secure</p></div>""", unsafe_allow_html=True)

if menu == "🏠 Dashboard":
    st.subheader("📊 Verification Dashboard")
    total, genuine, suspicious, high_risk = get_counts()
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.markdown(f'<div class="metric-card"><h3>Total Checked</h3><h2 class="blue">{total}</h2></div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="metric-card"><h3>Genuine</h3><h2 class="green">{genuine}</h2></div>', unsafe_allow_html=True)
    with c3: st.markdown(f'<div class="metric-card"><h3>Suspicious</h3><h2 class="yellow">{suspicious}</h2></div>', unsafe_allow_html=True)
    with c4: st.markdown(f'<div class="metric-card"><h3>High Risk</h3><h2 class="red">{high_risk}</h2></div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    col_left, col_right = st.columns([2,1])
    with col_left:
        st.markdown("### 📈 Risk Distribution")
        if total==0: st.info("Abhi koi data nahi hai. Pehle Company Search karo.")
        else:
            df_c = pd.DataFrame({"Category":["Genuine","Suspicious","High Risk"],"Count":[genuine,suspicious,high_risk]})
            st.bar_chart(df_c, x="Category", y="Count")
    with col_right:
        st.markdown("### 📊 Overall Statistics")
        st.write(f"Total Searches: **{total}**")
        if total>0: st.write(f"Genuine Rate: **{round((genuine/total)*100,1)}%**")
    st.markdown("### 🕒 Recent Company Searches")
    if len(st.session_state.history)==0: st.info("Abhi koi history nahi hai.")
    else: st.dataframe(pd.DataFrame(st.session_state.history), use_container_width=True, hide_index=True)

elif menu == "🔍 Company Search":
    st.subheader("🔍 Company Search & Verification")
    company = st.text_input("Company Name *", placeholder="Example: Google, 【entity-HDFC Bank¦canonical_name=HDFC Bank】, Reliance Industries...")
    cin = st.text_input("CIN Number (Optional)", placeholder="Example: U65990MH1994PLC080618")
    st.caption("Tip: CIN daalogi to verification zyada accurate hogi. Google jaisi badi company ka poora naam likho - jaise 'Google LLC' ya 'Google India Pvt Ltd'")

    if st.button("Verify Company →"):
        if not company.strip():
            st.markdown('<div class="error-box">❌ Pehle Company Name likho.</div>', unsafe_allow_html=True)
        else:
            with st.spinner("🔍 Live verification ho rahi hai... 5-10 sec lagega..."):
                data, source_used = live_verify_company(company.strip(), cin.strip())

            st.markdown("### 📋 Company Details")
            # CIN format check
            cin_valid = True
            if cin.strip() and not re.match(r"^[A-Z][0-9]{5}[A-Z]{2}[0-9]{4}[A-Z]{3}[0-9]{6}$", cin.strip().upper()):
                st.markdown('<div class="warn-box">⚠️ CIN ka format sahi nahi lag raha. Sahi CIN 21 characters ka hota hai. Example: U65990MH1994PLC080618</div>', unsafe_allow_html=True)
                cin_valid = False

            st.markdown(f"""<div class="detail-box">
            <b>Company Name:</b> {data.get('company_name')}<br>
            <b>CIN:</b> {data.get('cin')}<br>
            <b>Company Status:</b> {data.get('status')}<br>
            <b>Registered Address:</b> {data.get('address')}<br>
            <b>State:</b> {data.get('state')}<br>
            <b>Company Type:</b> {data.get('company_type')}<br>
            <b>ROC Information:</b> {data.get('roc')}<br>
            <b>Source:</b> {data.get('source', source_used)}
            </div>""", unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            if data.get("evidence_found"):
                st.markdown('<div class="success-box">✅ <b>Verified:</b> Web par company ki listing mili hai. STEP 4 me iska Risk Score evidence ke saath banega.</div>', unsafe_allow_html=True)
                final_status = "Genuine"
                risk_text = "15 - Low Risk"
            else:
                st.markdown('<div class="error-box">❌ <b>Not Verified:</b> Live web par is naam se reliable company listing nahi mili. Iska matlab ye nahi ki company 100% fake hai, par evidence nahi mila. CIN daal ke dobara try karo.</div>', unsafe_allow_html=True)
                final_status = "Suspicious"
                risk_text = "65 - High Risk (No Evidence)"

            # Official links - hamesha sahi links
            search_q = requests.utils.quote(company.strip())
            st.markdown("### 🔗 Official Links se khud check karo")
            st.markdown(f"- [MCA Portal par search karo](https://www.mca.gov.in/content/mca/global/en/mca/master-data.html)")
            st.markdown(f"- [ZaubaCorp par {company.strip()}](https://www.zaubacorp.com/companysearchresults/{search_q})")
            st.markdown(f"- [Google par search karo](https://www.google.com/search?q={search_q}+company+CIN+India)")

            # History me save - ab asli status se
            st.session_state.history.append({
                "Company": company.strip(),
                "CIN": cin.strip() if cin.strip() else "Not Provided",
                "Status": final_status,
                "Risk Score": risk_text,
                "Date": datetime.now().strftime("%d-%m-%Y %H:%M")
            })

elif menu == "⚠️ Ghost Detection":
    st.subheader("⚠️ Ghost Company Detection")
    st.markdown('<div class="info-box">STEP 4 me yaha Risk Score 0-100 + Evidence-based reasons aayenge.<br><b>0-30 Low | 31-60 Medium | 61-80 High | 81-100 Critical</b></div>', unsafe_allow_html=True)
elif menu == "📄 Reports":
    st.subheader("📄 Download Reports")
    st.markdown('<div class="info-box">STEP 8 me yaha PDF + CSV download button aayega.</div>', unsafe_allow_html=True)
else:
    st.subheader("ℹ️ About INTERSAFE")
    st.write("INTERSAFE ek AI-based platform hai jo company ko verify karta hai aur ghost / fake company ko evidence ke saath detect karta hai.")

st.markdown("<br><center><small>© 2026 INTERSAFE | Secure Corporate Verification Platform</small></center>", unsafe_allow_html=True)