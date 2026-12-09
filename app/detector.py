def check_company(name):

    if not name or not name.strip():
        return {
            "company": "",
            "ghost_score": 0,
            "status": "Invalid Input",
            "reasons": ["Please enter a company name or CIN."]
        }

    name = name.strip().upper()

    reasons = []

    is_cin = len(name) == 21 and name[0] in ("U", "L")

    if is_cin:
        reasons.append("Input appears to be a CIN.")
    else:
        reasons.append("Input provided as company name.")

    return {
        "company": name,
        "ghost_score": None,
        "status": "Pending Verification",
        "reasons": reasons,
        "verification": "Actual MCA verification is not implemented yet."
    }