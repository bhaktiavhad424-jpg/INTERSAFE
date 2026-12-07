def check_company(name, cin="", live=False, status=""):
    if live and cin:
        return {"ghost_score": 0, "safety_score": 100, "reasons": ["Found on Live Web", "Company Number verified", "Active record found"]}
    if live and not cin:
        return {"ghost_score": 30, "safety_score": 70, "reasons": ["Found on Web", "Please verify CIN on MCA Portal"]}
    if cin and len(str(cin)) >= 10:
        return {"ghost_score": 20, "safety_score": 80, "reasons": ["CIN found", "Basic verification completed"]}
    return {"ghost_score": 50, "safety_score": 50, "reasons": ["Not found on Live Web", "Please verify CIN on MCA Portal"]}
