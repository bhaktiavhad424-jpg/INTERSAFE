import streamlit as st
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from detector import check_company
st.set_page_config(page_title='INTERSAFE', page_icon='🛡️')
st.title('🛡️ INTERSAFE - Ghost Company Detector')
st.write('Internship / Job offer check karo - company real hai ya ghost?')
name=st.text_input('Company Name')
cin=st.text_input('CIN (optional - 21 digit)')
if st.button('Check Company'):
    r=check_company(name, cin)
    st.metric('Ghost Score', f"{r['ghost_score']}/100")
    if r['ghost_score'] < 50:
        st.success(r['status'])
    elif r['ghost_score'] < 75:
        st.warning(r['status'])
    else:
        st.error(r['status'])
    st.subheader('Reasons:')
    for x in r['reasons']:
        st.write('-', x)
st.caption('Data Source: MCA / data.gov.in - Free & Legal Only | Target Accuracy: 80%')
