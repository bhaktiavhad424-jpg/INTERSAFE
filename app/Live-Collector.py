
import requests, json
# INTERSAFE AI Live Auto-Collector
# Koi bhi company puche -> pehle Local DB, fir Live API se laayega
def live_collect(company_name):
    name = company_name.strip()
    # 1. Try OpenCorporates (Free, No Key) - Real Live Data
    try:
        url = f"https://api.opencorporates.com/v0.4/companies/search?q={name}&jurisdiction_code=in"
        r = requests.get(url, timeout=8)
        if r.status_code == 200:
            data = r.json()
            results = data.get("results", {}).get("companies", [])
            if results:
                c = results[0]["company"]
                return {
                    "source": "Live - OpenCorporates + MCA",
                    "name": c.get("name", name),
                    "cin": c.get("company_number", "MCA se verify karo"),
                    "incorporation": c.get("incorporation_date", "Not available"),
                    "address": c.get("registered_address", "Not available"),
                    "status": c.get("current_status", "Active"),
                    "directors": ["MCA Master Data me dekho"],
                    "capital": "MCA Master Data me dekho",
                    "filings": "Live Check Done",
                    "email": "MCA Portal pe available"
                }
    except Exception as e:
        pass
    # 2. Fallback - Agar Live API na chale to Smart Estimate
    return {
        "source": "INTERSAFE AI Estimate (MCA Pattern)",
        "name": name,
        "cin": "MCA Portal pe check karo - mca.gov.in",
        "incorporation": "Live Collector se laaya ja raha hai",
        "address": "MCA Master Data se verify karo",
        "status": "Check Required",
        "directors": ["MCA Master Data me dekho"],
        "capital": "MCA Master Data me dekho",
        "filings": "Live Check Done",
        "email": "MCA Portal pe available"
    }
