import streamlit as st, sys, hashlib, sqlite3, re, io, base64
from pathlib import Path
from datetime import datetime
import pandas as pd, requests, urllib.parse
APP_DIR=Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path: sys.path.insert(0,str(APP_DIR))
st.set_page_config(page_title="INTERSAFE",page_icon="🛡",layout="wide")
DB=Path(__file__).resolve().parent/"intersafe.db"
COLLEGE="SNDT Women's University, SCB College of Arts & Commerce"
SRC=["Naukri.com","Job Hai App","Indeed","LinkedIn","WhatsApp / Telegram","Instagram / Facebook","Company Website","Other / Not Sure"]
COMP=["Infosys","TCS","Wipro","HCLTech","Tech Mahindra","Accenture","Capgemini","IBM","Microsoft","Google","Amazon","【entity-Flipkart¦canonical_name=Flipkart】","Zomato","Swiggy","Paytm","HDFC Bank","ICICI Bank","Reliance","Tata","Adani","Jio","Airtel","Deloitte","Cognizant","TechLearn Pvt Ltd","DesignHub Studio","Other / Type Manually"]
ROLE=["Data Entry","Customer Support","Work From Home","Python Developer","Data Analyst","UI Designer","Content Writer","Sales Executive","HR Executive","Accountant","Digital Marketing","Delivery Partner","Back Office","Telecaller","Other / Type Manually"]
SAL=["Salary Not Mentioned","Below 10000","10000 - 20000","20000 - 35000","35000 - 50000","50000 - 80000","Above 80000"]
LOC=["Bengaluru","Mumbai","Pune","Chennai","Hyderabad","Gurugram","Noida","Ahmedabad","Kolkata","Delhi / NCR","Remote"]
IQ={"Cyber Security":[("What is Phishing? How can we stay safe from it?",["fake","link","email","password","otp","verify"],"In phishing, attackers send fake emails or links to steal passwords and OTPs. Always verify the link and never share your OTP."),("What is 2FA? Why is it important?",["otp","password","second","code","secure"],"2FA adds a second layer of security with an OTP or code along with the password. Even if the password leaks, the account stays safe."),("What will you do if you receive a suspicious job link?",["verify","intersafe","check","company","report"],"First, I will verify it on INTERSAFE, I will not share money or OTP, and if it looks fake, I will report it.")],"Python Developer":[("What is Python? Why is it popular?",["easy","simple","popular","library"],"Python is an easy and readable language with a large number of libraries. It is used in web, data and AI projects."),("What is the difference between List and Tuple?",["mutable","immutable","change"],"List is mutable, Tuple is immutable."),("Tell me about the INTERSAFE project.",["intersafe","verify","company","fake"],"In INTERSAFE, as soon as you enter a company name, a live check is done to find whether it is real or ghost. It is built with Python and Streamlit.")],"Data Analyst":[("What is Data Analysis?",["data","insight","decision","pattern"],"Data is cleaned and patterns are analysed to get insights for better decisions."),("What is SQL? Give an example.",["select","from","where"],"SQL is used to fetch data from a database. Example: SELECT * FROM users WHERE city='Mumbai';"),("What will you do if there are missing values?",["clean","fill","remove","mean"],"If few, I will fill with mean. If too many, I will drop the column.")]}
def score_ans(a,kw):
 a=a.lower().strip()
 if len(a)<10: return 2,"Answer is too short. Write in 2-3 lines."
 h=sum(1 for k in kw if k in a)
 if h>=3: return 9,"Excellent! You covered all correct points."
 if h>=2: return 7,"Good. Add one more point."
 if h>=1: return 5,"You are in the right direction. Read the model answer."
 return 3,"Off-topic. Read the model answer and try again."
def resume_calc(t):
 t=t.lower(); s=0; det=[]; tips=[]
 if "@" in t or "phone" in t or "mumbai" in t: s+=10; det.append(("Contact",10,"Found"))
 else: det.append(("Contact",0,"Missing")); tips.append("Add Email, Phone and LinkedIn at the top.")
 sk=["python","sql","html","css","java","excel","【entity-figma¦canonical_name=Figma】","javascript","communication","cyber"]; f=[x for x in sk if x in t]; sc=min(25,len(f)*5); s+=sc; det.append(("Skills",sc,"Found: "+", ".join(f) if f else "None found"))
 if len(f)<4: tips.append("Write at least 5-6 skills.")
 if "project" in t or "intersafe" in t: s+=25; det.append(("Projects",25,"Found"))
 else: det.append(("Projects",0,"Not mentioned")); tips.append("Add the INTERSAFE project.")
 if "b.sc" in t or "bsc" in t or "college" in t: s+=15; det.append(("Education",15,"Found"))
 else: det.append(("Education",0,"Missing")); tips.append("Add B.Sc IT Second Year + College.")
 w=len(t.split())
 if 100<=w<=600: s+=15; det.append(("Length",15,"Perfect - "+str(w)+" words"))
 elif w<100: s+=5; det.append(("Length",5,"Too short - "+str(w)+" words")); tips.append("Write in 150-300 words.")
 else: s+=8; det.append(("Length",8,"Too long"))
 if "built" in t or "developed" in t: s+=10; det.append(("Action Words",10,"Found"))
 else: det.append(("Action Words",0,"Not found")); tips.append("Use words like Built / Developed.")
 if not tips: tips.append("Perfect! Now create a PDF and apply.")
 return min(100,s),det,tips,f
def build_resume(n,role,skills,proj,col):
 return n.upper()+"\n"+role+" | Mumbai | Email: your.email@gmail.com | LinkedIn: linkedin.com/in/"+n.lower().replace(" ","")+"\nSUMMARY\nMotivated B.Sc IT student with skills in "+skills+".\nSKILLS\n"+skills+"\nPROJECTS\n"+proj+"\nEDUCATION\nB.Sc IT - Second Year\n"+col+"\nBe Aware. Be Secure. Be INTERSAFE.\n"
def salary_logic(role,city,skills_txt):
 base={"Cyber Security Analyst":35000,"Python Developer":40000,"Data Analyst":38000,"UI Designer":32000,"HR Executive":25000,"IT Support":22000,"Sales Executive":23000,"Content Writer":20000,"Accountant":24000,"Digital Marketing":26000}.get(role,25000)
 mult={"Mumbai":1.15,"Pune":1.05,"Bengaluru":1.20,"Chennai":1.05,"Hyderabad":1.05,"Delhi / NCR":1.10,"Remote":0.95}.get(city,1.0)
 sk=[x.strip() for x in skills_txt.split(",") if x.strip()]; bonus=min(15000,len(sk)*1500); low=int((base*mult+bonus)*0.85); high=int((base*mult+bonus+5000)*1.25); return low,high,base
def scam_msg_check(msg):
 t=msg.lower(); sc=0; rs=[]
 words=["otp","password","bank details","account blocked","kyc blocked","verify immediately","urgent","lottery","won prize","job offer","registration fee","joining fee","refund","click here","limited offer","congratulations you won","pay now"]
 for w in words:
  if w in t: sc+=18; rs.append("Red Flag: '"+w+"' - Scammers commonly use these words.")
 if "http" in t or "bit.ly" in t: sc+=15; rs.append("Red Flag: Short / unknown link found.")
 if re.search(r"\d{10}",t): sc+=10; rs.append("Red Flag: Phone number found in the message.")
 if "paise" in t or "payment" in t or "fee" in t or "₹" in t: sc+=20; rs.append("Red Flag: Money / Fee is being asked - Genuine companies never ask for money.")
 sc=min(100,sc)
 if sc>=70: v="HIGH RISK - Looks Like a Scam"; col="red"
 elif sc>=40: v="NEEDS CHECKING - Be Careful"; col="yellow"
 else: v="SAFE SIGNS - No Major Red Flag Found"; col="green"
 if not rs: rs.append("No major scam word found. Still, verify before clicking any link.")
 return sc,v,col,rs
COMP_DIR=[("Biron Mining India",4.0,629,"Corporate","Industrial Equipment","Mumbai","B2B"),("CMS IT Services",3.0,3300,"Startup","IT Services","Bengaluru","B2B"),("FirstCry Com",3.5,2600,"Corporate","Retail","Pune","B2C"),("Kahr Technologies",4.0,795,"Corporate","IT Services","Chennai","B2B"),("Tata IQ",3.2,73,"Corporate","Analytics","Mumbai","B2B"),("ParentPay",2.9,122,"Startup","EdTech","Bengaluru","B2C"),("TeamLease Digital",3.2,799,"Corporate","Recruitment","Bengaluru","B2B"),("JAGGAR",4.1,22,"Foreign MNC","Software Product","Mumbai","SaaS"),("Shalby Hospitals",4.1,881,"Corporate","Medical","Ahmedabad","B2C"),("Appdan",4.1,124,"Foreign MNC","IT Services","Pune","B2B"),("Food Hub Software",3.3,100,"Startup","Internet","Mumbai","B2C"),("Swiggy",3.6,6900,"Corporate","Internet","Bengaluru","B2C"),("Infosys",4.3,12500,"Corporate","IT Services","Bengaluru","B2B"),("TCS",4.1,9800,"Corporate","IT Services","Mumbai","B2B"),("Wipro",3.9,7600,"Corporate","IT Services","Bengaluru","B2B"),("【entity-Flipkart¦canonical_name=Flipkart】",4.0,8900,"Corporate","Internet","Bengaluru","B2C")]
JOB_DATA=[{"Company":"TechLearn Pvt Ltd","Role":"Python Developer","Skills":"Python, SQL, HTML","Mode":"Remote","Location":"Remote","Salary":"4-6 LPA","Band":"35000+","Rating":"4.8","Provider":"Portal A","Color":"#0ea5e9","Exp":"Fresher","Nature":"B2B","Days":2,"Dept":"Engineering","Type":"Full Time"},{"Company":"DesignHub Studio","Role":"UI Designer","Skills":"【entity-Figma¦canonical_name=Figma】, HTML, CSS","Mode":"Hybrid","Location":"Mumbai","Salary":"3-5 LPA","Band":"20000-35000","Rating":"4.7","Provider":"Portal B","Color":"#f59e0b","Exp":"0-1 Yr","Nature":"B2C","Days":5,"Dept":"Engineering","Type":"Full Time"},{"Company":"DataWise Labs","Role":"Data Analyst","Skills":"Python, SQL, Excel","Mode":"On-site","Location":"Pune","Salary":"5-7 LPA","Band":"35000+","Rating":"4.9","Provider":"Portal C","Color":"#2563eb","Exp":"1-3 Yr","Nature":"SaaS","Days":1,"Dept":"Finance","Type":"Full Time"},{"Company":"SafeKart Retail","Role":"Cyber Security Analyst","Skills":"Cyber Security, Networking","Mode":"On-site","Location":"Mumbai","Salary":"8-13 LPA","Band":"35000+","Rating":"4.5","Provider":"Portal B","Color":"#7c3aed","Exp":"0-5 Yr","Nature":"B2C","Days":1,"Dept":"Engineering","Type":"Full Time"},{"Company":"EduPlus Learning","Role":"Content Writer","Skills":"Content, SEO, English","Mode":"Remote","Location":"Remote","Salary":"2-3 LPA","Band":"10000-20000","Rating":"4.2","Provider":"Portal A","Color":"#22c55e","Exp":"Fresher","Nature":"B2C","Days":10,"Dept":"Marketing","Type":"Full Time"},{"Company":"PeopleFirst HR","Role":"HR Executive","Skills":"Communication, HR","Mode":"Hybrid","Location":"Bengaluru","Salary":"3-4 LPA","Band":"20000-35000","Rating":"4.0","Provider":"Portal C","Color":"#ec4899","Exp":"0-1 Yr","Nature":"B2B","Days":15,"Dept":"HR","Type":"Full Time"}]
INTERNSHIP_DATA=[{"Company":"TechLearn Pvt Ltd","Role":"Python Developer Intern","Skills":"Python, HTML","Mode":"Remote","Location":"Remote","Salary":"10,000 / month Stipend","Band":"10000-20000","Rating":"4.8","Provider":"Internshala","Color":"#0ea5e9","Exp":"Student","Nature":"B2B","Days":1,"Dept":"Engineering","Type":"Internship","Duration":"3 Months"},{"Company":"DesignHub Studio","Role":"UI Design Intern","Skills":"【entity-Figma¦canonical_name=Figma】, Canva","Mode":"Hybrid","Location":"Mumbai","Salary":"8,000 / month Stipend","Band":"10000-20000","Rating":"4.7","Provider":"Internshala","Color":"#f59e0b","Exp":"Student","Nature":"B2C","Days":2,"Dept":"Engineering","Type":"Internship","Duration":"2 Months"},{"Company":"DataWise Labs","Role":"Data Analyst Intern","Skills":"Excel, SQL","Mode":"Remote","Location":"Remote","Salary":"12,000 / month Stipend","Band":"10000-20000","Rating":"4.9","Provider":"LinkedIn","Color":"#2563eb","Exp":"Student","Nature":"SaaS","Days":3,"Dept":"Finance","Type":"Internship","Duration":"3 Months"},{"Company":"SecureNet India","Role":"Cyber Security Intern","Skills":"Cyber Security, Networking","Mode":"On-site","Location":"Pune","Salary":"15,000 / month Stipend","Band":"10000-20000","Rating":"4.6","Provider":"Internshala","Color":"#7c3aed","Exp":"Student","Nature":"B2B","Days":1,"Dept":"Engineering","Type":"Internship","Duration":"6 Months"},{"Company":"EduPlus Learning","Role":"Content Writing Intern","Skills":"Content, English","Mode":"Remote","Location":"Remote","Salary":"5,000 / month Stipend","Band":"10000-20000","Rating":"4.2","Provider":"LinkedIn","Color":"#22c55e","Exp":"Student","Nature":"B2C","Days":4,"Dept":"Marketing","Type":"Internship","Duration":"1 Month"}]
REC=[{"Title":"Security Associate - AI & Cyber","Company":"TSUR Consultancy Services (UK) LTD","Exp":"0-2 Yrs","Salary":"2.5-3.5 Lacs PA","Loc":"Hybrid - Chennai","Desc":"AI & Cyber Security Associate role for freshers. Training + live projects.","Skills":"IT risk - Hacking - Cloud - Communication","Women":True,"Days":"2 Days Ago","Initial":"T","Match":"Recommended","Color":"#e9d5ff"},{"Title":"Cyber Security Specialist","Company":"Bonzer Business Solutions (BBS)","Exp":"0-1 Yrs","Salary":"3-3.5 Lacs PA","Loc":"Mumbai","Desc":"Monitor networks and systems to identify threats.","Skills":"Information security - Cyber - Security","Women":False,"Days":"2 Days Ago","Initial":"B","Match":"You might like","Color":"#fecaca"},{"Title":"SOC Analyst - Fresher","Company":"SecureNet India Pvt Ltd","Exp":"0-1 Yrs","Salary":"3-4 Lacs PA","Loc":"Mumbai, Pune","Desc":"Monitor alerts in 24x7 SOC. Fresher friendly.","Skills":"SIEM - Networking - Cyber Security - Python","Women":True,"Days":"1 Day Ago","Initial":"S","Match":"You might like","Color":"#bfdbfe"},{"Title":"Python Developer - Fresher","Company":"TechLearn Pvt Ltd","Exp":"0-1 Yrs","Salary":"4-6 Lacs PA","Loc":"Remote","Desc":"Build web apps with Python, SQL and HTML. Live projects.","Skills":"Python - SQL - HTML - CSS","Women":False,"Days":"3 Days Ago","Initial":"T","Match":"You might like","Color":"#bbf7d0"}]
COURSES=[{"Title":"Python for Beginners","Cat":"Python","Level":"Beginner","Dur":"6 Hours","Lessons":12,"Rating":"4.9","Color":"#2563eb","Desc":"Learn Python from zero - variables, loops, functions and a live project.","Topics":["Python Basics","Loops & Functions","File Handling","Mini Project - INTERSAFE"]},{"Title":"Cyber Security Basics","Cat":"Cyber Security","Level":"Beginner","Dur":"5 Hours","Lessons":10,"Rating":"4.8","Color":"#7c3aed","Desc":"Phishing, OTP scam, fake jobs and safe browsing - all with practical examples.","Topics":["What is Phishing?","How to Identify Fake Jobs","Safe Browsing","Password Security"]},{"Title":"Data Analyst - Excel + SQL","Cat":"Data Analyst","Level":"Beginner","Dur":"8 Hours","Lessons":15,"Rating":"4.9","Color":"#0ea5e9","Desc":"Learn to clean data and create reports with Excel + SQL.","Topics":["Excel Basics","SQL Queries","Data Cleaning","Final Project"]},{"Title":"UI Design with Figma","Cat":"UI Designer","Level":"Beginner","Dur":"4 Hours","Lessons":8,"Rating":"4.7","Color":"#f59e0b","Desc":"Learn to design beautiful app screens in Figma.","Topics":["Design Basics","Figma Tools","Colour & Font","Portfolio Project"]}]
ROADMAPS={"Cyber Security Analyst":["Week 1-2: Learn Computer + Networking Basics","Week 3-4: Learn Cyber Security Basics, Phishing and OTP Scam","Week 5-6: Learn Python Basics + Linux Commands","Week 7-8: Build 1 live project like INTERSAFE","Week 9-10: Apply for SOC Analyst / Security Associate Jobs","Week 11-12: Interview Practice + Resume Score 90+"],"Python Developer":["Week 1-2: Python Basics - Variables, Loops, Functions","Week 3-4: Learn SQL + HTML + CSS","Week 5-6: Build 2 live projects with Streamlit","Week 7-8: Upload projects on 【entity-GitHub¦canonical_name=GitHub】 + Build Portfolio","Week 9-10: Apply for Python Developer Jobs","Week 11-12: Interview + Resume 90+"],"Data Analyst":["Week 1-2: Excel Basics - VLOOKUP, Pivot Table","Week 3-4: SQL - SELECT, WHERE, JOIN","Week 5-6: Python + Pandas Basics","Week 7-8: Build 2 Data Projects - Sales + Student Data","Week 9-10: Apply for Data Analyst Jobs","Week 11-12: Interview + Portfolio Ready"],"UI Designer":["Week 1-2: Design Basics - Colour, Font, Layout","Week 3-4: Learn Figma Tools","Week 5-6: Design 3 App Screens","Week 7-8: Publish Portfolio on Behance","Week 9-10: Apply for UI Designer Jobs","Week 11-12: Interview + Resume Ready"],"HR Executive":["Week 1-2: Learn HR Basics - Recruitment Process","Week 3-4: Learn Communication + Interview Coordination","Week 5-6: Learn Excel + HR Tools","Week 7-8: Do 1 HR Internship / Project","Week 9-10: Apply for HR Executive Jobs","Week 11-12: Interview + Resume Ready"],"Digital Marketing":["Week 1-2: Learn Digital Marketing Basics","Week 3-4: Learn SEO + Social Media Marketing","Week 5-6: Learn Google Ads + Analytics","Week 7-8: Run 1 Live Campaign Project","Week 9-10: Apply for Digital Marketing Jobs","Week 11-12: Interview + Portfolio Ready"],"Content Writer":["Week 1-2: Learn Content Writing Basics + Grammar","Week 3-4: Learn SEO Content Writing","Week 5-6: Write 5 Blogs + Portfolio","Week 7-8: Learn Canva + Social Media Content","Week 9-10: Apply for Content Writer Jobs","Week 11-12: Interview + Resume Ready"],"Accountant":["Week 1-2: Learn Accounting Basics - Tally","Week 3-4: Learn Excel + GST Basics","Week 5-6: Learn Tally Prime Practically","Week 7-8: Do 1 Accounting Project","Week 9-10: Apply for Accountant Jobs","Week 11-12: Interview + Resume Ready"],"Sales Executive":["Week 1-2: Learn Sales Basics + Communication","Week 3-4: Learn Customer Handling + CRM","Week 5-6: Learn Excel + Lead Management","Week 7-8: Do 1 Sales Internship","Week 9-10: Apply for Sales Executive Jobs","Week 11-12: Interview + Resume Ready"],"IT Support Engineer":["Week 1-2: Learn Computer Hardware + Networking","Week 3-4: Learn Windows + Troubleshooting","Week 5-6: Learn Ticketing Tools + Customer Support","Week 7-8: Do 1 Support Project","Week 9-10: Apply for IT Support Jobs","Week 11-12: Interview + Resume Ready"]}
def live_collect(q):
 ql=q.strip().lower(); proof=0; found=False; links=[]
 headers={"User-Agent":"Mozilla/5.0"}
 try:
  url="https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch="+urllib.parse.quote(q)+"&format=json"; r=requests.get(url,headers=headers,timeout=10); res=r.json().get("query",{}).get("search",[])
  for it in res:
   title=it.get("title","") or ""
   if ql in title.lower() or title.lower() in ql: proof+=60; found=True; links.append("https://en.wikipedia.org/wiki/"+title.replace(" ","_")); break
 except Exception: pass
 try:
  url="https://api.opencorporates.com/companies/search?q="+urllib.parse.quote(q)+"&per_page=3"; r=requests.get(url,headers=headers,timeout=10); comps=r.json().get("results",{}).get("companies",[]) or []
  for c in comps:
   nm=(c.get("company",{}) or {}).get("name","") or ""
   if ql in nm.lower() or nm.lower() in ql: proof+=40; found=True; break
 except Exception: pass
 try:
  clean=re.sub(r"[^a-z0-9]","",ql)
  if clean:
   for dom in ["https://www."+clean+".com","https://"+clean+".com"]:
    try:
     r=requests.get(dom,headers=headers,timeout=5)
     if r.status_code==200: proof+=20; found=True; links.append(dom); break
    except Exception: continue
 except Exception: pass
 return {"proof":max(0,min(100,proof)),"found":found,"links":links}
def make_cert(name,score_text):
 try: from PIL import Image, ImageDraw, ImageFont
 except Exception: return None
 W,H=1200,750; img=Image.new("RGB",(W,H),(10,10,30)); d=ImageDraw.Draw(img); d.rectangle([20,20,W-20,H-20],outline=(124,58,237),width=6)
 def ft(sz):
  try: return ImageFont.truetype("arial.ttf",sz)
  except Exception: return ImageFont.load_default()
 d.text((W//2,90),"INTERSAFE",font=ft(60),fill=(96,165,250),anchor="ma"); d.text((W//2,155),"CERTIFICATE OF ACHIEVEMENT",font=ft(36),fill=(255,255,255),anchor="ma"); d.text((W//2,210),"Safety Champion",font=ft(52),fill=(250,204,21),anchor="ma"); d.text((W//2,300),"This certificate is proudly presented to",font=ft(28),fill=(203,213,225),anchor="ma"); d.text((W//2,360),name.upper(),font=ft(58),fill=(255,255,255),anchor="ma"); d.text((W//2,460),"For scoring "+score_text+" in Cyber Safety Assessment",font=ft(28),fill=(203,213,225),anchor="ma"); d.text((W//2,500),"For complete knowledge of Fake Jobs, Fake Companies",font=ft(26),fill=(203,213,225),anchor="ma"); d.text((W//2,530),"and Website Scams.",font=ft(26),fill=(203,213,225),anchor="ma"); d.text((150,640),"Date: "+datetime.now().strftime("%d %B %Y"),font=ft(24),fill=(255,255,255),anchor="la"); d.text((W-150,640),"INTERSAFE - Verified",font=ft(24),fill=(96,165,250),anchor="ra"); d.text((W//2,690),"Be Aware. Be Secure. Be INTERSAFE.",font=ft(22),fill=(148,163,184),anchor="ma"); buf=io.BytesIO(); img.save(buf,format="PNG"); buf.seek(0); return buf.getvalue()
def db():
 c=sqlite3.connect(str(DB)); c.row_factory=sqlite3.Row; return c
def init_db():
 c=db(); c.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, password_hash TEXT, created_at TEXT)"); c.execute("CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY, user_email TEXT, company TEXT, company_norm TEXT, website TEXT, score INTEGER, ghost INTEGER, verdict TEXT, reasons TEXT, created_at TEXT)"); c.execute("CREATE TABLE IF NOT EXISTS feedback (id INTEGER PRIMARY KEY, user_email TEXT, company TEXT, type TEXT, message TEXT, created_at TEXT)"); c.execute("CREATE TABLE IF NOT EXISTS certificates (id INTEGER PRIMARY KEY, user_email TEXT, name TEXT, score TEXT, created_at TEXT)"); c.execute("CREATE TABLE IF NOT EXISTS interviews (id INTEGER PRIMARY KEY, user_email TEXT, role TEXT, score INTEGER, total INTEGER, created_at TEXT)"); c.execute("CREATE TABLE IF NOT EXISTS applications (id INTEGER PRIMARY KEY, user_email TEXT, title TEXT, company TEXT, status TEXT, note TEXT, created_at TEXT)"); c.execute("CREATE TABLE IF NOT EXISTS scam_alerts (id INTEGER PRIMARY KEY, user_email TEXT, title TEXT, detail TEXT, scam_type TEXT, created_at TEXT)"); c.commit(); c.close()
init_db()
def hash_pw(p): return hashlib.sha256(p.encode()).hexdigest()
def norm(n): return re.sub(r"[^a-z0-9]","",n.lower().strip())
def pct_calc(P):
 checks=[P.get("name"),P.get("email"),P.get("age"),P.get("location"),P.get("course"),P.get("college"),P.get("skills"),P.get("headline"),P.get("pref_locations"),P.get("pref_salary"),P.get("gender")]; got=sum(1 for v in checks if v and str(v).strip() and str(v).strip()!="[]"); return int(got/len(checks)*100)
def analyze(company,website="",job_source="",job_role="",salary_offer=""):
 live=live_collect(company); proof=live["proof"]
 if not live["found"]: return {"company":company,"website":website,"score":5,"ghost":95,"status":"Not Found","verdict":"No Company Detected","flags":["No Company Detected - No company with this name was found on the internet","No official website found"],"reasons":["Live Check: "+company+" was not found on Wikipedia / OpenCorporates / Official Website. Proof: "+str(proof)+"/100","No real company exists with this name. If anyone is offering a job with this name, it is 100% FAKE."],"intern_link":""}
 score=90 if proof>=80 else 82 if proof>=60 else 65 if proof>=40 else 50
 if job_source in ["WhatsApp / Telegram","Instagram / Facebook"]: score-=20
 if salary_offer:
  nums=re.findall(r"\d+",salary_offer.replace(",",""))
  if nums and int(nums[0])>=40000 and job_role.lower() in ["data entry","work from home","typing"]: score-=25
 score=max(5,min(100,score)); ghost=100-score; verdict="Safe Signs" if score>=70 else "Needs Checking" if score>=40 else "High Risk"; reasons=["Live Check: "+company+" was found on the internet. Proof: "+str(proof)+"/100"]+["Official Link: "+l for l in live["links"]]; flags=[]
 if job_source in ["WhatsApp / Telegram","Instagram / Facebook"]: flags.append("Offer came from "+job_source+" - scam chances are higher")
 if not website: flags.append("No official website provided")
 return {"company":company,"website":website,"score":score,"ghost":ghost,"status":"Found","verdict":verdict,"flags":flags,"reasons":reasons,"intern_link":""}
for k,v in {"user":None,"page":"Dashboard","result":None,"pending_company":"","profile_skills":"Python, SQL, HTML","show_login":False,"login_mode":"User Login","show_signup":False,"rec_tab":"Recommended","selected_jobs":[],"hidden_jobs":[],"saved_jobs":[],"pref_role":"","pref_loc":"Mumbai","pref_sal":"50,000","sidebar_search":"","assessment_score":None,"cert_name":"","interview_role":"Cyber Security","interview_started":False,"interview_result":None,"detail_job":None,"open_course":None,"show_roadmap":None,"my_courses":[],"done_topics":[],"roadmap_done":[],"resource_open":None}.items():
 if k not in st.session_state: st.session_state[k]=v
st.markdown("<style>.stApp{background:#050510;color:white}header{visibility:hidden}.block-container{padding-top:.5rem;max-width:1450px}h1,h2,h3,p,label{color:white!important}h1 a,h2 a,h3 a{display:none!important}.kpi{background:#151522;border:1px solid #2a2a3d;border-radius:14px;padding:16px}.kpi p{color:#9ca3af!important;font-size:12px;margin:0!important}.kpi h2{margin:6px 0!important}.card{background:#151522;border:1px solid #2a2a3d;border-radius:14px;padding:18px}.pro-card{background:#10101d;border:1px solid #26263a;border-radius:16px;padding:22px}.pro-label{font-size:12px;font-weight:700;letter-spacing:.6px;color:#94a3b8!important;text-transform:uppercase;margin-bottom:6px}.badge{display:inline-block;padding:3px 10px;border-radius:999px;font-size:11px;font-weight:700}.badge-green{background:#14532d;color:#bbf7d0}.badge-yellow{background:#713f12;color:#fde68a}.badge-red{background:#7f1d1d;color:#fecaca}div[data-testid='stButton']>button{border-radius:10px!important;background:linear-gradient(90deg,#7c3aed,#6366f1)!important;color:white!important;border:1px solid #4f46e5!important;font-weight:700!important}div[data-testid='stSidebar']{background:linear-gradient(180deg,#0b1226 0%,#0a0a1a 100%)!important;border-right:1px solid #1e293b}div[data-testid='stSidebar'] button{background:linear-gradient(90deg,#7c3aed,#6366f1)!important;border:none!important;color:white!important;text-align:center!important;padding:12px 16px!important;font-size:15px!important;font-weight:600!important;border-radius:12px!important;margin-bottom:8px!important}.sidebar-group{font-size:11px;font-weight:800;letter-spacing:1.5px;color:#94a3b8!important;padding:14px 8px 6px 8px;text-transform:uppercase}.rec-card{background:#fff;border:1px solid #e5e7eb;border-radius:16px;padding:20px;color:#111827}.rec-card h3,.rec-card span{color:#111827!important}.rec-card p{color:#4b5563!important}</style>",unsafe_allow_html=True)
if not st.session_state.user and not st.session_state.show_login:
 n1,n2,n3=st.columns([1.2,2,.6])
 with n1: st.markdown("<div style='display:flex;gap:8px;'><div style='font-size:28px;'>🛡</div><b style='font-size:20px;'>INTERSAFE</b></div>",unsafe_allow_html=True)
 with n2: st.markdown("<div style='text-align:center;padding-top:10px;color:#cbd5e1;font-size:14px;'>Home &nbsp; About &nbsp; Features &nbsp; Resources &nbsp; Contact</div>",unsafe_allow_html=True)
 with n3:
  if st.button("Login",key="landing_login_btn"): st.session_state.show_login=True; st.rerun()
 st.divider(); h1,h2=st.columns([1.3,1])
 with h1:
  st.markdown("<span style='background:rgba(34,197,94,.15);border:1px solid #22c55e;color:#bbf7d0;padding:6px 12px;border-radius:999px;font-size:12px;font-weight:700;'>Stay Safe. Stay Informed.</span>",unsafe_allow_html=True); st.markdown("<h1 style='font-size:52px;line-height:1.05;'>Welcome to<br><span style='color:#3b82f6;'>INTERSAFE</span></h1><p style='font-size:17px;color:#cbd5e1;'>Your Smart Cybersecurity Companion</p><p style='color:#94a3b8;'>Verify jobs, check companies, and browse the web safely.</p>",unsafe_allow_html=True)
  b1,b2=st.columns([1,1])
  with b1:
   if st.button("Get Started",use_container_width=True,key="get_started"): st.session_state.show_login=True; st.rerun()
  with b2:
   if st.button("Learn More",use_container_width=True,key="learn_more"): st.session_state.show_login=True; st.rerun()
 with h2: st.markdown("<div style='text-align:center;background:radial-gradient(circle,#1e40af 0%,transparent 70%);border-radius:24px;padding:30px;'><div style='font-size:110px;'>🛡</div><div style='font-size:14px;color:#93c5fd;'>Protected by INTERSAFE</div></div>",unsafe_allow_html=True)
 st.divider(); c1,c2,c3=st.columns(3)
 with c1: st.markdown("<div style='background:rgba(30,58,138,.35);border:1px solid #2563eb;border-radius:16px;padding:20px;'><div style='font-size:36px;'>💼</div><h3>Job Safety Checker</h3><p style='color:#cbd5e1;'>Detect fake job offers.</p></div>",unsafe_allow_html=True)
 with c2: st.markdown("<div style='background:rgba(30,58,138,.35);border:1px solid #2563eb;border-radius:16px;padding:20px;'><div style='font-size:36px;'>🏢</div><h3>Company Verification</h3><p style='color:#cbd5e1;'>Know if the company is trustworthy.</p></div>",unsafe_allow_html=True)
 with c3: st.markdown("<div style='background:rgba(30,58,138,.35);border:1px solid #2563eb;border-radius:16px;padding:20px;'><div style='font-size:36px;'>🌐</div><h3>Website Safety Checker</h3><p style='color:#cbd5e1;'>Check website risk.</p></div>",unsafe_allow_html=True)
 st.divider(); st.markdown("<h2 style='text-align:center;'>Why Choose <span style='color:#60a5fa;'>INTERSAFE?</span></h2><div style='text-align:center;background:linear-gradient(90deg,#0f172a,#1e3a8a);border-radius:16px;padding:20px;'><h3>Be Aware. Be Secure. Be INTERSAFE.</h3></div>",unsafe_allow_html=True); st.stop()
if not st.session_state.user and st.session_state.show_login:
 if st.button("Back to Home",key="back_home"): st.session_state.show_login=False; st.rerun()
 left,right=st.columns([1,1.25],gap="medium")
 with left: st.markdown("<div style='background:linear-gradient(180deg,#0a0a2e,#0f172a,#1e1b4b);border:1px solid #312e81;border-radius:20px;padding:32px 24px;text-align:center;'><div style='font-size:56px;'>🛡</div><div style='font-size:32px;font-weight:800;color:#38bdf8;'>INTERSAFE</div><div style='color:#94a3b8;font-size:12px;'>Secure - Verify - Stay Safe</div><div style='font-size:18px;font-weight:700;margin-top:20px;'>Cyber Safety<br>is Everyone's Right</div><div style='font-size:78px;'>🧑💻</div><div style='background:#0ea5e9;color:white;border-radius:10px;padding:6px 10px;font-size:13px;font-weight:700;display:inline-block;'>Protected</div></div>",unsafe_allow_html=True)
 with right:
  st.markdown("<div style='text-align:center;'><div style='font-size:28px;font-weight:800;'>Welcome Back!</div><div style='color:#94a3b8;font-size:13px;'>Login to continue to INTERSAFE</div></div>",unsafe_allow_html=True)
  t1,t2=st.columns(2)
  with t1:
   if st.button("User Login",key="mode_user",use_container_width=True): st.session_state.login_mode="User Login"; st.rerun()
  with t2:
   if st.button("Admin Login",key="mode_admin",use_container_width=True): st.session_state.login_mode="Admin Login"; st.rerun()
  st.caption("Selected: "+st.session_state.login_mode)
  if not st.session_state.show_signup:
   email=st.text_input("Email Address",placeholder="Enter your email",key="l_email"); pw=st.text_input("Password",type="password",placeholder="Enter your password",key="l_pw"); st.checkbox("Remember Me",key="remember_me")
   if st.button("Login",use_container_width=True,key="login_main_btn"):
    c=db(); row=c.execute("SELECT * FROM users WHERE email=? AND password_hash=?",(email.strip().lower(),hash_pw(pw))).fetchone(); c.close()
    if row:
     if st.session_state.login_mode=="Admin Login" and "admin" not in email.lower(): st.error("Admin Login requires an admin email.")
     else: st.session_state.user=dict(row); st.session_state.page="Dashboard"; st.rerun()
    else: st.error("Invalid email or password.")
   if st.button("Create New Account",key="go_signup"): st.session_state.show_signup=True; st.rerun()
  else:
   name=st.text_input("Full Name",key="s_name"); email2=st.text_input("Email Address",key="s_email"); pw2=st.text_input("Password",type="password",key="s_pw")
   if st.button("Create Account",use_container_width=True):
    if not name or not email2 or not pw2: st.warning("Please fill all fields.")
    else:
     try: c=db(); c.execute("INSERT INTO users (name,email,password_hash,created_at) VALUES (?,?,?,?)",(name,email2.strip().lower(),hash_pw(pw2),datetime.now().strftime("%Y-%m-%d %H:%M"))); c.commit(); c.close(); st.success("Account created! Now please Login."); st.session_state.show_signup=False; st.rerun()
     except Exception: st.error("This email is already registered.")
   if st.button("Back to Login",key="back_login"): st.session_state.show_signup=False; st.rerun()
 st.stop()
user=st.session_state.user; user_email=user.get("email",""); first_name=user.get("name","").split()[0] if user.get("name") else "User"
with st.sidebar:
 st.markdown("<div style='text-align:center;padding:14px 0 6px 0;'><div style='font-size:42px;'>🛡</div><div style='font-size:20px;font-weight:800;'>INTERSAFE</div></div>",unsafe_allow_html=True)
 st.text_input("Search features",placeholder="🔍 Search features...",label_visibility="collapsed",key="sidebar_search")
 def _nav(icon,label):
  if st.session_state.page==label: st.markdown("<div style='background:linear-gradient(90deg,#2563eb,#3b82f6);color:white;padding:12px 16px;border-radius:12px;font-weight:700;font-size:15px;margin-bottom:8px;text-align:center;'>"+icon+" &nbsp; "+label+"</div>",unsafe_allow_html=True)
  elif st.button(icon+"  "+label,key="nav_"+label,use_container_width=True): st.session_state.page=label; st.rerun()
 def _show(label):
  q=(st.session_state.sidebar_search or "").strip().lower(); return (not q) or (q in label.lower())
 st.markdown("<div class='sidebar-group'>Main</div>",unsafe_allow_html=True)
 if _show("Dashboard"): _nav("🏠","Dashboard")
 if _show("Check Website"): _nav("🌐","Check Website")
 if _show("Job Safety Checker"): _nav("💼","Job Safety Checker")
 if _show("Company Verification"): _nav("🏢","Company Verification")
 st.markdown("<div class='sidebar-group'>Explore</div>",unsafe_allow_html=True)
 if _show("Companies"): _nav("🏢","Companies")
 if _show("Interview Practice"): _nav("🎤","Interview Practice")
 if _show("Resume Score"): _nav("📝","Resume Score")
 if _show("Apply Tracker"): _nav("📌","Apply Tracker")
 if _show("Scam Alert Wall"): _nav("🚨","Scam Alert Wall")
 if _show("Salary Predictor"): _nav("💰","Salary Predictor")
 if _show("Scam Message Checker"): _nav("📩","Scam Message Checker")
 if _show("Reports"): _nav("📊","Reports")
 if _show("Resources"): _nav("📚","Resources")
 if _show("Job Opportunities"): _nav("💼","Job Opportunities")
 if _show("Internship Opportunities"): _nav("🎓","Internship Opportunities")
 if _show("Job Detail"): _nav("📋","Job Detail")
 if _show("Learning Hub"): _nav("📚","Learning Hub")
 if _show("Career Roadmap"): _nav("🗺️","Career Roadmap")
 st.markdown("<div class='sidebar-group'>My Account</div>",unsafe_allow_html=True)
 if _show("CV Upload"): _nav("📄","CV Upload")
 if _show("Bulk Verification"): _nav("📦","Bulk Verification")
 if _show("Verification History"): _nav("🕘","Verification History")
 if _show("Feedback"): _nav("💬","Feedback")
 if _show("Profile"): _nav("👤","Profile")
 if _show("Settings"): _nav("⚙","Settings")
 st.markdown("<div style='height:8px;border-top:1px solid #2a2a3d;margin-top:10px;'></div>",unsafe_allow_html=True)
 _pn=user.get("name","Bhakti Avhad"); _pi=_pn[0].upper() if _pn else "B"
 st.markdown("<div style='background:#151522;border:1px solid #2a2a3d;border-radius:12px;padding:12px;display:flex;gap:10px;align-items:center;margin-bottom:8px;'><div style='width:38px;height:38px;border-radius:50%;background:linear-gradient(135deg,#7c3aed,#6366f1);display:flex;align-items:center;justify-content:center;font-weight:800;font-size:18px;'>"+_pi+"</div><div><div style='font-weight:700;font-size:14px;'>"+_pn+"</div><div style='font-size:11px;color:#94a3b8;'>Verified Student</div></div></div>",unsafe_allow_html=True)
 if st.button("Logout",key="nav_logout",use_container_width=True): st.session_state.user=None; st.session_state.result=None; st.session_state.show_login=False; st.rerun()
page=st.session_state.page
def save_history(res):
 c=db(); c.execute("INSERT INTO history (user_email,company,company_norm,website,score,ghost,verdict,reasons,created_at) VALUES (?,?,?,?,?,?,?,?,?)",(user_email,res["company"],norm(res["company"]),res["website"],res["score"],res["ghost"],res["verdict"]," | ".join(res["reasons"]+res["flags"]),datetime.now().strftime("%Y-%m-%d %H:%M"))); c.commit(); c.close()
def get_history():
 c=db(); rows=c.execute("SELECT * FROM history WHERE user_email=? ORDER BY id DESC",(user_email,)).fetchall(); c.close(); return [dict(r) for r in rows]
def badge(v):
 if "Safe" in v: return "<span class='badge badge-green'>Safe Signs</span>"
 if "Needs" in v: return "<span class='badge badge-yellow'>Needs Checking</span>"
 if "No Company" in v: return "<span class='badge badge-red'>No Company Detected</span>"
 return "<span class='badge badge-red'>High Risk</span>"
def show_result(res):
 if res["verdict"]=="No Company Detected":
  st.error("No Company Detected - No company with this name exists!"); st.warning("If anyone is offering a job with this name, do NOT share money, OTP or documents. This is fake."); st.markdown("<div class='card'><h3>"+res["company"]+"</h3><p>Proof: 0/100 - Status: Not Found</p></div>",unsafe_allow_html=True); st.subheader("Verification Reasons")
  for r in res["reasons"]: st.write("• "+r)
  return
 st.markdown("<div class='card'><div style='display:flex;justify-content:space-between;'><div><h3 style='margin:0;'>"+res["company"]+"</h3><p style='color:#9ca3af;'>Website: "+(res["website"] or "Not provided")+" - Status: "+res["status"]+"</p></div><div>"+badge(res["verdict"])+"</div></div></div>",unsafe_allow_html=True); st.divider(); c1,c2,c3=st.columns(3)
 with c1: st.markdown("<div class='kpi'><p>SAFETY SCORE</p><h2>"+str(res["score"])+"%</h2></div>",unsafe_allow_html=True)
 with c2: st.markdown("<div class='kpi'><p>GHOST RISK</p><h2>"+str(res["ghost"])+"%</h2></div>",unsafe_allow_html=True)
 with c3: st.markdown("<div class='kpi'><p>VERDICT</p><h2 style='font-size:20px'>"+res["verdict"]+"</h2></div>",unsafe_allow_html=True)
 st.divider(); st.subheader("Red Flags")
 if res["flags"]:
  for f in res["flags"]: st.warning(f)
 else: st.success("No major red flags detected")
 st.subheader("Verification Reasons")
 for r in res["reasons"]: st.write("• "+r)
 st.info("This is an indicative screening assessment.")
def verify_flow(company,website="",job_source="",job_role="",salary_offer=""):
 res=analyze(company,website,job_source,job_role,salary_offer); save_history(res); st.session_state.result=res; st.rerun()
if page=="Dashboard":
 hist=get_history(); total=len(hist); high_n=len([h for h in hist if "High" in h["verdict"]])
 s1,s2,s3=st.columns([3,.4,1.2])
 with s1: st.text_input("Search",placeholder="Search features... (e.g. job, company)",label_visibility="collapsed",key="dash_search")
 with s2: st.markdown("<div style='text-align:center;font-size:20px;padding-top:4px;'>🔔</div>",unsafe_allow_html=True)
 with s3: st.markdown("<div style='display:flex;gap:8px;justify-content:flex-end;'><div style='width:36px;height:36px;border-radius:50%;background:#2563eb;display:flex;align-items:center;justify-content:center;font-weight:800;'>"+first_name[0].upper()+"</div><b>"+user.get("name","")+"</b></div>",unsafe_allow_html=True)
 st.markdown("<div style='background:linear-gradient(90deg,#0f172a,#1e3a8a,#0f172a);border:1px solid #1e40af;border-radius:16px;padding:20px;'><div style='display:flex;justify-content:space-between;'><div style='display:flex;gap:16px;'><div style='font-size:48px;'>🛡</div><div><h2 style='margin:0;'>Hello, "+first_name+"!</h2><p style='color:#38bdf8;font-weight:700;'>Welcome back to INTERSAFE</p><p style='color:#94a3b8;font-size:13px;'>Stay alert. Stay safe in the digital world.</p></div></div><div style='background:#14532d;border:1px solid #22c55e;color:#bbf7d0;border-radius:999px;padding:8px 14px;height:fit-content;font-size:13px;font-weight:700;'>All Systems Secure</div></div></div>",unsafe_allow_html=True); st.divider(); k1,k2,k3,k4=st.columns(4)
 with k1: st.markdown("<div style='background:linear-gradient(135deg,#1e3a8a,#0ea5e9);border-radius:14px;padding:16px;'><div>Websites Scanned</div><h1>"+str(total+24)+"+</h1><p style='font-size:12px;color:#bfdbfe;'>12% this week</p></div>",unsafe_allow_html=True)
 with k2: st.markdown("<div style='background:linear-gradient(135deg,#14532d,#22c55e);border-radius:14px;padding:16px;'><div>Threats Blocked</div><h1>"+str(high_n+8)+"</h1><p style='font-size:12px;color:#bbf7d0;'>20% this week</p></div>",unsafe_allow_html=True)
 with k3: st.markdown("<div style='background:linear-gradient(135deg,#4c1d95,#a855f7);border-radius:14px;padding:16px;'><div>Jobs Verified</div><h1>"+str(total+15)+"</h1><p style='font-size:12px;color:#ddd6fe;'>18% this week</p></div>",unsafe_allow_html=True)
 with k4: st.markdown("<div style='background:linear-gradient(135deg,#9a3412,#f59e0b);border-radius:14px;padding:16px;'><div>Companies Checked</div><h1>"+str(total+12)+"</h1><p style='font-size:12px;color:#fed7aa;'>23% this week</p></div>",unsafe_allow_html=True)
 st.divider(); b1,b2,b3=st.columns([1,1.2,1])
 with b1:
  st.markdown("<div class='card'><b>Security Overview</b>",unsafe_allow_html=True); sv=95 if total==0 else max(60,min(99,int(sum([h["score"] for h in hist])/total))) if total else 95; st.markdown("<div style='text-align:center;margin:14px 0;'><div style='width:120px;height:120px;border-radius:50%;border:10px solid #22c55e;border-top-color:#1e293b;margin:0 auto;display:flex;flex-direction:column;align-items:center;justify-content:center;'><div style='font-size:28px;font-weight:800;'>"+str(sv)+"%</div><div style='font-size:11px;color:#94a3b8;'>Security Score</div></div></div><p style='font-size:13px;'>Website Safety<br>Job Safety<br>Company Verification<br>Account Security</p></div>",unsafe_allow_html=True)
 with b2:
  st.markdown("<div class='card'><b>Activity Trend</b>",unsafe_allow_html=True); cdf=pd.DataFrame({"Scans":[40,55,48,65,52,70,62],"Threats":[10,15,12,20,14,18,16]},index=["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]); st.line_chart(cdf,height=210); st.markdown("</div>",unsafe_allow_html=True)
 with b3:
  st.markdown("<div class='card'><b>Quick Actions</b></div>",unsafe_allow_html=True)
  if st.button("Scan a Website",use_container_width=True): st.session_state.page="Check Website"; st.rerun()
  if st.button("Check a Job",use_container_width=True): st.session_state.page="Job Safety Checker"; st.rerun()
  if st.button("Verify a Company",use_container_width=True): st.session_state.page="Company Verification"; st.rerun()
  if st.button("Interview Practice",use_container_width=True): st.session_state.page="Interview Practice"; st.rerun()
  st.markdown("<div class='card' style='margin-top:12px;background:linear-gradient(135deg,#4c1d95,#1e3a8a);text-align:center;'><div style='font-size:28px;'>🛡</div><h3>Be Aware.<br>Be Secure.</h3><p style='font-size:12px;color:#cbd5e1;'>Together for a safer digital world.</p></div>",unsafe_allow_html=True)
elif page=="Check Website":
 st.markdown("<div><span style='font-size:12px;font-weight:700;color:#38bdf8;'>INTERSAFE - WEBSITE SAFETY</span></div><h1 style='font-size:34px;'>Check Website</h1><p style='color:#94a3b8;'>Verify any link in 10 seconds before clicking it.</p>",unsafe_allow_html=True); url=st.text_input("Website URL *",placeholder="example.com or https://example.com",key="cw_url"); src=st.selectbox("Where Did You Get This Link?",["WhatsApp / Telegram","Instagram / Facebook","SMS / Email","Google Search","Shared by a Friend","Not Sure"],key="cw_src"); pur=st.selectbox("Why Are You Opening It?",["Job / Offer","Shopping / Payment","Login / OTP","News / Info","Download"],key="cw_pur")
 if st.button("Scan Website",use_container_width=True,key="cw_scan"):
  if not url.strip(): st.warning("Please enter a website link.")
  else: clean=url.strip().replace("https://","").replace("http://","").split("/")[0]; verify_flow(clean,url.strip())
 st.caption("Note: Genuine websites never ask for OTP or password through a link.")
 st.divider()
 if st.session_state.result: show_result(st.session_state.result)
elif page=="Job Safety Checker":
 st.markdown("<div><span style='font-size:12px;font-weight:700;color:#38bdf8;'>INTERSAFE - VERIFICATION TOOL</span></div><h1 style='font-size:34px;'>Job Safety Checker</h1><p style='color:#94a3b8;'>Is this job offer real or a scam? Verify before paying anything.</p>",unsafe_allow_html=True); js_src=st.selectbox("Where Did You Get This Job? *",SRC,index=0,key="js_src"); comp_c=st.selectbox("Company Name *",COMP,index=0,key="js_comp"); comp_custom=""
 if comp_c=="Other / Type Manually": comp_custom=st.text_input("Enter Company Name *",placeholder="Enter the complete company name",key="js_comp_c")
 role_c=st.selectbox("Job Role *",ROLE,index=0,key="js_role"); role_custom=""
 if role_c=="Other / Type Manually": role_custom=st.text_input("Enter Job Role *",placeholder="Enter your job role",key="js_role_c")
 c1,c2=st.columns(2)
 with c1:
  sal_c=st.selectbox("Salary Offer",SAL,index=0,key="js_sal"); sal_v=""
  if sal_c=="Below 10000": sal_v="8000"
  elif sal_c=="10000 - 20000": sal_v="15000"
  elif sal_c=="20000 - 35000": sal_v="25000"
  elif sal_c=="35000 - 50000": sal_v="40000"
  elif sal_c=="50000 - 80000": sal_v="60000"
  elif sal_c=="Above 80000": sal_v="90000"
 with c2: jtype=st.selectbox("Job Type",["Full Time","Part Time","Work From Home","Internship"],key="js_type")
 if st.button("Check Job Safety",use_container_width=True,key="js_check"):
  fc=comp_custom.strip() if comp_c=="Other / Type Manually" else comp_c; fr=role_custom.strip() if role_c=="Other / Type Manually" else role_c
  if not fc: st.warning("Please select or enter a company name.")
  elif not fr: st.warning("Please select or enter a job role.")
  else: verify_flow(fc,"",js_src,fr,sal_v)
 st.caption("Note: A genuine company never asks for joining fees.")
 st.divider()
 if st.session_state.result: show_result(st.session_state.result)
elif page=="Company Verification":
 st.title("Company Verification"); comp=st.text_input("Company Name *",placeholder="Enter company name",value=st.session_state.pending_company); web=st.text_input("Company Website (Optional)",placeholder="example.com")
 if st.button("Verify Company",use_container_width=True):
  if not comp.strip(): st.warning("Please enter a company name.")
  else: verify_flow(comp.strip(),web.strip())
 st.divider()
 if st.session_state.result: show_result(st.session_state.result)
elif page=="Companies":
 st.markdown("<h1>Companies</h1><p style='color:#94a3b8;'>Top companies with ratings, reviews, type and industry.</p>",unsafe_allow_html=True); left,right=st.columns([1,2.2])
 with left:
  st.markdown("<div class='pro-card'><h3>All Filters</h3></div>",unsafe_allow_html=True); f_type=st.multiselect("Company Type",["Corporate","Foreign MNC","Startup","Indian MNC"],key="comp_type_f"); f_loc=st.multiselect("Location",["Mumbai","Bengaluru","Delhi / NCR","Pune","Chennai","Hyderabad","Ahmedabad"],key="comp_loc_f"); f_ind=st.multiselect("Industry",["IT Services","Internet","Retail","Medical","Recruitment","Software Product","Pharmaceutical","Analytics","EdTech","Industrial Equipment"],key="comp_ind_f"); f_nat=st.selectbox("Nature",["All","B2B","B2C","SaaS"],key="comp_nat_f"); f_s=st.text_input("Search Company",placeholder="Type a name",key="comp_search_f")
  if st.button("Clear All Filters",key="comp_clear"): st.session_state.comp_type_f=[]; st.session_state.comp_loc_f=[]; st.session_state.comp_ind_f=[]; st.session_state.comp_nat_f="All"; st.session_state.comp_search_f=""; st.rerun()
 with right:
  items=list(COMP_DIR)
  if f_type: items=[x for x in items if x[3] in f_type]
  if f_loc: items=[x for x in items if x[5] in f_loc]
  if f_ind: items=[x for x in items if x[4] in f_ind]
  if f_nat!="All": items=[x for x in items if x[6]==f_nat]
  if f_s: items=[x for x in items if f_s.lower() in x[0].lower()]
  st.markdown("<p style='font-weight:700;'>Showing "+str(len(items))+" companies</p>",unsafe_allow_html=True); c1,c2=st.columns(2)
  for i,(nm,rt,rv,typ,ind,loc,nat) in enumerate(items):
   with [c1,c2][i%2]:
    st.markdown("<div class='pro-card' style='padding:16px;margin-bottom:14px;'><h3>"+nm+"</h3><p>⭐ "+str(rt)+" | "+str(rv)+" reviews</p><p style='font-size:12px;color:#94a3b8;'>📍 "+loc+" - "+nat+"</p><p><span style='background:#1e3a8a;padding:4px 10px;border-radius:999px;font-size:12px;'>"+typ+"</span> &nbsp; <span style='background:#26263a;padding:4px 10px;border-radius:999px;font-size:12px;'>"+ind+"</span></p></div>",unsafe_allow_html=True)
    if st.button("Verify Company",key="comp_verify_"+nm,use_container_width=True): st.session_state.pending_company=nm; st.session_state.page="Company Verification"; st.rerun()
elif page=="Interview Practice":
 st.markdown("<h1>🎤 AI Interview Practice</h1><p style='color:#94a3b8;'>Practice here before your real interview.</p>",unsafe_allow_html=True); role=st.selectbox("Interview Role *",list(IQ.keys()),key="int_role")
 if st.button("Start Interview",use_container_width=True,key="start_int"): st.session_state.interview_role=role; st.session_state.interview_started=True; st.session_state.interview_result=None
 if st.session_state.interview_started:
  st.divider(); st.markdown("<h3>"+st.session_state.interview_role+" - Questions</h3>",unsafe_allow_html=True); qs=IQ.get(st.session_state.interview_role,IQ["Cyber Security"])
  for i,(q,kw,model) in enumerate(qs): st.markdown("<div class='card' style='padding:16px;margin-bottom:10px;'><b>Q"+str(i+1)+". "+q+"</b></div>",unsafe_allow_html=True); st.text_area("Your Answer Q"+str(i+1),placeholder="Write your answer here... 2-3 lines",key="ans_"+str(i),height=80)
  if st.button("Submit All Answers - Get Score",use_container_width=True,key="submit_int"):
   total=0; details=[]
   for i,(q,kw,model) in enumerate(qs):
    ans=st.session_state.get("ans_"+str(i),"") or ""; sc,fb=score_ans(ans,kw); total+=sc; details.append({"q":q,"ans":ans,"score":sc,"feedback":fb,"model":model})
   st.session_state.interview_result={"total":total,"details":details,"role":st.session_state.interview_role}
   try: c=db(); c.execute("INSERT INTO interviews (user_email,role,score,total,created_at) VALUES (?,?,?,?,?)",(user_email,st.session_state.interview_role,total,30,datetime.now().strftime("%Y-%m-%d %H:%M"))); c.commit(); c.close()
   except Exception: pass
   st.rerun()
 if st.session_state.interview_result:
  res=st.session_state.interview_result; total=res["total"]; st.divider()
  if total>=25: st.balloons(); st.success("Excellent! Total Score: "+str(total)+"/30 - Interview Ready!")
  elif total>=18: st.success("Good! Total Score: "+str(total)+"/30")
  else: st.warning("Total Score: "+str(total)+"/30 - Read the model answers and try again.")
  st.progress(total/30)
  for i,d in enumerate(res["details"]): st.markdown("<div class='card' style='padding:16px;margin-bottom:12px;'><b>Q"+str(i+1)+". "+d["q"]+"</b><p><b>Your Answer:</b> "+(d["ans"] or "(Empty)")+"</p><p><b>Score:</b> "+str(d["score"])+"/10 | "+d["feedback"]+"</p><p style='color:#bbf7d0;'><b>Model Answer:</b> "+d["model"]+"</p></div>",unsafe_allow_html=True)
  if st.button("Practice Again",use_container_width=True,key="prac_again"): st.session_state.interview_result=None; st.rerun()
elif page=="Resume Score":
 st.markdown("<h1>📝 Resume Score + AI Resume Builder</h1><p style='color:#94a3b8;'>How strong is your resume? Get a professional score in 1 minute.</p>",unsafe_allow_html=True); tab1,tab2=st.tabs(["📊 Check My Resume Score","✨ AI Resume Builder"])
 with tab1:
  st.markdown("<div class='pro-card'><h3>Professional Resume Analysis</h3><p style='color:#94a3b8;font-size:13px;'>Paste your resume text below. Our AI checks Contact, Skills, Projects, Education, Length and Action Words.</p></div>",unsafe_allow_html=True); cv_txt=st.text_area("Paste Your Resume Text Here",placeholder="Example: Bhakti Avhad, B.Sc IT, Skills: Python, SQL, HTML...",height=180,key="resume_txt")
  if st.button("Check My Resume Score",use_container_width=True,key="check_res"):
   if len(cv_txt.strip())<30: st.warning("Please write a longer resume text.")
   else:
    sc,det,tips,fnd=resume_calc(cv_txt); st.divider()
    if sc>=80: st.success("Excellent! Resume Score: "+str(sc)+"/100 - Your resume is interview-ready.")
    elif sc>=60: st.success("Good! Resume Score: "+str(sc)+"/100")
    elif sc>=40: st.warning("Resume Score: "+str(sc)+"/100 - Needs improvement.")
    else: st.error("Resume Score: "+str(sc)+"/100 - Create a new one with the Builder.")
    st.progress(sc/100); st.subheader("Score Breakdown")
    for label,pts,msg in det: st.markdown("<div class='card' style='padding:12px 16px;margin-bottom:8px;display:flex;justify-content:space-between;'><span><b>"+label+"</b><br><span style='font-size:13px;color:#94a3b8;'>"+msg+"</span></span><b>"+str(pts)+"</b></div>",unsafe_allow_html=True)
    st.subheader("Professional Suggestions to Improve")
    for t in tips: st.write("• "+t)
 with tab2:
  st.markdown("<div class='pro-card'><h3>AI Resume Builder - Professional Format</h3><p style='color:#94a3b8;font-size:13px;'>Fill the details below and get a clean, professional resume in seconds.</p></div>",unsafe_allow_html=True); b_name=st.text_input("Full Name",value=user.get("name","Bhakti Avhad"),key="b_name"); b_role=st.selectbox("Applying For Which Role?",["Cyber Security Analyst","Python Developer","Data Analyst","UI Designer","HR Executive","IT Support"],key="b_role"); b_skills=st.text_input("Skills (comma separated)",value="Python, SQL, HTML, CSS, Communication",key="b_skills"); b_proj=st.text_area("Your Best Project - 2 Lines",value="INTERSAFE - Corporate Verification & Ghost Company Detection Platform.",height=80,key="b_proj"); b_col=st.text_input("College",value=COLLEGE,key="b_col")
  if st.button("Generate My AI Resume",use_container_width=True,key="gen_res"):
   if not b_name.strip() or not b_skills.strip(): st.warning("Please enter Name and Skills.")
   else: rt=build_resume(b_name,b_role,b_skills,b_proj,b_col); st.success("Your AI Resume is ready!"); st.code(rt,language="text"); st.download_button("⬇ Download Resume (TXT)",data=rt,file_name="Resume.txt",mime="text/plain",use_container_width=True); sc2,_,tips2,_=resume_calc(rt); st.info("Score of this new resume: "+str(sc2)+"/100")
elif page=="Apply Tracker":
 st.markdown("<h1>📌 Apply Tracker</h1><p style='color:#94a3b8;'>Track your journey: Applied → Interview → Selected / Rejected</p>",unsafe_allow_html=True)
 try: c=db(); apps=c.execute("SELECT * FROM applications WHERE user_email=? ORDER BY id DESC",(user_email,)).fetchall(); c.close()
 except Exception: apps=[]
 a1,a2,a3,a4=st.columns(4)
 with a1: st.markdown("<div class='card'><p>Applied</p><h1>"+str(len([x for x in apps if x["status"]=="Applied"]))+"</h1></div>",unsafe_allow_html=True)
 with a2: st.markdown("<div class='card'><p>Interview</p><h1>"+str(len([x for x in apps if x["status"]=="Interview"]))+"</h1></div>",unsafe_allow_html=True)
 with a3: st.markdown("<div class='card'><p>Selected</p><h1>"+str(len([x for x in apps if x["status"]=="Selected"]))+"</h1></div>",unsafe_allow_html=True)
 with a4: st.markdown("<div class='card'><p>Rejected</p><h1>"+str(len([x for x in apps if x["status"]=="Rejected"]))+"</h1></div>",unsafe_allow_html=True)
 st.divider(); n_title=st.text_input("Job Title",placeholder="e.g. Cyber Security Analyst",key="app_title"); n_comp=st.text_input("Company",placeholder="e.g. SecureNet India",key="app_comp"); n_status=st.selectbox("Status",["Applied","Interview","Selected","Rejected"],key="app_status"); n_note=st.text_input("Note (Optional)",placeholder="e.g. Interview is on Monday",key="app_note")
 if st.button("Add Application",use_container_width=True,key="add_app"):
  if not n_title.strip() or not n_comp.strip(): st.warning("Please enter both Job Title and Company.")
  else: c=db(); c.execute("INSERT INTO applications (user_email,title,company,status,note,created_at) VALUES (?,?,?,?,?,?)",(user_email,n_title,n_comp,n_status,n_note,datetime.now().strftime("%Y-%m-%d %H:%M"))); c.commit(); c.close(); st.success("Application added successfully!"); st.rerun()
 st.divider(); st.subheader("My Applications")
 if not apps: st.info("No applications yet.")
 for a in apps:
  c1,c2=st.columns([3,1])
  with c1: st.markdown("<div class='card' style='padding:14px;margin-bottom:10px;'><b>"+a["title"]+"</b> - "+a["company"]+"<br><span style='font-size:12px;color:#94a3b8;'>"+a["created_at"]+" - "+(a["note"] or "No note")+"</span><br><b>Status: "+a["status"]+"</b></div>",unsafe_allow_html=True)
  with c2:
   ns=st.selectbox("Change Status",["Applied","Interview","Selected","Rejected"],index=["Applied","Interview","Selected","Rejected"].index(a["status"]) if a["status"] in ["Applied","Interview","Selected","Rejected"] else 0,key="chg_"+str(a["id"]))
   if st.button("Update",key="upd_"+str(a["id"])): c=db(); c.execute("UPDATE applications SET status=? WHERE id=?",(ns,a["id"])); c.commit(); c.close(); st.rerun()
   if st.button("Delete",key="del_"+str(a["id"])): c=db(); c.execute("DELETE FROM applications WHERE id=?",(a["id"],)); c.commit(); c.close(); st.rerun()
elif page=="Scam Alert Wall":
 st.markdown("<h1>🚨 Scam Alert Wall</h1><p style='color:#94a3b8;'>Did someone scam you? Report it here so others can stay safe.</p>",unsafe_allow_html=True); left,right=st.columns([1.2,1.5])
 with left:
  s_title=st.text_input("Scam Title *",placeholder="e.g. Fake Job Call - 98765XXXXX",key="scam_title"); s_type=st.selectbox("Scam Type",["Fake Job Offer","Fake Company","WhatsApp Scam","Email Scam","Payment / Fee Scam","OTP Scam","Fake Website / Link","Other"],key="scam_type"); s_detail=st.text_area("What Happened? Write Full Details *",placeholder="I received a WhatsApp message...",height=120,key="scam_detail")
  if st.button("Post Scam Alert",use_container_width=True,key="post_scam"):
   if not s_title.strip() or not s_detail.strip(): st.warning("Please enter both Title and Details.")
   else: c=db(); c.execute("INSERT INTO scam_alerts (user_email,title,detail,scam_type,created_at) VALUES (?,?,?,?,?)",(user_email,s_title,s_detail,s_type,datetime.now().strftime("%Y-%m-%d %H:%M"))); c.commit(); c.close(); st.success("Alert posted successfully!"); st.rerun()
 with right:
  st.markdown("<h3>Latest Scam Alerts</h3>",unsafe_allow_html=True)
  try: c=db(); rows=c.execute("SELECT * FROM scam_alerts ORDER BY id DESC").fetchall(); c.close()
  except Exception: rows=[]
  if not rows: st.info("No alerts yet. Be the first to report.")
  for r in rows:
   st.markdown("<div class='card' style='padding:14px;margin-bottom:10px;border-left:4px solid #ef4444;'><b>🚨 "+r["title"]+"</b><br><span style='font-size:13px;color:#cbd5e1;'>"+r["detail"]+"</span><br><span style='font-size:12px;color:#94a3b8;'>"+r["created_at"]+" - "+r["scam_type"]+"</span></div>",unsafe_allow_html=True)
   if st.button("Delete My Alert",key="del_scam_"+str(r["id"])):
    if r["user_email"]==user_email: c=db(); c.execute("DELETE FROM scam_alerts WHERE id=?",(r["id"],)); c.commit(); c.close(); st.rerun()
    else: st.warning("This alert is not yours.")
elif page=="Salary Predictor":
 st.markdown("<h1>💰 Salary Predictor</h1><p style='color:#94a3b8;'>Is the salary offered by the company correct or a fake high salary to trap you?</p>",unsafe_allow_html=True); left,right=st.columns([1.2,1])
 with left:
  p_role=st.selectbox("Job Role *",["Cyber Security Analyst","Python Developer","Data Analyst","UI Designer","HR Executive","IT Support","Sales Executive","Content Writer","Accountant","Digital Marketing"],key="sal_role"); p_city=st.selectbox("City *",["Mumbai","Pune","Bengaluru","Chennai","Hyderabad","Delhi / NCR","Remote"],key="sal_city"); p_skills=st.text_input("Your Skills (comma separated)",value=st.session_state.get("profile_skills","Python, SQL, HTML, CSS"),key="sal_skills"); p_offer=st.text_input("What Salary Did The Company Offer? (Optional)",placeholder="e.g. 80000",key="sal_offer")
  if st.button("Predict My Salary",use_container_width=True,key="predict_sal"):
   low,high,base=salary_logic(p_role,p_city,p_skills); st.success("For "+p_role+" in "+p_city+", you should get approx Rs. "+str(low)+" - Rs. "+str(high)+" / month."); st.markdown("<div class='card'><b>Breakdown:</b><br>Base: Rs. "+str(base)+"<br>City: "+p_city+"<br>Skills: "+p_skills+"<br>Expected: <b>Rs. "+str(low)+" - Rs. "+str(high)+"</b></div>",unsafe_allow_html=True)
   if p_offer.strip():
    try:
     off=int(re.sub(r"[^0-9]","",p_offer))
     if off>high*1.8: st.error("WARNING! Company offered Rs. "+str(off)+" - much higher than expected. This is a big scam sign!")
     elif off<low*0.5: st.warning("Company offered Rs. "+str(off)+" - this is too low.")
     else: st.success("Company offer of Rs. "+str(off)+" is in the correct range.")
    except Exception: st.warning("Please enter salary in numbers only, e.g. 45000")
 with right: st.markdown("<div class='pro-card'><h3>How to Identify a Scam Salary?</h3><p style='font-size:13px;line-height:1.9;'>- If a fresher is offered 80,000-1 Lakh, it is 99% fake<br>- If Data Entry is offered 40,000+, it is fake<br>- First they offer high salary, then they ask for fees</p></div>",unsafe_allow_html=True)
elif page=="Scam Message Checker":
 st.markdown("<h1>📩 WhatsApp / Email Scam Checker</h1><p style='color:#94a3b8;'>Paste the message you received here and check it.</p>",unsafe_allow_html=True); left,right=st.columns([1.55,1])
 with left:
  msg_src=st.selectbox("Where Did The Message Come From?",["WhatsApp","SMS","Email","Telegram","Instagram / Facebook","Call"],key="msg_src"); msg_txt=st.text_area("Paste Message Here *",placeholder="Example: Congratulations! You have won a job. Pay 5000 fee...",height=160,key="msg_txt")
  if st.button("Check This Message",use_container_width=True,key="check_msg"):
   if len(msg_txt.strip())<10: st.warning("Please paste the complete message.")
   else:
    sc,v,col,rs=scam_msg_check(msg_txt); st.divider()
    if col=="red": st.error("Scam Score: "+str(sc)+"/100 - "+v)
    elif col=="yellow": st.warning("Scam Score: "+str(sc)+"/100 - "+v)
    else: st.success("Scam Score: "+str(sc)+"/100 - "+v)
    st.progress(sc/100); st.subheader("Why This Result?")
    for r in rs: st.write("• "+r)
    st.subheader("What Should I Do Now?")
    if col=="red": st.write("• Do NOT click the link"); st.write("• Do NOT share OTP / Money / Bank details"); st.write("• Report it on Scam Alert Wall")
    elif col=="yellow": st.write("• Before clicking, check it on Check Website")
    else: st.write("• Still, verify the sender once.")
 with right: st.markdown("<div class='pro-card'><h3>How to Identify a Fake Message</h3><p style='font-size:13px;line-height:1.9;'>- Asks for OTP / Password<br>- Asks for Money / Fee<br>- Threatens Account Block<br>- Says Lottery / Prize<br>- Short link - bit.ly<br>- Says Urgent - Do It Now</p></div>",unsafe_allow_html=True)
elif page=="Reports":
 st.title("Reports"); hist=get_history()
 if hist: st.dataframe(pd.DataFrame(hist)[["company","website","score","ghost","verdict","created_at"]],use_container_width=True,hide_index=True); st.download_button("Download Report CSV",pd.DataFrame(hist).to_csv(index=False),file_name="intersafe_report.csv")
 else: st.info("No reports yet.")
elif page=="Resources":
 st.title("Resources"); st.markdown("<p style='color:#94a3b8;'>Click any card below to open the complete guide.</p>",unsafe_allow_html=True); r1,r2,r3=st.columns(3)
 with r1:
  st.markdown("<div class='card'><h3>🛡 Safety Guide</h3><p>How to identify fake jobs.</p></div>",unsafe_allow_html=True)
  if st.button("Open Safety Guide",key="open_guide",use_container_width=True): st.session_state.resource_open="guide"; st.rerun()
 with r2:
  st.markdown("<div class='card'><h3>🎥 Video Lessons</h3><p>Short videos on cyber safety.</p></div>",unsafe_allow_html=True)
  if st.button("Open Video Lessons",key="open_video",use_container_width=True): st.session_state.resource_open="video"; st.rerun()
 with r3:
  st.markdown("<div class='card'><h3>✅ Checklist</h3><p>Check 10 things before applying.</p></div>",unsafe_allow_html=True)
  if st.button("Open Checklist",key="open_check",use_container_width=True): st.session_state.resource_open="check"; st.rerun()
 st.divider()
 if st.session_state.resource_open=="guide":
  st.markdown("<div class='pro-card'><h2>🛡 Complete Safety Guide - How to Identify Fake Jobs</h2><h3>1. Company Verification</h3><p style='font-size:14px;line-height:1.8;'>Always verify the company on INTERSAFE before applying. If it shows No Company Detected, do not apply.<br><b>2. Money / Fee</b><br>A genuine company never asks for joining fees, training fees or document fees.<br><b>3. Too High Salary</b><br>If a fresher is offered 80,000+ for Data Entry, it is fake.<br><b>4. WhatsApp Offer</b><br>Real HR contacts from official email, not from random WhatsApp numbers.<br><b>5. OTP / Bank Details</b><br>Never share OTP, password or bank details with anyone.</p></div>",unsafe_allow_html=True)
  if st.button("Close Guide",key="close_guide"): st.session_state.resource_open=None; st.rerun()
 elif st.session_state.resource_open=="video":
  st.markdown("<div class='pro-card'><h2>🎥 Video Lessons - Cyber Safety in 5 Minutes</h2><p style='font-size:14px;line-height:1.8;'><b>Lesson 1: What is Phishing? (2 min)</b><br>Fake links and fake websites - how to identify them.<br><b>Lesson 2: Fake Job Scam (3 min)</b><br>How scammers trap freshers with high salary offers.<br><b>Lesson 3: Safe Browsing (2 min)</b><br>Check HTTPS, do not click short links, verify before login.<br><b>Lesson 4: Password Security (2 min)</b><br>Use strong passwords + 2FA on every account.<br><b>Tip:</b> After watching, complete Learning Hub - Cyber Security Basics course for a certificate.</p></div>",unsafe_allow_html=True)
  if st.button("Go to Learning Hub",key="res_to_learn"): st.session_state.page="Learning Hub"; st.rerun()
 elif st.session_state.resource_open=="check":
  st.markdown("<div class='pro-card'><h2>✅ Pre-Apply Checklist - Check These 10 Things</h2><p style='font-size:14px;line-height:1.9;'>1. Company verified on INTERSAFE?<br>2. Official website exists?<br>3. No joining / training fee asked?<br>4. Salary is in realistic range?<br>5. Offer came from official email?<br>6. No OTP / Bank details asked?<br>7. Job description is clear?<br>8. Company has reviews on Google / LinkedIn?<br>9. HR contact number is official?<br>10. You have checked the company on Salary Predictor?</p><p><b>If any 2 answers are NO - Do NOT Apply. First verify on INTERSAFE.</b></p></div>",unsafe_allow_html=True)
  if st.button("Close Checklist",key="close_check"): st.session_state.resource_open=None; st.rerun()
elif page=="Verification History":
 st.title("Verification History"); hist=get_history()
 if hist:
  for h in hist: st.markdown("<div class='card' style='padding:14px;margin-bottom:10px;'><div style='display:flex;justify-content:space-between;'><div><b>"+h["company"]+"</b><p style='color:#9ca3af;font-size:12px;'>"+(h["website"] or "Website not provided")+" - "+h["created_at"]+"</p></div><div>"+badge(h["verdict"])+"<p>Safety "+str(h["score"])+"% - Ghost "+str(h["ghost"])+"%</p></div></div></div>",unsafe_allow_html=True)
  if st.button("Clear My History"): c=db(); c.execute("DELETE FROM history WHERE user_email=?",(user_email,)); c.commit(); c.close(); st.session_state.result=None; st.rerun()
 else: st.info("No history yet.")
elif page=="Job Detail":
 st.markdown("<h1>📋 Job Detail</h1><p style='color:#94a3b8;'>Complete job details - first verify, then apply.</p>",unsafe_allow_html=True)
 if st.session_state.detail_job is None: st.session_state.detail_job=JOB_DATA[0]
 j=st.session_state.detail_job
 st.markdown("<div class='pro-card'><h2 style='margin:0;'>"+j["Role"]+"</h2><p style='color:#94a3b8;font-size:14px;'>"+j["Company"]+" - "+j["Location"]+"</p><p>⭐ "+j["Rating"]+" | "+j["Provider"]+" | "+j["Salary"]+"</p><p><b>Skills:</b> "+j["Skills"]+"</p><p><b>Mode:</b> "+j["Mode"]+" | <b>Experience:</b> "+j["Exp"]+" | <b>Nature:</b> "+j["Nature"]+" | <b>Department:</b> "+j["Dept"]+"</p><hr><h3>Job Description</h3><p style='font-size:14px;line-height:1.8;'>In this role, you will work on real projects using "+j["Skills"]+". You will get daily tasks, learning and full growth opportunities with the team. This is fresher friendly - you will be trained with mentorship.</p><h3>What Is Required?</h3><p style='font-size:14px;line-height:1.8;'>- Skills: "+j["Skills"]+"<br>- Good Communication<br>- Learning Attitude<br>- B.Sc IT / Any Graduate can apply</p></div>",unsafe_allow_html=True); st.markdown("<div style='height:12px;'></div>",unsafe_allow_html=True); b1,b2,b3=st.columns(3)
 with b1:
  if st.button("Verify Company",use_container_width=True,key="jd_verify"): st.session_state.pending_company=j["Company"]; st.session_state.page="Company Verification"; st.rerun()
 with b2:
  if st.button("Apply Now",use_container_width=True,key="jd_apply"):
   try: c=db(); c.execute("INSERT INTO applications (user_email,title,company,status,note,created_at) VALUES (?,?,?,?,?,?)",(user_email,j["Role"],j["Company"],"Applied","Applied from Job Detail",datetime.now().strftime("%Y-%m-%d %H:%M"))); c.commit(); c.close(); st.success("Applied successfully! Check Apply Tracker.")
   except Exception: st.error("Already applied.")
 with b3:
  if st.button("Back to Jobs",use_container_width=True,key="jd_back"): st.session_state.page="Job Opportunities"; st.rerun()
elif page=="Learning Hub":
 st.markdown("<h1>📚 Learning Hub</h1><p style='color:#94a3b8;'>Free courses - learn, practice and get a certificate.</p>",unsafe_allow_html=True); f_cat=st.selectbox("Category Filter",["All","Python","Cyber Security","Data Analyst","UI Designer"],key="lh_cat"); show_c=[c for c in COURSES if f_cat=="All" or c["Cat"]==f_cat]; st.markdown("<p style='font-weight:700;'>Showing "+str(len(show_c))+" courses - My Courses: "+str(len(st.session_state.my_courses))+"</p>",unsafe_allow_html=True); cols=st.columns(2)
 for idx,c in enumerate(show_c):
  with cols[idx%2]:
   done=len([t for t in c["Topics"] if (c["Title"]+"_"+t) in st.session_state.done_topics]); prog=int(done/len(c["Topics"])*100) if c["Topics"] else 0; st.markdown("<div style='background:#151522;border:1px solid #2a2a3d;border-radius:16px;overflow:hidden;margin-bottom:14px;'><div style='padding:16px;color:white;font-weight:800;background:"+c["Color"]+";'>"+c["Cat"]+" - ⭐ "+c["Rating"]+"</div><div style='padding:16px;'><h3 style='font-size:18px;'>"+c["Title"]+"</h3><p style='color:#94a3b8;font-size:13px;'>"+c["Level"]+" | "+c["Dur"]+" | "+str(c["Lessons"])+" Lessons</p><p style='font-size:13px;'>"+c["Desc"]+"</p><p><b>Progress: "+str(prog)+"%</b></p></div></div>",unsafe_allow_html=True); st.progress(prog/100); b1,b2=st.columns(2)
   with b1:
    if st.button("Start Course",key="lh_start_"+c["Title"],use_container_width=True):
     if c["Title"] not in st.session_state.my_courses: st.session_state.my_courses.append(c["Title"])
     st.session_state.open_course=c["Title"]; st.rerun()
   with b2:
    if st.button("View Topics",key="lh_top_"+c["Title"],use_container_width=True): st.session_state.open_course=c["Title"]; st.rerun()
 st.divider()
 if st.session_state.get("open_course"):
  oc=[c for c in COURSES if c["Title"]==st.session_state.open_course]
  if oc:
   c=oc[0]; st.markdown("<div class='pro-card'><h2>"+c["Title"]+"</h2><p style='color:#94a3b8;'>"+c["Desc"]+"</p><h3>Topics - Tick to mark as complete</h3></div>",unsafe_allow_html=True)
   for t in c["Topics"]:
    k=c["Title"]+"_"+t; chk=st.checkbox(t,value=(k in st.session_state.done_topics),key="chk_"+k)
    if chk and k not in st.session_state.done_topics: st.session_state.done_topics.append(k)
    if not chk and k in st.session_state.done_topics: st.session_state.done_topics.remove(k)
   done2=len([t for t in c["Topics"] if (c["Title"]+"_"+t) in st.session_state.done_topics]); prog2=int(done2/len(c["Topics"])*100) if c["Topics"] else 0; st.progress(prog2/100); st.caption("Progress: "+str(prog2)+"%")
   if prog2==100:
    st.balloons(); st.success("Course Completed! Now get your Certificate.")
    if st.button("Download Course Certificate",use_container_width=True,key="lh_cert"):
     cb=make_cert(user.get("name",""),c["Title"]+" - Completed")
     if cb: st.image(cb); st.download_button("⬇ Download Certificate",data=cb,file_name="Course_Certificate.png",mime="image/png",use_container_width=True)
elif page=="Career Roadmap":
 st.markdown("<h1>🗺️ AI Career Roadmap</h1><p style='color:#94a3b8;'>Select your dream job - AI will show you the complete 12-week path.</p>",unsafe_allow_html=True); dream=st.selectbox("What Is Your Dream Job?",list(ROADMAPS.keys()),key="dream_job")
 if st.button("Create My Roadmap",use_container_width=True,key="make_road"): st.session_state.show_roadmap=dream; st.rerun()
 if st.session_state.get("show_roadmap"):
  steps=ROADMAPS.get(st.session_state.show_roadmap,[]); st.markdown("<div class='pro-card'><h2>"+st.session_state.show_roadmap+" - 12 Week Roadmap</h2><p style='color:#94a3b8;'>Tick each step after completing it.</p></div>",unsafe_allow_html=True)
  for i,s in enumerate(steps):
   k=st.session_state.show_roadmap+"_"+str(i); chk=st.checkbox(s,value=(k in st.session_state.roadmap_done),key="road_"+k)
   if chk and k not in st.session_state.roadmap_done: st.session_state.roadmap_done.append(k)
   if not chk and k in st.session_state.roadmap_done: st.session_state.roadmap_done.remove(k)
  done=len([x for x in st.session_state.roadmap_done if x.startswith(st.session_state.show_roadmap)]); prog=int(done/len(steps)*100) if steps else 0; st.progress(prog/100); st.markdown("<h3>Progress: "+str(prog)+"% - "+str(done)+" / "+str(len(steps))+" steps completed</h3>",unsafe_allow_html=True)
  if prog==100: st.balloons(); st.success("Congratulations! Roadmap Completed! You are now fully ready for a job. Apply from Job Opportunities.")
  if st.button("Reset Roadmap",key="road_reset"): st.session_state.roadmap_done=[x for x in st.session_state.roadmap_done if not x.startswith(st.session_state.show_roadmap)]; st.rerun()
  st.divider(); st.markdown("<div class='pro-card'><h3>What Is The Next Step?</h3><p style='font-size:14px;line-height:1.8;'>1. Start a course from Learning Hub<br>2. Try 5 questions in Interview Practice<br>3. Make your Resume Score 90+<br>4. Apply from Job Opportunities</p></div>",unsafe_allow_html=True)
if page in ["Job Opportunities","Internship Opportunities"]:
 is_intern=(page=="Internship Opportunities")
 st.markdown("<h1 style='font-size:28px;'>"+("Internship Opportunities" if is_intern else "Job Opportunities")+"</h1><p style='color:#94a3b8;'>"+("Paid internships for students - learn + earn + certificate." if is_intern else "Verified full-time jobs for freshers - first verify, then apply.")+"</p>",unsafe_allow_html=True)
 if not is_intern:
  st.markdown("<div style='display:flex;justify-content:space-between;'><h2 style='font-size:22px;'>Recommended Jobs For You</h2><div><span style='font-size:14px;color:#94a3b8;'>You can select up to 5 jobs</span></div></div>",unsafe_allow_html=True); top1,top2=st.columns([3,1])
  with top1: st.caption("Selected: "+str(len(st.session_state.selected_jobs))+" / 5 - Saved: "+str(len(st.session_state.saved_jobs))+" - CV Skills: Python, SQL, HTML, CSS")
  with top2:
   if st.button("Apply",use_container_width=True,key="rec_apply_top"):
    if not st.session_state.selected_jobs: st.warning("Please select a job first.")
    else:
     for sel in st.session_state.selected_jobs:
      parts=sel.split("_"); title=parts[0] if parts else sel; comp=parts[1] if len(parts)>1 else ""
      try: c=db(); c.execute("INSERT INTO applications (user_email,title,company,status,note,created_at) VALUES (?,?,?,?,?,?)",(user_email,title,comp,"Applied","Applied from Recommended Jobs",datetime.now().strftime("%Y-%m-%d %H:%M"))); c.commit(); c.close()
      except Exception: pass
     st.success(str(len(st.session_state.selected_jobs))+" jobs added to Apply Tracker!"); st.session_state.selected_jobs=[]; st.rerun()
  t1,t2=st.columns([1,3])
  with t1:
   if st.button("Recommended (1)",key="rec_tab1",use_container_width=True): st.session_state.rec_tab="Recommended"; st.rerun()
  with t2:
   if st.button("You Might Like (15)",key="rec_tab2",use_container_width=True): st.session_state.rec_tab="You might like"; st.rerun()
  st.caption("Showing: "+st.session_state.rec_tab); st.divider(); left,right=st.columns([1.55,1],gap="large")
  with left:
   show_list=[j for j in REC if j["Match"]==st.session_state.rec_tab]
   for idx,j in enumerate(show_list):
    kb=j["Title"]+"_"+j["Company"]
    if kb in st.session_state.hidden_jobs: continue
    is_sel=kb in st.session_state.selected_jobs; is_saved=kb in st.session_state.saved_jobs; wtag="<span style='border:1px solid #a855f7;color:#7c3aed;padding:3px 10px;border-radius:999px;font-size:11px;font-weight:700;'>♀ Prefers Women</span>" if j["Women"] else ""
    st.markdown("<div class='rec-card' style='margin-bottom:16px;'><div style='display:flex;justify-content:space-between;'><div><h3 style='font-size:19px;'>"+j["Title"]+"</h3><p style='font-size:14px;color:#6b7280!important;'>"+j["Company"]+"</p></div><div style='width:48px;height:48px;background:"+j["Color"]+";border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:800;'>"+j["Initial"]+"</div></div><p style='font-size:13px;'>💼 "+j["Exp"]+" | ₹ "+j["Salary"]+" | 📍 "+j["Loc"]+"</p><p style='font-size:13px;line-height:1.6;'>"+j["Desc"]+"</p><p style='font-size:12px;color:#6b7280!important;'>"+j["Skills"]+"</p><div style='display:flex;justify-content:space-between;margin-top:10px;'><div>"+wtag+" &nbsp; <span style='font-size:12px;color:#6b7280;'>"+j["Days"]+"</span></div><div style='font-size:13px;'>"+("✅ Selected" if is_sel else "")+" "+("🔖 Saved" if is_saved else "")+"</div></div></div>",unsafe_allow_html=True); c1,c2,c3,c4=st.columns([1,1,1,1])
    with c1:
     if st.button("Select" if not is_sel else "Unselect",key="sel_"+kb,use_container_width=True):
      if is_sel: st.session_state.selected_jobs.remove(kb)
      else:
       if len(st.session_state.selected_jobs)>=5: st.warning("You can select a maximum of 5 jobs!")
       else: st.session_state.selected_jobs.append(kb)
      st.rerun()
    with c2:
     if st.button("Save" if not is_saved else "Saved",key="save_"+kb,use_container_width=True):
      if is_saved: st.session_state.saved_jobs.remove(kb)
      else: st.session_state.saved_jobs.append(kb)
      st.rerun()
    with c3:
     if st.button("Hide",key="hide_"+kb,use_container_width=True):
      st.session_state.hidden_jobs.append(kb)
      if kb in st.session_state.selected_jobs: st.session_state.selected_jobs.remove(kb)
      st.rerun()
    with c4:
     if st.button("Verify Company",key="vrec_"+kb,use_container_width=True): st.session_state.pending_company=j["Company"].split("(")[0].strip(); st.session_state.page="Company Verification"; st.rerun()
   if st.button("Show Hidden Jobs Again",key="unhide_rec"): st.session_state.hidden_jobs=[]; st.rerun()
  with right:
   st.markdown("<div class='pro-card'><h3>Add Preferences To Get Matching Jobs</h3></div>",unsafe_allow_html=True); st.markdown("<div style='height:12px;'></div>",unsafe_allow_html=True); st.markdown("<div class='pro-card'>",unsafe_allow_html=True); st.markdown("<p style='font-size:14px;font-weight:700;'>Preferred Job Role</p>",unsafe_allow_html=True); pref_in=st.text_input("Preferred Job Role",value=st.session_state.pref_role,placeholder="e.g. Cyber Security",label_visibility="collapsed",key="pref_role_in")
   if st.button("Add",key="pref_role_add"): st.session_state.pref_role=pref_in; st.success("Preferred role set: "+(pref_in or "Cyber Security")); st.rerun()
   st.markdown("<p style='font-size:14px;font-weight:700;margin-top:14px;'>Preferred Work Location</p>",unsafe_allow_html=True); st.markdown("<div style='background:#26263a;border-radius:999px;padding:8px 14px;display:inline-block;font-weight:600;'>"+st.session_state.pref_loc+"</div>",unsafe_allow_html=True); loc_new=st.selectbox("Change Location",LOC,index=LOC.index(st.session_state.pref_loc) if st.session_state.pref_loc in LOC else 1,key="pref_loc_sel",label_visibility="collapsed")
   if st.button("Update Location",key="pref_loc_btn"): st.session_state.pref_loc=loc_new; st.rerun()
   st.markdown("<p style='font-size:14px;font-weight:700;margin-top:14px;'>Preferred Salary</p>",unsafe_allow_html=True); st.markdown("<div style='background:#26263a;border-radius:999px;padding:8px 14px;display:inline-block;font-weight:600;'>₹ "+st.session_state.pref_sal+"</div>",unsafe_allow_html=True); sal_new=st.text_input("Preferred Salary",value=st.session_state.pref_sal,placeholder="50,000",label_visibility="collapsed",key="pref_sal_in")
   if st.button("Update Salary",key="pref_sal_btn"): st.session_state.pref_sal=sal_new; st.rerun()
   st.markdown("</div>",unsafe_allow_html=True)
 st.divider(); st.markdown("<h3>"+("All Internships - Filters" if is_intern else "All Jobs - Filters")+"</h3>",unsafe_allow_html=True); left2,right2=st.columns([1,2.2])
 with left2:
  st.markdown("<div class='pro-card'><h3>All Filters</h3></div>",unsafe_allow_html=True); jf_search=st.text_input("Search",placeholder="Role, skill or company",key="jf_search"); jf_mode=st.multiselect("Work Mode",["Remote","Hybrid","On-site"],key="jf_mode"); jf_loc=st.multiselect("Location",["Remote","Mumbai","Pune","Bengaluru","Delhi","Ahmedabad"],key="jf_loc"); jf_exp=st.multiselect("Experience",["Fresher","Student","0-1 Yr","0-5 Yr","1-3 Yr","3+ Yr"],key="jf_exp"); jf_nat=st.multiselect("Nature",["B2B","B2C","SaaS"],key="jf_nat"); jf_dept=st.multiselect("Department",["Engineering","Sales","Finance","HR","Marketing"],key="jf_dept"); jf_sal=st.multiselect("Salary",["10000-20000","20000-35000","35000+"],key="jf_sal"); jf_date=st.selectbox("Posting Date",["All","Today","<7 Days","<15 Days","<30 Days"],key="jf_date"); jf_prov=st.multiselect("Platform",["Portal A","Portal B","Portal C","Internshala","LinkedIn"],key="jf_prov")
  if st.button("Clear All Filters",key="jf_clear"):
   for k in ["jf_mode","jf_loc","jf_exp","jf_nat","jf_dept","jf_sal","jf_prov"]: st.session_state[k]=[]
   st.session_state.jf_search=""; st.session_state.jf_date="All"; st.rerun()
 with right2:
  base_list=INTERNSHIP_DATA if is_intern else JOB_DATA; filtered=list(base_list)
  if jf_search: filtered=[j for j in filtered if jf_search.lower() in (j["Role"]+j["Company"]+j["Skills"]).lower()]
  if jf_mode: filtered=[j for j in filtered if j["Mode"] in jf_mode]
  if jf_loc: filtered=[j for j in filtered if j["Location"] in jf_loc]
  if jf_exp: filtered=[j for j in filtered if j["Exp"] in jf_exp]
  if jf_nat: filtered=[j for j in filtered if j["Nature"] in jf_nat]
  if jf_dept: filtered=[j for j in filtered if j["Dept"] in jf_dept]
  if jf_sal: filtered=[j for j in filtered if j["Band"] in jf_sal]
  if jf_prov: filtered=[j for j in filtered if j["Provider"] in jf_prov]
  if jf_date=="Today": filtered=[j for j in filtered if j["Days"]<=1]
  elif jf_date=="<7 Days": filtered=[j for j in filtered if j["Days"]<7]
  elif jf_date=="<15 Days": filtered=[j for j in filtered if j["Days"]<15]
  elif jf_date=="<30 Days": filtered=[j for j in filtered if j["Days"]<30]
  st.markdown("<p style='font-weight:700;'>Showing "+str(len(filtered))+(" internships" if is_intern else " opportunities")+"</p>",unsafe_allow_html=True); cols=st.columns(2)
  for idx,j in enumerate(filtered):
   with cols[idx%2]:
    days_txt="Today" if j["Days"]<=1 else str(j["Days"])+"d ago"; extra=(" - Duration: "+j.get("Duration","")) if is_intern else ""; st.markdown("<div style='background:#151522;border:1px solid #2a2a3d;border-radius:16px;overflow:hidden;margin-bottom:14px;'><div style='padding:16px;color:white;font-weight:800;background:"+j["Color"]+";'>"+j["Provider"]+" - ⭐ "+j["Rating"]+" - "+days_txt+"</div><div style='padding:16px;'><h3 style='font-size:17px;'>"+j["Role"]+"</h3><p style='color:#9ca3af;font-size:13px;'>"+j["Company"]+"</p><p style='font-size:13px;'>Skills: "+j["Skills"]+"</p><p style='font-size:12px;color:#94a3b8;'>"+j["Exp"]+" - "+j["Nature"]+" - "+j["Dept"]+" - "+j["Mode"]+" - "+j["Location"]+extra+"</p><p><b>"+j["Salary"]+"</b></p></div></div>",unsafe_allow_html=True); b1,b2=st.columns(2)
    with b1:
     if st.button("Verify",key="vj_"+("int_" if is_intern else "")+str(idx),use_container_width=True): st.session_state.pending_company=j["Company"]; st.session_state.page="Company Verification"; st.rerun()
    with b2:
     if st.button("View Details",key="vd_"+("int_" if is_intern else "")+str(idx),use_container_width=True): st.session_state.detail_job=j; st.session_state.page="Job Detail"; st.rerun()
elif page=="CV Upload":
 st.title("CV Upload & Skill Matching"); st.info("After uploading your CV, Recommended Jobs will appear in Job Opportunities."); up=st.file_uploader("Upload CV (PDF / DOCX / TXT)",type=["pdf","docx","txt"]); job_skills=st.text_input("Job Required Skills (comma separated)",value="Python, SQL, HTML"); txt=""
 if up:
  file_bytes=up.getvalue(); fname=up.name.lower()
  if fname.endswith(".txt"): txt=file_bytes.decode(errors="ignore")
  elif fname.endswith(".docx"):
   try:
    import docx; d=docx.Document(io.BytesIO(file_bytes)); txt="\n".join([p.text for p in d.paragraphs])
   except Exception: txt=""
  elif fname.endswith(".pdf"):
   try:
    import fitz; doc=fitz.open(stream=file_bytes,filetype="pdf"); txt="\n".join([p.get_text() for p in doc])
   except Exception: txt=""
   if len(txt.strip())<20:
    try:
     from PyPDF2 import PdfReader; reader=PdfReader(io.BytesIO(file_bytes)); txt="\n".join([(p.extract_text() or "") for p in reader.pages])
    except Exception: pass
   if len(txt.strip())<20: st.warning("This is an image-based PDF. Please paste the text below.")
  st.caption("Text found in CV: " + str(len(txt.strip())) + " characters")
  if txt.strip():
   with st.expander("View text found in CV"): st.write(txt[:3000])
 manual_txt=st.text_area("Paste CV Text Here (if 0 characters found above, paste here)",placeholder="Paste your complete CV text here... Python, SQL, HTML...",height=150)
 if manual_txt.strip(): txt=manual_txt; st.success("Manual text found: " + str(len(txt.strip())) + " characters")
 if txt.strip():
  txt_low=txt.lower(); all_skills=["Python","Java","SQL","MySQL","React","HTML","CSS","Figma","Excel","JavaScript","C++","C","SEO","Communication","Power BI","Tableau","Machine Learning","Data Analysis","Django","Flask","Streamlit","Pandas","PowerPoint","Word","Canva","Photoshop"]; found=[s for s in all_skills if s.lower() in txt_low]
  if found:
   skills_txt=", ".join(found); st.success("Detected Skills: " + skills_txt); st.session_state.profile_skills=skills_txt
  else: st.error("Detected Skills: No skills detected")
  req=[s.strip() for s in job_skills.split(",") if s.strip()]; rows=[]
  for r in req:
   fl=[f.lower() for f in found]; stt="Matched" if r.lower() in fl else "Missing"; rows.append({"Required Skill":r,"Status":stt})
  st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True); matched=len([r for r in rows if r["Status"]=="Matched"]); match=int(matched/len(rows)*100) if rows else 0; st.progress(match/100); st.metric("Skill Match",str(match) + "%")
  if st.button("See Recommended Jobs For Me",use_container_width=True): st.session_state.page="Job Opportunities"; st.rerun()
 elif up: st.error("No text found in CV. Please paste your CV text in the box below.")
elif page=="Bulk Verification":
 st.title("Bulk Verification")
 st.download_button("Download Sample CSV","Company Name,Website\nSample Tech,https://example.com\n",file_name="sample.csv")
 f=st.file_uploader("Upload CSV",type=["csv"])
 if f:
  df=pd.read_csv(f); st.dataframe(df,use_container_width=True)
  if st.button("Verify All"):
   out=[]
   for _,row in df.iterrows():
    comp=str(row.iloc[0]); web=str(row.iloc[1]) if len(row)>1 else ""; res=analyze(comp,web); save_history(res); out.append({"Company":comp,"Website":web,"Score":res["score"],"Ghost":res["ghost"],"Verdict":res["verdict"]})
   odf=pd.DataFrame(out); st.dataframe(odf,use_container_width=True); st.download_button("Download Results CSV",odf.to_csv(index=False),file_name="bulk_results.csv")
elif page=="Feedback":
 st.title("Feedback"); comp2=st.text_input("Company Name",key="fb_comp"); typ=st.selectbox("Type",["Incorrect Safe Result","Incorrect High Risk Result","Incorrect Company Information","Other"]); msg=st.text_area("Details")
 if st.button("Submit Feedback"): c=db(); c.execute("INSERT INTO feedback (user_email,company,type,message,created_at) VALUES (?,?,?,?,?)",(user_email,comp2,typ,msg,datetime.now().strftime("%Y-%m-%d %H:%M"))); c.commit(); c.close(); st.success("Feedback saved successfully.")
elif page=="Profile":
 if "profile_data" not in st.session_state: st.session_state.profile_data={"name":user.get("name","Bhakti Avhad"),"email":user.get("email",""),"age":"19 Years","location":"Mumbai, Maharashtra","course":"B.Sc. IT - Second Year","college":COLLEGE,"bio":"SY BSc IT","skills":"Python, SQL, HTML, CSS","phone":"","headline":"","pref_locations":[],"pref_salary":"","gender":""}
 if "profile_tab" not in st.session_state: st.session_state.profile_tab="Personal Info"
 if "edit_profile" not in st.session_state: st.session_state.edit_profile=False
 if "show_pref" not in st.session_state: st.session_state.show_pref=False
 P=st.session_state.profile_data; pct=pct_calc(P); initial=P["name"][0].upper() if P["name"] else "B"
 st.markdown("<div style='background:linear-gradient(90deg,#0a0a2e,#1e3a8a,#0a0a2e);border:1px solid #1e40af;border-radius:16px;padding:18px 20px;display:flex;justify-content:space-between;'><div style='display:flex;gap:14px;'><div style='width:56px;height:56px;border-radius:50%;background:linear-gradient(135deg,#7c3aed,#06b6d4);display:flex;align-items:center;justify-content:center;font-size:28px;'>👤</div><div><h2 style='font-size:26px;'>My Profile</h2><p style='color:#94a3b8;font-size:13px;'>Manage your personal information</p></div></div><div style='font-size:48px;'>🛡</div></div>",unsafe_allow_html=True); st.markdown("<div style='height:14px;'></div>",unsafe_allow_html=True); left,right=st.columns([1,2.1])
 with left:
  st.markdown("<div style='background:linear-gradient(180deg,#1e1b4b,#0f172a);border:1px solid #4c1d95;border-radius:16px;padding:22px;text-align:center;'><div style='width:110px;height:110px;border-radius:50%;background:linear-gradient(135deg,#a855f7,#7c3aed);display:flex;align-items:center;justify-content:center;font-size:52px;font-weight:800;border:4px solid #06b6d4;margin:0 auto;'>"+initial+"</div><h2 style='margin:14px 0 4px 0;'>"+P["name"]+"</h2><p style='color:#cbd5e1;font-size:13px;'>"+(P.get("headline") or "Not Mentioned")+"</p><p style='color:#94a3b8;font-size:12px;'>Last updated today</p><div style='margin-top:12px;'><span style='background:#14532d;border:1px solid #22c55e;color:#bbf7d0;padding:6px 14px;border-radius:999px;font-size:12px;font-weight:700;'>Verified Student</span></div></div>",unsafe_allow_html=True); st.markdown("<div style='height:12px;'></div>",unsafe_allow_html=True); st.progress(pct/100); st.caption("Profile "+str(pct)+"% complete")
  if pct<100:
   if st.button("Complete Profile",use_container_width=True,key="complete_prof_btn"): st.session_state.edit_profile=True; st.session_state.show_pref=True; st.rerun()
 with right:
  t1,t2,t3,t4,t5=st.columns(5); tabs=["Personal Info","Education","Skills","Achievements","Activity"]
  for i,tab in enumerate(tabs):
   with [t1,t2,t3,t4,t5][i]:
    if st.button(tab,key="ptab_"+tab,use_container_width=True): st.session_state.profile_tab=tab; st.rerun()
  st.caption("Selected: "+st.session_state.profile_tab)
  if st.session_state.show_pref or st.session_state.edit_profile:
   st.markdown("<div class='pro-card'><h3>Add Headline & Preferences</h3></div>",unsafe_allow_html=True); e_head=st.text_area("Resume Headline *",value=P.get("headline",""),placeholder="Add resume headline...",key="pref_headline"); e_locs=st.multiselect("Preferred Work Locations (Maximum 10) *",LOC,default=P.get("pref_locations",[]),key="pref_locs"); e_sal=st.text_input("Preferred Salary *",value=P.get("pref_salary",""),placeholder="Eg. 5,64,000",key="pref_sal"); e_gen=st.selectbox("Gender *",["","Male","Female","Transgender"],index=["","Male","Female","Transgender"].index(P.get("gender","")) if P.get("gender","") in ["","Male","Female","Transgender"] else 0,key="pref_gender")
   if st.button("Submit Preferences",use_container_width=True,key="submit_pref"): st.session_state.profile_data.update({"headline":e_head,"pref_locations":e_locs,"pref_salary":e_sal,"gender":e_gen}); st.session_state.pref_loc=e_locs[0] if e_locs else "Mumbai"; st.session_state.pref_sal=e_sal or "50,000"; st.session_state.show_pref=False; st.session_state.edit_profile=False; st.success("Preferences saved successfully!"); st.rerun()
   st.divider()
  if st.session_state.edit_profile and not st.session_state.show_pref:
   ename=st.text_input("Full Name",value=P["name"]); eage=st.text_input("Age",value=P["age"]); eloc=st.text_input("Location",value=P["location"]); ecourse=st.text_input("Course",value=P["course"]); ecollege=st.text_input("College",value=P["college"]); eskills=st.text_input("Skills (comma separated)",value=P["skills"]); ephone=st.text_input("Phone (Optional)",value=P["phone"]); c1,c2=st.columns(2)
   with c1:
    if st.button("Save Profile",use_container_width=True): st.session_state.profile_data.update({"name":ename,"age":eage,"location":eloc,"course":ecourse,"college":ecollege,"skills":eskills,"phone":ephone}); st.session_state.user["name"]=ename
    try: c=db(); c.execute("UPDATE users SET name=? WHERE email=?",(ename,user_email)); c.commit(); c.close()
    except Exception: pass
    st.session_state.edit_profile=False; st.success("Profile updated successfully!"); st.rerun()
   with c2:
    if st.button("Cancel",use_container_width=True): st.session_state.edit_profile=False; st.rerun()
  else:
   if st.session_state.profile_tab=="Personal Info":
    locs_txt=", ".join(P.get("pref_locations",[])) if P.get("pref_locations") else "Not Mentioned"; st.markdown("<div class='card'><h3>Personal Information</h3><p><b>Name:</b> "+P["name"]+"<br><b>Email:</b> "+P["email"]+"<br><b>Age:</b> "+P["age"]+"<br><b>Gender:</b> "+(P.get("gender") or "Not Mentioned")+"<br><b>Location:</b> "+P["location"]+"<br><b>Course:</b> "+P["course"]+"<br><b>College:</b> "+P["college"]+"<br><b>Salary:</b> "+(P.get("pref_salary") or "Not Mentioned")+"</p><hr><p><b>Headline:</b> "+(P.get("headline") or "Not Mentioned")+"<br><b>Preferred Locations:</b> "+locs_txt+"</p></div>",unsafe_allow_html=True); b1,b2=st.columns(2)
    with b1:
     if st.button("Update Profile",use_container_width=True): st.session_state.edit_profile=True; st.rerun()
    with b2:
     if st.button("Change Password",use_container_width=True): st.session_state.page="Settings"; st.rerun()
   elif st.session_state.profile_tab=="Education": st.markdown("<div class='card'><h3>Education</h3><p><b>"+P["course"]+"</b><br><span style='color:#94a3b8;'>"+P["college"]+"</span><br><span style='color:#22c55e;'>Currently Studying</span></p><hr><p><b>12th - Science</b><br><span style='color:#94a3b8;'>Completed</span></p></div>",unsafe_allow_html=True)
   elif st.session_state.profile_tab=="Skills":
    skills_list=[s.strip() for s in P["skills"].split(",") if s.strip()]; chips=" ".join(["<span style='background:#1e3a8a;color:#bfdbfe;padding:6px 12px;border-radius:999px;font-size:12px;font-weight:700;margin:3px;display:inline-block;'>"+s+"</span>" for s in skills_list]); st.markdown("<div class='card'><h3>My Skills</h3><div style='margin-top:10px;'>"+chips+"</div></div>",unsafe_allow_html=True)
   elif st.session_state.profile_tab=="Achievements": hist2=get_history(); st.markdown("<div class='card'><h3>Achievements</h3><p><b>"+str(len(hist2))+" Companies Verified</b> - On INTERSAFE</p><p><b>Verified Student</b> - Account verified</p><p><b>B.Sc IT Student</b></p></div>",unsafe_allow_html=True)
   elif st.session_state.profile_tab=="Activity":
    hist2=get_history()
    if hist2:
     for h in hist2[:5]: st.markdown("<div class='card' style='padding:12px;margin-bottom:8px;'><b>"+h["company"]+"</b> - "+h["verdict"]+" - Safety "+str(h["score"])+"% - "+h["created_at"]+"</div>",unsafe_allow_html=True)
    else: st.info("No activity yet. Verify a company first.")
elif page=="Settings":
 st.title("Settings"); npw=st.text_input("New Password",type="password"); cpw=st.text_input("Confirm New Password",type="password")
 if st.button("Change Password"):
  if not npw or npw!=cpw: st.error("Passwords do not match.")
  else: c=db(); c.execute("UPDATE users SET password_hash=? WHERE email=?",(hash_pw(npw),user_email)); c.commit(); c.close(); st.success("Password changed successfully.")
 st.divider(); st.subheader("Notifications"); st.toggle("Verification alerts",value=True); st.toggle("New job / internship alerts",value=True); st.divider(); st.subheader("About & Help"); st.write("Version: 2.5.0 - Help Center - Privacy Policy - Terms - Contact Support")
 if st.button("Logout",key="settings_logout"): st.session_state.user=None; st.session_state.show_login=False; st.rerun()