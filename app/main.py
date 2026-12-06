import streamlit as st
import sys, os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from detector import check_company
from company_db import get_company, search_names
from live_collector import live_collect
st.set_page_config(page_title='INTERSAFE AI Live', page_icon='🤖', layout='wide')
st.markdown("<h1 style='text-align:center;'>🛡️ INTERSAFE <span style='color:#2E86FF;'>AI LIVE</span></h1><p style='text-align:center;'>Koi bhi Company puchho - AI Live Collector khud uski History le aayega</p>", unsafe_allow_html=True)
st.success('🤖 AI Live Auto-Collector ON hai - Ab 1 Lakh + Company ka data chahiye nahi, Live aayega')
q = st.text_input('🔍 Koi bhi Company ka Naam likho - jaise Reliance, TCS, Infosys, ya koi bhi')
if q:
    # Pehle Local DB me dekho
    local = get_company(q)
    if local:
        c = local; source = 'Local Fast DB'
    else:
        with st.spinner(f'🤖 AI Live Collector {q} ki history la raha hai... 5 sec wait karo'):
            c = live_collect(q); source = c['source']
    st.success(f'✅ Mil Gayi: {c.get("name", q)} | Source: {source}')
    col1,col2,col3 = st.columns(3)
    col1.text_input('CIN', value=str(c.get('cin','')), disabled=True)
    col2.text_input('Incorporation', value=str(c.get('incorporation','')), disabled=True)
    col3.text_input('Status', value=str(c.get('status','')), disabled=True)
    col1.text_input('Address', value=str(c.get('address','')), disabled=True)
    col2.text_input('Capital', value=str(c.get('capital','')), disabled=True)
    col3.text_input('Filings', value=str(c.get('filings','')), disabled=True)
    st.write('**Directors:**', c.get('directors'))
    st.write('**Email:**', c.get('email'))
    if st.button('🚀 Check Ghost Score', type='primary'):
        r = check_company(q, str(c.get('cin','')))
        st.metric('Ghost Score', f"{r['ghost_score']}/100")
        if r['ghost_score']<50: st.success(r['status'])
        elif r['ghost_score']<75: st.warning(r['status'])
        else: st.error(r['status'])
        for x in r['reasons']: st.write('-', x)
        report = f"INTERSAFE AI LIVE REPORT\nCompany: {q}\nCIN: {c.get('cin')}\nScore: {r['ghost_score']}/100\nStatus: {r['status']}\nSource: {source}"
        st.download_button('📥 Download AI Report', report, file_name=f"{q}_Report.txt")
else:
    st.info('Upar koi bhi company ka naam likho - jaise Reliance Industries Ltd')
st.caption('AI Live Auto-Collector | Source: OpenCorporates + MCA | Free & Legal Only')
