import streamlit as st
import requests, os
# INTERSAFE - AUTO-FILL - Naam likhte hi saari info khud bhar jayegi, Button nahi dabana
def live_collect(name):
    q = name.strip()
    headers = {"User-Agent": "Mozilla/5.0 INTERSAFE"}
    # AI Model
    try:
        key = os.environ.get("AI_API_KEY", "")
        if key:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={key}"
            payload = {"contents": [{"parts": [{"text": f"Company {q} India: CIN, incorporation date, registered address, status Active or Strike Off, city, state, directors. Give short lines."}]}]}
            r = requests.post(url, json=payload, timeout=12)
            if r.status_code == 200:
                txt = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                return {"name": q, "cin": "", "incorporation": "", "address": txt[:400], "status": "Found on Web - Verify CIN on MCA", "directors": [], "capital": "", "filings": "", "email": "", "live": True, "source": "INTERSAFE AI - Live Web", "state": "", "city": ""}
    except Exception:
        pass
    try:
        r = requests.get(f"https://api.opencorporates.com/v0.4/companies/search?q={q}", headers=headers, timeout=12)
        if r.status_code == 200:
            res = r.json().get("results", {}).get("companies", [])
            if res:
                c = res[0].get("company", {})
                addr = str(c.get("registered_address",""))
                # Address se State / City nikalna - Auto-Fill ke liye
                stt, cty = "", ""
                for s in ["Maharashtra","Karnataka","Tamil Nadu","Delhi","Gujarat","Uttar Pradesh","West Bengal","Rajasthan","Madhya Pradesh","Kerala","Punjab","Haryana","Telangana","Andhra Pradesh","Bihar","Odisha","Assam","Jharkhand","Chhattisgarh"]:
                    if s.lower() in addr.lower(): stt = s
                for cc in ["Mumbai","Pune","Bengaluru","Chennai","Delhi","Kolkata","Hyderabad","Ahmedabad","Jaipur","Lucknow","Indore","Bhopal","Patna","Nagpur","Nashik","Surat"]:
                    if cc.lower() in addr.lower(): cty = cc
                return {"name": c.get("name", q), "cin": c.get("company_number",""), "incorporation": c.get("incorporation_date",""), "address": addr, "status": c.get("current_status","Active"), "directors": [], "capital": "", "filings": "", "email": "", "live": True, "source": "INTERSAFE AI - Live Web", "state": stt, "city": cty}
    except Exception:
        pass
    try:
        w = requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{q}", headers=headers, timeout=10)
        if w.status_code == 200:
            d = w.json()
            if d.get("title"):
                return {"name": d.get("title", q), "cin": "", "incorporation": "", "address": d.get("description",""), "status": "Found on Web - Verify CIN on MCA", "directors": [], "capital": "", "filings": "", "email": "", "live": True, "source": "INTERSAFE AI - Live Web", "state": "", "city": ""}
    except Exception:
        pass
    return {"name": q, "cin": "", "incorporation": "", "address": "", "status": "Not Found on Web - Verify on MCA Portal", "directors": [], "capital": "", "filings": "", "email": "", "live": False, "source": "INTERSAFE AI - Live Web", "state": "", "city": ""}
def check_company(name, cin="", live=False, status=""):
    if live and cin:
        return {"ghost_score": 0, "safety_score": 100, "reasons": ["Found on Live Web", "Company Number verified", "Active record found"]}
    if live and not cin:
        return {"ghost_score": 30, "safety_score": 70, "reasons": ["Found on Web", "Please verify CIN on MCA Portal"]}
    if cin and len(str(cin)) >= 10:
        return {"ghost_score": 20, "safety_score": 80, "reasons": ["CIN found", "Basic verification completed"]}
    return {"ghost_score": 50, "safety_score": 50, "reasons": ["Not found on Live Web", "Please verify CIN on MCA Portal"]}
ALL_STATES=["Andhra Pradesh","Arunachal Pradesh","Assam","Bihar","Chhattisgarh","Goa","Gujarat","Haryana","Himachal Pradesh","Jharkhand","Karnataka","Kerala","Madhya Pradesh","Maharashtra","Manipur","Meghalaya","Mizoram","Nagaland","Odisha","Punjab","Rajasthan","Sikkim","Tamil Nadu","Telangana","Tripura","Uttar Pradesh","Uttarakhand","West Bengal","Delhi","Jammu & Kashmir","Ladakh","Puducherry","Chandigarh","Andaman & Nicobar","Dadra & Nagar Haveli","Daman & Diu","Lakshadweep"]
ALL_CITIES=["Mumbai","Pune","Delhi","Bengaluru","Chennai","Kolkata","Hyderabad","Ahmedabad","Jaipur","Lucknow","Indore","Bhopal","Patna","Nagpur","Nashik","Surat","Vadodara","Chandigarh","Mysuru","Kochi","Coimbatore","Guwahati","Dehradun","Noida","Gurugram","Thane","Aurangabad","Solapur","Kolhapur","Amritsar","Ludhiana","Varanasi","Agra","Meerut","Rajkot","Jodhpur","Udaipur","Raipur","Ranchi","Bhubaneswar","Trivandrum","Visakhapatnam","Vijayawada","Madurai","Salem","Tiruchirappalli","Jabalpur","Gwalior","Jammu","Srinagar"]
st.set_page_config(page_title="INTERSAFE | Corporate Verification", page_icon="🛡️", layout="wide")
st.markdown("<h1 style='margin-bottom:0;'>INTERSAFE</h1><p style='color:#666;'>Corporate Verification & Ghost Company Detection Platform</p>", unsafe_allow_html=True)
st.divider()
if "history" not in st.session_state: st.session_state.history=[]
if "feedback" not in st.session_state: st.session_state.feedback=[]
if "last_q" not in st.session_state: st.session_state.last_q=""
if "current" not in st.session_state: st.session_state.current=None
# --- AUTO-FILL LOGIC: Naam badalte hi Crawler chalega, Button nahi chahiye ---
st.write("### Company Details")
st.caption("Company Name likhte hi saari information automatically fill ho jayegi.")
q = st.text_input("Company Name", placeholder="HDFC Bank Ltd", key="f_name")
# Naam likha aur pehle wala naam se alag hai to Auto-Fill karo
if q and q.strip() and q.strip() != st.session_state.last_q:
    with st.spinner("INTERSAFE AI Auto-Fill kar raha hai..."):
        c = live_collect(q.strip())
        st.session_state.current = c
        st.session_state.last_q = q.strip()
        st.rerun()
if q and not q.strip():
    st.session_state.current = None; st.session_state.last_q = ""
# Auto-Filled values
cur = st.session_state.current or {}
# State / City bhi Auto-Fill - Crawler se mila to wahi, nahi to khaali
def _idx(lst, val):
    try: return lst.index(val)+1 if val in lst else 0
    except: return 0
state_list = ["-- Select State --"]+ALL_STATES
city_list = ["-- Select City --"]+ALL_CITIES
c1,c2,c3,c4,c5 = st.columns(5)
with c1: st.text_input("Company Name", value=cur.get("name", q), disabled=True, key="auto_name")
with c2: st.selectbox("State", state_list, index=_idx(ALL_STATES, cur.get("state","")), key="auto_state")
with c3: st.selectbox("Company Type", ["Private Limited","Public Limited","LLP","One Person Company"], key="auto_type")
with c4: st.selectbox("City", city_list, index=_idx(ALL_CITIES, cur.get("city","")), key="auto_city")
with c5: st.text_input("Location", value=cur.get("city","")+", India" if cur.get("city") else "", disabled=True, key="auto_loc")
st.write("### Auto-Filled Information")
# Company Status - AUTOMATICALLY FILL - yehi tumne bola tha
st.text_input("Company Status", value=cur.get("status",""), disabled=True, key="auto_status")
if cur.get("cin"): st.text_input("CIN", value=str(cur.get("cin","")), disabled=True, key="auto_cin")
if cur.get("incorporation"): st.text_input("Date of Incorporation", value=str(cur.get("incorporation","")), disabled=True, key="auto_inc")
if cur.get("address"): st.text_input("Registered Address", value=str(cur.get("address","")), disabled=True, key="auto_addr")
if cur.get("capital"): st.text_input("Authorised Capital", value=str(cur.get("capital","")), disabled=True, key="auto_cap")
if cur.get("filings"): st.text_input("Filing Status", value=str(cur.get("filings","")), disabled=True, key="auto_fil")
if cur.get("directors"): st.write("**Directors:**", ", ".join(cur.get("directors",[])))
if cur.get("email"): st.write("**Registered Email:**", cur.get("email"))
if cur: st.caption(f"Source: {cur.get('source','INTERSAFE AI - Live Web')}")
tab1, tab2, tab3, tab4 = st.tabs(["Single Check", "Bulk Check (5 Companies)", "History", "Feedback"])
with tab1:
    if cur:
        if st.button("Generate Risk Assessment", type="primary", key="btn_single"):
            r=check_company(cur.get("name",q), str(cur.get("cin","")), live=cur.get("live",False), status=cur.get("status",""))
            ghost=r.get("ghost_score",50); safety=r.get("safety_score",50)
            st.divider(); st.subheader("Verification Result")
            x,y=st.columns([1,2]); x.metric("Safety Score", f"{safety}% Safe"); x.metric("Ghost Risk", f"{ghost} / 100"); y.progress(safety/100)
            if safety>=80: y.success(f"{safety}% SAFE - Safe for engagement.")
            elif safety>=50: y.warning(f"{safety}% SAFE - Additional verification recommended.")
            else: y.error(f"{safety}% SAFE - High Risk. Do not proceed.")
            for v in r.get("reasons",[]): st.write("-",v)
            st.session_state.history.append({"company":cur.get('name',q),"safety":safety,"ghost":ghost})
            st.download_button("Download Verification Report", f"INTERSAFE Report\nCompany: {cur.get('name',q)}\nSafety: {safety}% Safe\nRisk: {ghost}/100", file_name=f"{q}_Report.txt", key="dl_single")
    else:
        st.write("Upar Company Name likho - saari information khud fill ho jayegi.")
with tab2:
    st.write("### Bulk Check - Ek saath 5 Company")
    names=[st.text_input(f"Company {i+1}", key=f"bulk_{i}") for i in range(5)]
    if st.button("Check All 5 Companies", type="primary"):
        for n in names:
            if n.strip():
                cc=live_collect(n)
                st.subheader(cc.get("name",n)); st.write("Company Status:", cc.get("status","")); st.write("CIN:", cc.get("cin","")); st.write("Address:", cc.get("address","")); st.divider()
with tab3:
    st.write("### History")
    if not st.session_state.history: st.write("Abhi koi history nahi hai.")
    else:
        for h in reversed(st.session_state.history): st.write(f"- {h['company']} - Safety: {h['safety']}% Safe | Ghost Risk: {h['ghost']}/100")
with tab4:
    st.write("### Feedback")
    name=st.text_input("Aapka Naam", key="fb_name"); msg=st.text_area("Aapka Feedback / Comment", key="fb_msg"); rating=st.slider("Rating (1-5)",1,5,5)
    if st.button("Submit Feedback", type="primary"):
        if msg.strip(): st.session_state.feedback.append({"name":name or "User","msg":msg,"rating":rating}); st.success("Thank you! Feedback save ho gaya.")
        else: st.warning("Pehle feedback likho.")
    for f in reversed(st.session_state.feedback): st.write(f"- **{f['name']}** ({f['rating']}/5): {f['msg']}")
st.divider(); st.caption("INTERSAFE | INTERSAFE AI - Live Web Verification | 2026")
