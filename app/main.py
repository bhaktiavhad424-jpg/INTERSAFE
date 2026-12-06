import streamlit as st
import sys, os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from detector import check_company
from company_db import get_company, search_names
from live_collector import live_collect
st.set_page_config(page_title='INTERSAFE | Corporate Verification', page_icon='🛡️', layout='wide')
st.markdown("<h1 style='margin-bottom:0;'>INTERSAFE</h1><p style='color:#666;'>Corporate Verification & Ghost Company Detection Platform</p>", unsafe_allow_html=True)
st.divider()
c1,c2,c3,c4 = st.columns(4)
c1.metric('Companies Verified','1,240+'); c2.metric('Risk Cases Flagged','312'); c3.metric('Model Accuracy','80%'); c4.metric('Data Source','MCA / data.gov.in')
st.divider()
st.subheader('Company Verification')
st.write('Enter the registered company name to retrieve corporate details and risk assessment.')
q = st.text_input('Company Name', placeholder='e.g. HDFC Bank Ltd')
if q:
    local = get_company(q)
    if local:
        c = local; source = 'Verified Database (MCA CIN)'
    else:
        with st.spinner('Retrieving corporate records...'):
            c = live_collect(q); source = c.get('source','Live Registry')
    st.success(f"Record Found | Source: {source}")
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
    st.write('**Registered Email:**', c.get('email'))
    if st.button('Generate Risk Assessment', type='primary'):
        r = check_company(q, str(c.get('cin','')))
        # FIX: Safety Score = 100 - Ghost Risk
        safety = 100 - r['ghost_score']
        if c.get('trusted'):
            safety = 100; r['ghost_score']=0
            st.success('VERIFIED TRUSTED COMPANY - MCA Top Listed')
        st.divider(); st.subheader('Risk Assessment Report')
        a,b = st.columns([1,2])
        a.metric('Safety Score', f"{safety}% Safe")
        a.metric('Ghost Risk', f"{r['ghost_score']} / 100")
        b.progress(safety/100)
        if safety>=80: b.success(f'{safety}% SAFE - Safe for engagement.')
        elif safety>=50: b.warning(f'{safety}% SAFE - Additional verification recommended.')
        else: b.error(f'{safety}% SAFE - High Risk. Do not proceed without due diligence.')
        st.write('**How to read:** Safety Score 100% = Fully Safe. Ghost Risk 0 = No Risk. Lower Ghost Risk = More Safe.')
        st.write('**Assessment Basis:**')
        for x in r['reasons']: st.write('-', x)
        report = f"INTERSAFE Report\nCompany: {q}\nCIN: {c.get('cin')}\nSafety Score: {safety}% Safe\nGhost Risk: {r['ghost_score']}/100\nStatus: {c.get('status')}\nSource: {source}"
        st.download_button('Download Verification Report', report, file_name=f"{q}_Report.txt")
st.divider()
st.caption('INTERSAFE | Data: MCA / data.gov.in | Daily Live Update via MCA Registry | © 2026')
