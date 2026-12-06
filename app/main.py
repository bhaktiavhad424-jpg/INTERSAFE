import streamlit as st
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from detector import check_company
from company_db import get_company, search_names
st.set_page_config(page_title='INTERSAFE', page_icon='🛡️')
st.title('🛡️ INTERSAFE - Ghost Company Detector')
st.write('Company ka naam likho - poori history auto-fill ho jayegi')
q=st.text_input('Company Name likho (jaise ABC Pvt Ltd)')
names=search_names(q) if q else []
selected=st.selectbox('Company Select Karo (Auto-Fill)', ['-- Select --']+names) if names else None
if selected and selected!='-- Select --':
    c=get_company(selected)
    st.success(f"Auto-Filled: {selected}")
    col1,col2=st.columns(2)
    col1.text_input('CIN', value=c['cin'], disabled=True)
    col2.text_input('Incorporation Date', value=c['incorporation'], disabled=True)
    col1.text_input('Address', value=c['address'], disabled=True)
    col2.text_input('Status', value=c['status'], disabled=True)
    st.write('**Directors:**', ', '.join(c['directors']))
    st.write('**Capital:**', c['capital'])
    st.write('**Filings:**', c['filings'])
    st.write('**Email:**', c['email'])
    if st.button('Check Ghost Score'):
        r=check_company(selected, c['cin'])
        st.metric('Ghost Score', f"{r['ghost_score']}/100")
        if r['ghost_score']<50: st.success(r['status'])
        elif r['ghost_score']<75: st.warning(r['status'])
        else: st.error(r['status'])
        for x in r['reasons']: st.write('-', x)
else:
    st.info('Upar Company Name likho, jaise ABC Pvt Ltd, DEF Tech Pvt Ltd')
    name=st.text_input('Ya naya naam likho')
    cin=st.text_input('CIN (optional)')
    if st.button('Check Company'):
        r=check_company(name, cin)
        st.metric('Ghost Score', f"{r['ghost_score']}/100")
        st.write(r['status'])
st.caption('Data Source: MCA / data.gov.in - Free & Legal Only | Auto-Fill Demo Database')