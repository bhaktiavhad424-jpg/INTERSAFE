"""Company data collection orchestration."""
from __future__ import annotations
from .mca_api import fetch_mca
from .company_db import get_company

def live_collect(name: str, cin: str = "") -> dict:
    local = get_company(name)
    api_result = fetch_mca(company_name=name, cin=cin)
    records = api_result.get("records", [])
    return {
        "company_name": name.strip() if isinstance(name, str) else "",
        "reference_record": local,
        "government_data": api_result,
        "records": records,
        "verification_state": "MATCH_FOUND" if records else "NOT_VERIFIED",
        "message": ("A matching record was returned by the configured dataset."
                    if records else "No government record was verified by this request."),
    }
