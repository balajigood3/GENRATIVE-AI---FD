"""Offline, deterministic multi-agent industrial decision-support orchestrator.

Agents analyse operator-provided facts and indexed evidence. They do not control
or write to PLC/DCS/SCADA/SIS/ESD, create SAP transactions, or replace procedures.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from typing import Any
import re
import uuid

AGENTS = {
    "operations": {"en": "Operations Agent", "ta": "செயல்பாட்டு முகவர்", "terms": ["flow", "pressure", "temperature", "level", "production", "process", "throughput"]},
    "electrical": {"en": "Electrical Agent", "ta": "மின்சாரப் பொறியியல் முகவர்", "terms": ["voltage", "current", "transformer", "motor", "breaker", "relay", "earth", "switchgear"]},
    "mechanical": {"en": "Mechanical Agent", "ta": "இயந்திரப் பொறியியல் முகவர்", "terms": ["pump", "compressor", "bearing", "vibration", "lubrication", "turbine", "seal"]},
    "process": {"en": "Process Agent", "ta": "செயல்முறைப் பொறியியல் முகவர்", "terms": ["reactor", "boiler", "furnace", "column", "distillation", "cavitation", "composition"]},
    "maintenance": {"en": "Maintenance Agent", "ta": "பராமரிப்பு முகவர்", "terms": ["maintenance", "failure", "inspection", "overhaul", "spare", "work order", "mttr", "mtbf"]},
    "automation": {"en": "Automation Agent", "ta": "தானியக்க முகவர்", "terms": ["plc", "scada", "dcs", "instrument", "sensor", "alarm", "interlock", "opc ua", "modbus"]},
    "safety": {"en": "Process Safety Agent", "ta": "செயல்முறைப் பாதுகாப்பு முகவர்", "terms": ["leak", "fire", "gas", "toxic", "trip", "esd", "sis", "hazard", "pressure relief"]},
    "materials": {"en": "Materials & Supply Agent", "ta": "பொருட்கள் மற்றும் உதிரிபாக முகவர்", "terms": ["spare", "inventory", "warehouse", "sap mm", "material", "lead time"]},
}

FORBIDDEN_ACTION_PATTERNS = [r"\b(write|set|change|force|bypass|override|trip|reset)\b.{0,35}\b(plc|dcs|scada|sis|esd|setpoint|interlock|valve|breaker)\b",
                             r"\b(open|close)\b.{0,25}\b(valve|breaker|switchgear)\b"]


def _clean_lines(value: Any, limit: int = 20) -> list[str]:
    if isinstance(value, str):
        items = value.splitlines()
    elif isinstance(value, (list, tuple)):
        items = value
    else:
        items = []
    return [str(x).strip()[:1000] for x in items if str(x).strip()][:limit]


def select_agents(text: str, requested: list[str] | None = None) -> list[str]:
    """Select relevant specialists by transparent keyword routing; never infer facts."""
    if requested:
        unknown = sorted(set(requested) - set(AGENTS))
        if unknown:
            raise ValueError(f"Unknown agent(s): {', '.join(unknown)}")
        return list(dict.fromkeys(requested))
    haystack = text.lower()
    selected = [key for key, spec in AGENTS.items() if any(term in haystack for term in spec["terms"])]
    return selected or ["operations", "maintenance"]


def create_incident(plant: str, department: str, asset_id: str, description: str,
                    observations: list[str] | str = (), alarm_tags: list[str] | str = (),
                    evidence: list[dict] | None = None, requested_agents: list[str] | None = None) -> dict:
    fields = {"plant": plant, "department": department, "asset_id": asset_id, "description": description}
    if any(not isinstance(v, str) or not v.strip() for v in fields.values()):
        raise ValueError("plant, department, asset_id and description are required")
    observations = _clean_lines(observations)
    alarm_tags = _clean_lines(alarm_tags)
    evidence = evidence or []
    safe_evidence = []
    for item in evidence[:20]:
        if not isinstance(item, dict):
            continue
        content = str(item.get("content", "")).strip()[:3000]
        source = str(item.get("source", "unknown"))[:300]
        if content:
            safe_evidence.append({"source": source, "content": content, "revision": str(item.get("revision", "unknown"))[:100]})
    routing_text = " ".join([description, *observations, *alarm_tags])
    agents = select_agents(routing_text, requested_agents)
    return {"incident_id": str(uuid.uuid4()), "created_at": datetime.now(timezone.utc).isoformat(),
            "plant": plant.strip(), "department": department.strip(), "asset_id": asset_id.strip(),
            "description": description.strip(), "observations": observations, "alarm_tags": alarm_tags,
            "evidence": safe_evidence, "selected_agents": agents,
            "status": "DRAFT_FOR_ENGINEERING_REVIEW", "approval": {"required": True, "approved": False}}


def run_agent_analysis(incident: dict) -> dict:
    """Run deterministic specialist triage and evidence-linked questions."""
    if not isinstance(incident, dict) or not incident.get("incident_id"):
        raise ValueError("A valid incident record is required")
    text = " ".join([incident.get("description", ""), *incident.get("observations", []), *incident.get("alarm_tags", [])]).lower()
    reports = []
    for key in incident.get("selected_agents", []):
        spec = AGENTS[key]
        matched = [term for term in spec["terms"] if term in text]
        evidence_hits = []
        for ev in incident.get("evidence", []):
            if any(term in ev["content"].lower() for term in matched[:5]):
                evidence_hits.append({"source": ev["source"], "revision": ev["revision"], "excerpt": ev["content"][:500]})
        reports.append({"agent": key, "name_en": spec["en"], "name_ta": spec["ta"],
                        "matched_terms": matched, "evidence_matches": evidence_hits,
                        "assessment": "REVIEW_REQUIRED" if matched else "NO_DOMAIN_SIGNAL_FOUND",
                        "questions_for_engineer": [
                            "Confirm the equipment tag, timestamp, operating mode and instrument validity.",
                            "Compare readings with current OEM and site-approved limits for this asset.",
                            "Check current approved SOP, alarm response and recent maintenance history.",
                        ],
                        "limitations": "Keyword routing is not a diagnosis; no root cause or safe action is inferred."})
    # Flag urgent keywords for prompt human escalation, without assigning a safety state.
    urgent_terms = ["fire", "gas leak", "toxic", "loss of containment", "explosion", "esd", "sis trip"]
    urgent = [term for term in urgent_terms if term in text]
    return {"incident_id": incident["incident_id"], "agent_reports": reports,
            "potential_escalation_terms": urgent,
            "escalation_message": ("Immediately follow the current site emergency plan and notify site emergency command if applicable."
                                   if urgent else "Use the approved site alarm-response and escalation procedure."),
            "evidence_status": "SOURCE_LINKED" if any(r["evidence_matches"] for r in reports) else "NO_MATCHING_CONTROLLED_EVIDENCE",
            "overall_status": "ADVISORY_ONLY_REQUIRES_AUTHORIZED_REVIEW"}


def create_action_workflow(incident: dict, analysis: dict, action_text: str, owner: str,
                           due_date: str, source_procedure: str) -> dict:
    """Create a human-review task; this function never executes operational actions."""
    if analysis.get("incident_id") != incident.get("incident_id"):
        raise ValueError("Incident and analysis identifiers do not match")
    required = {"action_text": action_text, "owner": owner, "due_date": due_date, "source_procedure": source_procedure}
    if any(not isinstance(v, str) or not v.strip() for v in required.values()):
        raise ValueError("action_text, owner, due_date and source_procedure are required")
    blocked = any(re.search(pattern, action_text, flags=re.I) for pattern in FORBIDDEN_ACTION_PATTERNS)
    return {"workflow_id": str(uuid.uuid4()), "incident_id": incident["incident_id"],
            "action_text": action_text.strip(), "owner": owner.strip(), "due_date": due_date.strip(),
            "source_procedure": source_procedure.strip(),
            "status": "BLOCKED_CONTROL_COMMAND" if blocked else "PENDING_AUTHORIZED_APPROVAL",
            "approval": {"required": True, "approved": False, "approver": None, "approved_at": None},
            "execution": {"performed": False, "execution_channel": "NONE", "verified_result": None},
            "audit_events": [{"event": "CREATED", "at": datetime.now(timezone.utc).isoformat()}],
            "safety_note": "This is a work-tracking record only. No PLC/DCS/SCADA/SIS/ESD, SAP or field action is executed."}


def record_human_approval(workflow: dict, approver: str, approved: bool, comment: str = "") -> dict:
    if workflow.get("status") == "BLOCKED_CONTROL_COMMAND":
        raise ValueError("Control-command-like action is blocked and cannot be approved in this platform")
    if not isinstance(approved, bool) or not approver.strip():
        raise ValueError("A named approver and explicit boolean decision are required")
    result = dict(workflow)
    result["approval"] = {"required": True, "approved": approved, "approver": approver.strip(),
                          "approved_at": datetime.now(timezone.utc).isoformat(), "comment": comment.strip()}
    result["status"] = "APPROVED_FOR_SEPARATE_SITE_WORKFLOW" if approved else "REJECTED_BY_REVIEWER"
    result["audit_events"] = list(workflow.get("audit_events", [])) + [{"event": "APPROVED" if approved else "REJECTED",
        "approver": approver.strip(), "comment": comment.strip(), "at": result["approval"]["approved_at"]}]
    return result
