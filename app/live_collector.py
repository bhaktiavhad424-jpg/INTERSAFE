import requests
import re

def live_collect(company_name, job_source="Naukri.com", job_role="", salary_offer=""):
    q = company_name.strip()
    q_low = q.lower()
    headers = {"User-Agent": "Mozilla/5.0"}

    proof_points = 0
    red_flags = []
    official_links = []
    found_online = False

    # --- 1. INTERNET SE LIVE SEARCH ---
    try:
        # Company + MCA / CIN search
        url = f"https://html.duckduckgo.com/html/?q={q} company India MCA CIN official website"
        r = requests.get(url, headers=headers, timeout=12)
        html = r.text
        text_low = html.lower()

        # Kitni baar company ka naam mila?
        mention_count = text_low.count(q_low)

        # Official links nikalo
        links = re.findall(r'result__a[^>]*href="([^"]+)"', html)
        # DuckDuckGo ke ud= wale links saaf karo
        clean = []
        for link in links:
            if "uddg=" in link:
                link = link.split("uddg=")[-1]
                import urllib.parse
                link = urllib.parse.unquote(link)
            clean.append(link)

        for link in clean:
            if any(x in link for x in ["mca.gov.in", "zaubacorp.com", "linkedin.com/company", "naukri.com", "thecompanycheck", "crunchbase.com"]):
                if link not in official_links:
                    official_links.append(link)

        # --- PROOF POINTS - YAHI SCORE BANATA HAI, ISLIYE HAR COMPANY KA ALAG HOGA ---
        if mention_count >= 10:
            proof_points += 40
            found_online = True
        elif mention_count >= 4:
            proof_points += 25
            found_online = True
        elif mention_count >= 1:
            proof_points += 10
        else:
            red_flags.append("Company ka naam internet pe kahin nahi mila - ye sabse bada red flag hai")

        if any("mca.gov" in l for l in official_links):
            proof_points += 30
        if any("zaubacorp" in l or "thecompanycheck" in l for l in official_links):
            proof_points += 20
        if any("linkedin.com/company" in l for l in official_links):
            proof_points += 10
        if any("naukri.com" in l for l in official_links):
            proof_points += 5

        if not official_links:
            red_flags.append("Koi official MCA / Zauba / LinkedIn link nahi mila")

    except Exception as e:
        red_flags.append(f"Live check me error: {e}")
        proof_points = 0

    # --- 2. JOB SOURCE KA RISK ---
    if job_source in ["【entity-WhatsApp¦canonical_name=WhatsApp】 / Telegram", "【entity-Instagram¦canonical_name=Instagram】 / 【entity-Facebook¦canonical_name=Facebook】"]:
        proof_points -= 20
        red_flags.append(f"Offer {job_source} se aaya hai - isme scam ke chances zyada hote hai")
    elif job_source in ["【entity-Naukri.com¦canonical_name=Naukri】", "LinkedIn", "【entity-Indeed¦canonical_name=Indeed】", "Job Hai App"]:
        proof_points += 5
    elif job_source == "Other / Pata Nahi":
        proof_points -= 10
        red_flags.append("Job source pata nahi hai - verify kiye bina aage mat badho")

    # --- 3. SALARY KA SCAM CHECK ---
    salary_num = 0
    if salary_offer:
        nums = re.findall(r'\d+', salary_offer.replace(",", ""))
        if nums:
            salary_num = int(nums[0])
            # Data Entry / Work From Home me 50k+ salary = doubt
            if job_role.lower() in ["data entry", "work from home", "typing", "part time"] and salary_num >= 40000:
                proof_points -= 25
                red_flags.append(f"Data Entry / Work From Home ke liye ₹{salary_num} salary bahut zyada hai - ye common scam pattern hai")
            if salary_num >= 100000 and "fresher" in job_role.lower():
                proof_points -= 20
                red_flags.append("Fresher ko 1 Lakh+ salary ka offer - bahut zyada doubt hai")

    # --- 4. FINAL SCORE - 0 SE 100 KE BEECH, FIXED NAHI ---
    proof_points = max(0, min(100, proof_points))
    safe_score = proof_points
    risk_score = 100 - safe_score

    # Status bhi score pe depend karega
    if safe_score >= 70:
        status = "VERIFIED / SAFE LAG RAHI HAI"
        reason = f"{q} internet pe verified sources (MCA / Zauba / LinkedIn) me mili. Proof: {proof_points}/100. Fir bhi offer letter bina paise diye check karo."
    elif safe_score >= 40:
        status = "DOUBT HAI - SAVDHAN RAHO"
        reason = f"{q} internet pe thodi bahut mili, par pura proof nahi mila. Proof: {proof_points}/100. Paise / OTP / original document mat dena."
    else:
        status = "HIGH RISK / FAKE LAG RAHI HAI"
        reason = f"{q} internet pe verified company ke roop me nahi mili. Proof: {proof_points}/100. Ye ghost / fake company ho sakti hai. Paise mat dena."

    return {
        "company": q,
        "status": status,
        "safe_score": safe_score,
        "risk_score": risk_score,
        "proof_points": proof_points,
        "source": f"Live Web Crawler - {job_source}",
        "found_online": found_online,
        "official_links": official_links[:5],
        "red_flags": red_flags,
        "reason": reason
    }