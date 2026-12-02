"""Phase 17: local enterprise knowledge graph, provenance and decision lineage."""
from __future__ import annotations
from datetime import datetime, timezone
from hashlib import sha256
import json, sqlite3
from pathlib import Path
from uuid import uuid4

ENTITY_TYPES={"Plant","Department","Equipment","Instrument","Process","Document","Alarm","WorkOrder","Incident","Risk","Control","PersonRole","Supplier","Material","KPI","Decision","Action","Regulation","Evidence"}
RELATION_TYPES={"CONTAINS","LOCATED_IN","OWNS","MONITORS","MEASURES","AFFECTS","CAUSED_BY","RELATED_TO","REFERENCES","MITIGATES","REQUIRES","SUPPLIED_BY","PART_OF","TRIGGERED","APPROVED_BY","ASSIGNED_TO","SUPERSEDES","SUPPORTED_BY","DERIVED_FROM"}
def _required(value,name):
    if value is None or not str(value).strip(): raise ValueError(f"{name} is required")
    return str(value).strip()

def create_entity(entity_type, name, site_id="", domain="Operations", description="", source_reference="", attributes=None, valid_from="", valid_to=""):
    if entity_type not in ENTITY_TYPES: raise ValueError("Unsupported entity_type")
    name=_required(name,"name")
    if valid_from and valid_to and str(valid_to)<str(valid_from): raise ValueError("valid_to cannot precede valid_from")
    return {"entity_id":"ENT-"+uuid4().hex[:12].upper(),"entity_type":entity_type,"name":name,
            "site_id":str(site_id),"domain":str(domain),"description":str(description),
            "source_reference":str(source_reference),"attributes":attributes or {},
            "valid_from":str(valid_from),"valid_to":str(valid_to),
            "created_at":datetime.now(timezone.utc).isoformat(),"status":"PROPOSED_REQUIRES_VALIDATION"}

def create_relationship(source_id, target_id, relation_type, source_reference="", confidence=1.0, valid_from="", valid_to=""):
    if relation_type not in RELATION_TYPES: raise ValueError("Unsupported relation_type")
    if source_id==target_id: raise ValueError("Self relationships are not allowed")
    try: confidence=float(confidence)
    except (TypeError,ValueError) as exc: raise ValueError("confidence must be numeric") from exc
    if not 0<=confidence<=1: raise ValueError("confidence must be between 0 and 1")
    if valid_from and valid_to and str(valid_to)<str(valid_from): raise ValueError("valid_to cannot precede valid_from")
    return {"relationship_id":"REL-"+uuid4().hex[:12].upper(),"source_id":_required(source_id,"source_id"),
            "target_id":_required(target_id,"target_id"),"relation_type":relation_type,
            "source_reference":str(source_reference),"confidence":confidence,
            "valid_from":str(valid_from),"valid_to":str(valid_to),
            "created_at":datetime.now(timezone.utc).isoformat(),"status":"PROPOSED_REQUIRES_VALIDATION"}

def create_evidence_provenance(content: bytes, filename, source_system, owner, period, classification="INTERNAL", reference=""):
    if not isinstance(content,(bytes,bytearray)) or not content: raise ValueError("evidence bytes are required")
    for v,n in ((filename,"filename"),(source_system,"source_system"),(owner,"owner"),(period,"period")): _required(v,n)
    if classification not in {"PUBLIC","INTERNAL","CONFIDENTIAL","RESTRICTED"}: raise ValueError("invalid classification")
    return {"evidence_id":"EVD-"+uuid4().hex[:12].upper(),"filename":str(filename),"source_system":str(source_system),
            "owner":str(owner),"period":str(period),"classification":classification,"reference":str(reference),
            "sha256":sha256(bytes(content)).hexdigest(),"size_bytes":len(content),
            "captured_at":datetime.now(timezone.utc).isoformat(),"status":"HASHED_PROVENANCE_METADATA",
            "caution":"Hash does not establish authenticity, approval, completeness or legal admissibility."}

def create_decision_record(title, decision, rationale, owner, period, evidence_ids=None, alternatives=None, risk_notes=""):
    for v,n in ((title,"title"),(decision,"decision"),(rationale,"rationale"),(owner,"owner"),(period,"period")): _required(v,n)
    return {"decision_id":"DEC-"+uuid4().hex[:12].upper(),"title":str(title),"decision":str(decision),
            "rationale":str(rationale),"owner":str(owner),"period":str(period),
            "evidence_ids":[str(x) for x in (evidence_ids or [])],
            "alternatives":[str(x) for x in (alternatives or [])],"risk_notes":str(risk_notes),
            "created_at":datetime.now(timezone.utc).isoformat(),"status":"DRAFT_REQUIRES_AUTHORIZED_APPROVAL"}

def init_knowledge_store(db_path):
    Path(db_path).parent.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(db_path) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS kg_entities(
            entity_id TEXT PRIMARY KEY, entity_type TEXT NOT NULL, name TEXT NOT NULL,
            site_id TEXT NOT NULL, domain TEXT NOT NULL, payload_json TEXT NOT NULL,
            created_at TEXT NOT NULL, status TEXT NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS kg_relationships(
            relationship_id TEXT PRIMARY KEY, source_id TEXT NOT NULL, target_id TEXT NOT NULL,
            relation_type TEXT NOT NULL, payload_json TEXT NOT NULL, created_at TEXT NOT NULL,
            status TEXT NOT NULL, FOREIGN KEY(source_id) REFERENCES kg_entities(entity_id),
            FOREIGN KEY(target_id) REFERENCES kg_entities(entity_id))""")
        con.execute("""CREATE TABLE IF NOT EXISTS kg_evidence(
            evidence_id TEXT PRIMARY KEY, sha256 TEXT NOT NULL, payload_json TEXT NOT NULL,
            created_at TEXT NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS kg_decisions(
            decision_id TEXT PRIMARY KEY, payload_json TEXT NOT NULL, created_at TEXT NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS kg_lineage_events(
            event_id TEXT PRIMARY KEY, subject_id TEXT NOT NULL, event_type TEXT NOT NULL,
            actor TEXT NOT NULL, event_json TEXT NOT NULL, created_at TEXT NOT NULL)""")
        con.commit()

def _event(con, subject_id, event_type, actor, details):
    con.execute("INSERT INTO kg_lineage_events VALUES (?,?,?,?,?,?)",
                ("LIN-"+uuid4().hex[:12].upper(),subject_id,event_type,str(actor),
                 json.dumps(details,ensure_ascii=False),datetime.now(timezone.utc).isoformat()))

def add_entity(db_path, entity, actor="local-user"):
    with sqlite3.connect(db_path) as con:
        con.execute("INSERT INTO kg_entities VALUES (?,?,?,?,?,?,?,?)",
                    (entity["entity_id"],entity["entity_type"],entity["name"],entity["site_id"],entity["domain"],
                     json.dumps(entity,ensure_ascii=False),entity["created_at"],entity["status"]))
        _event(con,entity["entity_id"],"ENTITY_PROPOSED",actor,entity)
        con.commit()
    return entity

def add_relationship(db_path, relationship, actor="local-user"):
    with sqlite3.connect(db_path) as con:
        for key in ("source_id","target_id"):
            if con.execute("SELECT 1 FROM kg_entities WHERE entity_id=?",(relationship[key],)).fetchone() is None:
                raise KeyError(f"{key} not found in graph")
        con.execute("INSERT INTO kg_relationships VALUES (?,?,?,?,?,?,?)",
                    (relationship["relationship_id"],relationship["source_id"],relationship["target_id"],
                     relationship["relation_type"],json.dumps(relationship,ensure_ascii=False),
                     relationship["created_at"],relationship["status"]))
        _event(con,relationship["relationship_id"],"RELATIONSHIP_PROPOSED",actor,relationship)
        con.commit()
    return relationship

def add_evidence(db_path, evidence, actor="local-user"):
    with sqlite3.connect(db_path) as con:
        con.execute("INSERT INTO kg_evidence VALUES (?,?,?,?)",
                    (evidence["evidence_id"],evidence["sha256"],json.dumps(evidence,ensure_ascii=False),evidence["captured_at"]))
        _event(con,evidence["evidence_id"],"EVIDENCE_HASH_RECORDED",actor,evidence)
        con.commit()
    return evidence

def add_decision(db_path, decision, actor="local-user"):
    with sqlite3.connect(db_path) as con:
        con.execute("INSERT INTO kg_decisions VALUES (?,?,?)",
                    (decision["decision_id"],json.dumps(decision,ensure_ascii=False),decision["created_at"]))
        _event(con,decision["decision_id"],"DECISION_DRAFT_CREATED",actor,decision)
        con.commit()
    return decision

def get_entity(db_path, entity_id):
    with sqlite3.connect(db_path) as con:
        row=con.execute("SELECT payload_json FROM kg_entities WHERE entity_id=?",(entity_id,)).fetchone()
    return json.loads(row[0]) if row else None

def search_entities(db_path, query="", entity_type=None, site_id=None, limit=200):
    if int(limit) < 1: raise ValueError("limit must be >= 1")
    sql="SELECT payload_json FROM kg_entities WHERE 1=1"; args=[]
    if entity_type: sql+=" AND entity_type=?"; args.append(entity_type)
    if site_id: sql+=" AND site_id=?"; args.append(site_id)
    sql+=" ORDER BY created_at DESC LIMIT ?"; args.append(max(int(limit)*5, int(limit)))
    with sqlite3.connect(db_path) as con: rows=con.execute(sql,args).fetchall()
    items=[json.loads(r[0]) for r in rows]
    if query:
        q=str(query).casefold()
        items=[e for e in items if q in e.get("name","").casefold() or q in e.get("description","").casefold() or q in e.get("entity_id","").casefold()]
    return items[:int(limit)]

def graph_neighbors(db_path, entity_id, depth=1, direction="both", max_nodes=100):
    if depth<1 or depth>5: raise ValueError("depth must be between 1 and 5")
    if direction not in {"both","outgoing","incoming"}: raise ValueError("invalid direction")
    root=get_entity(db_path,entity_id)
    if root is None: raise KeyError("entity not found")
    visited={entity_id}; frontier={entity_id}; edges=[]
    with sqlite3.connect(db_path) as con:
        for _ in range(depth):
            if not frontier: break
            candidates=set()
            for node in frontier:
                if direction in {"both","outgoing"}:
                    rows=con.execute("SELECT payload_json,target_id FROM kg_relationships WHERE source_id=?",(node,)).fetchall()
                    for payload,target in rows:
                        edges.append(json.loads(payload)); candidates.add(target)
                if direction in {"both","incoming"}:
                    rows=con.execute("SELECT payload_json,source_id FROM kg_relationships WHERE target_id=?",(node,)).fetchall()
                    for payload,source in rows:
                        edges.append(json.loads(payload)); candidates.add(source)
            frontier=candidates-visited
            visited.update(frontier)
            if len(visited)>max_nodes: raise ValueError("Traversal exceeded max_nodes safety limit")
    nodes=[]
    for node_id in visited:
        item=get_entity(db_path,node_id)
        if item: nodes.append(item)
    unique_edges={e["relationship_id"]:e for e in edges}
    return {"root":root,"nodes":nodes,"relationships":list(unique_edges.values()),"depth":depth,
            "status":"GRAPH_EXPLORATION_REQUIRES_RELATION_VALIDATION"}

def list_decisions(db_path, limit=200):
    with sqlite3.connect(db_path) as con: rows=con.execute("SELECT payload_json FROM kg_decisions ORDER BY created_at DESC LIMIT ?",(int(limit),)).fetchall()
    return [json.loads(r[0]) for r in rows]

def lineage_for_subject(db_path, subject_id):
    with sqlite3.connect(db_path) as con:
        rows=con.execute("SELECT event_json FROM kg_lineage_events WHERE subject_id=? ORDER BY created_at",(subject_id,)).fetchall()
    return [json.loads(r[0]) for r in rows]

def graph_summary(db_path):
    with sqlite3.connect(db_path) as con:
        entities=con.execute("SELECT entity_type,COUNT(*) FROM kg_entities GROUP BY entity_type").fetchall()
        rels=con.execute("SELECT relation_type,COUNT(*) FROM kg_relationships GROUP BY relation_type").fetchall()
        evidence=con.execute("SELECT COUNT(*) FROM kg_evidence").fetchone()[0]
        decisions=con.execute("SELECT COUNT(*) FROM kg_decisions").fetchone()[0]
        events=con.execute("SELECT COUNT(*) FROM kg_lineage_events").fetchone()[0]
    return {"entity_counts":dict(entities),"relationship_counts":dict(rels),"evidence_records":evidence,
            "decision_records":decisions,"lineage_events":events}
