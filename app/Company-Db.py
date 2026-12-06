# INTERSAFE Trusted Database - Top Real Companies (MCA Verified CINs)
COMPANIES = {
    "HDFC Bank Ltd": {"cin":"L65920MH1994PLC080618","incorporation":"30-08-1994","age":30,"directors":["Sashidhar Jagdishan","Kaizad Bharucha"],"address":"HDFC Bank House, Mumbai","capital":"1,500 Cr","status":"Active","filings":"2023-24 Filed","email":"investor@hdfcbank.com","trusted":True},
    "Reliance Industries Ltd": {"cin":"L17110MH1973PLC019786","incorporation":"08-05-1973","age":50,"directors":["Mukesh Ambani"],"address":"Maker Chambers IV, Mumbai","capital":"6,000 Cr","status":"Active","filings":"2023-24 Filed","email":"investor@ril.com","trusted":True},
    "Tata Consultancy Services Ltd": {"cin":"L22210MH1995PLC084781","incorporation":"19-01-1995","age":29,"directors":["K. Krithivasan"],"address":"TCS House, Mumbai","capital":"200 Cr","status":"Active","filings":"2023-24 Filed","email":"investor@tcs.com","trusted":True},
    "Infosys Ltd": {"cin":"L85110KA1981PLC013115","incorporation":"02-07-1981","age":43,"directors":["Salil Parekh"],"address":"Electronics City, Bengaluru","capital":"2,000 Cr","status":"Active","filings":"2023-24 Filed","email":"investor@infosys.com","trusted":True},
    "ICICI Bank Ltd": {"cin":"L65190GJ1994PLC021012","incorporation":"05-01-1994","age":30,"directors":["Sandeep Bakhshi"],"address":"Vadodara, Gujarat","capital":"1,400 Cr","status":"Active","filings":"2023-24 Filed","email":"investor@icicibank.com","trusted":True},
    "State Bank of India": {"cin":"L65900DL1973PLC006662","incorporation":"01-07-1955","age":69,"directors":["Challa Sreenivasulu Setty"],"address":"State Bank Bhavan, Mumbai","capital":"900 Cr","status":"Active","filings":"2023-24 Filed","email":"investor@sbi.co.in","trusted":True},
    "Hindustan Unilever Ltd": {"cin":"L15140MH1933PLC002030","incorporation":"17-10-1933","age":91,"directors":["Rohit Jawa"],"address":"Unilever House, Mumbai","capital":"235 Cr","status":"Active","filings":"2023-24 Filed","email":"investor@hul.co.in","trusted":True},
    "ITC Ltd": {"cin":"L16005WB1910PLC001985","incorporation":"24-08-1910","age":114,"directors":["Sanjiv Puri"],"address":"Virginia House, Kolkata","capital":"1,250 Cr","status":"Active","filings":"2023-24 Filed","email":"investor@itc.in","trusted":True},
    "Wipro Ltd": {"cin":"L32102KA1945PLC020800","incorporation":"29-12-1945","age":79,"directors":["Srini Pallia"],"address":"Sarjapur Road, Bengaluru","capital":"1,100 Cr","status":"Active","filings":"2023-24 Filed","email":"investor@wipro.com","trusted":True},
    "Asian Paints Ltd": {"cin":"L24220MH1945PLC004598","incorporation":"24-01-1945","age":79,"directors":["Amit Syngle"],"address":"Shantinagar, Mumbai","capital":"100 Cr","status":"Active","filings":"2023-24 Filed","email":"investor@asianpaints.com","trusted":True},
    "ABC Pvt Ltd": {"cin":"U12345MH2020PTC123456","incorporation":"15-03-2020","age":4,"directors":["Rahul Sharma","Priya Verma"],"address":"Andheri East, Mumbai","capital":"10 Lakh","status":"Active","filings":"2023-24 Filed","email":"info@abc.com","trusted":False},
    "DEF Tech Pvt Ltd": {"cin":"U72200MH2019PTC332145","incorporation":"10-01-2019","age":5,"directors":["Amit Patel","Neha Singh"],"address":"Baner, Pune","capital":"50 Lakh","status":"Active","filings":"2023-24 Filed","email":"hello@deftech.com","trusted":False},
    "XYZ Ghost Ltd": {"cin":"U99999MH2023PTC999999","incorporation":"02-01-2023","age":0,"directors":["Unknown"],"address":"Not Verified","capital":"1 Lakh","status":"Suspect","filings":"Missing","email":"Not available","trusted":False},
}
def get_company(name):
    for k,v in COMPANIES.items():
        if k.lower()==name.strip().lower() or name.strip().lower() in k.lower():
            return v
    return None
def search_names(q):
    q=q.lower().strip()
    return [k for k in COMPANIES if q in k.lower()] if q else list(COMPANIES.keys())
