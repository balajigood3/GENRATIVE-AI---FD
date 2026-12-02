"""Local SQLite persistence for Phase 16 workflow proposals and audit events."""
from __future__ import annotations
import json, sqlite3
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4

def init_ops_store(db_path):
    Path(db_path).parent.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(db_path) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS enterprise_workflows (
            workflow_id TEXT PRIMARY KEY, title TEXT NOT NULL, site_id TEXT NOT NULL,
            owner TEXT NOT NULL, status TEXT NOT NULL, payload_json TEXT NOT NULL,
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS enterprise_workflow_events (
            event_id TEXT PRIMARY KEY, workflow_id TEXT NOT NULL, from_status TEXT NOT NULL,
            to_status TEXT NOT NULL, actor TEXT NOT NULL, actor_role TEXT NOT NULL,
            reason TEXT NOT NULL, event_json TEXT NOT NULL, created_at TEXT NOT NULL,
            FOREIGN KEY(workflow_id) REFERENCES enterprise_workflows(workflow_id))""")
        con.commit()

def save_workflow(db_path, draft):
    wid="WF-"+uuid4().hex[:12].upper()
    now=datetime.now(timezone.utc).isoformat()
    payload={**draft,"workflow_id":wid}
    with sqlite3.connect(db_path) as con:
        con.execute("INSERT INTO enterprise_workflows VALUES (?,?,?,?,?,?,?,?)",
                    (wid,draft["title"],draft["site_id"],draft["owner"],draft.get("status","Draft"),
                     json.dumps(payload,ensure_ascii=False),now,now))
        con.commit()
    return payload

def list_workflows(db_path, limit=200):
    with sqlite3.connect(db_path) as con:
        rows=con.execute("SELECT payload_json FROM enterprise_workflows ORDER BY updated_at DESC LIMIT ?",(int(limit),)).fetchall()
    return [json.loads(r[0]) for r in rows]

def update_workflow_status(db_path, workflow_id, transition):
    now=datetime.now(timezone.utc).isoformat()
    with sqlite3.connect(db_path) as con:
        row=con.execute("SELECT payload_json,status FROM enterprise_workflows WHERE workflow_id=?",(workflow_id,)).fetchone()
        if row is None: raise KeyError("workflow not found")
        payload=json.loads(row[0])
        if row[1] != transition["from_status"]: raise ValueError("Workflow status changed; reload before applying transition")
        payload["status"]=transition["to_status"]
        payload.setdefault("events",[]).append(transition)
        con.execute("UPDATE enterprise_workflows SET status=?,payload_json=?,updated_at=? WHERE workflow_id=?",
                    (payload["status"],json.dumps(payload,ensure_ascii=False),now,workflow_id))
        con.execute("INSERT INTO enterprise_workflow_events VALUES (?,?,?,?,?,?,?,?,?)",
                    ("EV-"+uuid4().hex[:12].upper(),workflow_id,transition["from_status"],transition["to_status"],
                     transition["actor"],transition["actor_role"],transition["reason"],
                     json.dumps(transition,ensure_ascii=False),now))
        con.commit()
    return payload

def list_workflow_events(db_path, workflow_id):
    with sqlite3.connect(db_path) as con:
        rows=con.execute("SELECT event_json FROM enterprise_workflow_events WHERE workflow_id=? ORDER BY created_at",(workflow_id,)).fetchall()
    return [json.loads(r[0]) for r in rows]
