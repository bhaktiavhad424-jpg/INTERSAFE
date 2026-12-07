import csv, os
# INTERSAFE - 1 Lakh Company Data Loader
# Pehle CSV se padhega, nahi mila to Trusted Database se
TRUSTED = {
    "HDFC Bank Ltd": {"cin":"L65920MH1994PLC080618","incorporation":"30-08-1994","address":"HDFC Bank House, Mumbai","capital":"1,500 Cr","status":"Active","filings":"2023-24 Filed","email":"investor@hdfcbank.com","directors":["Sashidhar Jagdishan"],"trusted":True},
    "Reliance Industries Ltd": {"cin":"L17110MH1973PLC019786","incorporation":"08-05-1973","address":"Maker Chambers IV, Mumbai","capital":"6,000 Cr","status":"Active","filings":"2023-24 Filed","email":"investor@ril.com","directors":["Mukesh Ambani"],"trusted":True},
}
def get_company(name):
    q = name.strip().lower()
    # 1. Trusted me dekho
    for k,v in TRUSTED.items():
        if q in k.lower() or k.lower() in q:
            return v
    # 2. CSV me dekho - 1 Lakh wali
    csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "sample_companies.csv")
    try:
        with open(csv_path, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if q in row["company_name"].lower():
                    return {"cin":row["cin"],"incorporation":row["incorporation"],"address":f"{row['city']}, {row['state']}","capital":row["capital"],"status":row["status"],"filings":row["filings"],"email":"","directors":[row["directors"]],"trusted":False}
    except FileNotFoundError:
        pass
    return None
def search_names(q):
    return []
