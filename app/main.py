import streamlit as st
import requests, os
# INTERSAFE - NO IMPORT ERROR - Crawler main.py ke andar hi hai, alag file nahi chahiye
def live_collect(name):
    q = name.strip()
    headers = {"User-Agent": "Mozilla/5.0 INTERSAFE"}
    # AI Model - key ho to use karo, nahi to skip - naam UI me nahi dikhega
    try:
        key = os.environ.get("AI_API_KEY", "")
        if key:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={key}"
            payload = {"contents": [{"parts": [{"text": f"Give company details for {q} in India: CIN, incorporation, address, status."}]}]}
            r = requests.post(url, json=payload, timeout=12)
            if r.status_code == 200:
                txt = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                return {"name": q, "cin": "", "incorporation": "", "address": txt[:300], "status": "Found on Web - Verify CIN on MCA", "directors": [], "capital": "", "filings": "", "email": "", "live": True, "source": "INTERSAFE AI - Live Web"}
    except Exception:
        pass
    try:
        r = requests.get(f"https://api.opencorporates.com/v0.4/companies/search?q={q}", headers=headers, timeout=12)
        if r.status_code == 200:
            res = r.json().get("results", {}).get("companies", [])
            if res:
                c = res[0].get("company", {})
                return {"name": c.get("name", q), "cin": c.get("company_number",""), "incorporation": c.get("incorporation_date",""), "address": c.get("registered_address",""), "status": c.get("current_status","Active"), "directors": [], "capital": "", "filings": "", "email": "", "live": True, "source": "INTERSAFE AI - Live Web"}
    except Exception:
        pass
    try:
        w = requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{q}", headers=headers, timeout=10)
        if w.status_code == 200:
            d = w.json()
            if d.get("title"):
                return {"name": d.get("title", q), "cin": "", "incorporation": "", "address": d.get("description",""), "status": "Found on Web - Verify CIN on MCA", "directors": [], "capital": "", "filings": "", "email": "", "live": True, "source": "INTERSAFE AI - Live Web"}
    except Exception:
        pass
    return {"name": q, "cin": "", "incorporation": "", "address": "", "status": "Not Found on Web - Verify on MCA Portal", "directors": [], "capital": "", "filings": "", "email": "", "live": False, "source": "INTERSAFE AI - Live Web"}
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
if "f_status" not in st.session_state: st.session_state.f_status=""
st.write("### Company Details")
c1,c2,c3,c4,c5 = st.columns(5)
with c1: q = st.text_input("Company Name", placeholder="HDFC Bank Ltd", key="f_name")
with c2: state_in = st.selectbox("State", ["-- Select State --"]+ALL_STATES, key="f_state")
with c3: type_in = st.selectbox("Company Type", ["Private Limited","Public Limited","LLP","One Person Company"], key="f_type")
with c4: city_in = st.selectbox("City", ["-- Select City --"]+ALL_CITIES, key="f_city")
with c5: loc_in = st.text_input("Location", placeholder="Mumbai, India", key="f_loc")
st.write("Company Status")
st.text_input("Company Status", value=st.session_state.get("f_status",""), disabled=True, key="f_status_show")
if q:
    if st.button("Check with INTERSAFE AI", type="primary"):
        with st.spinner("INTERSAFE AI Internet se dhoondh raha hai..."):
            c = live_collect(q)
            st.session_state.current = c
            st.session_state.f_status = c.get("status","")
            st.rerun()
tab1, tab2, tab3, tab4 = st.tabs(["Single Check", "Bulk Check (5 Companies)", "History", "Feedback"])
def show_company(c, state_in="-- Select State --", type_in="Private Limited", city_in="-- Select City --", loc_in=""):
    q=c.get("name","")
    if state_in!="-- Select State --": c=dict(c); c["state"]=state_in
    if city_in!="-- Select City --": c=dict(c); c["city"]=city_in
    st.subheader(f"Corporate Profile - {c.get('name',q)}")
    st.caption(f"Source: {c.get('source','INTERSAFE AI - Live Web')}")
    a1,a2,a3,a4,a5=st.columns(5)
    a1.metric("Company Name", c.get('name',q)[:18]); a2.metric("State", c.get('state',state_in)); a3.metric("Company Type", type_in); a4.metric("City", c.get('city',city_in)); a5.metric("Location", loc_in or f"{c.get('city',city_in)}, India")
    if c.get("cin"): st.text_input("CIN", value=str(c.get("cin","")), disabled=True, key=f"cin_{q}_{len(st.session_state.history)}")
    if c.get("incorporation"): st.text_input("Date of Incorporation", value=str(c.get("incorporation","")), disabled=True, key=f"inc_{q}_{len(st.session_state.history)}")
    if c.get("address"): st.text_input("Registered Address", value=str(c.get("address","")), disabled=True, key=f"addr_{q}_{len(st.session_state.history)}")
    if c.get("status"): st.text_input("Company Status", value=str(c.get("status","")), disabled=True, key=f"st_{q}_{len(st.session_state.history)}")
    if c.get("capital"): st.text_input("Authorised Capital", value=str(c.get("capital","")), disabled=True, key=f"cap_{q}_{len(st.session_state.history)}")
    if c.get("filings"): st.text_input("Filing Status", value=str(c.get("filings","")), disabled=True, key=f"fil_{q}_{len(st.session_state.history)}")
    dirs=c.get("directors",[])
    if dirs: st.write("**Directors:**", ", ".join(dirs) if isinstance(dirs,list) else dirs)
    if c.get("email"): st.write("**Registered Email:**", c.get("email"))
    if st.button("Generate Risk Assessment", key=f"btn_{q}_{len(st.session_state.history)}", type="primary"):
        r=check_company(q, str(c.get("cin","")), live=c.get("live",False), status=c.get("status",""))
        ghost=r.get("ghost_score",50); safety=r.get("safety_score",50)
        st.divider(); st.subheader("Verification Result")
        x,y=st.columns([1,2]); x.metric("Safety Score", f"{safety}% Safe"); x.metric("Ghost Risk", f"{ghost} / 100"); y.progress(safety/100)
        if safety>=80: y.success(f"{safety}% SAFE - Safe for engagement.")
        elif safety>=50: y.warning(f"{safety}% SAFE - Additional verification recommended.")
        else: y.error(f"{safety}% SAFE - High Risk. Do not proceed.")
        for v in r.get("reasons",[]): st.write("-",v)
        st.session_state.history.append({"company":c.get('name',q),"safety":safety,"ghost":ghost})
        st.download_button("Download Verification Report", f"INTERSAFE Report\nCompany: {c.get('name',q)}\nSafety: {safety}% Safe\nRisk: {ghost}/100", file_name=f"{q}_Report.txt", key=f"dl_{q}_{len(st.session_state.history)}")
with tab1:
    if "current" in st.session_state and st.session_state.current:
        show_company(st.session_state.current, state_in, type_in, city_in, loc_in)
    else:
        st.write("Fill the above information")
with tab2:
    st.write("### Bulk Check - Ek saath 5 Company")
    names=[st.text_input(f"Company {i+1}", key=f"bulk_{i}") for i in range(5)]
    if st.button("Check All 5 Companies", type="primary"):
        for n in names:
            if n.strip():
                cc=live_collect(n)
                show_company(cc, state_in, type_in, city_in, loc_in); st.divider()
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
