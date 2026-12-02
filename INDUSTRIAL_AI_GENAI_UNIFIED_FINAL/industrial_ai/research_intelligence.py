"""Offline research intelligence and evidence-based innovation records.

All outputs are human-reviewed research drafts. No external API or autonomous
engineering approval is used.
"""
from __future__ import annotations
import hashlib
import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SOURCE_TYPES = {"OEM_MANUAL", "ENGINEERING_STANDARD", "RESEARCH_PAPER", "TECHNICAL_REPORT",
                "SITE_PROCEDURE", "PATENT", "INCIDENT_LEARNING", "OTHER"}
EVIDENCE_LEVELS = {"PRIMARY", "SECONDARY", "SITE_DATA", "EXPERT_OPINION", "UNVERIFIED"}
ARTIFACT_TYPES = {"SYNTHESIS", "KNOWLEDGE_GAP", "INNOVATION_OPPORTUNITY", "EXPERIMENT_PLAN"}
STATUSES = {"DRAFT", "UNDER_REVIEW", "APPROVED", "REJECTED", "ARCHIVED"}

def _now() -> str:
    return datetime.now(timezone.utc).isoformat()

def _id(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:12].upper()}"

def init_research_store(db_path: str | Path) -> None:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS research_sources (
            source_id TEXT PRIMARY KEY, title TEXT NOT NULL, source_type TEXT NOT NULL,
            authors TEXT, publisher TEXT, publication_year INTEGER, reference_uri TEXT,
            abstract TEXT, keywords TEXT, evidence_level TEXT NOT NULL,
            site_asset_scope TEXT, revision TEXT, sha256 TEXT, notes TEXT,
            status TEXT NOT NULL, created_at TEXT NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS research_artifacts (
            artifact_id TEXT PRIMARY KEY, artifact_type TEXT NOT NULL, title TEXT NOT NULL,
            body_json TEXT NOT NULL, linked_source_ids TEXT NOT NULL, owner TEXT NOT NULL,
            status TEXT NOT NULL, created_at TEXT NOT NULL)""")
        con.execute("CREATE INDEX IF NOT EXISTS idx_research_source_title ON research_sources(title)")
        con.execute("CREATE INDEX IF NOT EXISTS idx_research_artifact_type ON research_artifacts(artifact_type)")

def create_source_record(title: str, source_type: str, *, authors: str = "",
                         publisher: str = "", publication_year: int | None = None,
                         reference_uri: str = "", abstract: str = "", keywords: str = "",
                         evidence_level: str = "UNVERIFIED", site_asset_scope: str = "",
                         revision: str = "", file_bytes: bytes | None = None,
                         notes: str = "", status: str = "DRAFT") -> dict[str, Any]:
    title = title.strip()
    if not title: raise ValueError("Source title is required")
    if source_type not in SOURCE_TYPES: raise ValueError("Unsupported source type")
    if evidence_level not in EVIDENCE_LEVELS: raise ValueError("Unsupported evidence level")
    if status not in STATUSES: raise ValueError("Unsupported status")
    if publication_year is not None and not 1800 <= int(publication_year) <= 2200:
        raise ValueError("Publication year must be between 1800 and 2200")
    if not isinstance(abstract, str) or not isinstance(notes, str):
        raise ValueError("Abstract and notes must be text")
    digest = hashlib.sha256(file_bytes).hexdigest() if file_bytes else None
    return {"source_id": _id("SRC"), "title": title, "source_type": source_type,
            "authors": authors.strip(), "publisher": publisher.strip(),
            "publication_year": int(publication_year) if publication_year is not None else None,
            "reference_uri": reference_uri.strip(), "abstract": abstract.strip(),
            "keywords": keywords.strip(), "evidence_level": evidence_level,
            "site_asset_scope": site_asset_scope.strip(), "revision": revision.strip(),
            "sha256": digest, "notes": notes.strip(), "status": status, "created_at": _now()}

def add_source(db_path: str | Path, source: dict[str, Any]) -> dict[str, Any]:
    required = {"source_id","title","source_type","evidence_level","status","created_at"}
    if not required.issubset(source): raise ValueError("Incomplete source record")
    if source["source_type"] not in SOURCE_TYPES or source["evidence_level"] not in EVIDENCE_LEVELS:
        raise ValueError("Invalid source classification")
    with sqlite3.connect(db_path) as con:
        con.execute("""INSERT INTO research_sources VALUES
        (:source_id,:title,:source_type,:authors,:publisher,:publication_year,:reference_uri,
         :abstract,:keywords,:evidence_level,:site_asset_scope,:revision,:sha256,:notes,:status,:created_at)""", source)
    return source

def list_sources(db_path: str | Path, query: str = "", source_type: str | None = None,
                 limit: int = 200) -> list[dict[str, Any]]:
    if not 1 <= int(limit) <= 1000: raise ValueError("limit must be 1..1000")
    sql = "SELECT * FROM research_sources WHERE 1=1"
    args: list[Any] = []
    if source_type:
        if source_type not in SOURCE_TYPES: raise ValueError("Unsupported source type")
        sql += " AND source_type=?"; args.append(source_type)
    sql += " ORDER BY created_at DESC LIMIT ?"; args.append(int(limit))
    with sqlite3.connect(db_path) as con:
        con.row_factory = sqlite3.Row
        rows = [dict(r) for r in con.execute(sql, args)]
    q = query.casefold().strip()
    if q:
        rows = [r for r in rows if q in " ".join(str(r.get(k) or "") for k in
                 ("title","authors","publisher","abstract","keywords","site_asset_scope","notes")).casefold()]
    return rows

def _create_artifact(kind: str, title: str, body: dict[str, Any],
                     linked_source_ids: list[str] | None, owner: str,
                     status: str = "DRAFT") -> dict[str, Any]:
    if kind not in ARTIFACT_TYPES: raise ValueError("Unsupported artifact type")
    if not title.strip() or not owner.strip(): raise ValueError("Title and owner are required")
    if status not in STATUSES: raise ValueError("Unsupported status")
    ids = list(dict.fromkeys(str(x).strip() for x in (linked_source_ids or []) if str(x).strip()))
    return {"artifact_id": _id(kind[:3]), "artifact_type": kind, "title": title.strip(),
            "body_json": json.dumps(body, ensure_ascii=False, sort_keys=True),
            "linked_source_ids": json.dumps(ids), "owner": owner.strip(),
            "status": status, "created_at": _now()}

def create_literature_synthesis(title: str, research_question: str, key_findings: str,
                                evidence_ids: list[str], contradictions: str = "",
                                limitations: str = "", owner: str = "Research team") -> dict[str, Any]:
    if not research_question.strip() or not key_findings.strip():
        raise ValueError("Research question and key findings are required")
    return _create_artifact("SYNTHESIS", title, {"research_question":research_question.strip(),
        "key_findings":key_findings.strip(),"contradictions":contradictions.strip(),
        "limitations":limitations.strip(),"review_note":"Verify every claim against original controlled sources."},
        evidence_ids, owner)

def create_knowledge_gap(title: str, domain: str, gap_statement: str, impact: str,
                         evidence_ids: list[str], owner: str) -> dict[str, Any]:
    if not domain.strip() or not gap_statement.strip(): raise ValueError("Domain and gap statement are required")
    return _create_artifact("KNOWLEDGE_GAP", title, {"domain":domain.strip(),
        "gap_statement":gap_statement.strip(),"potential_impact":impact.strip(),
        "validation_required":True}, evidence_ids, owner)

def create_innovation_opportunity(title: str, problem: str, proposed_approach: str,
                                  expected_value: str, risks: str, evidence_ids: list[str],
                                  owner: str) -> dict[str, Any]:
    if not problem.strip() or not proposed_approach.strip(): raise ValueError("Problem and proposed approach are required")
    return _create_artifact("INNOVATION_OPPORTUNITY", title, {"problem":problem.strip(),
        "proposed_approach":proposed_approach.strip(),"expected_value":expected_value.strip(),
        "risks_and_constraints":risks.strip(),"stage_gate":"IDEA — engineering and business validation pending"},
        evidence_ids, owner)

def create_experiment_plan(title: str, hypothesis: str, method: str, metrics: str,
                           controls: str, stop_criteria: str, evidence_ids: list[str],
                           owner: str) -> dict[str, Any]:
    if not all(x.strip() for x in (hypothesis,method,metrics,controls,stop_criteria)):
        raise ValueError("Hypothesis, method, metrics, controls and stop criteria are required")
    return _create_artifact("EXPERIMENT_PLAN", title, {"hypothesis":hypothesis.strip(),
        "method":method.strip(),"success_metrics":metrics.strip(),"controls_and_safety":controls.strip(),
        "stop_criteria":stop_criteria.strip(),
        "execution_gate":"Draft only. Obtain site approvals, risk review and permit controls before any field trial."},
        evidence_ids, owner)

def save_artifact(db_path: str | Path, artifact: dict[str, Any]) -> dict[str, Any]:
    if artifact.get("artifact_type") not in ARTIFACT_TYPES: raise ValueError("Invalid artifact type")
    with sqlite3.connect(db_path) as con:
        con.execute("INSERT INTO research_artifacts VALUES (?,?,?,?,?,?,?,?)",
                    (artifact["artifact_id"],artifact["artifact_type"],artifact["title"],
                     artifact["body_json"],artifact["linked_source_ids"],artifact["owner"],
                     artifact["status"],artifact["created_at"]))
    return artifact

def list_artifacts(db_path: str | Path, artifact_type: str | None = None,
                   limit: int = 300) -> list[dict[str, Any]]:
    if not 1 <= int(limit) <= 1000: raise ValueError("limit must be 1..1000")
    if artifact_type and artifact_type not in ARTIFACT_TYPES: raise ValueError("Invalid artifact type")
    sql = "SELECT * FROM research_artifacts"
    args: list[Any] = []
    if artifact_type: sql += " WHERE artifact_type=?"; args.append(artifact_type)
    sql += " ORDER BY created_at DESC LIMIT ?"; args.append(int(limit))
    with sqlite3.connect(db_path) as con:
        con.row_factory = sqlite3.Row
        rows = [dict(r) for r in con.execute(sql,args)]
    for row in rows:
        row["body"] = json.loads(row.pop("body_json"))
        row["linked_source_ids"] = json.loads(row["linked_source_ids"])
    return rows

def research_summary(db_path: str | Path) -> dict[str, Any]:
    with sqlite3.connect(db_path) as con:
        sources = con.execute("SELECT COUNT(*) FROM research_sources").fetchone()[0]
        artifacts = con.execute("SELECT artifact_type,COUNT(*) FROM research_artifacts GROUP BY artifact_type").fetchall()
    return {"sources":sources,"artifacts":dict(artifacts)}
