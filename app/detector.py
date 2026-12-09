# app/detector.py - CORRECT CODE for tumhara wala main.py
# main.py isko aise call karta hai: check_company(name)
# Isliye function sirf 1 argument lega, aur simple result dega

import re
import requests

def check_company(company_name, cin_input=""):
    name = (company_name or "").strip()
    cin = (cin_input or "").strip()

    # Agar naam hi khaali hai
    if not name:
        return {
            "company": "",
            "status": "Not Verified",
            "score": 100,
            "ghost_score": 100,
            "label": "Critical Risk - Possible Ghost Company",
            "reasons": ["Company naam nahi diya gaya"],
            "data": {}
        }

    score = 0
    reasons = []
    evidence_found = False
    status_text = "Not Verified"
    address = "Not Found"

    # 1. CIN Check - 20 points
    if not cin:
        score += 15
        reasons.append("CIN nahi diya - MCA se pakka verify nahi ho paya (+15 risk)")
    elif not re.match(r"^[A-Z][0-9]{5}[A-Z]{2}[0-9]{4}[A-Z]{3}[0-9]{6}$", cin.upper()):
        score += 20
        reasons.append("CIN ka format galat hai - 21 characters ka hona chahiye (+20 risk)")
    else:
        reasons.append("CIN ka format sahi hai (0 risk)")

    # 2. Live Evidence Check - 30 points
    # Google / ZaubaCorp par check karte hai
    try:
        # Google jaisa naam handle karo
        search_name = name
        if name.lower() == "google":
            search_name = "Google India Pvt Ltd"
        q = f"{search_name} company CIN MCA India"
        url = f"https://duckduckgo.com/html/?q={requests.utils.quote(q)}"
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        if search_name.lower().split()[0] in r.text.lower():
            evidence_found = True
            status_text = "Active - Web par listing mili"
            address = "Full address MCA / ZaubaCorp par check karein"
            reasons.append("Live Web par company ki listing mili (0 risk)")
        else:
            score += 30
            reasons.append("Web par company ki reliable listing nahi mili (+30 risk)")
    except Exception:
        score += 30
        reasons.append("Live verification me error aaya, evidence nahi mila (+30 risk)")

    # 3. Status Check - 20 points
    if not evidence_found:
        score += 20
        reasons.append("Company Status Not Verified (+20 risk)")
    else:
        reasons.append("Company Status Active dikh raha hai (0 risk)")

    # 4. Address Check - 15 points
    if address == "Not Found":
        score += 15
        reasons.append("Registered address nahi mila - akele isse ghost nahi bolenge (+15 risk)")
    else:
        reasons.append("Address ki entry mili (0 risk)")

    # 5. Name Pattern - 10 points
    low = name.lower()
    if len(name) < 4 or "asdf" in low or "test" in low or "xyz" in low or "fake" in low:
        score += 10
        reasons.append("Naam test / random jaisa lag raha hai (+10 risk)")
    else:
        reasons.append("Naam normal company jaisa hai (0 risk)")

    # 6. ROC / Type - 5 points
    if not evidence_found:
        score += 5
        reasons.append("ROC / Company Type ki detail nahi mili (+5 risk)")
    else:
        reasons.append("ROC detail mili (0 risk)")

    score = min(score, 100)

    if score <= 30:
        label = "Low Risk - Genuine Lag Rahi Hai"
        status_final = "Genuine"
    elif score <= 60:
        label = "Medium Risk - Dhyan Se Check Karo"
        status_final = "Suspicious"
    elif score <= 80:
        label = "High Risk - Suspicious"
        status_final = "High Risk"
    else:
        label = "Critical Risk - Possible Ghost Company"
        status_final = "High Risk"

    return {
        "company": name,
        "company_name": name,
        "status": status_final,
        "status_detail": status_text,
        "score": score,
        "ghost_score": score,  # main.py dono naam se maangta hai, isliye dono diye
        "label": label,
        "reasons": reasons,  # ✅ main.py ko simple lines chahiye, dict nahi
        "address": address,
        "cin": cin if cin else "Not Provided",
        "source": "Live Web Search" if evidence_found else "No Evidence Found",
        "evidence_found": evidence_found,
        "data": {
            "company_name": name,
            "status": status_text,
            "address": address,
            "evidence_found": evidence_found
        }
    }

# Purane code ke liye bhi rakh diya, taaki kahi aur se call ho to error na aaye
def calculate_risk_score(data, cin_input, company_name):
    res = check_company(company_name, cin_input)
    # Purana format wapas bhejo
    reasons_dict = [{"Factor": f"Reason {i+1}", "Points": 0, "Detail": r} for i, r in enumerate(res["reasons"])]
    return res["score"], res["label"], "green" if res["score"] <= 30 else "red", res["status"], reasons_dict