import json, sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path.home() / ".local/share/osintx/history.sqlite3"

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.execute("CREATE TABLE IF NOT EXISTS investigations (id INTEGER PRIMARY KEY, target_type TEXT, target TEXT, created_at TEXT, results_json TEXT)")
    db.commit()
    return db

def save_investigation(target_type, target, results):
    created = datetime.now(timezone.utc).isoformat()
    with connect() as db:
        cur = db.execute("INSERT INTO investigations(target_type,target,created_at,results_json) VALUES(?,?,?,?)",
                         (target_type, target, created, json.dumps(results, ensure_ascii=False)))
        return cur.lastrowid

def list_investigations(limit=100):
    with connect() as db:
        rows = db.execute("SELECT id,target_type,target,created_at FROM investigations ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [dict(id=r[0], target_type=r[1], target=r[2], created_at=r[3]) for r in rows]

def get_investigation(ident):
    with connect() as db:
        row = db.execute("SELECT id,target_type,target,created_at,results_json FROM investigations WHERE id=?", (ident,)).fetchone()
    if not row: return None
    return {"id": row[0], "target_type": row[1], "target": row[2], "created_at": row[3], "results": json.loads(row[4])}
