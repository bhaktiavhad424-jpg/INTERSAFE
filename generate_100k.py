import csv, random
# INTERSAFE - 1 Lakh Sample Company Data Generator
# VS Code me chalao: py generate_100k.py
# Ye khud 100,000 company ka Sample Data bana dega - haath se type karne ki zaroorat nahi

states = ["MH","DL","KA","GJ","UP","TN","WB","RJ","MP","PB"]
cities = ["Mumbai","Delhi","Bengaluru","Pune","Ahmedabad","Chennai","Kolkata","Jaipur"]
prefix = ["Sharma","Verma","Patel","Singh","Tech","Global","Sunrise","Green","City","Quick","Bright","Royal"]
suffix = ["Tech","Traders","Solutions","Industries","Retail","Energy","Edu","Mart","Labs","Systems"]

print("Generating 100,000 companies... wait 10 sec")
with open("data/sample_companies.csv","w",newline="",encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["company_name","cin","incorporation","state","city","status","capital","directors","filings"])
    for i in range(1, 100001):
        name = f"{random.choice(prefix)} {random.choice(suffix)} Pvt Ltd {i}"
        state = random.choice(states)
        year = random.randint(1995, 2025)
        cin = f"U{random.randint(10000,99999)}{state}{year}PTC{random.randint(100000,999999)}"
        status = "Active" if i % 10 != 0 else "Suspect"
        capital = random.choice(["10 Lakh","25 Lakh","50 Lakh","1 Cr"])
        city = random.choice(cities)
        w.writerow([name, cin, f"01-01-{year}", state, city, status, capital, "2 Directors", "2023-24 Filed" if status=="Active" else "Missing"])
print("Ho gaya! data/sample_companies.csv me 100,000 companies aa gayi.")
print("Ab app khud is CSV se padh lega.")
