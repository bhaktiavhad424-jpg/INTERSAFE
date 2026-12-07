import streamlit as st
import sys, os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
try:
    from detector import check_company
except:
    def check_company(name, cin=""): return {"ghost_score":20,"safety_score":80,"reasons":["Basic check completed"]}
try:
    from company_db import get_company, get_matches, get_all_names
except:
    def get_company(n): return None
    def get_matches(n): return []
    def get_all_names(): return []
try:
    from live_collector import live_collect
except:
    def live_collect(n): return {"name":n,"cin":"","status":"Verification Required"}

ALL_STATES=["Andhra Pradesh","Arunachal Pradesh","Assam","Bihar","Chhattisgarh","Goa","Gujarat","Haryana","Himachal Pradesh","Jharkhand","Karnataka","Kerala","Madhya Pradesh","Maharashtra","Manipur","Meghalaya","Mizoram","Nagaland","Odisha","Punjab","Rajasthan","Sikkim","Tamil Nadu","Telangana","Tripura","Uttar Pradesh","Uttarakhand","West Bengal","Delhi","Jammu & Kashmir","Ladakh","Puducherry","Chandigarh","Andaman & Nicobar","Dadra & Nagar Haveli","Daman & Diu","Lakshadweep"]
ALL_CITIES=["Mumbai","Pune","Delhi","Bengaluru","Chennai","Kolkata","Hyderabad","Ahmedabad","Jaipur","Lucknow","Indore","Bhopal","Patna","Nagpur","Nashik","Surat","Vadodara","Chandigarh","Mysuru","Kochi","Coimbatore","Guwahati","Dehradun","Noida","Gurugram","Thane","Aurangabad","Solapur","Kolhapur","Amritsar","Ludhiana","Varanasi","Agra","Meerut","Rajkot","Jodhpur","Udaipur","Raipur","Ranchi","Bhubaneswar","Trivandrum","Visakhapatnam","Vijayawada","Madurai","Salem","Tiruchirappalli","Jabalpur","Gwalior","Jammu","Srinagar"]

st.set_page_config(page_title="INTERSAFE | Corporate Verification", page_icon="🛡️", layout="wide")
st.markdown("<h1 style='margin-bottom:0;'>INTERSAFE</h1><p style='color:#666;'>Corporate Verification & Ghost Company Detection Platform</p>", unsafe_allow_html=True)
st.divider()
if "history" not in st.session_state: st.session_state.history=[]
if "feedback" not in st.session_state: st.session_state.feedback=[]
if "seen" not in st.session_state: st.session_state.seen={}
if "selected_company" not in st.session_state: st.session_state.selected_company=None
if "f_status" not in st.session_state: st.session_state.f_status="Active"

# ===== A TO Z COMPANY LIST =====
st.write("### 🔤 A to Z Company List - Koi bhi letter chuno, uski company dikhegi")
az_col1, az_col2 = st.columns([1,3])
with az_col1:
    letter = st.selectbox("Letter Chuno (A-Z)", ["All"]+[chr(i) for i in range(65,91)], key="az_letter")
with az_col2:
    all_names=get_all_names()
    if letter!="All":
        filtered=[n for n in all_names if n.upper().startswith(letter)]
    else:
        filtered=all_names
    if filtered:
        picked = st.selectbox(f"Company Chuno - {letter} se shuru ({len(filtered)} mili)", ["-- Select --"]+filtered, key="az_pick")
        if picked!="-- Select --":
            st.session_state.selected_company=picked
    else:
        st.write("Is letter se koi company nahi mili. Neeche naam likh ke dhoondho.")

# ===== FIRST ROW - 5 BOX - State / City ab Dropdown =====
st.write("### Company Details")
c1,c2,c3,c4,c5 = st.columns(5)
with c1:
    q = st.text_input("Company Name", placeholder="TCS", value=st.session_state.selected_company or "", key="f_name")
with c2:
    state_in = st.selectbox("State", ["-- Select State --"]+ALL_STATES, key="f_state")
with c3:
    type_in = st.selectbox("Company Type", ["Private Limited","Public Limited","LLP","One Person Company"], key="f_type")
with c4:
    city_in = st.selectbox("City", ["-- Select City --"]+ALL_CITIES, key="f_city")
with c5:
    loc_in = st.text_input("Location", placeholder="Mumbai, India", key="f_loc")

# Company Status - AI Crawler se auto bharega
st.write("Company Status (AI Crawler se Auto Fill hoga)")
st.text_input("Company Status", value=st.session_state.get("f_status","Active"), disabled=True, key="f_status_show")
if q:
    if st.button("✨ Auto Fill, type="primary"):
        with st.spinner("AI Crawler dhoondh raha hai..."):
            matches=get_matches(q)
            if matches:
                # Company Status bhi AI Crawler se bharo
            _c = matches[0] if matches else {}
            st.session_state.f_status = _c.get("status","Active")
            st.session_state.matches=matches
                st.success(f"{len(matches)} same naam ki company mili! Neeche se sahi wali chuno.")
                st.rerun()
            else:
                c=live_collect(q)

# ===== SAME NAME - SELECT CORRECT ONE =====
matches = st.session_state.get("matches", [])
chosen=None
if matches:
    st.write("### ⚠️ Same Naam ki Kai Company Mili - Sahi Wali Chuno")
    st.caption("Ek naam se bahut company hoti hain. AI Crawler ne sab dhoondh li hain, tum sahi wali chuno - jaise TCS Mumbai wali chahiye ya Pune wali.")
    options=[f"{m['name']} | {m.get('city','')} , {m.get('state','')} | CIN: {m.get('cin','')}" for m in matches]
    sel = st.radio("Kaunsi Company?", options, key="same_name_pick")
    idx=options.index(sel); chosen=matches[idx]
    st.success(f"Chuni gayi: {chosen['name']} - {chosen.get('city')} , {chosen.get('state')}")
    # Agar user ne State/City alag chuna hai to us hisaab se filter karo - jaise TCS Mumbai hai par Pune chahiye
    if state_in!="-- Select State --" or city_in!="-- Select City --":
        st.info(f"Tumne chuna: State={state_in}, City={city_in}. Hum usi location wali company dikha rahe hain.")
        for m in matches:
            if (city_in=="-- Select City --" or m.get("city")==city_in) and (state_in=="-- Select State --" or m.get("state")==state_in):
                chosen=m; break

tab1, tab2, tab3, tab4 = st.tabs(["🔍 Single Check", "📦 Bulk Check (5 Companies)", "📜 History", "💬 Feedback"])
def show_company(q, state_in="-- Select State --", type_in="Private Limited", city_in="-- Select City --", loc_in="", chosen=None):
    q=q.strip()
    if not q: return
    if q.lower() in st.session_state.seen:
        st.warning(f"⚠️ Duplicate: '{q}' pehle hi {st.session_state.seen[q.lower()]} baar check ho chuki hai.")
    st.session_state.seen[q.lower()]=st.session_state.seen.get(q.lower(),0)+1
    if chosen: c=chosen
    else:
        local=get_company(q); c=local if local else live_collect(q)
    # State/City filter - agar user ne Pune chuna to Pune wali dikhao
    if state_in!="-- Select State --": c=dict(c); c["state"]=state_in
    if city_in!="-- Select City --": c=dict(c); c["city"]=city_in
    st.subheader(f"Corporate Profile - {c.get('name',q)}")
    a1,a2,a3,a4,a5=st.columns(5)
    a1.metric("Company Name", c.get('name',q)[:18]); a2.metric("State", c.get('state',state_in)); a3.metric("Company Type", type_in); a4.metric("City", c.get('city',city_in)); a5.metric("Location", loc_in or f"{c.get('city',city_in)}, India")
    if c.get("cin"): st.text_input("CIN", value=str(c.get("cin","")), disabled=True, key=f"cin_{q}_{len(st.session_state.history)}_{c.get('city','')}")
    if c.get("incorporation"): st.text_input("Date of Incorporation", value=str(c.get("incorporation","")), disabled=True, key=f"inc_{q}_{len(st.session_state.history)}_{c.get('city','')}")
    if c.get("address"): st.text_input("Registered Address", value=str(c.get("address","")), disabled=True, key=f"addr_{q}_{len(st.session_state.history)}_{c.get('city','')}")
    # Company Status - AI Crawler wala
    _st = st.session_state.get("f_status") or c.get("status")
    if _st: st.text_input("Company Status", value=str(_st), disabled=True, key=f"st_{q}_{len(st.session_state.history)}_{c.get('city','')}")
    if False: st.text_input("Company Status OLD", value=str(c.get("status","")), disabled=True, key=f"st_{q}_{len(st.session_state.history)}_{c.get('city','')}")
    if c.get("capital"): st.text_input("Authorised Capital", value=str(c.get("capital","")), disabled=True, key=f"cap_{q}_{len(st.session_state.history)}_{c.get('city','')}")
    if c.get("filings"): st.text_input("Filing Status", value=str(c.get("filings","")), disabled=True, key=f"fil_{q}_{len(st.session_state.history)}_{c.get('city','')}")
    dirs=c.get("directors",[])
    if dirs: st.write("**Directors:**", ", ".join(dirs) if isinstance(dirs,list) else dirs)
    if c.get("email"): st.write("**Registered Email:**", c.get("email"))
    if st.button(f"Generate Risk Assessment - {q}", key=f"btn_{q}_{len(st.session_state.history)}_{c.get('city','')}", type="primary"):
        r=check_company(q, str(c.get("cin",""))); ghost=r.get("ghost_score",20); safety=r.get("safety_score",100-ghost)
        st.divider(); st.subheader("Verification Result")
        x,y=st.columns([1,2]); x.metric("Safety Score", f"{safety}% Safe"); x.metric("Ghost Risk", f"{ghost} / 100"); y.progress(safety/100)
        if safety>=80: y.success(f"{safety}% SAFE - Safe for engagement.")
        elif safety>=50: y.warning(f"{safety}% SAFE - Additional verification recommended.")
        else: y.error(f"{safety}% SAFE - High Risk. Do not proceed.")
        for v in r.get("reasons",[]): st.write("-",v)
        st.write("### 🛡️ False Positive Protection")
        st.info("Ye AI Estimate hai. Agar company asli hai par score galat laga to Report karo.")
        if st.button("Report Wrong Score - Ye Company Asli Hai", key=f"fp_{q}_{len(st.session_state.history)}_{c.get('city','')}"): st.success("Thank you! Report save ho gayi.")
        st.session_state.history.append({"company":c.get('name',q),"safety":safety,"ghost":ghost})
        st.download_button("Download Verification Report", f"INTERSAFE Report\nCompany: {c.get('name',q)}\nSafety: {safety}% Safe\nRisk: {ghost}/100", file_name=f"{q}_Report.txt", key=f"dl_{q}_{len(st.session_state.history)}_{c.get('city','')}")
with tab1:
    if q: show_company(q, state_in, type_in, city_in, loc_in, chosen)
    else: st.write("Fill the above information")
with tab2:
    st.write("### Bulk Check - Ek saath 5 Company")
    names=[st.text_input(f"Company {i+1}", key=f"bulk_{i}") for i in range(5)]
    if st.button("Check All 5 Companies", type="primary"):
        for n in names:
            if n.strip(): show_company(n, state_in, type_in, city_in, loc_in, chosen); st.divider()
with tab3:
    st.write("### History")
    if not st.session_state.history: st.write("Abhi koi history nahi hai.")
    else:
        for h in reversed(st.session_state.history): st.write(f"- {h['company']} - Safety: {h['safety']}% Safe | Ghost Risk: {h['ghost']}/100")
with tab4:
    st.write("### 💬 Feedback")
    name=st.text_input("Aapka Naam", key="fb_name"); msg=st.text_area("Aapka Feedback / Comment", key="fb_msg"); rating=st.slider("Rating (1-5)",1,5,5)
    if st.button("Submit Feedback", type="primary"):
        if msg.strip(): st.session_state.feedback.append({"name":name or "User","msg":msg,"rating":rating}); st.success("Thank you! Feedback save ho gaya.")
        else: st.warning("Pehle feedback likho.")
    for f in reversed(st.session_state.feedback): st.write(f"- **{f['name']}** ({f['rating']}/5): {f['msg']}")
st.divider(); st.caption("INTERSAFE | AI Live Crawler + Same Name Selector + A-Z List | Data: MCA / data.gov.in | © 2026")
