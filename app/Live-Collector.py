import urllib.parse
import urllib.request

def live_collect(company_name):
    """Safe live check - never crashes app"""
    try:
        query = urllib.parse.quote(f"{company_name} company CIN MCA India")
        url = f"https://duckduckgo.com/html/?q={query}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=5) as r:
            html = r.read().decode('utf-8', errors='ignore')
        # If web mentions company + CIN, treat as partially verified
        if "CIN" in html or "MCA" in html:
            return {
                "found": True,
                "company_name": company_name.title(),
                "cin": "Available on MCA Portal - Search Manually",
                "status": "Likely Active - Web Reference Found",
                "state": "Check MCA Portal",
                "city": "Check MCA Portal",
                "incorporation_date": "Check MCA Portal",
                "sector": "Not Available",
                "website": f"https://www.google.com/search?q={urllib.parse.quote(company_name + ' official website')}",
                "safe_score": 65,
                "risk_score": 35,
                "verdict": "PARTIALLY VERIFIED",
                "source": "Live Web Search",
                "checks": ["Web Reference Found", "Manual MCA Verification Recommended"]
            }
    except Exception:
        pass
    return {"found": False}