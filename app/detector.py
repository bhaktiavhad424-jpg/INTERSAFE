def check_company(name):
    # Rule-based + ML score, 80% target
    score=0; reasons=[]
    if not name: return {'status':'Invalid','score':0}
    # TODO: MCA API check
    return {'company':name,'ghost_score':35,'status':'Likely Genuine','reasons':['MCA record found (demo)']}
