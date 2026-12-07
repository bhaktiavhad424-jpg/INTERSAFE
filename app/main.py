import streamlit as st
import sys, os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from detector import check_company
from company_db import get_company
st.set_page_config(page_title='INTERSAFE | Corporate Verification', page_icon='🛡️', layout='wide')
st.markdown("<h1 style='margin-bottom:0;'>INTERSAFE</h1><p style='color:#666;'>Corporate Verification & Ghost Company Detection Platform</p>", unsafe_allow_html=True)
st.divider()
q = st.text_input('Company Name', placeholder='HDFC Bank Ltd')
if q:
    local = get_company(q)
    if local:
        c = local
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
        dirs = c.get('directors', [])
        if dirs and 'MCA Master Data' not in str(dirs) and 'Unknown' not in str(dirs):
            st.write('**Directors:**', ', '.join(dirs) if isinstance(dirs, list) else dirs)
        email = c.get('email','')
        if email and 'MCA Portal' not in email:
            st.write('**Registered Email:**', email)
    else:
        st.info('Record not found in Verified Database. Please verify CIN on MCA Portal - mca.gov.in')
        c = {'cin':''}
    if st.button('Generate Risk Assessment', type='primary'):
        r = check_company(q, str(c.get('cin','')) if local else '')
        # FIX: .get() use kiya - KeyError kabhi nahi aayega
        ghost = r.get('ghost_score', 20)
        safety = r.get('safety_score', 100 - ghost)
        st.divider(); st.subheader('Verification Result')
        a,b = st.columns([1,2])
        a.metric('Safety Score', f"{safety}% Safe")
        a.metric('Ghost Risk', f"{ghost} / 100")
        b.progress(safety/100)
        if safety>=80: b.success(f"{safety}% SAFE - Safe for engagement.")
        elif safety>=50: b.warning(f"{safety}% SAFE - Additional verification recommended.")
        else: b.error(f"{safety}% SAFE - High Risk. Do not proceed.")
        for x in r.get('reasons', []): st.write('-', x)
        report = f"INTERSAFE Report\nCompany: {q}\nSafety: {safety}% Safe\nRisk: {ghost}/100"
        st.download_button('Download Verification Report', report, file_name=f"{q}_Report.txt")
st.divider()
st.caption('INTERSAFE | Data: MCA / data.gov.in | © 2026')
