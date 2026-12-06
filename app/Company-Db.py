# Demo Company Database - Asli me MCA / data.gov.in se aayega
COMPANIES = {
    'ABC Pvt Ltd': {'cin':'U12345MH2020PTC123456','incorporation':'15-03-2020','age':4,'directors':['Rahul Sharma','Priya Verma'],'address':'Andheri East, Mumbai','capital':'10 Lakh','status':'Active','filings':'2023-24 Filed','email':'info@abc.com'},
    'DEF Tech Pvt Ltd': {'cin':'U72200MH2019PTC332145','incorporation':'10-01-2019','age':5,'directors':['Amit Patel','Neha Singh','Vikram Rao'],'address':'Baner, Pune','capital':'50 Lakh','status':'Active','filings':'2023-24 Filed','email':'hello@deftech.com'},
    'Sharma Traders Pvt Ltd': {'cin':'U51909DL2018PTC334567','incorporation':'22-08-2018','age':6,'directors':['Suresh Sharma','Anita Sharma'],'address':'Karol Bagh, Delhi','capital':'25 Lakh','status':'Active','filings':'2023-24 Filed','email':'contact@sharma.com'},
    'XYZ Ghost Ltd': {'cin':'U99999MH2023PTC999999','incorporation':'02-01-2023','age':0,'directors':['Unknown'],'address':'No proper address','capital':'1 Lakh','status':'Suspect','filings':'Missing','email':'Not available'},
    'Quick Money Pvt Ltd': {'cin':'U74999UP2024PTC198765','incorporation':'15-05-2024','age':0,'directors':['Unknown'],'address':'Not verified','capital':'1 Lakh','status':'Suspect','filings':'Missing','email':'Not available'},
}
def get_company(name):
    for k,v in COMPANIES.items():
        if k.lower()==name.strip().lower():
            return v
    return None
def search_names(q):
    q=q.lower().strip()
    return [k for k in COMPANIES if q in k.lower()] if q else list(COMPANIES.keys())