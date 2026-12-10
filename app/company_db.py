"""Local reference records. These are illustrative records, NOT live MCA verification."""
from __future__ import annotations

# Retained only as a small demonstration dataset. Never describe these records as
# government-verified or use them alone to label a company fraudulent.
COMPANIES = {
    "HDFC Bank Ltd": {"cin": "L65920MH1994PLC080618", "status": "Reference record - verify with MCA",
        "source": "Local demonstration dataset", "record_type": "REFERENCE"},
    "Reliance Industries Ltd": {"cin": "L17110MH1973PLC019786", "status": "Reference record - verify with MCA",
        "source": "Local demonstration dataset", "record_type": "REFERENCE"},
    "Tata Consultancy Services Ltd": {"cin": "L22210MH1995PLC084781", "status": "Reference record - verify with MCA",
        "source": "Local demonstration dataset", "record_type": "REFERENCE"},
    "Infosys Ltd": {"cin": "L85110KA1981PLC013115", "status": "Reference record - verify with MCA",
        "source": "Local demonstration dataset", "record_type": "REFERENCE"},
    "ICICI Bank Ltd": {"cin": "L65190GJ1994PLC021012", "status": "Reference record - verify with MCA",
        "source": "Local demonstration dataset", "record_type": "REFERENCE"},
}

def get_company(name: str):
    if not isinstance(name, str) or not name.strip():
        return None
    query = " ".join(name.casefold().split())
    exact = [v for k, v in COMPANIES.items() if " ".join(k.casefold().split()) == query]
    if exact:
        return dict(exact[0])
    # Return partial matches only when unambiguous; avoid accidental substring trust.
    matches = [v for k, v in COMPANIES.items()
               if query in " ".join(k.casefold().split()) or " ".join(k.casefold().split()) in query]
    return dict(matches[0]) if len(matches) == 1 else None

def search_names(query: str):
    q = (query or "").strip().casefold()
    return [name for name in COMPANIES if not q or q in name.casefold()]
