import requests
import re

# Ye AI Web Crawler hai - koi bhi company jo database me nahi hai,
# usko internet se dhoond ke layega
def web_crawl_company(company_name):
    company_name = company_name.strip()
    print(f"🌐 Crawling for: {company_name}")

    # 1. TRY 1: OpenCorporates - Free, Legal, Govt-like Database
    # Ye duniya ka sabse bada open company database hai
    try:
        url = f"https://api.opencorporates.com/companies/search?q={company_name}&jurisdiction_code=in"
        res = requests.get(url, timeout=10)
        if res.status_code == 200:
            data = res.json()
            results = data.get("results", {}).get("companies", [])
            if results:
                c = results[0]["company"]
                return {
                    "cin": c.get("company_number", "Not Found"),
                    "status": "Active ✅" if c.get("current_status") == "Active" else c.get("current_status", "Unknown"),
                    "state": c.get("registered_address", {}).get("state", ""),
                    "city": c.get("registered_address", {}).get("locality", ""),
                    "type": c.get("company_type", "Private Limited"),
                    "location": c.get("registered_address_in_full", ""),
                    "incorporation_date": c.get("incorporation_date", ""),
                    "official_link": f"https://opencorporates.com/companies/in/{c.get('company_number')}",
                    "mca_link": "https://www.mca.gov.in/content/mca/global/en/mca/master-data/MDS.html",
                    "source": "OpenCorporates (Internet)"
                }
    except Exception as e:
        print(f"OpenCorporates fail: {e}")

    # 2. TRY 2: MCA Portal Search Link Generator
    # Agar API se na mile, to kam se kam MCA ka direct search link bana do
    # taaki user ek click me verify kar sake
    search_name = company_name.replace(" ", "+")
    return {
        "cin": "MCA Portal pe check karo",
        "status": "Internet se Verify Karo ⚠️",
        "state": "",
        "city": "",
        "type": "",
        "location": "",
        "incorporation_date": "",
        "official_link": f"https://www.google.com/search?q={search_name}+company+CIN+address",
        "mca_link": f"https://www.mca.gov.in/content/mca/global/en/mca/master-data/MDS.html",
        "source": "MCA Search Link Generated"
    }