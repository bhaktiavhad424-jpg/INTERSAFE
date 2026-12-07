import requests
def live_collect(name):
    q=name.strip()
    headers={"User-Agent":"INTERSAFE/1.0"}
    try:
        r=requests.get(f"https://api.opencorporates.com/v0.4/companies/search?q={q}&jurisdiction_code=in", headers=headers, timeout=10)
        if r.status_code==200:
            res=r.json().get("results",{}).get("companies",[])
            if res:
                c=res[0]["company"]
                return {"name":c.get("name",q),"cin":c.get("company_number",""),"incorporation":c.get("incorporation_date",""),"address":c.get("registered_address",""),"status":c.get("current_status","Active"),"directors":[],"capital":"","filings":"","email":"","live":True,"source":"OpenCorporates Live"}
    except: pass
    try:
        w=requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{q}", headers=headers, timeout=8)
        if w.status_code==200:
            d=w.json()
            if d.get("title"):
                return {"name":d.get("title",q),"cin":"","incorporation":"","address":d.get("description",""),"status":"Verification Required","directors":[],"capital":"","filings":"","email":"","live":True,"source":"Wikipedia Live"}
    except: pass
    return {"name":q,"cin":"","incorporation":"","address":"","status":"Verification Required","directors":[],"capital":"","filings":"","email":"","live":False,"source":"Not Found"}
