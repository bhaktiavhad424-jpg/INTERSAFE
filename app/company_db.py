import csv, os
TRUSTED = {
    "HDFC Bank Ltd": {"cin":"L65920MH1994PLC080618","incorporation":"30-08-1994","address":"HDFC Bank House, Senapati Bapat Marg, Mumbai","capital":"1,500 Cr","status":"Active","filings":"2023-24 Filed","email":"investor@hdfcbank.com","directors":["Sashidhar Jagdishan"],"trusted":True},
    "Tata Consultancy Services Ltd": {"cin":"L74999MH1995PLC084908","incorporation":"19-01-1995","address":"TCS House, Raveline Street, Mumbai","capital":"2,000 Cr","status":"Active","filings":"2023-24 Filed","email":"investor.relations@tcs.com","directors":["K. Krithivasan"],"trusted":True},
    "TCS": {"cin":"L74999MH1995PLC084908","incorporation":"19-01-1995","address":"TCS House, Raveline Street, Mumbai","capital":"2,000 Cr","status":"Active","filings":"2023-24 Filed","email":"investor.relations@tcs.com","directors":["K. Krithivasan"],"trusted":True},
    "Reliance Industries Ltd": {"cin":"L17110MH1973PLC019786","incorporation":"08-05-1973","address":"Maker Chambers IV, Mumbai","capital":"6,000 Cr","status":"Active","filings":"2023-24 Filed","email":"investor@ril.com","directors":["Mukesh Ambani"],"trusted":True},
    "Infosys Ltd": {"cin":"L85110KA1981PLC013115","incorporation":"02-07-1981","address":"Electronics City, Bengaluru","capital":"1,500 Cr","status":"Active","filings":"2023-24 Filed","email":"investors@infosys.com","directors":["Salil Parekh"],"trusted":True},
    "Infosys": {"cin":"L85110KA1981PLC013115","incorporation":"02-07-1981","address":"Electronics City, Bengaluru","capital":"1,500 Cr","status":"Active","filings":"2023-24 Filed","email":"investors@infosys.com","directors":["Salil Parekh"],"trusted":True},
    "ICICI Bank Ltd": {"cin":"L65190GJ1994PLC021012","incorporation":"05-01-1994","address":"ICICI Bank Tower, Vadodara","capital":"1,400 Cr","status":"Active","filings":"2023-24 Filed","email":"investor@icicibank.com","directors":["Sandeep Bakhshi"],"trusted":True},
    "State Bank of India": {"cin":"L65909MH1955GOI008626","incorporation":"01-07-1955","address":"State Bank Bhavan, Mumbai","capital":"8,000 Cr","status":"Active","filings":"2023-24 Filed","email":"investor@sbi.co.in","directors":["Challa Sreenivasulu Setty"],"trusted":True},
    "SBI": {"cin":"L65909MH1955GOI008626","incorporation":"01-07-1955","address":"State Bank Bhavan, Mumbai","capital":"8,000 Cr","status":"Active","filings":"2023-24 Filed","email":"investor@sbi.co.in","directors":["Challa Sreenivasulu Setty"],"trusted":True},
    "Hindustan Unilever Ltd": {"cin":"L15140MH1933PLC002030","incorporation":"17-10-1933","address":"Unilever House, Mumbai","capital":"500 Cr","status":"Active","filings":"2023-24 Filed","email":"investor@hul.co.in","directors":["Rohit Jawa"],"trusted":True},
    "ITC Ltd": {"cin":"L16005WB1910PLC001985","incorporation":"24-08-1910","address":"Virginia House, Kolkata","capital":"1,200 Cr","status":"Active","filings":"2023-24 Filed","email":"itc@itc.in","directors":["Sanjiv Puri"],"trusted":True},
    "Wipro Ltd": {"cin":"L32102KA1945PLC020800","incorporation":"29-12-1945","address":"Sarjapur Road, Bengaluru","capital":"1,000 Cr","status":"Active","filings":"2023-24 Filed","email":"investor@wipro.com","directors":["Srini Pallia"],"trusted":True},
}
def get_company(name):
    q=name.strip().lower()
    for k,v in TRUSTED.items():
        if q==k.lower() or q in k.lower() or k.lower() in q:
            return v
    csv_path=os.path.join(os.path.dirname(os.path.dirname(__file__)),"data","sample_companies.csv")
    try:
        with open(csv_path,encoding="utf-8") as f:
            import csv as _csv
            for row in _csv.DictReader(f):
                if q in row["company_name"].lower():
                    return {"cin":row["cin"],"incorporation":row["incorporation"],"address":f"{row['city']}, {row['state']}","capital":row["capital"],"status":row["status"],"filings":row["filings"],"email":"","directors":[row["directors"]],"trusted":False}
    except FileNotFoundError:
        pass
    return None
