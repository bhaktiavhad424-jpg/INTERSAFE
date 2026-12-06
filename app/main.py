import streamlit as st
from detector import check_company
st.title('INTERSAFE - Ghost Company Detector')
name=st.text_input('Company Name / CIN')
if st.button('Check'):
    r=check_company(name)
    st.json(r)
