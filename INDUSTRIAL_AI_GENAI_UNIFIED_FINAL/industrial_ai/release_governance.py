"""Release 1.0 deployment, integration, SRE, acceptance and release governance.

All records are local advisory governance artifacts. This module never deploys
software, changes OT controls, or authorizes industrial operations.
"""
from __future__ import annotations
import json, sqlite3, uuid
from pathlib import Path
from datetime import datetime, timezone

PHASES = {
    20: "Production Deployment & Enterprise Rollout",
    21: "End-to-End Integration & Cross-Domain Validation",
    22: "Security, Reliability, Performance & Disaster Recovery",
    23: "Enterprise Acceptance & Operational Readiness",
    24: "Final Documentation, Packaging & Release Governance",
}
ARTIFACT_TYPES = {
    20: {"ENVIRONMENT_READINESS", "ROLLOUT_PLAN", "DEPLOYMENT_VERIFICATION"},
    21: {"INTEGRATION_CHECK", "DATA_RECONCILIATION", "REGRESSION_CHECK"},
    22: {"SECURITY_REVIEW", "SLO", "INCIDENT", "POSTMORTEM", "BACKUP_RESTORE", "DR_EXERCISE", "PERFORMANCE_TEST"},
    23: {"UAT_CASE", "OPERATIONAL_ACCEPTANCE", "TRAINING_READINESS", "SUPPORT_READINESS"},
    24: {"DOCUMENTATION_CHECK", "PACKAGE_CHECK", "RELEASE_SIGNOFF", "KNOWN_LIMITATION"},
}
STATUSES = {"DRAFT", "IN_REVIEW", "BLOCKED", "ACCEPTED", "REJECTED", "CLOSED"}
TERMINAL = {"ACCEPTED", "CLOSED"}


def _now(): return datetime.now(timezone.utc).isoformat()
def _id(): return "REL-" + uuid.uuid4().hex[:12].upper()


def init_release_store(db_path):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS release_artifacts(
            artifact_id TEXT PRIMARY KEY, phase INTEGER NOT NULL, artifact_type TEXT NOT NULL,
            title TEXT NOT NULL, owner TEXT NOT NULL, status TEXT NOT NULL,
            payload_json TEXT NOT NULL, evidence_refs_json TEXT NOT NULL,
            reviewer TEXT NOT NULL DEFAULT '', review_note TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL)""")
        con.execute("CREATE INDEX IF NOT EXISTS idx_release_phase_status ON release_artifacts(phase,status)")
        con.execute("""CREATE TABLE IF NOT EXISTS release_events(
            event_id TEXT PRIMARY KEY, artifact_id TEXT NOT NULL, from_status TEXT NOT NULL,
            to_status TEXT NOT NULL, actor TEXT NOT NULL, note TEXT NOT NULL, event_time TEXT NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS release_metadata(
            key TEXT PRIMARY KEY, value TEXT NOT NULL, updated_at TEXT NOT NULL)""")
        con.execute("INSERT OR IGNORE INTO release_metadata VALUES(?,?,?)",
                    ("release_target", "INDUSTRIAL_AI_GENAI_UNIFIED_FINAL Release 1.0", _now()))
        con.execute("INSERT OR IGNORE INTO release_metadata VALUES(?,?,?)",
                    ("phase_scope", "1-24", _now()))


def create_artifact(phase, artifact_type, title, owner, payload=None, evidence_refs=None):
    phase = int(phase)
    if phase not in ARTIFACT_TYPES or artifact_type not in ARTIFACT_TYPES[phase]:
        raise ValueError("Artifact type is not valid for this release phase")
    if not str(title).strip() or not str(owner).strip():
        raise ValueError("Title and accountable owner are required")
    refs = list(dict.fromkeys(str(x).strip() for x in (evidence_refs or []) if str(x).strip()))
    return {"artifact_id": _id(), "phase": phase, "artifact_type": artifact_type,
            "title": str(title).strip(), "owner": str(owner).strip(), "status": "DRAFT",
            "payload_json": json.dumps(payload or {}, ensure_ascii=False, sort_keys=True),
            "evidence_refs_json": json.dumps(refs, ensure_ascii=False), "reviewer": "",
            "review_note": "", "created_at": _now(), "updated_at": _now()}


def save_artifact(db_path, artifact):
    with sqlite3.connect(db_path) as con:
        con.execute("""INSERT INTO release_artifacts VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
          tuple(artifact[k] for k in ("artifact_id","phase","artifact_type","title","owner","status",
          "payload_json","evidence_refs_json","reviewer","review_note","created_at","updated_at")))
    return artifact


def list_artifacts(db_path, phase=None, limit=1000):
    if not 1 <= int(limit) <= 5000: raise ValueError("limit must be 1..5000")
    with sqlite3.connect(db_path) as con:
        con.row_factory = sqlite3.Row
        if phase is None:
            rows = con.execute("SELECT * FROM release_artifacts ORDER BY updated_at DESC LIMIT ?", (int(limit),)).fetchall()
        else:
            rows = con.execute("SELECT * FROM release_artifacts WHERE phase=? ORDER BY updated_at DESC LIMIT ?", (int(phase),int(limit))).fetchall()
    out=[]
    for row in rows:
        item=dict(row); item["payload"] = json.loads(item.pop("payload_json")); item["evidence_refs"] = json.loads(item.pop("evidence_refs_json")); out.append(item)
    return out


def transition_artifact(db_path, artifact_id, new_status, actor, note="", evidence_refs=None):
    if new_status not in STATUSES: raise ValueError("Invalid status")
    if not str(actor).strip(): raise ValueError("Reviewer/actor is required")
    refs = [str(x).strip() for x in (evidence_refs or []) if str(x).strip()]
    with sqlite3.connect(db_path) as con:
        con.row_factory=sqlite3.Row
        row=con.execute("SELECT * FROM release_artifacts WHERE artifact_id=?",(artifact_id,)).fetchone()
        if row is None: raise KeyError(artifact_id)
        old=row["status"]
        if old in TERMINAL and new_status != old: raise ValueError("Terminal records cannot be reopened; create a superseding record")
        if new_status == "ACCEPTED" and not (refs or json.loads(row["evidence_refs_json"])):
            raise ValueError("Acceptance requires at least one evidence reference")
        if new_status in {"ACCEPTED","CLOSED"} and not str(note).strip():
            raise ValueError("Acceptance/closure requires a review rationale")
        merged=list(dict.fromkeys(json.loads(row["evidence_refs_json"])+refs))
        now=_now()
        con.execute("UPDATE release_artifacts SET status=?,evidence_refs_json=?,reviewer=?,review_note=?,updated_at=? WHERE artifact_id=?",
                    (new_status,json.dumps(merged,ensure_ascii=False),str(actor).strip(),str(note).strip(),now,artifact_id))
        con.execute("INSERT INTO release_events VALUES(?,?,?,?,?,?,?)",
                    (_id(),artifact_id,old,new_status,str(actor).strip(),str(note).strip(),now))
    return {"artifact_id":artifact_id,"from":old,"to":new_status,"evidence_refs":merged}


def list_events(db_path, artifact_id=None, limit=2000):
    if not 1 <= int(limit) <= 10000: raise ValueError("limit must be 1..10000")
    with sqlite3.connect(db_path) as con:
        con.row_factory=sqlite3.Row
        if artifact_id:
            rows=con.execute("SELECT * FROM release_events WHERE artifact_id=? ORDER BY event_time DESC LIMIT ?",(artifact_id,int(limit))).fetchall()
        else:
            rows=con.execute("SELECT * FROM release_events ORDER BY event_time DESC LIMIT ?",(int(limit),)).fetchall()
    return [dict(r) for r in rows]


def release_summary(db_path):
    items=list_artifacts(db_path)
    by_phase={str(p):{"name":name,"total":0,"accepted":0,"blocked":0,"open":0} for p,name in PHASES.items()}
    for item in items:
        bucket=by_phase[str(item["phase"])]
        bucket["total"]+=1
        if item["status"]=="ACCEPTED": bucket["accepted"]+=1
        elif item["status"]=="BLOCKED": bucket["blocked"]+=1
        else: bucket["open"]+=1
    total=len(items); accepted=sum(x["accepted"] for x in by_phase.values())
    return {"release":"INDUSTRIAL_AI_GENAI_UNIFIED_FINAL Release 1.0","phases":by_phase,
            "artifact_total":total,"accepted":accepted,"open_or_blocked":total-accepted,
            "completion_ratio":(accepted/total if total else 0.0)}


def release_gate_report(db_path):
    """Return evidence-backed phase gates; empty registers remain NOT ASSESSED."""
    items=list_artifacts(db_path)
    gates=[]
    for phase,name in PHASES.items():
        rows=[x for x in items if x["phase"]==phase]
        accepted=[x for x in rows if x["status"]=="ACCEPTED" and x["evidence_refs"] and x["reviewer"]]
        gates.append({"phase":phase,"name":name,"status":"NOT ASSESSED" if not rows else ("READY FOR OWNER REVIEW" if len(accepted)==len(rows) and rows else "INCOMPLETE"),
                      "records":len(rows),"evidence_accepted":len(accepted)})
    return gates


def export_release_bundle(db_path):
    return {"release":release_summary(db_path),"artifacts":list_artifacts(db_path),"events":list_events(db_path),
            "gate_report":release_gate_report(db_path),"exported_at":_now(),
            "disclaimer":"Governance evidence export only; not production certification or authorization."}
