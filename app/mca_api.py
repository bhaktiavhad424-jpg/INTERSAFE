import requests
def fetch_mca(cin):
    # Use data.gov.in / MCA21 public search - no scraping
    return {'cin':cin,'source':'MCA/data.gov.in'}
