import streamlit as st
import pandas as pd
import time, io, os, re
from datetime import datetime, timezone
from urllib.parse import urlparse
try:
    from pymongo import MongoClient
    HAS_PYMONGO = True
except Exception:
    HAS_PYMONGO = False
    MongoClient = None
st.set_page_config(page_title="InterSafe", page_icon="🛡️", layout="wide", initial_sidebar_state="expanded")
st.markdown("""<style>.stApp{background:#0a0f1e;color:#e6edf3}h1,h2,h3{color:#fff}div[data-testid="stMetric"]{background:#111a2e;border:1px solid #22304d;border-radius:14px;padding:14px}.badge{display:inline-block;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:700}.green{background:#14532d;color:#bbf7d0}.red{background:#7f1d1d;color:#fecaca}.yellow{background:#713f12;color:#fde68a}.card{background:#111a2e;border:1px solid #22304d;border-radius:14px;padding:16px;margin-bottom:12px}.small{color:#9fb0cc;font-size:13px}</style>""", unsafe_allow_html=True)
@st.cache_resource
def get_db():
    uri = ""
    try:
        uri = st.secrets.get("MONGO_URI", "")
    except Exception:
        uri = ""
    if not uri:
        uri = os.getenv("MONGO_URI", "")
    if not uri or not HAS_PYMONGO:
        return None
    try:
        client = MongoClient(uri, serverSelectionTimeoutMS=4000)
        client.admin.command("ping")
        return client["intersafe"]
    except Exception as e:
        st.warning(f"【entity-MongoDB¦canonical_name=MongoDB】 connect nahi hua, Local Mode chal raha hai: {e}")
        return None
db = get_db()
LIVE = db is not None
def now_utc():
    return datetime.now(timezone.utc)
DEFAULT_TRUSTED = [{"site":"google.com","added":"2026-12-01","status":"Trusted"},{"site":"hdfcbank.com","added":"2026-12-02","status":"Trusted"},{"site":"gov.in","added":"2026-12-03","status":"Trusted"}]
DEFAULT_MODULES = {"Phishing Protection":True,"Tracker Blocker":True,"Malicious URL Blocker":True,"Download Scanner":False,"Password Leak Alert":True,"Auto Safe Check":True}
DEFAULT_EXT = {"auto_block":True,"show_warnings":True,"send_telemetry":True,"strict_mode":False}
def db_get(coll,_id,default):
    if db is not None:
        try:
            doc = db[coll].find_one({"_id":_id})
            if doc and "data" in doc:
                return doc["data"]
        except Exception:
            pass
    return st.session_state.get(f"local_{coll}_{_id}", default)
def db_set(coll,_id,data):
    st.session_state[f"local_{coll}_{_id}"] = data
    if db is not None:
        try:
            db[coll].update_one({"_id":_id},{"$set":{"data":data,"updated_at":now_utc()}},upsert=True)
            return True
        except Exception as e:
            st.error(f"Save failed: {e}")
            return False
    return True
def load_telemetry(limit=100):
    if db is not None:
        try:
            return list(db.telemetry_events.find({},{"_id":0}).sort("created_at",-1).limit(limit))
        except Exception:
            return []
    return st.session_state.get("local_telemetry",[])
def save_telemetry(event):
    event["created_at"] = now_utc().isoformat()
    if db is not None:
        try:
            db.telemetry_events.insert_one(dict(event))
            return True
        except Exception as e:
            st.error(f"Telemetry save failed: {e}")
            return False
    lst = st.session_state.get("local_telemetry",[])
    lst.insert(0,event)
    st.session_state["local_telemetry"] = lst[:200]
    return True
def load_history():
    return db_get("history","global",[])
def save_history_entry(entry):
    h = load_history()
    h.insert(0,entry)
    db_set("history","global",h[:200])
if "trusted" not in st.session_state:
    st.session_state["trusted"] = db_get("trusted_sites","global",list(DEFAULT_TRUSTED))
if "modules" not in st.session_state:
    st.session_state["modules"] = db_get("protection_modules","global",dict(DEFAULT_MODULES))
if "ext" not in st.session_state:
    st.session_state["ext"] = db_get("extension_settings","global",dict(DEFAULT_EXT))
if "scan_result" not in st.session_state:
    st.session_state["scan_result"] = None
SUSPICIOUS_TLDS = [".tk",".ml",".ga",".cf",".gq",".xyz",".top",".click",".buzz"]
BRANDS = ["google","hdfc","sbi","paypal","amazon","flipkart","paytm","icici","axis"]
def analyse_url(url: str):
    url = url.strip().lower()
    if not url.startswith("http"):
        url = "https://" + url
    parsed = urlparse(url)
    domain = parsed.netloc.replace("www.","")
    reasons, score = [], 100
    if any(domain == t["site"] or domain.endswith("." + t["site"]) for t in st.session_state["trusted"]):
        return {"url":url,"domain":domain,"safe":100,"risk":0,"verdict":"SAFE - Trusted Site","reasons":["Trusted Sites list me hai"],"color":"green"}
    if parsed.scheme != "https":
        reasons.append("HTTPS nahi hai - data leak ka risk"); score -= 25
    if re.match(r"^\d+\.\d+\.\d+\.\d+", domain):
        reasons.append("IP address se khula site - phishing ka sign"); score -= 40
    if any(domain.endswith(t) for t in SUSPICIOUS_TLDS):
        reasons.append("Suspicious TLD"); score -= 20
    if len(domain) > 35 or domain.count("-") >= 3:
        reasons.append("Domain bahut lamba / bahut hyphen - typosquatting possible"); score -= 15
    for b in BRANDS:
        if b in domain and not domain.endswith(f"{b}.com") and not domain.endswith(f"{b}.in") and not domain.endswith(f"{b}.co.in"):
            reasons.append(f"Brand name '{b}' ka misuse lag raha hai"); score -= 35
    if "@" in url or parsed.netloc.count(".") >= 4:
        reasons.append("URL me @ / bahut subdomains - redirect trick"); score -= 15
    if "login" in url or "verify" in url or "free" in url:
        reasons.append("Login / Verify / Free jaisa urgent word hai"); score -= 10
    score = max(0,min(100,score))
    risk = 100 - score
    if score >= 80:
        verdict,color = "SAFE","green"
    elif score >= 55:
        verdict,color = "SUSPICIOUS - Dhyan se kholo","yellow"
    else:
        verdict,color = "DANGEROUS - Mat kholo","red"
    if not reasons:
        reasons = ["Koi bada risk sign nahi mila"]
    return {"url":url,"domain":domain,"safe":score,"risk":risk,"verdict":verdict,"reasons":reasons,"color":color}
c1,c2 = st.columns([3,1])
with c1:
    st.title("🛡️ InterSafe")
    st.caption("Corporate Verification & Ghost Company Detection + Browser Protection")
with c2:
    st.markdown(f'<span class="badge {"green" if LIVE else "yellow"}">{"LIVE - 【entity-MongoDB¦canonical_name=MongoDB】" if LIVE else "LOCAL MODE"}</span>', unsafe_allow_html=True)
with st.sidebar:
    st.header("⚙️ Quick Controls")
    for k in list(st.session_state["modules"].keys()):
        val = st.toggle(k, value=st.session_state["modules"][k], key=f"mod_{k}")
        if val != st.session_state["modules"][k]:
            st.session_state["modules"][k] = val
            db_set("protection_modules","global",st.session_state["modules"])
            st.toast(f"{k} {'ON' if val else 'OFF'} - Saved")
    st.divider()
    for k,label in [("auto_block","Auto Block Malicious"),("show_warnings","Show Warnings"),("send_telemetry","Send Live Telemetry"),("strict_mode","Strict Mode")]:
        v = st.toggle(label, value=st.session_state["ext"].get(k,False), key=f"ext_{k}")
        if v != st.session_state["ext"].get(k):
            st.session_state["ext"][k] = v
            db_set("extension_settings","global",st.session_state["ext"])
            st.toast("Extension setting saved")
    if st.button("🔄 Refresh Live Data"):
        st.rerun()
    st.caption("Data 【entity-MongoDB¦canonical_name=MongoDB】 me save hota hai, har device pe same dikhega.")
tab1,tab2,tab3,tab4,tab5,tab6,tab7 = st.tabs(["📊 Overview","🔍 Scanner","🛡️ Protection","🚨 Alerts","📜 History","🧩 Extensions","✅ Trusted Sites"])
with tab1:
    tele = load_telemetry(100)
    hist = load_history()
    blocked = len([x for x in tele if "block" in str(x.get("event_type","")).lower()])
    a,b,c,d = st.columns(4)
    a.metric("Total Scans", len(hist)); b.metric("Blocked Threats", blocked); c.metric("Trusted Sites", len(st.session_state["trusted"])); d.metric("Active Modules", sum(1 for v in st.session_state["modules"].values() if v))
    st.markdown("### 📈 Recent Activity")
    if tele:
        df = pd.DataFrame(tele)
        for col in ["event_type","url","severity","created_at"]:
            if col not in df.columns: df[col] = ""
        st.dataframe(df[["created_at","event_type","url","severity"]].head(10), use_container_width=True, hide_index=True)
    else:
        st.info("Abhi tak koi live event nahi. Scanner se scan karo ya extension connect karo.")
    q = st.text_input("Quick Scan URL", key="quick_scan")
    if st.button("Quick Scan", type="primary"):
        if q.strip():
            r = analyse_url(q)
            st.session_state["scan_result"] = r
            save_history_entry({"time":now_utc().isoformat()[:19],"url":r["url"],"domain":r["domain"],"safe":r["safe"],"verdict":r["verdict"]})
            save_telemetry({"device_id":"dashboard","event_type":"scan_completed","url":r["url"],"severity":"low" if r["safe"]>=80 else "high","details":{"safe":r["safe"]}})
            st.success(f"{r['verdict']} | Safe Score: {r['safe']}%")
        else:
            st.warning("Pehle URL daalo")
with tab2:
    st.subheader("🔍 Website / Company Scanner")
    url = st.text_input("Website URL", placeholder="https://example.com", key="scan_url")
    ca,cb = st.columns(2)
    if ca.button("🚀 Scan Now", type="primary", use_container_width=True):
        if not url.strip():
            st.warning("URL khali hai")
        else:
            prog = st.progress(0)
            for i in range(101):
                time.sleep(0.008); prog.progress(i)
            r = analyse_url(url)
            st.session_state["scan_result"] = r
            save_history_entry({"time":now_utc().isoformat()[:19],"url":r["url"],"domain":r["domain"],"safe":r["safe"],"verdict":r["verdict"]})
            save_telemetry({"device_id":"dashboard","event_type":"scan_completed","url":r["url"],"severity":"low" if r["safe"]>=80 else "high","details":{"safe":r["safe"]}})
            st.toast("Scan complete")
    if cb.button("🎲 Demo: Fake Site Test", use_container_width=True):
        r = analyse_url("https://hdfcbank-login-verify-free.xyz/login")
        st.session_state["scan_result"] = r
    r = st.session_state.get("scan_result")
    if r:
        st.markdown(f'<div class="card"><span class="badge {r["color"]}">{r["verdict"]}</span><h3>{r["domain"]}</h3><p class="small">{r["url"]}</p><p><b>Safe Score:</b> {r["safe"]}% | <b>Risk:</b> {r["risk"]}%</p></div>', unsafe_allow_html=True)
        st.progress(r["safe"]/100)
        st.write("**Kyu ye result aaya:**")
        for x in r["reasons"]:
            st.write(f"- {x}")
        if st.button("➕ Is site ko Trusted me add karo"):
            if not any(t["site"]==r["domain"] for t in st.session_state["trusted"]):
                st.session_state["trusted"].append({"site":r["domain"],"added":str(datetime.now().date()),"status":"Trusted"})
                db_set("trusted_sites","global",st.session_state["trusted"])
                st.success("Trusted me save ho gaya"); st.rerun()
            else:
                st.info("Pehle se Trusted me hai")
with tab3:
    st.subheader("🛡️ Protection Modules")
    for k,v in st.session_state["modules"].items():
        c1,c2 = st.columns([3,1]); c1.write(f"**{k}**"); c2.write("🟢 ON" if v else "🔴 OFF")
    st.divider()
    if st.button("Simulate Phishing Block"):
        save_telemetry({"device_id":"dashboard-test","event_type":"phishing_blocked","url":"https://fake-login.xyz","severity":"high","details":{"reason":"manual test"}})
        st.success("Phishing block event Live Telemetry me save ho gaya - Alerts me dekho")
    if st.button("Simulate Tracker Block"):
        save_telemetry({"device_id":"dashboard-test","event_type":"tracker_blocked","url":"https://tracker.example.com","severity":"low","details":{}})
        st.success("Tracker block saved")
with tab4:
    st.subheader("🚨 Live Alerts (Extension + Dashboard)")
    tele = load_telemetry(100)
    f = st.selectbox("Filter", ["All","phishing_blocked","tracker_blocked","scan_completed","malicious_site"])
    if f != "All":
        tele = [x for x in tele if x.get("event_type")==f]
    if tele:
        for e in tele[:30]:
            sev = str(e.get("severity","low")).lower()
            color = "red" if sev=="high" else "yellow" if sev=="medium" else "green"
            st.markdown(f'<div class="card"><span class="badge {color}">{str(e.get("event_type","")).upper()} - {sev.upper()}</span><br><b>{e.get("url","")}</b><br><span class="small">{e.get("created_at","")} | Device: {e.get("device_id","")}</span></div>', unsafe_allow_html=True)
    else:
        st.info("Koi alert nahi hai. Protection tab se Simulate karke dekho.")
with tab5:
    st.subheader("📜 Scan History")
    hist = load_history()
    if hist:
        df = pd.DataFrame(hist)
        st.dataframe(df, use_container_width=True, hide_index=True)
        buf = io.StringIO(); df.to_csv(buf, index=False)
        st.download_button("⬇️ CSV Export", buf.getvalue(), file_name="intersafe_history.csv", mime="text/csv")
        if st.button("🗑️ Clear History"):
            db_set("history","global",[])
            st.rerun()
    else:
        st.info("History khali hai.")
with tab6:
    st.subheader("🧩 Browser Extension")
    st.markdown("**Extension ka kaam:** 1) Har site check karega 2) Phishing/tracker mile to block karega 3) Har event Live Telemetry me bhejega")
    st.code("async function sendTelemetry(eventType, url, severity='low'){\n  await fetch('https://YOUR-API-URL/api/telemetry', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({device_id:'ext-001', event_type:eventType, url:url, severity:severity, details:{}})});\n}\n// sendTelemetry('phishing_blocked', details.url, 'high');", language="javascript")
    st.write("**Current Extension Settings (MongoDB se synced):**")
    st.json(st.session_state["ext"])
    st.info("API server nahi hai to Dashboard ka Simulate button use karo - wahi event MongoDB me jayega.")
with tab7:
    st.subheader("✅ Trusted Sites")
    new_site = st.text_input("Naya trusted site (sirf domain - jaise: example.com)")
    if st.button("➕ Add Trusted Site", type="primary"):
        ns = new_site.strip().lower().replace("https://","").replace("http://","").replace("www.","").split("/")[0]
        if not ns:
            st.warning("Domain daalo")
        elif any(t["site"]==ns for t in st.session_state["trusted"]):
            st.warning("Pehle se hai")
        else:
            st.session_state["trusted"].append({"site":ns,"added":str(datetime.now().date()),"status":"Trusted"})
            db_set("trusted_sites","global",st.session_state["trusted"])
            st.success(f"{ns} Trusted me save ho gaya"); st.rerun()
    if st.session_state["trusted"]:
        st.dataframe(pd.DataFrame(st.session_state["trusted"]), use_container_width=True, hide_index=True)
        to_del = st.selectbox("Delete karna hai to select karo", ["-- select --"] + [t["site"] for t in st.session_state["trusted"]])
        if to_del != "-- select --" and st.button("🗑️ Delete Selected"):
            st.session_state["trusted"] = [t for t in st.session_state["trusted"] if t["site"] != to_del]
            db_set("trusted_sites","global",st.session_state["trusted"])
            st.success("Deleted"); st.rerun()
    else:
        st.info("Koi trusted site nahi hai.")
st.divider()
st.caption("InterSafe - MongoDB Persist + Live Telemetry - Local Mode me bhi chalega, MongoDB milte hi auto Live")