"""Engineering validation, technology transfer and pilot lifecycle governance."""
from __future__ import annotations
import json, sqlite3, uuid
from pathlib import Path
from datetime import datetime, timezone
from typing import Any

VALIDATION_TYPES={"DESIGN_REVIEW","FUNCTIONAL_TEST","PERFORMANCE_TEST","CYBER_REVIEW","SAFETY_REVIEW","DATA_VALIDATION","MODEL_VALIDATION","INTEGRATION_TEST","USER_ACCEPTANCE"}
REVIEW_STATUSES={"DRAFT","IN_REVIEW","ACCEPTED","REJECTED","CONDITIONAL"}
TRANSFER_SECTIONS={"TECHNICAL_PACKAGE","OPERATIONS_HANDOVER","MAINTENANCE_HANDOVER","TRAINING","DOCUMENTATION","SUPPORT_PLAN","SPARES_AND_TOOLS","CYBERSECURITY"}
PILOT_GATES=("SCOPE_DEFINED","SITE_OWNER_ASSIGNED","HAZARD_AND_RISK_REVIEW","MOC_SCREENING","DATA_AND_CYBER_APPROVAL","ENGINEERING_DESIGN_REVIEW","TEST_PROTOCOL_APPROVED","OPERATING_PROCEDURE_APPROVED","TRAINING_COMPLETED","EMERGENCY_AND_STOP_PLAN","SUCCESS_METRICS_DEFINED","ROLLBACK_PLAN","PERMITS_AND_ISOLATION_REVIEW","MANAGEMENT_APPROVAL")
LIFECYCLE_STAGES=("IDEA","DISCOVERY","FEASIBILITY","ENGINEERING_VALIDATION","TECHNOLOGY_TRANSFER","PILOT_PREPARATION","PILOT_EXECUTION","EVALUATION","SCALE_UP_REVIEW","DEPLOYED","CLOSED")
ALLOWED_TRANSITIONS={
"IDEA":{"DISCOVERY","CLOSED"},"DISCOVERY":{"FEASIBILITY","CLOSED"},
"FEASIBILITY":{"ENGINEERING_VALIDATION","CLOSED"},
"ENGINEERING_VALIDATION":{"TECHNOLOGY_TRANSFER","FEASIBILITY","CLOSED"},
"TECHNOLOGY_TRANSFER":{"PILOT_PREPARATION","ENGINEERING_VALIDATION","CLOSED"},
"PILOT_PREPARATION":{"PILOT_EXECUTION","TECHNOLOGY_TRANSFER","CLOSED"},
"PILOT_EXECUTION":{"EVALUATION","PILOT_PREPARATION","CLOSED"},
"EVALUATION":{"SCALE_UP_REVIEW","PILOT_PREPARATION","CLOSED"},
"SCALE_UP_REVIEW":{"DEPLOYED","PILOT_PREPARATION","CLOSED"},
"DEPLOYED":{"CLOSED"},"CLOSED":set()
}
def _id(prefix): return f"{prefix}-{uuid.uuid4().hex[:12].upper()}"
def _now(): return datetime.now(timezone.utc).isoformat()
def init_validation_store(db_path):
    Path(db_path).parent.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(db_path) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS validation_records(
        record_id TEXT PRIMARY KEY, title TEXT NOT NULL, validation_type TEXT NOT NULL,
        scope TEXT NOT NULL, acceptance_criteria TEXT NOT NULL, method TEXT NOT NULL,
        result TEXT NOT NULL, evidence_refs TEXT NOT NULL, reviewer TEXT NOT NULL,
        status TEXT NOT NULL, open_issues TEXT NOT NULL, created_at TEXT NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS transfer_packages(
        package_id TEXT PRIMARY KEY, title TEXT NOT NULL, technology TEXT NOT NULL,
        receiving_owner TEXT NOT NULL, sections_json TEXT NOT NULL, source_refs TEXT NOT NULL,
        gaps TEXT NOT NULL, status TEXT NOT NULL, created_at TEXT NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS pilot_projects(
        pilot_id TEXT PRIMARY KEY, title TEXT NOT NULL, site TEXT NOT NULL, owner TEXT NOT NULL,
        current_stage TEXT NOT NULL, gate_json TEXT NOT NULL, success_metrics TEXT NOT NULL,
        stop_criteria TEXT NOT NULL, risk_summary TEXT NOT NULL, decision_log TEXT NOT NULL,
        created_at TEXT NOT NULL, updated_at TEXT NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS lifecycle_events(
        event_id TEXT PRIMARY KEY, pilot_id TEXT NOT NULL, from_stage TEXT NOT NULL,
        to_stage TEXT NOT NULL, rationale TEXT NOT NULL, approver TEXT NOT NULL,
        evidence_refs TEXT NOT NULL, created_at TEXT NOT NULL)""")
def create_validation_record(title, validation_type, scope, acceptance_criteria, method,
                             result, evidence_refs, reviewer, open_issues=""):
    if validation_type not in VALIDATION_TYPES: raise ValueError("Unsupported validation type")
    required=[title,scope,acceptance_criteria,method,result,reviewer]
    if any(not str(x).strip() for x in required): raise ValueError("Title, scope, criteria, method, result and reviewer are required")
    return {"record_id":_id("VAL"),"title":title.strip(),"validation_type":validation_type,
        "scope":scope.strip(),"acceptance_criteria":acceptance_criteria.strip(),"method":method.strip(),
        "result":result.strip(),"evidence_refs":json.dumps(list(dict.fromkeys(x.strip() for x in evidence_refs if x.strip()))),
        "reviewer":reviewer.strip(),"status":"DRAFT","open_issues":open_issues.strip(),"created_at":_now()}
def add_validation_record(db_path, record):
    if record.get("validation_type") not in VALIDATION_TYPES: raise ValueError("Invalid validation type")
    with sqlite3.connect(db_path) as con:
        con.execute("INSERT INTO validation_records VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
          tuple(record[k] for k in ("record_id","title","validation_type","scope","acceptance_criteria","method","result","evidence_refs","reviewer","status","open_issues","created_at")))
    return record
def update_validation_status(db_path, record_id, status, reviewer_note=""):
    if status not in REVIEW_STATUSES: raise ValueError("Invalid review status")
    with sqlite3.connect(db_path) as con:
        cur=con.execute("UPDATE validation_records SET status=?, open_issues=CASE WHEN ?='' THEN open_issues ELSE ? END WHERE record_id=?",
                        (status,reviewer_note,reviewer_note,record_id))
        if not cur.rowcount: raise KeyError(record_id)
    return status
def list_validation_records(db_path, limit=500):
    if not 1<=int(limit)<=2000: raise ValueError("limit must be 1..2000")
    with sqlite3.connect(db_path) as con:
        con.row_factory=sqlite3.Row
        rows=[dict(x) for x in con.execute("SELECT * FROM validation_records ORDER BY created_at DESC LIMIT ?",(int(limit),))]
    for r in rows: r["evidence_refs"]=json.loads(r["evidence_refs"])
    return rows
def create_transfer_package(title, technology, receiving_owner, sections, source_refs, gaps=""):
    if not all(str(x).strip() for x in (title,technology,receiving_owner)): raise ValueError("Title, technology and receiving owner are required")
    clean={k: str(sections.get(k,"")).strip() for k in TRANSFER_SECTIONS}
    return {"package_id":_id("TTP"),"title":title.strip(),"technology":technology.strip(),
      "receiving_owner":receiving_owner.strip(),"sections_json":json.dumps(clean,ensure_ascii=False),
      "source_refs":json.dumps(list(dict.fromkeys(x.strip() for x in source_refs if x.strip()))),
      "gaps":gaps.strip(),"status":"DRAFT","created_at":_now()}
def save_transfer_package(db_path, package):
    if not package.get("package_id"): raise ValueError("Invalid transfer package")
    with sqlite3.connect(db_path) as con:
        con.execute("INSERT INTO transfer_packages VALUES (?,?,?,?,?,?,?,?,?)",
         tuple(package[k] for k in ("package_id","title","technology","receiving_owner","sections_json","source_refs","gaps","status","created_at")))
    return package
def list_transfer_packages(db_path):
    with sqlite3.connect(db_path) as con:
        con.row_factory=sqlite3.Row; rows=[dict(x) for x in con.execute("SELECT * FROM transfer_packages ORDER BY created_at DESC")]
    for r in rows:
        r["sections"]=json.loads(r.pop("sections_json")); r["source_refs"]=json.loads(r["source_refs"])
    return rows
def create_pilot(title, site, owner, success_metrics, stop_criteria, risk_summary=""):
    if not all(str(x).strip() for x in (title,site,owner,success_metrics,stop_criteria)):
        raise ValueError("Title, site, owner, success metrics and stop criteria are required")
    gates={k:{"complete":False,"evidence":"","reviewer":""} for k in PILOT_GATES}
    return {"pilot_id":_id("PILOT"),"title":title.strip(),"site":site.strip(),"owner":owner.strip(),
      "current_stage":"PILOT_PREPARATION","gate_json":json.dumps(gates),"success_metrics":success_metrics.strip(),
      "stop_criteria":stop_criteria.strip(),"risk_summary":risk_summary.strip(),"decision_log":"[]",
      "created_at":_now(),"updated_at":_now()}
def save_pilot(db_path,pilot):
    with sqlite3.connect(db_path) as con:
        con.execute("INSERT INTO pilot_projects VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
         tuple(pilot[k] for k in ("pilot_id","title","site","owner","current_stage","gate_json","success_metrics","stop_criteria","risk_summary","decision_log","created_at","updated_at")))
    return pilot
def list_pilots(db_path):
    with sqlite3.connect(db_path) as con:
        con.row_factory=sqlite3.Row; rows=[dict(x) for x in con.execute("SELECT * FROM pilot_projects ORDER BY updated_at DESC")]
    for r in rows:
        r["gates"]=json.loads(r.pop("gate_json")); r["decision_log"]=json.loads(r["decision_log"])
    return rows
def update_pilot_gate(db_path,pilot_id,gate,complete,evidence,reviewer):
    if gate not in PILOT_GATES: raise ValueError("Unknown pilot readiness gate")
    if complete and (not evidence.strip() or not reviewer.strip()):
        raise ValueError("Completed gates require evidence reference and reviewer")
    with sqlite3.connect(db_path) as con:
        row=con.execute("SELECT gate_json FROM pilot_projects WHERE pilot_id=?",(pilot_id,)).fetchone()
        if not row: raise KeyError(pilot_id)
        gates=json.loads(row[0]); gates[gate]={"complete":bool(complete),"evidence":evidence.strip(),"reviewer":reviewer.strip()}
        con.execute("UPDATE pilot_projects SET gate_json=?,updated_at=? WHERE pilot_id=?",(json.dumps(gates),_now(),pilot_id))
    return gates[gate]
def transition_pilot(db_path,pilot_id,to_stage,rationale,approver,evidence_refs=None):
    if to_stage not in LIFECYCLE_STAGES: raise ValueError("Unknown lifecycle stage")
    if not rationale.strip() or not approver.strip(): raise ValueError("Transition rationale and approver are required")
    with sqlite3.connect(db_path) as con:
        row=con.execute("SELECT current_stage,gate_json FROM pilot_projects WHERE pilot_id=?",(pilot_id,)).fetchone()
        if not row: raise KeyError(pilot_id)
        old,gates_json=row
        if to_stage not in ALLOWED_TRANSITIONS[old]: raise ValueError(f"Transition not allowed: {old} -> {to_stage}")
        if to_stage=="PILOT_EXECUTION":
            gates=json.loads(gates_json)
            incomplete=[k for k,v in gates.items() if not v["complete"]]
            if incomplete: raise ValueError("Pilot execution blocked; incomplete readiness gates: "+", ".join(incomplete))
        con.execute("UPDATE pilot_projects SET current_stage=?,updated_at=? WHERE pilot_id=?",(to_stage,_now(),pilot_id))
        con.execute("INSERT INTO lifecycle_events VALUES (?,?,?,?,?,?,?,?)",
            (_id("EVT"),pilot_id,old,to_stage,rationale.strip(),approver.strip(),
             json.dumps(evidence_refs or []),_now()))
    return {"from":old,"to":to_stage}
def lifecycle_history(db_path,pilot_id):
    with sqlite3.connect(db_path) as con:
        con.row_factory=sqlite3.Row
        return [dict(x) for x in con.execute("SELECT * FROM lifecycle_events WHERE pilot_id=? ORDER BY created_at",(pilot_id,))]
def validation_summary(db_path):
    with sqlite3.connect(db_path) as con:
        return {"validation_records":con.execute("SELECT COUNT(*) FROM validation_records").fetchone()[0],
        "transfer_packages":con.execute("SELECT COUNT(*) FROM transfer_packages").fetchone()[0],
        "pilots":con.execute("SELECT COUNT(*) FROM pilot_projects").fetchone()[0]}
