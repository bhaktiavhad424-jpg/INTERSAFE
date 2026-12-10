"""Small SQLite audit store for searches and assessments."""
from __future__ import annotations
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(os.getenv("INTERSAFE_DB_PATH", str(Path(__file__).resolve().parent.parent / "intersafe.db"))).expanduser()

@contextmanager
def _connect():
    """Yield a SQLite connection and always close it after the operation.

    sqlite3.Connection's context manager commits/rolls back transactions but
    does not close the underlying connection. Explicitly close it so temporary
    database files can be removed on Windows after tests finish.
    """
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=10)
    try:
        conn.execute("""CREATE TABLE IF NOT EXISTS assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT NOT NULL,
            cin TEXT,
            status TEXT NOT NULL,
            ghost_score INTEGER,
            created_at TEXT NOT NULL
        )""")
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def save_assessment(result: dict, cin: str = "") -> None:
    with _connect() as conn:
        conn.execute("INSERT INTO assessments(company_name, cin, status, ghost_score, created_at) VALUES (?, ?, ?, ?, ?)",
            (result.get("company", ""), cin, result.get("status", "UNKNOWN"),
             result.get("ghost_score"), datetime.now(timezone.utc).isoformat()))

def recent_assessments(limit: int = 10) -> list[dict]:
    with _connect() as conn:
        rows = conn.execute("SELECT company_name, cin, status, ghost_score, created_at FROM assessments ORDER BY id DESC LIMIT ?",
                            (max(1, min(int(limit), 100)),)).fetchall()
    return [{"company_name": r[0], "cin": r[1], "status": r[2], "ghost_score": r[3], "created_at": r[4]} for r in rows]
