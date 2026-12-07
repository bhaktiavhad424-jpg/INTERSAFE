import requests
# INTERSAFE AI Live Crawler - FIXED - 3 Sources
# 1. OpenCorporates -> 2. Wikipedia -> 3. Fallback (khali nahi, Verification Required)
def live_collect(name):
    q = name.strip()
    headers = {"User-Agent": "INTERSAFE/1.0 (Student Project)"}
    # 1. OpenCorporates - Real Company API
    try:
        url = f"https://api.opencorporates.com/v0.4/companies/search?q={q}&jurisdiction_code=in"
        r = requests.get(url, headers=headers, timeout=10)
        if r.status_code == 200:
            data = r.json()
            results = data.get("results", {}).get("companies", [])
            if results:
                c = results[0]["company"]
                return {"name": c.get("name", q), "cin": c.get("company_number",""), "incorporation": c.get("incorporation_date",""), "address": c.get("registered_address",""), "status": c.get("current_status","Active"), "directors": [], "capital": "", "filings": "", "email": "", "live": True, "source": "OpenCorporates Live"}
    except Exception as e:
        print("OpenCorporates fail:", e)
    # 2. Wikipedia - Badi company ke liye - kam se kam naam + address to milega
    try:
        w = requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{q}", headers=headers, timeout=8)
        if w.status_code == 200:
            d = w.json()
            if d.get("title"):
                return {"name": d.get("title", q), "cin": "", "incorporation": "", "address": d.get("description",""), "status": "Verification Required - Check CIN on MCA", "directors": [], "capital": "", "filings": "", "email": "", "live": True, "source": "Wikipedia Live"}
    except Exception as e:
        print("Wikipedia fail:", e)
    # 3. Agar teeno fail - to saaf saaf bolo, fake mat dikhao
    return {"name": q, "cin": "", "incorporation": "", "address": "", "status": "Verification Required", "directors": [], "capital": "", "filings": "", "email": "", "live": False, "source": "Not Found"}
