import requests, os
# INTERSAFE AI Web Crawler - Internet se Live dhoondhta hai
# Koi bhi unknown company bhi chalegi
# AI Model: AI Model API agar key hai to, nahi to OpenCorporates + Wikipedia - UI me naam nahi dikhega
def live_collect(name):
    q = name.strip()
    headers = {"User-Agent": "Mozilla/5.0 INTERSAFE"}
    # 1. AI Model - AI Model (agar key hai) - naam UI me nahi dikhega
    try:
        key = os.environ.get("AI_API_KEY", "")
        if key:
            import json as _j
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={key}"
            payload = {"contents": [{"parts": [{"text": f"Give company details for {q} in India: CIN, incorporation date, registered address, status, city, state. Return as simple lines."}]}]}
            r = requests.post(url, json=payload, timeout=12)
            if r.status_code == 200:
                txt = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                return {"name": q, "cin": "", "incorporation": "", "address": txt[:300], "status": "Found on Web - Verify CIN on MCA", "directors": [], "capital": "", "filings": "", "email": "", "live": True, "source": "INTERSAFE AI - Live Web"}
    except Exception:
        pass
    # 2. OpenCorporates - Real Registry - Internet se
    try:
        r = requests.get(f"https://api.opencorporates.com/v0.4/companies/search?q={q}", headers=headers, timeout=12)
        if r.status_code == 200:
            res = r.json().get("results", {}).get("companies", [])
            if res:
                c = res[0].get("company", {})
                return {"name": c.get("name", q), "cin": c.get("company_number",""), "incorporation": c.get("incorporation_date",""), "address": c.get("registered_address",""), "status": c.get("current_status","Active"), "directors": [], "capital": "", "filings": "", "email": "", "live": True, "source": "INTERSAFE AI - Live Web"}
    except Exception:
        pass
    # 3. Wikipedia - Internet se
    try:
        w = requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{q}", headers=headers, timeout=10)
        if w.status_code == 200:
            d = w.json()
            if d.get("title"):
                return {"name": d.get("title", q), "cin": "", "incorporation": "", "address": d.get("description",""), "status": "Found on Web - Verify CIN on MCA", "directors": [], "capital": "", "filings": "", "email": "", "live": True, "source": "INTERSAFE AI - Live Web"}
    except Exception:
        pass
    return {"name": q, "cin": "", "incorporation": "", "address": "", "status": "Not Found on Web - Verify on MCA Portal", "directors": [], "capital": "", "filings": "", "email": "", "live": False, "source": "INTERSAFE AI - Live Web"}
