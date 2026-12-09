# app/detector.py
# INTERSAFE - STEP 4: Ghost Company Detection Engine
# Rule: Sirf 1 factor se company ko ghost NAHI bolenge.
# Score 6 factors se banega, har factor ka reason dikhega.

import re

def calculate_risk_score(data, cin_input, company_name):
    score = 0
    reasons = []

    # 1. CIN - 20 points
    cin = (cin_input or "").strip()
    if not cin:
        score += 15
        reasons.append({"Factor": "CIN Missing", "Points": 15, "Detail": "CIN nahi diya, MCA se pakka verify nahi ho paya"})
    elif not re.match(r"^[A-Z][0-9]{5}[A-Z]{2}[0-9]{4}[A-Z]{3}[0-9]{6}$", cin.upper()):
        score += 20
        reasons.append({"Factor": "CIN Invalid Format", "Points": 20, "Detail": "CIN 21 characters ka nahi hai, galat / fake ho sakta hai"})
    else:
        reasons.append({"Factor": "CIN Valid Format", "Points": 0, "Detail": "CIN ka format sahi hai"})

    # 2. Live Evidence - 30 points (sabse bada)
    if not data.get("evidence_found"):
        score += 30
        reasons.append({"Factor": "No Live Evidence", "Points": 30, "Detail": "Web par company ki reliable listing nahi mili"})
    else:
        reasons.append({"Factor": "Live Evidence Found", "Points": 0, "Detail": f"Source: {data.get('source')}"})

    # 3. Status - 20 points
    status = str(data.get("status", "")).lower()
    if "not verified" in status:
        score += 20
        reasons.append({"Factor": "Status Not Verified", "Points": 20, "Detail": "Company Active hai ya nahi, confirm nahi hua"})
    elif "active" in status:
        reasons.append({"Factor": "Status Active", "Points": 0, "Detail": "Company Active dikh rahi hai"})
    else:
        score += 10
        reasons.append({"Factor": "Status Unclear", "Points": 10, "Detail": f"Status: {data.get('status')}"})

    # 4. Address - 15 points
    if data.get("address") in ["Not Found", None, ""]:
        score += 15
        reasons.append({"Factor": "Address Not Found", "Points": 15, "Detail": "Registered address nahi mila - akele isse ghost nahi bolenge"})
    else:
        reasons.append({"Factor": "Address Found", "Points": 0, "Detail": "Address ki entry mili"})

    # 5. Name Pattern - 10 points
    name_low = company_name.strip().lower()
    if len(company_name.strip()) < 4 or "asdf" in name_low or "test" in name_low or "xyz" in name_low or "fake" in name_low:
        score += 10
        reasons.append({"Factor": "Suspicious Name Pattern", "Points": 10, "Detail": "Naam test / random jaisa lag raha hai"})
    else:
        reasons.append({"Factor": "Name Pattern Normal", "Points": 0, "Detail": "Naam normal company jaisa hai"})

    # 6. ROC / Type - 5 points
    if data.get("company_type") in ["Not Found", None] or data.get("roc") in ["Not Found", None]:
        score += 5
        reasons.append({"Factor": "ROC / Type Missing", "Points": 5, "Detail": "ROC ya Company Type ki detail nahi mili"})
    else:
        reasons.append({"Factor": "ROC / Type Found", "Points": 0, "Detail": "ROC detail mili"})

    score = min(score, 100)

    if score <= 30:
        label, color, status_final = "Low Risk - Genuine Lag Rahi Hai", "green", "Genuine"
    elif score <= 60:
        label, color, status_final = "Medium Risk - Dhyan Se Check Karo", "yellow", "Suspicious"
    elif score <= 80:
        label, color, status_final = "High Risk - Suspicious", "orange", "High Risk"
    else:
        label, color, status_final = "Critical Risk - Possible Ghost Company", "red", "High Risk"

    return score, label, color, status_final, reasons

def get_risk_scale():
    return [
        {"Score": "0 - 30", "Result": "Low Risk"},
        {"Score": "31 - 60", "Result": "Medium Risk"},
        {"Score": "61 - 80", "Result": "High Risk"},
        {"Score": "81 - 100", "Result": "Critical Risk"},
    ]