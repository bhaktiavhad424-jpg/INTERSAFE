import streamlit as st
import csv
import os
import re
import time
import io

from datetime import datetime, timezone
from urllib.parse import urlparse

from app.detector import check_company
from app.live_collector import live_collect
from app.company_store import save_assessment, recent_assessments

try:
    from pymongo import MongoClient
    HAS_PYMONGO = True
except Exception:
    HAS_PYMONGO = False
    MongoClient = None


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="InterSafe",
    page_icon="shield",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #080d1b;
    --panel: #111a2e;
    --panel2: #172641;
    --border: #294365;
    --cyan: #22d3ee;
    --blue: #3b82f6;
    --text: #eaf2ff;
    --muted: #91a4c2;
    --green: #22c55e;
    --red: #ef4444;
    --yellow: #f59e0b;
}

.stApp {
    background: radial-gradient(circle at top right,#172c4b 0%,#080d1b 55%);
    color: var(--text);
    font-family: 'Inter', sans-serif;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#101c32,#080d1b);
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: var(--cyan) !important;
}

h1,h2,h3,h4 {
    color: #f8fbff !important;
    font-weight: 800 !important;
    letter-spacing: -0.5px;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg,#172641,#101a2d);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 20px;
    box-shadow: 0 8px 24px rgba(0,0,0,.2);
    transition: .25s ease;
}

[data-testid="stMetric"]:hover {
    border-color: var(--cyan);
    transform: translateY(-3px);
    box-shadow: 0 8px 28px rgba(34,211,238,.12);
}

[data-testid="stMetricLabel"] {
    color: var(--muted) !important;
}

[data-testid="stMetricValue"] {
    color: var(--cyan) !important;
    font-weight: 800;
}

.card {
    background: linear-gradient(145deg,#172641,#101a2d);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 22px;
    margin-bottom: 16px;
    box-shadow: 0 8px 24px rgba(0,0,0,.2);
}

.badge {
    display: inline-block;
    padding: 7px 14px;
    border-radius: 30px;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: .5px;
}

.green {
    background: #123d30;
    color: #86efac;
    border: 1px solid #166534;
}

.red {
    background: #481d2a;
    color: #fca5a5;
    border: 1px solid #991b1b;
}

.yellow {
    background: #493519;
    color: #fde68a;
    border: 1px solid #92400e;
}

.small {
    color: var(--muted);
    font-size: 13px;
}

.stButton > button {
    border-radius: 11px;
    border: 1px solid #31577c;
    background: linear-gradient(135deg,#173b63,#164e75);
    color: white;
    font-weight: 700;
    padding: 10px 18px;
    transition: .2s ease;
}

.stButton > button:hover {
    border-color: var(--cyan);
    color: white;
    box-shadow: 0 0 18px rgba(34,211,238,.22);
}

.stButton > button[kind="primary"] {
    background: linear-gradient(135deg,#0891b2,#2563eb);
    border: none;
}

.stTextInput input,
.stTextArea textarea {
    background: #111d32 !important;
    color: white !important;
    border-radius: 10px !important;
    border-color: #304665 !important;
}

.stSelectbox div[data-baseweb="select"] {
    background: #111d32 !important;
    border-radius: 10px !important;
}

[data-baseweb="tab-list"] {
    gap: 8px;
    background: #101a2d;
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 8px;
}

[data-baseweb="tab"] {
    border-radius: 9px;
    color: #a9bad3;
    font-weight: 700;
}

[data-baseweb="tab"][aria-selected="true"] {
    background: #164e75;
    color: white;
}

[data-testid="stDataFrame"] {
    border: 1px solid var(--border);
    border-radius: 12px;
}

[data-testid="stAlert"] {
    border-radius: 12px;
}

hr {
    border-color: var(--border);
}

.stProgress > div > div > div {
    background: linear-gradient(90deg,#06b6d4,#3b82f6);
}

footer {
    visibility: hidden;
}

@media(max-width:768px) {
    .block-container {
        padding: 1rem;
    }
    h1 {
        font-size: 1.8rem !important;
    }
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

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
        client = MongoClient(
            uri,
            serverSelectionTimeoutMS=4000
        )

        client.admin.command("ping")

        return client["intersafe"]

    except Exception as e:
        st.warning(
            f"MongoDB connection failed. Local Mode active: {e}"
        )
        return None


db = get_db()
LIVE = db is not None


def now_utc():
    return datetime.now(timezone.utc)


# --------------------------------------------------
# DEFAULT SETTINGS
# --------------------------------------------------

DEFAULT_TRUSTED = [
    {
        "site": "google.com",
        "added": "2026-12-01",
        "status": "Trusted"
    },
    {
        "site": "hdfcbank.com",
        "added": "2026-12-02",
        "status": "Trusted"
    },
    {
        "site": "gov.in",
        "added": "2026-12-03",
        "status": "Trusted"
    }
]

DEFAULT_MODULES = {
    "Phishing Protection": True,
    "Tracker Blocker": True,
    "Malicious URL Blocker": True,
    "Download Scanner": False,
    "Password Leak Alert": True,
    "Auto Safe Check": True
}

DEFAULT_EXT = {
    "auto_block": True,
    "show_warnings": True,
    "send_telemetry": True,
    "strict_mode": False
}


# --------------------------------------------------
# DATABASE FUNCTIONS
# --------------------------------------------------

def db_get(coll, _id, default):

    if db is not None:

        try:
            doc = db[coll].find_one({"_id": _id})

            if doc and "data" in doc:
                return doc["data"]

        except Exception:
            pass

    return st.session_state.get(
        f"local_{coll}_{_id}",
        default
    )


def db_set(coll, _id, data):

    st.session_state[f"local_{coll}_{_id}"] = data

    if db is not None:

        try:
            db[coll].update_one(
                {"_id": _id},
                {
                    "$set": {
                        "data": data,
                        "updated_at": now_utc()
                    }
                },
                upsert=True
            )

            return True

        except Exception as e:
            st.error(f"Save failed: {e}")
            return False

    return True


def load_telemetry(limit=100):

    if db is not None:

        try:
            return list(
                db.telemetry_events.find(
                    {},
                    {"_id": 0}
                ).sort(
                    "created_at", -1
                ).limit(limit)
            )

        except Exception:
            return []

    return st.session_state.get(
        "local_telemetry",
        []
    )


def save_telemetry(event):

    event["created_at"] = now_utc().isoformat()

    if db is not None:

        try:
            db.telemetry_events.insert_one(dict(event))
            return True

        except Exception as e:
            st.error(f"Telemetry save failed: {e}")
            return False

    lst = st.session_state.get("local_telemetry", [])

    lst.insert(0, event)

    st.session_state["local_telemetry"] = lst[:200]

    return True


def load_history():
    return db_get("history", "global", [])


def save_history_entry(entry):

    history = load_history()

    history.insert(0, entry)

    db_set("history", "global", history[:200])


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "trusted" not in st.session_state:
    st.session_state["trusted"] = db_get(
        "trusted_sites",
        "global",
        list(DEFAULT_TRUSTED)
    )

if "modules" not in st.session_state:
    st.session_state["modules"] = db_get(
        "protection_modules",
        "global",
        dict(DEFAULT_MODULES)
    )

if "ext" not in st.session_state:
    st.session_state["ext"] = db_get(
        "extension_settings",
        "global",
        dict(DEFAULT_EXT)
    )

if "scan_result" not in st.session_state:
    st.session_state["scan_result"] = None

if "company_result" not in st.session_state:
    st.session_state["company_result"] = None


# --------------------------------------------------
# URL SCANNER
# --------------------------------------------------

SUSPICIOUS_TLDS = [
    ".tk", ".ml", ".ga", ".cf",
    ".gq", ".xyz", ".top",
    ".click", ".buzz"
]

BRANDS = [
    "google", "hdfc", "sbi",
    "paypal", "amazon", "flipkart",
    "paytm", "icici", "axis"
]


def analyse_url(url: str):

    url = url.strip().lower()

    if not url.startswith("http"):
        url = "https://" + url

    parsed = urlparse(url)

    domain = parsed.netloc.replace("www.", "")

    reasons = []
    score = 100

    if any(
        domain == t["site"]
        or domain.endswith("." + t["site"])
        for t in st.session_state["trusted"]
    ):

        return {
            "url": url,
            "domain": domain,
            "safe": 100,
            "risk": 0,
            "verdict": "SAFE - Trusted Site",
            "reasons": ["Trusted Sites list me hai"],
            "color": "green"
        }

    if parsed.scheme != "https":
        reasons.append("HTTPS nahi hai - data leak ka risk")
        score -= 25

    if re.match(r"^\d+\.\d+\.\d+\.\d+", domain):
        reasons.append("IP address se khula site - phishing ka sign")
        score -= 40

    if any(domain.endswith(t) for t in SUSPICIOUS_TLDS):
        reasons.append("Suspicious TLD")
        score -= 20

    if len(domain) > 35 or domain.count("-") >= 3:
        reasons.append("Domain bahut lamba / bahut hyphen")
        score -= 15

    for brand in BRANDS:

        if (
            brand in domain
            and not domain.endswith(f"{brand}.com")
            and not domain.endswith(f"{brand}.in")
            and not domain.endswith(f"{brand}.co.in")
        ):

            reasons.append(
                f"Brand name '{brand}' ka misuse possible hai"
            )

            score -= 35

    if "@" in url or parsed.netloc.count(".") >= 4:
        reasons.append("URL me @ / bahut subdomains")
        score -= 15

    if any(word in url for word in ["login", "verify", "free"]):
        reasons.append("Login / Verify / Free jaisa urgent word")
        score -= 10

    score = max(0, min(100, score))

    risk = 100 - score

    if score >= 80:
        verdict, color = "SAFE", "green"

    elif score >= 55:
        verdict, color = "SUSPICIOUS - Dhyan se kholo", "yellow"

    else:
        verdict, color = "DANGEROUS - Mat kholo", "red"

    if not reasons:
        reasons = ["Koi bada risk sign nahi mila"]

    return {
        "url": url,
        "domain": domain,
        "safe": score,
        "risk": risk,
        "verdict": verdict,
        "reasons": reasons,
        "color": color
    }


# --------------------------------------------------
# HEADER
# --------------------------------------------------

c1, c2 = st.columns([3, 1])

with c1:

    st.title(" InterSafe")

    st.caption(
        "Corporate Verification & Ghost Company Detection + Browser Protection"
    )

with c2:

    badge_text = "LIVE - MongoDB" if LIVE else "LOCAL MODE"

    badge_color = "green" if LIVE else "yellow"

    st.markdown(
        f'<span class="badge {badge_color}">{badge_text}</span>',
        unsafe_allow_html=True
    )


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.header(" Quick Controls")

    for k in list(st.session_state["modules"].keys()):

        val = st.toggle(
            k,
            value=st.session_state["modules"][k],
            key=f"mod_{k}"
        )

        if val != st.session_state["modules"][k]:

            st.session_state["modules"][k] = val

            db_set(
                "protection_modules",
                "global",
                st.session_state["modules"]
            )

            st.toast(f"{k} {'ON' if val else 'OFF'} - Saved")

    st.divider()

    for k, label in [
        ("auto_block", "Auto Block Malicious"),
        ("show_warnings", "Show Warnings"),
        ("send_telemetry", "Send Live Telemetry"),
        ("strict_mode", "Strict Mode")
    ]:

        v = st.toggle(
            label,
            value=st.session_state["ext"].get(k, False),
            key=f"ext_{k}"
        )

        if v != st.session_state["ext"].get(k):

            st.session_state["ext"][k] = v

            db_set(
                "extension_settings",
                "global",
                st.session_state["ext"]
            )

            st.toast("Extension setting saved")

    st.divider()

    if st.button(" Refresh Live Data"):
        st.rerun()

    st.caption(
        "Data MongoDB me save hota hai. "
        "MongoDB unavailable hone par Local Mode active rahega."
    )


# --------------------------------------------------
# DASHBOARD TABS
# --------------------------------------------------

tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
    " Overview",
    " Scanner",
    " Company Verification",
    " Protection",
    " Alerts",
    " History",
    " Extensions",
    " Trusted Sites"
])


# --------------------------------------------------
# TAB 1 - OVERVIEW
# --------------------------------------------------

with tab1:

    tele = load_telemetry(100)

    hist = load_history()

    blocked = len([
        x for x in tele
        if "block" in str(x.get("event_type", "")).lower()
    ])

    a, b, c, d = st.columns(4)

    a.metric("Total Scans", len(hist))

    b.metric("Blocked Threats", blocked)

    c.metric("Trusted Sites", len(st.session_state["trusted"]))

    d.metric(
        "Active Modules",
        sum(
            1 for v in st.session_state["modules"].values()
            if v
        )
    )

    st.markdown("###  Recent Activity")

    if tele:

        recent_rows = [
            {
                col: item.get(col, "")
                for col in ["created_at", "event_type", "url", "severity"]
            }
            for item in tele[-10:]
        ]
        st.json(recent_rows)

    else:

        st.info(
            "Abhi tak koi live event nahi. "
            "Scanner se scan karo ya extension connect karo."
        )

    q = st.text_input("Quick Scan URL", key="quick_scan")

    if st.button("Quick Scan", type="primary"):

        if q.strip():

            r = analyse_url(q)

            st.session_state["scan_result"] = r

            save_history_entry({
                "time": now_utc().isoformat()[:19],
                "url": r["url"],
                "domain": r["domain"],
                "safe": r["safe"],
                "verdict": r["verdict"]
            })

            save_telemetry({
                "device_id": "dashboard",
                "event_type": "scan_completed",
                "url": r["url"],
                "severity": "low" if r["safe"] >= 80 else "high",
                "details": {"safe": r["safe"]}
            })

            st.success(
                f"{r['verdict']} | Safe Score: {r['safe']}%"
            )

        else:

            st.warning("Pehle URL daalo")


# --------------------------------------------------
# TAB 2 - WEBSITE SCANNER
# --------------------------------------------------

with tab2:

    st.subheader(" Website / URL Scanner")

    url = st.text_input(
        "Website URL",
        placeholder="https://example.com",
        key="scan_url"
    )

    ca, cb = st.columns(2)

    if ca.button(
        " Scan Now",
        type="primary",
        use_container_width=True
    ):

        if not url.strip():

            st.warning("URL khali hai")

        else:

            prog = st.progress(0)

            for i in range(101):

                time.sleep(0.008)

                prog.progress(i)

            r = analyse_url(url)

            st.session_state["scan_result"] = r

            save_history_entry({
                "time": now_utc().isoformat()[:19],
                "url": r["url"],
                "domain": r["domain"],
                "safe": r["safe"],
                "verdict": r["verdict"]
            })

            save_telemetry({
                "device_id": "dashboard",
                "event_type": "scan_completed",
                "url": r["url"],
                "severity": "low" if r["safe"] >= 80 else "high",
                "details": {"safe": r["safe"]}
            })

            st.toast("Scan complete")

    if cb.button(
        " Demo: Fake Site Test",
        use_container_width=True
    ):

        r = analyse_url(
            "https://hdfcbank-login-verify-free.xyz/login"
        )

        st.session_state["scan_result"] = r

    r = st.session_state.get("scan_result")

    if r:

        st.markdown(
            f"""
            <div class="card">
            <span class="badge {r['color']}">{r['verdict']}</span>
            <h3>{r['domain']}</h3>
            <p class="small">{r['url']}</p>
            <p><b>Safe Score:</b> {r['safe']}% |
            <b>Risk:</b> {r['risk']}%</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.progress(r["safe"] / 100)

        st.write("**Kyu ye result aaya:**")

        for reason in r["reasons"]:
            st.write(f"- {reason}")

        if st.button("âž• Is site ko Trusted me add karo"):

            if not any(
                t["site"] == r["domain"]
                for t in st.session_state["trusted"]
            ):

                st.session_state["trusted"].append({
                    "site": r["domain"],
                    "added": str(datetime.now().date()),
                    "status": "Trusted"
                })

                db_set(
                    "trusted_sites",
                    "global",
                    st.session_state["trusted"]
                )

                st.success("Trusted me save ho gaya")

                st.rerun()

            else:

                st.info("Pehle se Trusted me hai")


# --------------------------------------------------
# TAB 3 - COMPANY VERIFICATION
# --------------------------------------------------

with tab3:

    st.subheader(" Company Verification System")

    st.write(
        "Verify company information and review available evidence."
    )

    company_name = st.text_input(
        "Company Name",
        placeholder="Enter company name",
        key="company_name"
    )

    cin = st.text_input(
        "Corporate Identification Number (CIN) - Optional",
        placeholder="Enter CIN if available",
        key="company_cin"
    )

    if st.button(
        " Verify Company",
        type="primary",
        use_container_width=True
    ):

        if not company_name.strip():

            st.warning("Please enter a company name.")

        else:

            try:

                with st.spinner(
                    "Collecting available company information..."
                ):

                    evidence = live_collect(
                        company_name.strip(),
                        cin.strip()
                    )

                    result = check_company(
                        company_name.strip(),
                        cin.strip(),
                        evidence
                    )

                    save_assessment(
                        result,
                        cin.strip()
                    )

                    st.session_state["company_result"] = result

                st.success("Company assessment completed.")

            except Exception as e:

                st.error(f"Company verification error: {e}")

    result = st.session_state.get("company_result")

    if result:

        st.markdown("###  Company Assessment")

        st.json(result)

    st.divider()

    st.subheader(" Recent Company Assessments")

    try:

        assessments = recent_assessments()

        if assessments:

            st.json(assessments)

        else:

            st.info("No company assessments available yet.")

    except Exception as e:

        st.warning(f"Could not load assessment history: {e}")

    st.caption(
        "Note: This tool evaluates available evidence. "
        "An incomplete or unavailable record does not by itself "
        "prove that a company is fraudulent."
    )


# --------------------------------------------------
# TAB 4 - PROTECTION
# --------------------------------------------------

with tab4:

    st.subheader(" Protection Modules")

    for k, v in st.session_state["modules"].items():

        c1, c2 = st.columns([3, 1])

        c1.write(f"**{k}**")

        c2.write(" ON" if v else " OFF")

    st.divider()

    if st.button("Simulate Phishing Block"):

        save_telemetry({
            "device_id": "dashboard-test",
            "event_type": "phishing_blocked",
            "url": "https://fake-login.xyz",
            "severity": "high",
            "details": {"reason": "manual test"}
        })

        st.success(
            "Phishing block event saved in Live Telemetry."
        )

    if st.button("Simulate Tracker Block"):

        save_telemetry({
            "device_id": "dashboard-test",
            "event_type": "tracker_blocked",
            "url": "https://tracker.example.com",
            "severity": "low",
            "details": {}
        })

        st.success("Tracker block saved.")


# --------------------------------------------------
# TAB 5 - ALERTS
# --------------------------------------------------

with tab5:

    st.subheader(" Live Alerts")

    tele = load_telemetry(100)

    f = st.selectbox(
        "Filter",
        [
            "All",
            "phishing_blocked",
            "tracker_blocked",
            "scan_completed",
            "malicious_site"
        ]
    )

    if f != "All":

        tele = [
            x for x in tele
            if x.get("event_type") == f
        ]

    if tele:

        for e in tele[:30]:

            sev = str(
                e.get("severity", "low")
            ).lower()

            color = (
                "red" if sev == "high"
                else "yellow" if sev == "medium"
                else "green"
            )

            st.markdown(
                f"""
                <div class="card">
                <span class="badge {color}">
                {str(e.get('event_type', '')).upper()} - {sev.upper()}
                </span>
                <br>
                <b>{e.get('url', '')}</b>
                <br>
                <span class="small">
                {e.get('created_at', '')}
                | Device: {e.get('device_id', '')}
                </span>
                </div>
                """,
                unsafe_allow_html=True
            )

    else:

        st.info("No alerts available.")


# --------------------------------------------------
# TAB 6 - HISTORY
# --------------------------------------------------

with tab6:

    st.subheader(" Scan History")

    hist = load_history()

    if hist:

        st.json(hist)

        buf = io.StringIO()
        if hist and all(isinstance(row, dict) for row in hist):
            fields = list(dict.fromkeys(
                key for row in hist for key in row.keys()
            ))
            writer = csv.DictWriter(buf, fieldnames=fields)
            writer.writeheader()
            writer.writerows(hist)

        st.download_button(
            "â¬‡ï¸ CSV Export",
            buf.getvalue(),
            file_name="intersafe_history.csv",
            mime="text/csv"
        )

        if st.button(" Clear History"):

            db_set("history", "global", [])

            st.rerun()

    else:

        st.info("History khali hai.")


# --------------------------------------------------
# TAB 7 - BROWSER EXTENSION
# --------------------------------------------------

with tab7:

    st.subheader(" Browser Extension")

    st.markdown("""
    **Extension ka kaam:**

    1. Website check karega.
    2. Phishing aur tracker events detect karne mein help karega.
    3. Configured API ke through telemetry bhej sakta hai.
    """)

    st.code("""
async function sendTelemetry(eventType, url, severity='low') {
    await fetch('https://YOUR-API-URL/api/telemetry', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            device_id: 'ext-001',
            event_type: eventType,
            url: url,
            severity: severity,
            details: {}
        })
    });
}
""", language="javascript")

    st.write("**Current Extension Settings:**")

    st.json(st.session_state["ext"])

    st.info(
        "API server configure hone ke baad browser extension "
        "telemetry connect ki ja sakti hai."
    )


# --------------------------------------------------
# TAB 8 - TRUSTED SITES
# --------------------------------------------------

with tab8:

    st.subheader(" Trusted Sites")

    new_site = st.text_input(
        "Naya trusted site (sirf domain - jaise: example.com)"
    )

    if st.button(
        "âž• Add Trusted Site",
        type="primary"
    ):

        ns = (
            new_site.strip()
            .lower()
            .replace("https://", "")
            .replace("http://", "")
            .replace("www.", "")
            .split("/")[0]
        )

        if not ns:

            st.warning("Domain daalo")

        elif any(
            t["site"] == ns
            for t in st.session_state["trusted"]
        ):

            st.warning("Pehle se hai")

        else:

            st.session_state["trusted"].append({
                "site": ns,
                "added": str(datetime.now().date()),
                "status": "Trusted"
            })

            db_set(
                "trusted_sites",
                "global",
                st.session_state["trusted"]
            )

            st.success(f"{ns} Trusted me save ho gaya")

            st.rerun()

    if st.session_state["trusted"]:

        st.json(st.session_state["trusted"])

        to_del = st.selectbox(
            "Delete karna hai to select karo",
            ["-- select --"] + [
                t["site"]
                for t in st.session_state["trusted"]
            ]
        )

        if (
            to_del != "-- select --"
            and st.button(" Delete Selected")
        ):

            st.session_state["trusted"] = [
                t for t in st.session_state["trusted"]
                if t["site"] != to_del
            ]

            db_set(
                "trusted_sites",
                "global",
                st.session_state["trusted"]
            )

            st.success("Deleted")

            st.rerun()

    else:

        st.info("Koi trusted site nahi hai.")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "InterSafe | Company Verification | Website Protection | "
    "Live Telemetry | Local Mode Supported"
)
