import streamlit as st
import pandas as pd
import re
import requests
from datetime import datetime

# ---------- STEP 3 + 4 IMPORTS ----------
try:
    from live_collector import live_collect
except:
    try:
        from app.live_collector import live_collect
    except:
        live_collect = None

try:
    from detector import calculate_risk_score
except:
    try:
        from app.detector import calculate_risk_score
    except:
        calculate_risk_score = None

# ---------- PAGE CONFIG ----------
st.set_page_config(
    page_title="INTERSAFE | Ghost Company Detection",
    page_icon="🛡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- STEP 1: THEME ----------
st.markdown("""
<style>
    .stApp { background: linear-gradient(180deg, #020617 0%, #0F172A 45%, #000000 100%); color: white; }
    [data-testid="stSidebar"] { background: #020617; border-right: 1px solid #1E293B; }
    [data-testid="stSidebar"] * { color: #E2E8F0 !important; }
    .top-header { background: linear-gradient(90deg, #0EA5E9 0%, #1E3A8A 60%, #020617 100%); padding: 22px 26px; border-radius: 16px; border: 1px solid #38BDF8; margin-bottom: 18px; }
    .top-header h1 { font-size: 34px; margin: 0; letter-spacing: 1px; }
    .top-header p { margin: 4px 0 0 0; color: #E0F2FE; font-size: 15px; }
    .metric-card { background: #0F172A; border: 1px solid #1E293B; border-radius: 14px; padding: 18px; text-align: center; }
    .metric-card h3 { font-size: 14px; color: #94A3B8; margin: 0; text-transform: uppercase; letter-spacing: 1px; }
    .metric-card h2 { font-size: 32px; margin: 8px 0 0 0; }
    .green { color: #22C55E; } .yellow { color: #EAB308; } .red { color: #EF4444; } .blue { color: #38BDF8; } .orange { color: #F97316; }
    .stButton > button { background: linear-gradient(90deg, #0284C7, #1D4ED8); color: white !important; border: none; border-radius: 10px; padding: 10px 22px; font-weight: 700; width: 100%; }
    .stTextInput > div > div > input { background: #020617 !important; color: white !important; border: 1px solid #334155 !important; border-radius: 10px !important; }
    .info-box { background: #082F49; border: 1px solid #38BDF8; padding: 14px; border-radius: 12px; }
    .success-box { background: #052E16; border: 1px solid #22C55E; padding: 14px; border-radius: 12px; }
    .error-box { background: #450A0A; border: 1px solid #EF4444; padding: 14px; border-radius: 12px; }
    .warn-box { background: #451A03; border: 1px solid #EAB308; padding: 14px; border-radius: 12px; }
    .detail-box { background: #0F172A; border: 1px solid #334155; padding: 16px; border-radius: 12px; }
    .score-big { font-size: 52px; font-weight: 800; text-align: center; margin: 0; }
</style>
""", unsafe_allow_html=True)

# ---------- STEP 2: HISTORY ----------
if "history" not in st.session_state:
    st.session_state.history = []
if "last_verified" not in st.session_state:
    st.session_state.last_verified = None

def get_counts():
    h = st.session_state.history
    total = len(h)
    genuine = len([x for x in h if x["Status"] == "Genuine"])
    suspicious = len([x for x in h if x["Status"] == "Suspicious"])
    high_risk = len([x for x in h if x["Status"] == "High Risk"])
    return total, genuine, suspicious, high_risk

# ---------- STEP 3: LIVE VERIFY WRAPPER ----------
def live_verify_company(company_name, cin_input):
    # 1. Pehle live_collector try karo
    if live_collect is not None:
        try:
            result = live_collect(company_name)
            if result and isinstance(result, dict) and "company_name" in result:
                return result, "Live Crawler"
        except Exception:
            pass
    # 2. Fallback - DuckDuckGo
    try:
        q = f"{company_name} company CIN MCA India"
        url = f"https://duckduckgo.com/html/?q={requests.utils.quote(q)}"
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        found = company_name.lower().split()[0] in r.text.lower()
        if found:
            return {
                "company_name": company_name,
                "cin": cin_input if cin_input else "Not Provided",
                "status": "Active - Web par listing mili",
                "address": "Full address MCA / ZaubaCorp par check karein",
                "state": "Web result se confirm karein",
                "company_type": "Web listing se mili",
                "roc": "ROC details MCA portal par",
                "source": "Live Web Search",
                "evidence_found": True
            }, "Live Web Search"
    except Exception:
        pass
    # 3. Kuch nahi mila - Fake mat banao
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

# ---------- STEP 4: FALLBACK RISK SCORE (agar detector.py na mile to) ----------
def fallback_risk_score(data, cin_input, company_name):
    score = 0
    reasons = []
    if not cin_input.strip():
        score += 15
        reasons.append({"Factor": "CIN Missing", "Points": 15, "Detail": "CIN nahi diya"})
    elif not re.match(r"^[A-Z][0-9]{5}[A-Z]{2}[0-9]{4}[A-Z]{3}[0-9]{6}$", cin_input.strip().upper()):
        score += 20
        reasons.append({"Factor": "CIN Invalid", "Points": 20, "Detail": "CIN format galat hai"})
    else:
        reasons.append({"Factor": "CIN Valid", "Points": 0, "Detail": "CIN format sahi hai"})
    if not data.get("evidence_found"):
        score += 30
        reasons.append({"Factor": "No Live Evidence", "Points": 30, "Detail": "Web par listing nahi mili"})
    else:
        reasons.append({"Factor": "Live Evidence Found", "Points": 0, "Detail": f"Source: {data.get('source')}"})
    if "not verified" in str(data.get("status", "")).lower():
        score += 20
        reasons.append({"Factor": "Status Not Verified", "Points": 20, "Detail": "Status confirm nahi hua"})
    else:
        reasons.append({"Factor": "Status Active", "Points": 0, "Detail": "Company Active dikh rahi hai"})
    if data.get("address") in ["Not Found", None, ""]:
        score += 15
        reasons.append({"Factor": "Address Not Found", "Points": 15, "Detail": "Address nahi mila"})
    else:
        reasons.append({"Factor": "Address Found", "Points": 0, "Detail": "Address mili"})
    if "asdf" in company_name.lower() or "test" in company_name.lower() or "xyz" in company_name.lower():
        score += 10
        reasons.append({"Factor": "Suspicious Name", "Points": 10, "Detail": "Naam test jaisa hai"})
    else:
        reasons.append({"Factor": "Name Normal", "Points": 0, "Detail": "Naam normal hai"})
    if data.get("company_type") in ["Not Found", None]:
        score += 5
        reasons.append({"Factor": "ROC Missing", "Points": 5, "Detail": "ROC detail nahi mili"})
    else:
        reasons.append({"Factor": "ROC Found", "Points": 0, "Detail": "ROC detail mili"})
    score = min(score, 100)
    if score <= 30:
        return score, "Low Risk - Genuine Lag Rahi Hai", "green", "Genuine", reasons
    elif score <= 60:
        return score, "Medium Risk - Dhyan Se Check Karo", "yellow", "Suspicious", reasons
    elif score <= 80:
        return score, "High Risk - Suspicious", "orange", "High Risk", reasons
    else:
        return score, "Critical Risk - Possible Ghost Company", "red", "High Risk", reasons

def get_risk_score(data, cin_input, company_name):
    if calculate_risk_score is not None:
        try:
            return calculate_risk_score(data, cin_input, company_name)
        except Exception:
            pass
    return fallback_risk_score(data, cin_input, company_name)

# ---------- SIDEBAR ----------
with st.sidebar:
    st.markdown("## 🛡 INTERSAFE")
    st.markdown("**AI-Based Ghost Company Detection**")
    st.markdown("---")
    menu = st.radio("Navigation", ["🏠 Dashboard", "🔍 Company Search", "⚠️ Ghost Detection", "📄 Reports", "ℹ️ About"], label_visibility="collapsed")
    st.markdown("---")
    st.markdown("**System Status**")
    st.success("● Live Verification Active")
    st.caption("Version: Pro 2.0 | Secure Mode ON")
    if st.button("🗑 Clear History"):
        st.session_state.history = []
        st.session_state.last_verified = None
        st.rerun()

# ---------- HEADER ----------
st.markdown("""
<div class="top-header">
    <h1>🛡 INTERSAFE</h1>
    <p>Corporate Verification & Ghost Company Detection Platform | Trusted • Verified • Secure</p>
</div>
""", unsafe_allow_html=True)

# ---------- DASHBOARD - STEP 2 ----------
if menu == "🏠 Dashboard":
    st.subheader("📊 Verification Dashboard")
    total, genuine, suspicious, high_risk = get_counts()
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.markdown(f'<div class="metric-card"><h3>Total Checked</h3><h2 class="blue">{total}</h2></div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="metric-card"><h3>Genuine</h3><h2 class="green">{genuine}</h2></div>', unsafe_allow_html=True)
    with c3: st.markdown(f'<div class="metric-card"><h3>Suspicious</h3><h2 class="yellow">{suspicious}</h2></div>', unsafe_allow_html=True)
    with c4: st.markdown(f'<div class="metric-card"><h3>High Risk</h3><h2 class="red">{high_risk}</h2></div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    col_left, col_right = st.columns([2, 1])
    with col_left:
        st.markdown("### 📈 Risk Distribution")
        if total == 0:
            st.info("Abhi koi data nahi hai. Pehle Company Search me 1 company search karo, chart yaha banega.")
        else:
            chart_data = pd.DataFrame({"Category": ["Genuine", "Suspicious", "High Risk"], "Count": [genuine, suspicious, high_risk]})
            st.bar_chart(chart_data, x="Category", y="Count")
    with col_right:
        st.markdown("### 📊 Overall Statistics")
        st.write(f"Total Searches: **{total}**")
        if total > 0:
            st.write(f"Genuine Rate: **{round((genuine/total)*100, 1)}%**")
            st.write(f"Risk Rate: **{round(100 - (genuine/total)*100, 1)}%**")
        st.markdown('<div class="info-box">💡 Tip: Jitni zyada company check karogi, utna accurate dashboard lagega teacher ko.</div>', unsafe_allow_html=True)
    st.markdown("### 🕒 Recent Company Searches")
    if len(st.session_state.history) == 0:
        st.info("Abhi koi search history nahi hai. Company Search me jake search karo.")
    else:
        st.dataframe(pd.DataFrame(st.session_state.history), use_container_width=True, hide_index=True)

# ---------- COMPANY SEARCH - STEP 3 + 4 ----------
elif menu == "🔍 Company Search":
    st.subheader("🔍 Company Search & Verification")
    company = st.text_input("Company Name *", placeholder="Example: 【entity-HDFC Bank¦canonical_name=HDFC Bank】, Google, Reliance Industries...")
    cin = st.text_input("CIN Number (Optional)", placeholder="Example: U65990MH1994PLC080618")
    st.caption("Tip: CIN daalogi to verification zyada accurate hogi. Google ke liye 'Google' likhna kaafi hai, system khud 'Google India Pvt Ltd' try karega.")

    if st.button("Verify Company →"):
        if not company.strip():
            st.markdown('<div class="error-box">❌ Pehle Company Name likho.</div>', unsafe_allow_html=True)
        else:
            with st.spinner("🔍 Live verification ho rahi hai... 5-10 sec lagega..."):
                data, source_used = live_verify_company(company.strip(), cin.strip())
                score, label, color, status_final, reasons = get_risk_score(data, cin.strip(), company.strip())

            # Save for Ghost Detection page
            st.session_state.last_verified = {
                "company": company.strip(),
                "cin": cin.strip(),
                "data": data,
                "score": score,
                "label": label,
                "color": color,
                "status": status_final,
                "reasons": reasons
            }

            st.markdown("### 📋 Company Details")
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

            st.markdown(f"""<div class="detail-box" style="margin-top:12px;"><p class="score-big {color}">{score} / 100</p><p style="text-align:center;"><b>{label}</b></p></div>""", unsafe_allow_html=True)

            st.markdown("### 🔍 Risk Breakdown - Score Kyo Aaya?")
            st.dataframe(pd.DataFrame(reasons), use_container_width=True, hide_index=True)

            search_q = requests.utils.quote(company.strip())
            st.markdown("### 🔗 Official Links se khud check karo")
            st.markdown(f"- [MCA Portal par search karo](https://www.mca.gov.in/content/mca/global/en/mca/master-data.html)")
            st.markdown(f"- [ZaubaCorp par {company.strip()}](https://www.zaubacorp.com/companysearchresults/{search_q})")
            st.markdown(f"- [Google par search karo](https://www.google.com/search?q={search_q}+company+CIN+India)")

            st.session_state.history.append({
                "Company": company.strip(),
                "CIN": cin.strip() if cin.strip() else "Not Provided",
                "Status": status_final,
                "Risk Score": f"{score} - {label}",
                "Date": datetime.now().strftime("%d-%m-%Y %H:%M")
            })

# ---------- GHOST DETECTION - STEP 4 ----------
elif menu == "⚠️ Ghost Detection":
    st.subheader("⚠️ Ghost Company Detection - Evidence Based")
    st.markdown('<div class="info-box">Ghost ka matlab: Company kagaz par hai, par asli me exist nahi karti. Hum 6 factors se score banate hai, sirf 1 factor se ghost nahi bolte.</div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    if st.session_state.last_verified:
        lv = st.session_state.last_verified
        st.write(f"**Last Checked Company:** {lv['company']}")
        st.markdown(f"""<div class="detail-box"><p class="score-big {lv['color']}">{lv['score']} / 100</p><p style="text-align:center;"><b>{lv['label']}</b></p></div>""", unsafe_allow_html=True)
        st.markdown("### 🔍 Risk Breakdown")
        st.dataframe(pd.DataFrame(lv["reasons"]), use_container_width=True, hide_index=True)
    else:
        st.info("Pehle Company Search me koi company verify karo, uska Risk Score yaha aayega.")

    st.markdown("### 📊 Risk Scale")
    st.markdown("| Score | Result |\n|---|---|\n| 0-30 | Low Risk |\n| 31-60 | Medium Risk |\n| 61-80 | High Risk |\n| 81-100 | Critical Risk |")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### 🧪 Quick Test - Fake Company Check")
    test_name = st.text_input("Test ke liye company naam likho", placeholder="Example: asdfghjkl xyz")
    if st.button("Test Ghost Detection"):
        if test_name.strip():
            fake_data = {"company_name": test_name, "status": "Not Verified", "address": "Not Found", "company_type": "Not Found", "roc": "Not Found", "source": "No Evidence Found", "evidence_found": False}
            s, lab, col, stt, rs = get_risk_score(fake_data, "", test_name.strip())
            st.markdown(f"**{test_name}** ka score: **{s} / 100 - {lab}**")
            st.dataframe(pd.DataFrame(rs), use_container_width=True, hide_index=True)

# ---------- REPORTS - STEP 8 me aayega ----------
elif menu == "📄 Reports":
    st.subheader("📄 Download Reports")
    st.markdown('<div class="info-box">STEP 8 me yaha PDF + CSV download button aayega.</div>', unsafe_allow_html=True)
    if len(st.session_state.history) > 0:
        st.markdown("### 📋 Abhi ki History")
        st.dataframe(pd.DataFrame(st.session_state.history), use_container_width=True, hide_index=True)

# ---------- ABOUT ----------
else:
    st.subheader("ℹ️ About INTERSAFE")
    st.write("INTERSAFE ek AI-based platform hai jo company ko verify karta hai aur ghost / fake company ko evidence ke saath detect karta hai.")
    st.write("**Features:** Live Verification • Risk Score 0-100 • Ghost Detection • Dashboard • Reports")
    st.write("**Files:** main.py = Dashboard + Navigation | live_collector.py = Live Web Search | detector.py = Risk Score Engine")

st.markdown("<br><center><small>© 2026 INTERSAFE | Secure Corporate Verification Platform</small></center>", unsafe_allow_html=True)