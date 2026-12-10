"""Transparent heuristic risk assessment; not a legal fraud determination."""
from __future__ import annotations
import re

CIN_PATTERN = re.compile(r"^[LUlu][0-9]{5}[A-Za-z]{2}[0-9]{4}[A-Za-z]{3}[0-9]{6}$")

def validate_cin(cin: str) -> bool:
    return bool(cin and CIN_PATTERN.fullmatch(cin.strip()))

def check_company(name: str, cin: str = "", evidence: dict | None = None) -> dict:
    evidence = evidence or {}
    if not isinstance(name, str) or len(name.strip()) < 3:
        return {"company": name or "", "ghost_score": None, "safety_score": None,
                "status": "INVALID INPUT", "reasons": ["Enter a company name containing at least 3 characters."],
                "assessment_type": "NOT ASSESSED"}
    risk = 35
    reasons = ["Company identity has not yet been independently established."]
    normalized_cin = (cin or "").strip()
    if normalized_cin:
        if validate_cin(normalized_cin):
            risk -= 10
            reasons.append("CIN format is valid; this does not confirm that the CIN is registered or active.")
        else:
            risk += 25
            reasons.append("The supplied CIN does not match the expected Indian CIN format.")
    else:
        risk += 10
        reasons.append("No CIN was supplied.")

    api = evidence.get("government_data", {}) if isinstance(evidence, dict) else {}
    records = api.get("records", []) if isinstance(api, dict) else []
    if records:
        risk -= 20
        reasons.append("A record was returned by the configured government dataset; confirm its fields and current status.")
    else:
        reasons.append("No matching government dataset record was available; absence of a result is not proof of fraud.")

    risk = max(0, min(100, risk))
    safety = 100 - risk
    if records and risk <= 35:
        status = "RECORD FOUND - FURTHER CHECKS REQUIRED"
    elif risk >= 60:
        status = "ELEVATED RISK - MANUAL REVIEW REQUIRED"
    else:
        status = "UNVERIFIED - ADDITIONAL CHECKS REQUIRED"
    return {"company": name.strip(), "ghost_score": risk, "safety_score": safety,
            "status": status, "reasons": reasons, "assessment_type": "HEURISTIC SCREENING",
            "disclaimer": "This score is an indicative screening aid, not proof of legitimacy, fraud, or legal status."}
