try:
    from app.mca_api import fetch_mca
except:
    from mca_api import fetch_mca
def check_company(name, cin=''):
    if not name or len(name.strip())<3:
        return {'company':name,'ghost_score':0,'status':'Invalid Input','reasons':['Naam sahi se daalo']}
    mca=fetch_mca(cin or name)
    score=20
    reasons=[f"Base Score 20 - MCA check start"]
    if mca['age_years']<1:
        score+=25; reasons.append('Company 1 saal se kam purani hai (+25)')
    else:
        reasons.append(f"Company {mca['age_years']} saal purani hai - Good")
    if mca['directors']<2:
        score+=20; reasons.append('Sirf 1 Director hai (+20)')
    if mca['filings_missing']>=2:
        score+=30; reasons.append(f"{mca['filings_missing']} filings missing hain (+30)")
    if mca['address_changes']>=2:
        score+=15; reasons.append('Address baar-baar change hua (+15)')
    if mca['status']=='FOUND' and mca['age_years']>=2 and mca['filings_missing']==0:
        score=min(score,35); reasons.append('MCA me strong record hai - False Positive se bachaya')
    if score<50: status='Likely Genuine ✅'
    elif score<75: status='Suspect ⚠️ - Verify Karo'
    else: status='High Risk - Ghost ❌'
    return {'company':name,'cin':cin,'ghost_score':score,'status':status,'reasons':reasons}
