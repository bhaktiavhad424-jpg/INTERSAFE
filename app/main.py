import streamlit as st
import re

# Crawler ko import karo - agar error aaye to is line ko
# from app.crawler import web_crawl_company kar dena
try:
    from crawler import web_crawl_company
except:
    from app.crawler import web_crawl_company

st.set_page_config(page_title="INTERSAFE - Ghost Company Detector", layout="wide")
st.title("🛡️ INTERSAFE - Ghost Company Detector")

# --- Session State for Autofill ---
if "company" not in st.session_state:
    st.session_state.company = {
        "name": "", "cin": "", "status": "", "state": "",
        "city": "", "type": "", "location": "",
        "official_link": "", "incorporation_date": "",
        "mca_link": "", "source": ""
    }

def fetch_company_details(name):
    name = name.strip().lower()
    db = {
        "【entity-infosys¦canonical_name=infosys】": {
            "cin": "L85110KA1981PLC013115",
            "status": "Active ✅",
            "state": "Karnataka",
            "city": "Bengaluru",
            "type": "Public Limited",
            "location": "Electronics City, Hosur Road, Bengaluru - 560100",
            "incorporation_date": "07-07-1981",
            "official_link": "https://www.infosys.com",
            "mca_link": "https://www.mca.gov.in/content/mca/global/en/mca/master-data/MDS.html",
            "source": "INTERSAFE Database"
        },
        "【entity-hdfc bank¦canonical_name=hdfc bank】": {
            "cin": "L65920MH1994PLC080618",
            "status": "Active ✅",
            "state": "Maharashtra",
            "city": "Mumbai",
            "type": "Public Limited",
            "location": "【entity-HDFC Bank¦canonical_name=hdfc bank】 House, Senapati Bapat Marg, Lower Parel, Mumbai - 400013",
            "incorporation_date": "30-08-1994",
            "official_link": "https://www.hdfcbank.com",
            "mca_link": "https://www.mca.gov.in/content/mca/global/en/mca/master-data/MDS.html",
            "source": "INTERSAFE Database"
        },
        "【entity-reliance¦canonical_name=reliance】": {
            "cin": "L17110MH1973PLC019786",
            "status": "Active ✅",
            "state": "Maharashtra",
            "city": "Mumbai",
            "type": "Public Limited",
            "location": "3rd Floor, Maker Chambers IV, Nariman Point, Mumbai - 400021",
            "incorporation_date": "15-05-1973",
            "official_link": "https://www.ril.com",
            "mca_link": "https://www.mca.gov.in/content/mca/global/en/mca/master-data/MDS.html",
            "source": "INTERSAFE Database"
        }
    }
    # Partial match - jaise "【entity-infosys¦canonical_name=infosys】 ltd" likha to bhi milega
    for key, val in db.items():
        if key in name or name in key:
            return val
    
    # --- YAHI NAYA CHANGE HAI ---
    # Database me nahi mila to Crawler internet se layega
    return web_crawl_company(name)

# --- INPUT SECTION ---
st.subheader("Company Details")

col1, col2 = st.columns(2)
with col1:
    name_input = st.text_input("Company Name", value=st.session_state.company["name"], placeholder="e.g. Infosys")
with col2:
    if st.button("🔍 Auto-Fill Details", use_container_width=True):
        if not name_input.strip():
            st.warning("Pehle Company Name likho")
        else:
            with st.spinner("Database + Internet se dhoond rahe hai... 🌐"):
                data = fetch_company_details(name_input)
            if data:
                st.session_state.company.update({"name": name_input, **data})
                st.success(f"Details auto-filled ho gaye! Source: {data.get('source', '')}")
                st.rerun()

# --- AUTO-FILLED FORM ---
c = st.session_state.company
col1, col2 = st.columns(2)
with col1:
    st.text_input("Company Name", value=c["name"], key="f_name", disabled=True)
    st.text_input("CIN Number", value=c["cin"], key="f_cin", disabled=True, help="Corporate Identity Number - MCA se milta hai")
    st.text_input("Company Status", value=c["status"], key="f_status", disabled=True)
    st.text_input("Company Type", value=c["type"], key="f_type", disabled=True)
with col2:
    st.text_input("State", value=c["state"], key="f_state", disabled=True)
    st.text_input("City", value=c["city"], key="f_city", disabled=True)
    st.text_input("Location / Address", value=c["location"], key="f_loc", disabled=True)
    st.text_input("Incorporation Date", value=c["incorporation_date"], key="f_date", disabled=True)

# --- OFFICIAL LINKS + RESULT ---
if c["cin"]:
    st.divider()
    st.subheader("✅ Verification Result")
    st.write(f"**Company:** {c['name'].title()}")
    st.write(f"**CIN:** `{c['cin']}`")
    st.write(f"**Status:** {c['status']}")
    st.write(f"**Source:** {c.get('source','')}")
    st.write(f"**Safety Score:** 100% Safe - MCA me Active hai" if "Active" in c["status"] else f"**Safety Score:** Check karo - Status: {c['status']}")

    st.subheader("🔗 Official Links")
    st.markdown(f"- 🌐 **Company Official Website:** [{c['official_link']}]({c['official_link']})")
    st.markdown(f"- 🏛️ **MCA Master Data (Govt):** [Verify on MCA Portal]({c['mca_link']})")
    st.markdown(f"- 🔍 **Google Search:** [Search {c['name']}](https://www.google.com/search?q={c['name']}+CIN+{c['cin']})")
else:
    st.info("Upar Company Name likh kar **Auto-Fill Details** dabao, fir saari details yahan aa jayengi.")