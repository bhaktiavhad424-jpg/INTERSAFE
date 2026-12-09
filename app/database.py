# app/database.py - STEP 9: Database Integration
# SQLite use kar rahe hai - free hai, koi server nahi chahiye, Streamlit Cloud par bhi chalega

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "intersafe.db")

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT,
            cin TEXT,
            status TEXT,
            risk_score TEXT,
            ml_result TEXT,
            date TEXT
        )
    """)
    conn.commit()
    return conn

def save_search(company, cin, status, risk_score, ml_result=""):
    try:
        conn = get_conn()
        conn.execute(
            "INSERT INTO history (company, cin, status, risk_score, ml_result, date) VALUES (?,?,?,?,?,?)",
            (company, cin, status, risk_score, ml_result, datetime.now().strftime("%d-%m-%Y %H:%M"))
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print("DB Error:", e)
        return False

def get_history():
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT company, cin, status, risk_score, ml_result, date FROM history ORDER BY id DESC LIMIT 100")
        rows = cur.fetchall()
        conn.close()
        # DataFrame ke liye list of dict banao
        return [
            {"Company": r[0], "CIN": r[1], "Status": r[2], "Risk Score": r[3], "ML Result": r[4], "Date": r[5]}
            for r in rows
        ]
    except Exception:
        return []

def clear_history():
    try:
        conn = get_conn()
        conn.execute("DELETE FROM history")
        conn.commit()
        conn.close()
    except Exception:
        pass

def get_stats():
    h = get_history()
    total = len(h)
    genuine = len([x for x in h if x["Status"] == "Genuine"])
    suspicious = len([x for x in h if x["Status"] == "Suspicious"])
    high = len([x for x in h if x["Status"] == "High Risk"])
    return total, genuine, suspicious, high