def web_crawl_company(name):
    import re
    name_clean = name.strip()
    key = name_clean.lower()

    # STEP 1: Apna Database
    for k, v in VERIFIED_DB.items():
        if k in key or key in k:
            d = v.copy()
            d["source"] = "INTERSAFE Verified Database"
            return d

    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    cin_pattern = r"\b[LU]\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6}\b"

    # STEP 2: OpenCorporates se CIN
    try:
        q = urllib.parse.quote(name_clean)
        r = requests.get(f"https://api.opencorporates.com/companies/search?q={q}", headers=headers, timeout=12)
        if r.status_code == 200:
            comps = r.json().get("results", {}).get("companies", [])
            if comps:
                c = comps[0]["company"]
                addr = c.get("registered_address") or {}
                cin = c.get("company_number", "")
                if cin and re.match(cin_pattern, cin):
                    return {"cin": cin, "status": c.get("current_status", "Active"), "state": addr.get("state", ""), "city": addr.get("locality", ""), "type": c.get("company_type", ""), "location": c.get("registered_address_in_full", ""), "incorporation_date": str(c.get("incorporation_date", "")), "official_link": f"https://opencorporates.com/companies/in/{cin}", "email": "", "source": "Web Crawler - OpenCorporates"}
    except:
        pass

    # STEP 3: ZaubaCorp se CIN - Yahan har Indian company ka CIN hota hai
    # ZaubaCorp ka search page khol ke CIN ka pattern dhoondenge
    found_cin = ""
    found_city = ""
    found_state = ""
    found_date = ""
    found_link = ""
    try:
        q = urllib.parse.quote(name_clean)
        z = requests.get(f"https://www.zaubacorp.com/company-search-results?q={q}", headers=headers, timeout=12)
        if z.status_code == 200:
            m = re.findall(cin_pattern, z.text)
            if m:
                found_cin = m[0]
            # City / State bhi usi page se
            cm = re.search(r"([A-Z][a-z]+),\s*(Maharashtra|Karnataka|Delhi|Gujarat|Tamil Nadu|Uttar Pradesh|West Bengal|Rajasthan|Madhya Pradesh|Telangana|Kerala|Punjab|Haryana)", z.text)
            if cm:
                found_city = cm.group(1)
                found_state = cm.group(2)
    except:
        pass

    # STEP 4: Agar Zauba se bhi na mile to DuckDuckGo Search se CIN dhoondo
    if not found_cin:
        try:
            q = urllib.parse.quote(f"{name_clean} company CIN")
            d = requests.get(f"https://html.duckduckgo.com/html/?q={q}", headers=headers, timeout=12)
            if d.status_code == 200:
                m = re.findall(cin_pattern, d.text)
                if m:
                    found_cin = m[0]
        except:
            pass

    # STEP 5: Wikipedia se baaki details - City, Date, Website
    wiki_city = ""
    wiki_date = ""
    wiki_link = ""
    wiki_summary = ""
    try:
        w = requests.get(f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={urllib.parse.quote(name_clean)}+company&format=json", headers=headers, timeout=12).json()
        if w.get("query", {}).get("search"):
            title = w["query"]["search"][0]["title"]
            p = requests.get(f"https://en.wikipedia.org/w/api.php?action=query&prop=extracts&exintro=1&explaintext=1&titles={urllib.parse.quote(title)}&format=json", headers=headers, timeout=12).json()
            pages = p.get("query", {}).get("pages", {})
            page = list(pages.values())[0]
            wiki_summary = page.get("extract", "")
            wiki_link = f"https://en.wikipedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}"
            mm = re.search(r"Headquarters.*?([A-Z][a-z]+(?:\s[A-Z][a-z]+)*)", wiki_summary, re.DOTALL)
            if mm:
                wiki_city = mm.group(1).split(",")[0].strip()
            dm = re.search(r"Founded.*?(\d{1,2}\s\w+\s\d{4}|\d{4})", wiki_summary)
            if dm:
                wiki_date = dm.group(1)
    except:
        pass

    # FINAL: Jo bhi mila usko jod ke Auto-Fill karo
    final_cin = found_cin if found_cin else "MCA Portal Pe Verify Karein"
    final_city = found_city if found_city else wiki_city
    final_state = found_state if found_state else ""
    final_date = found_date if found_date else wiki_date
    final_link = wiki_link if wiki_link else f"https://www.google.com/search?q={urllib.parse.quote(name_clean)}+official+website"

    return {
        "cin": final_cin,
        "status": "Active" if found_cin else "Found on Internet - Verify CIN",
        "state": final_state,
        "city": final_city,
        "type": "Private Limited",
        "location": wiki_summary[:250] + "..." if wiki_summary else "",
        "incorporation_date": final_date,
        "official_link": final_link,
        "email": "",
        "source": "Web Crawler - ZaubaCorp + Internet" if found_cin else "Web Crawler - Wikipedia + Internet"
    }