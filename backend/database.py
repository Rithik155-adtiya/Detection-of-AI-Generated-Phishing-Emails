"""Fixed-schema metadata. This module never receives a Mail object."""
from contextlib import closing
import os
import sqlite3
from datetime import datetime,timezone
from pathlib import Path
import uuid
import pandas as pd


def path():
    local = Path(os.getenv("LOCALAPPDATA",Path.home()))/"IntentGuardAI"
    return Path(os.getenv("INTENTGUARD_DB",local/"history.sqlite"))


def connect():
    file = path()
    file.parent.mkdir(parents=True,exist_ok=True)
    conn = sqlite3.connect(file,timeout=5)
    conn.execute("""CREATE TABLE IF NOT EXISTS scans (
        id TEXT PRIMARY KEY, timestamp TEXT, classification TEXT, score REAL, risk TEXT,
        intent TEXT, indicators TEXT, latency_ms REAL, model TEXT)""")
    return conn


def save(*results):
    with closing(connect()) as db, db:
        for r in results:
            db.execute("INSERT INTO scans VALUES (?,?,?,?,?,?,?,?,?)",
                       (uuid.uuid4().hex,datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                        r.label,r.score,r.risk,r.intent,", ".join(dict.fromkeys(f.name for f in r.findings)),
                        round(r.elapsed,3),r.model+" "+r.version))


def history():
    with closing(connect()) as db:
        return pd.read_sql_query("SELECT * FROM scans ORDER BY timestamp DESC, rowid DESC",db)


def delete(scan_id):
    with closing(connect()) as db,db:
        db.execute("DELETE FROM scans WHERE id=?",(scan_id,))


def clear():
    with closing(connect()) as db,db:
        db.execute("DELETE FROM scans")


def safe_csv(df):
    def protect(v):
        if isinstance(v,str) and v.lstrip().startswith(("=","+","-","@")):
            return "'"+v
        return v
    return df.map(protect).to_csv(index=False).encode("utf-8-sig")
