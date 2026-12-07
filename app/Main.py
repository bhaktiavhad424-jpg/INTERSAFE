import streamlit as st
import sys, os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from detector import check_company
from company_db import get_company
from live_collector import live_collect

st.set_page_config(page_title='INTERSAFE | Corporate Verification', page_icon='🛡️', layout='wide')
st.markdown("<h1 style='margin-bottom:0;'>INTERSAFE</h1><p style='color:#666;'>Corporate Verification & Ghost Company Detection Platform</p>", unsafe_allow_html=True)
st.divider()
q = st.text_input('Company Name', placeholder='【entity-HDFC Bank Ltd¦canonical_name=HDFC Bank Ltd】')
if q:
    local = get_company(q)
    if local:
        c = local
        st.subheader('Corporate Profile')
        col1, col2 = st.columns(2)
        with col1:
            st.text_input('CIN', value=str(c.get('cin','')), disabled=True)
            st.text_input('Date of Incorporation', value=str(c.get('incorporation','')), disabled=True)
            st.text_input('Registered Address', value=str(c.get('address','')), disabled=True)
        with col2:
            st.text_input('Company Status', value=str(c.get('status','')), disabled=True)
            st.text_input('Authorised Capital', value=str(c.get('capital','')), disabled=True)
            st.text_input('Filing Status', value=str(c.get('filings','')), disabled=True)
        dirs = c.get('directors', [])
        if dirs and 'MCA Master Data' not in str(dirs):
            st.write('**Directors:**', ', '.join(dirs) if isinstance(dirs, list) else dirs)
    else:
        st.info('Record not found in Verified Database. Please verify CIN on MCA Portal - mca.gov.in')
        c = {'cin':''}
    if st.button('Generate Risk Assessment', type='primary'):
        r = check_company(q, str(c.get('cin','')) if local else '')
        st.divider()
        st.subheader('Verification Result')
        a,b = st.columns([1,2])
        a.metric('Safety Score', f"{r['safety_score']}% Safe")
        a.metric('Ghost Risk', f"{r['ghost_score']} / 100")
        b.progress(r['safety_score']/100)
        if r['safety_score']>=80:
            b.success(f"{r['safety_score']}% SAFE - Safe for engagement.")
        elif r['safety_score']>=50:
            b.warning(f"{r['safety_score']}% SAFE - Additional verification recommended.")
        else:
            b.error(f"{r['safety_score']}% SAFE - High Risk. Do not proceed.")
        for x in r['reasons']:
            st.write('-', x)
st.divider()
st.caption('INTERSAFE | Data: MCA / data.gov.in | © 2026')