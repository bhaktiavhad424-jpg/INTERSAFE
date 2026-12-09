# app/live_collector.py
import requests
import re

def live_collect(company_name):
    company = company_name.strip()
    if not company:
        return None

    search_variants = [company]
    lower = company.lower()
    if lower == "google":
        search_variants = ["Google India Pvt Ltd", "Google LLC", "Google"]
    if lower == "【entity-hdfc bank¦canonical_name=HDFC Bank】":
        search_variants = ["【entity-HDFC Bank Ltd¦canonical_name=HDFC Bank Ltd】", "【entity-HDFC Bank¦canonical_name=HDFC Bank】"]
    if lower == "【entity-reliance¦canonical_name=Reliance】":
        search_variants = ["【entity-Reliance¦canonical_name=Reliance】 Industries Ltd", "【entity-Reliance¦canonical_name=Reliance】"]

    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

    for variant in search_variants:
        try:
            url = f"https://www.zaubacorp.com/companysearchresults/{requests.utils.quote(variant)}"
            r = requests.get(url, headers=headers, timeout=12)
            text = r.text.lower()
            first_word = variant.lower().split()[0]
            if first_word in text and ("private limited" in text or "limited" in text or "cin" in text):
                cin_match = re.search(r"[A-Z][0-9]{5}[A-Z]{2}[0-9]{4}[A-Z]{3}[0-9]{6}", r.text)
                cin_found = cin_match.group(0) if cin_match else "ZaubaCorp par check karein"
                return {
                    "company_name": variant,
                    "cin": cin_found,
                    "status": "Active - ZaubaCorp par listing mili",
                    "address": "Full address ZaubaCorp / MCA par check karein",
                    "state": "ZaubaCorp listing se confirm karein",
                    "company_type": "Private Limited / Limited - ZaubaCorp se",
                    "roc": "ROC details MCA portal par",
                    "source": "ZaubaCorp - Live Web",
                    "evidence_found": True
                }
        except Exception:
            continue
        try:
            q2 = f"{variant} company CIN MCA India"
            url2 = f"https://duckduckgo.com/html/?q={requests.utils.quote(q2)}"
            r2 = requests.get(url2, headers=headers, timeout=10)
            if variant.lower().split()[0] in r2.text.lower():
                return {
                    "company_name": variant,
                    "cin": "Not Provided - MCA par check karein",
                    "status": "Active - Web par listing mili",
                    "address": "Full address MCA / ZaubaCorp par check karein",
                    "state": "Web result se confirm karein",
                    "company_type": "Web listing se mili",
                    "roc": "ROC details MCA portal par",
                    "source": "Live Web Search",
                    "evidence_found": True
                }
        except Exception:
            continue

    return {
        "company_name": company,
        "cin": "Not Provided",
        "status": "Not Verified",
        "address": "Not Found",
        "state": "Not Found",
        "company_type": "Not Found",
        "roc": "Not Found",
        "source": "No Evidence Found",
        "evidence_found": False
    }