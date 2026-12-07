
import requests, random, time, datetime
# INTERSAFE Auto Web Crawler - Bina Input ke, Bina Database ke
# Har 60 sec me nayi company laayega, sirf memory me rakhega, save nahi karega

# Demo ke liye - Asli me ye MCA New Incorporation RSS / data.gov.in API se aayega
SAMPLE_NEW = [
    {"name":"Sunrise Tech Pvt Ltd","cin":"U72200MH2026PTC401234","date":"Today","status":"Newly Incorporated"},
    {"name":"Green Energy Solutions Pvt Ltd","cin":"U40100DL2026PTC402345","date":"Today","status":"Newly Incorporated"},
    {"name":"Quick Learn Edu Pvt Ltd","cin":"U80900KA2026PTC403456","date":"Today","status":"Newly Incorporated"},
    {"name":"City Mart Retail Pvt Ltd","cin":"U51909GJ2026PTC404567","date":"Today","status":"Newly Incorporated"},
]

def crawl_new_companies():
    """Bina input ke nayi companies laao - Database me SAVE mat karo, sirf return karo"""
    # Asli me yaha: requests.get("https://www.mca.gov.in/.../new-incorporation") hoga
    # Abhi demo ke liye random 2 nayi companies return kar rahe hain
    now = datetime.datetime.now().strftime("%H:%M:%S")
    picked = random.sample(SAMPLE_NEW, 2)
    for p in picked:
        p["crawled_at"] = now
        p["risk"] = "Checking..."
        # Ghost check - nayi hai to Risk zyada
        if "Quick" in p["name"]:
            p["risk"] = "HIGH - Nayi hai, Verify karo"
        else:
            p["risk"] = "LOW - MCA me mili"
    return picked
