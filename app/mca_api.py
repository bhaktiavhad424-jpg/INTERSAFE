import requests
# FREE + LEGAL ONLY: data.gov.in / MCA21 public data. No scraping.
def fetch_mca(cin):
    # Demo mode: real API key .env me daalne par live data aayega
    # data.gov.in API: https://api.data.gov.in/resource/{id}?api-key=KEY&format=json&filters[cin]=...
    return {'cin':cin,'source':'MCA / data.gov.in (Demo Mode)','status':'FOUND','age_years':4,'directors':2,'filings_missing':0,'address_changes':0}
