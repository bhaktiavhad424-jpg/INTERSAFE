import csv, os
TRUSTED_LIST = [
    {"name":"HDFC Bank Ltd","cin":"L65920MH1994PLC080618","incorporation":"30-08-1994","address":"HDFC Bank House, Mumbai, Maharashtra","city":"Mumbai","state":"Maharashtra","capital":"1,500 Cr","status":"Active","filings":"2023-24 Filed","email":"investor@hdfcbank.com","directors":["Sashidhar Jagdishan"],"type":"Public Limited"},
    {"name":"Tata Consultancy Services Ltd","cin":"L74999MH1995PLC084908","incorporation":"19-01-1995","address":"TCS House, Mumbai, Maharashtra","city":"Mumbai","state":"Maharashtra","capital":"2,000 Cr","status":"Active","filings":"2023-24 Filed","email":"investor.relations@tcs.com","directors":["K. Krithivasan"],"type":"Public Limited"},
    {"name":"TCS - Pune Branch","cin":"L74999MH1995PLC084908","incorporation":"19-01-1995","address":"TCS, Hinjewadi Phase 2, Pune, Maharashtra","city":"Pune","state":"Maharashtra","capital":"2,000 Cr","status":"Active","filings":"2023-24 Filed","email":"investor.relations@tcs.com","directors":["K. Krithivasan"],"type":"Public Limited"},
    {"name":"TCS - Bengaluru Branch","cin":"L74999MH1995PLC084908","incorporation":"19-01-1995","address":"TCS, Electronic City, Bengaluru, Karnataka","city":"Bengaluru","state":"Karnataka","capital":"2,000 Cr","status":"Active","filings":"2023-24 Filed","email":"investor.relations@tcs.com","directors":["K. Krithivasan"],"type":"Public Limited"},
    {"name":"TCS - Chennai Branch","cin":"L74999MH1995PLC084908","incorporation":"19-01-1995","address":"TCS, Sholinganallur, Chennai, Tamil Nadu","city":"Chennai","state":"Tamil Nadu","capital":"2,000 Cr","status":"Active","filings":"2023-24 Filed","email":"investor.relations@tcs.com","directors":["K. Krithivasan"],"type":"Public Limited"},
    {"name":"Infosys Ltd","cin":"L85110KA1981PLC013115","incorporation":"02-07-1981","address":"Electronics City, Bengaluru, Karnataka","city":"Bengaluru","state":"Karnataka","capital":"1,500 Cr","status":"Active","filings":"2023-24 Filed","email":"investors@infosys.com","directors":["Salil Parekh"],"type":"Public Limited"},
    {"name":"Infosys - Pune Branch","cin":"L85110KA1981PLC013115","incorporation":"02-07-1981","address":"Infosys, Hinjewadi, Pune, Maharashtra","city":"Pune","state":"Maharashtra","capital":"1,500 Cr","status":"Active","filings":"2023-24 Filed","email":"investors@infosys.com","directors":["Salil Parekh"],"type":"Public Limited"},
    {"name":"Reliance Industries Ltd","cin":"L17110MH1973PLC019786","incorporation":"08-05-1973","address":"Maker Chambers IV, Mumbai, Maharashtra","city":"Mumbai","state":"Maharashtra","capital":"6,000 Cr","status":"Active","filings":"2023-24 Filed","email":"investor@ril.com","directors":["Mukesh Ambani"],"type":"Public Limited"},
]
def get_company(name):
    m=get_matches(name)
    return m[0] if m else None
def get_matches(name):
    q=name.strip().lower()
    out=[]
    for v in TRUSTED_LIST:
        if q in v["name"].lower() or v["name"].lower() in q or q.split()[0] in v["name"].lower():
            out.append(v)
    # CSV se bhi
    try:
        csv_path=os.path.join(os.path.dirname(os.path.dirname(__file__)),"data","sample_companies.csv")
        with open(csv_path,encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if q in row["company_name"].lower():
                    out.append({"name":row["company_name"],"cin":row["cin"],"incorporation":row["incorporation"],"address":f"{row['city']}, {row['state']}","city":row["city"],"state":row["state"],"capital":row["capital"],"status":row["status"],"filings":row["filings"],"email":"","directors":[row["directors"]],"type":"Private Limited"})
                    if len(out)>=10: break
    except: pass
    return out[:10]
def get_all_names():
    return sorted(set([v["name"] for v in TRUSTED_LIST]))
