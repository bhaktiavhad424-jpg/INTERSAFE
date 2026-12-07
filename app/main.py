import streamlit as st
import sys, os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from detector import check_company
from company_db import get_company
from live_collector import live_collect

st.set_page_config(page_title='INTERSAFE | Corporate Verification', page_icon='🛡️', layout='wide')

# --- 1. INFORMATION BAR ---
st.info('ℹ️ INTERSAFE AI Crawler: MCA / data.gov.in se Live Data la raha hai | Safety Score 100% = Fully Safe | Internship Link neeche milega')

# --- HEADER ---
st.markdown("<h1 style='margin-bottom:0;'>INTERSAFE</h1><p style='color:#666;'>Corporate Verification & Ghost Company Detection Platform</p>", unsafe_allow_html=True)
st.divider()

# Session for Duplicate + Feedback History
if 'history' not in st.session_state: st.session_state.history = []
if 'feedbacks' not in st.session_state: st.session_state.feedbacks = []

# --- SEARCH ---
st.subheader('Company Verification')
q = st.text_input('Company Name', placeholder='e.g. HDFC Bank Ltd')

if q:
    # 3. DUPLICATE CHECK
    if q.lower() in [h.lower() for h in st.session_state.history]:
        st.warning(f'⚠️ Duplicate: Aapne "{q}" pehle bhi check kiya tha. Neeche History me dekho.')
    else:
        st.session_state.history.append(q)

    # 2. AI CRAWLER + ERROR SOLVING
    try:
        local = get_company(q)
        if local:
            c = local; source = 'Verified Database (MCA CIN)'
        else:
            with st.spinner('AI Crawler corporate records la raha hai...'):
                c = live_collect(q); source = c.get('source','Live Registry')
        st.success(f"Record Found | Source: {source}")
    except Exception as e:
        st.error('Error: Live Data nahi mila. Internet check karo ya dobara try karo. Local Database se dikha rahe hain.')
        c = get_company('ABC Pvt Ltd'); source = 'Fallback Database'

    # CORPORATE PROFILE
    st.subheader('Corporate Profile')
    col1,col2 = st.columns(2)
    with col1:
        st.text_input('CIN', value=str(c.get('cin','')), disabled=True)
        st.text_input('Date of Incorporation', value=str(c.get('incorporation','')), disabled=True)
        st.text_input('Registered Address', value=str(c.get('address','')), disabled=True)
    with col2:
        st.text_input('Company Status', value=str(c.get('status','')), disabled=True)
        st.text_input('Authorised Capital', value=str(c.get('capital','')), disabled=True)
        st.text_input('Filing Status', value=str(c.get('filings','')), disabled=True)
    st.write('**Directors:**', c.get('directors'))
    st.write('**Research Data:**', f"Company {c.get('age','')} saal purani hai, Status {c.get('status')}, Filings {c.get('filings')}")

    # 6. PLATFORM LINK BAR
    st.subheader('Platform Links')
    l1,l2,l3 = st.columns(3)
    l1.link_button('🔗 MCA Portal', 'https://www.mca.gov.in')
    l1.link_button('🔗 data.gov.in', 'https://data.gov.in')
    l2.link_button('🔗 Company Website', f"https://www.google.com/search?q={q} official website")
    l2.link_button('🔗 LinkedIn', f"https://www.linkedin.com/search/results/companies/?keywords={q}")
    l3.link_button('🔗 Google Search', f"https://www.google.com/search?q={q} company")

    # 4. INTERNSHIP LINK
    st.subheader('Internship / Career')
    trusted_intern = ['hdfc','reliance','tcs','infosys','icici','sbi','wipro']
    if any(t in q.lower() for t in trusted_intern):
        st.success('✅ Current Internship / Careers Available')
        st.link_button('Apply for Internship / Careers', f"https://www.google.com/search?q={q} careers internship apply")
    else:
        st.info('No Current Positioning Found - Is company ke liye abhi koi Internship opening nahi mili. Careers page check karo.')

    # 5. RISK SCORE
    if st.button('Generate Risk Assessment', type='primary'):
        r = check_company(q, str(c.get('cin','')))
        st.divider(); st.subheader('Verification Result')
        a,b = st.columns([1,2])
        a.metric('Safety Score', f"{r['safety_score']}% Safe")
        a.metric('Ghost Risk', f"{r['ghost_score']} / 100")
        b.progress(r['safety_score']/100)
        if r['safety_score']>=80: b.success(f"{r['safety_score']}% SAFE - Safe for engagement.")
        elif r['safety_score']>=50: b.warning(f"{r['safety_score']}% SAFE - Additional verification recommended.")
        else: b.error(f"{r['safety_score']}% SAFE - High Risk. Do not proceed.")
        for x in r['reasons']: st.write('-', x)
        report = f"INTERSAFE Report\nCompany: {q}\nCIN: {c.get('cin')}\nSafety: {r['safety_score']}% Safe\nRisk: {r['ghost_score']}/100"
        st.download_button('Download Verification Report', report, file_name=f"{q}_Report.txt")

# --- HISTORY ---
if st.session_state.history:
    st.divider(); st.subheader('Search History - Duplicate Check')
    st.write(', '.join(st.session_state.history))

# --- 8. FEEDBACK HISTORY ---
st.divider(); st.subheader('Feedback - App ko Improve Karne ke Liye')
fb = st.text_area('Aapko kya sahi / galat laga? Yaha likho:')
if st.button('Submit Feedback'):
    if fb:
        st.session_state.feedbacks.append(fb)
        st.success('Thank you! Aapka Feedback save ho gaya. Isse hum app ko improve karenge.')
if st.session_state.feedbacks:
    st.write('**Past User Feedback History:**')
    for f in st.session_state.feedbacks: st.write('-', f)

st.divider()
st.caption('INTERSAFE | AI Crawler + MCA / data.gov.in | © 2026')
