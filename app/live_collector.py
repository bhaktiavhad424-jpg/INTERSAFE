import requests
# INTERSAFE AI Live Crawler - Clean Version
# Koi bhi company puche -> Live se laayega, fake lines nahi dikhayega
def live_collect(name):
    q = name.strip()
    # 1. Try OpenCorporates - Real Live API, Free
    try:
        url = f"https://api.opencorporates.com/v0.4/companies/search?q={q}&jurisdiction_code=in"
        r = requests.get(url, timeout=8)
        if r.status_code == 200:
            data = r.json()
            results = data.get("results", {}).get("companies", [])
            if results:
                c = results[0]["company"]
                return {
                    "name": c.get("name", q),
                    "cin": c.get("company_number", ""),
                    "incorporation": c.get("incorporation_date", ""),
                    "address": c.get("registered_address", ""),
                    "status": c.get("current_status", "Active"),
                    "directors": [],
                    "capital": "",
                    "filings": "",
                    "email": "",
                    "live": True
                }
    except Exception:
        pass
    # 2. Agar Live na mile - to khali return karo, fake lines mat dikhao
    return {"name": q, "cin": "", "incorporation": "", "address": "", "status": "Verification Required", "directors": [], "capital": "", "filings": "", "email": "", "live": False}
