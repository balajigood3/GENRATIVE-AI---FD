"""Phase 11 workforce and operator-support decision-support utilities.

All records are drafts/checklists for site review. This module does not issue permits,
certify LOTO, authorize work, assign statutory fitness, or execute SAP/CMMS/OT actions.
"""
from __future__ import annotations
from datetime import datetime, date, timezone
from typing import Any
import uuid

REQUIRED_PTW_CHECKS = [
    "scope_and_asset_identified", "current_risk_assessment_attached",
    "approved_isolation_certificate_referenced", "LOTO_verification_record_referenced",
    "gas_test_required_and_status_recorded", "simultaneous_operations_reviewed",
    "competent_persons_identified", "PPE_and_tools_confirmed",
    "emergency_and_rescue_arrangements_confirmed", "permit_issuer_and_receiver_reviewed",
]
REQUIRED_LOTO_CHECKS = [
    "correct_asset_and_energy_sources_identified", "approved_isolation_plan_referenced",
    "all_energy_sources_isolated_by_authorized_person", "personal_locks_and_tags_applied",
    "stored_energy_dissipated_or_restrained", "try_test_verified_by_authorized_person",
    "zero_energy_state_confirmed_using_approved_method", "handover_and_shift_status_recorded",
]


def _required_text(data: dict, keys: list[str]) -> None:
    missing = [k for k in keys if not isinstance(data.get(k), str) or not data[k].strip()]
    if missing:
        raise ValueError("Required fields missing: " + ", ".join(missing))


def create_shift_handover(plant: str, area: str, outgoing_shift: str, incoming_shift: str,
                          handover_by: str, received_by: str, start_time: str,
                          operating_summary: str, active_alarms: list[str] | str = (),
                          abnormal_conditions: list[str] | str = (),
                          outstanding_work: list[str] | str = (),
                          safety_environment_notes: list[str] | str = ()) -> dict:
    data = locals()
    _required_text(data, ["plant", "area", "outgoing_shift", "incoming_shift", "handover_by", "received_by", "start_time", "operating_summary"])
    def lines(v):
        if isinstance(v, str): v = v.splitlines()
        return [str(x).strip()[:800] for x in (v or []) if str(x).strip()][:50]
    return {"handover_id": str(uuid.uuid4()), "created_at": datetime.now(timezone.utc).isoformat(),
            "plant": plant.strip(), "area": area.strip(), "outgoing_shift": outgoing_shift.strip(),
            "incoming_shift": incoming_shift.strip(), "handover_by": handover_by.strip(),
            "received_by": received_by.strip(), "start_time": start_time.strip(),
            "operating_summary": operating_summary.strip(), "active_alarms": lines(active_alarms),
            "abnormal_conditions": lines(abnormal_conditions), "outstanding_work": lines(outstanding_work),
            "safety_environment_notes": lines(safety_environment_notes),
            "status": "DRAFT_ACKNOWLEDGEMENT_REQUIRED", "acknowledgement": None,
            "limitations": "Operator-entered handover draft; reconcile with control-room log and approved shift procedure."}


def acknowledge_handover(record: dict, receiver: str, comment: str = "") -> dict:
    if not record.get("handover_id") or not receiver.strip(): raise ValueError("Valid handover and receiver are required")
    out = dict(record)
    out["acknowledgement"] = {"receiver": receiver.strip(), "comment": comment.strip(), "at": datetime.now(timezone.utc).isoformat()}
    out["status"] = "ACKNOWLEDGED_BY_RECEIVER"
    return out


def evaluate_competency(competencies: list[dict], required_skills: list[str], as_of: str | None = None) -> dict:
    today = date.fromisoformat(as_of) if as_of else date.today()
    by_skill = {str(x.get("skill", "")).strip().lower(): x for x in competencies if x.get("skill")}
    results = []
    for skill in required_skills:
        item = by_skill.get(skill.strip().lower())
        if not item:
            status = "MISSING"
        else:
            expiry = item.get("valid_until")
            try: valid = bool(expiry) and date.fromisoformat(str(expiry)) >= today
            except ValueError: valid = False
            status = "VALID" if valid and item.get("verified_by") else "EXPIRED_OR_UNVERIFIED"
        results.append({"skill": skill, "status": status})
    return {"eligible_for_review": bool(results) and all(x["status"] == "VALID" for x in results),
            "required_skills": results, "decision": "COMPETENCY_EVIDENCE_COMPLETE_FOR_SUPERVISOR_REVIEW" if results and all(x["status"] == "VALID" for x in results) else "DO_NOT_ASSIGN_UNTIL_GAPS_RESOLVED",
            "as_of": today.isoformat(), "note": "This check does not replace site authorization, medical fitness, task-specific briefing or supervisor assignment."}


def assess_work_assignment(worker: dict, task: dict, max_hours_in_window: float = 12.0) -> dict:
    _required_text(worker, ["worker_id", "name"])
    _required_text(task, ["task_id", "description", "required_skill"])
    try:
        hours = float(worker.get("hours_worked_in_rolling_window", 0))
        duration = float(task.get("estimated_hours", 0))
        max_hours = float(max_hours_in_window)
    except (TypeError, ValueError): raise ValueError("Hours must be numeric")
    if min(hours, duration) < 0 or max_hours <= 0: raise ValueError("Hours must be non-negative and configured maximum positive")
    skills = [str(x).lower() for x in worker.get("verified_skills", [])]
    skill_ok = task["required_skill"].lower() in skills
    projected = hours + duration
    within = projected <= max_hours
    availability = bool(worker.get("available", True))
    status = "ELIGIBLE_FOR_SUPERVISOR_REVIEW" if skill_ok and within and availability else "NOT_ELIGIBLE_PENDING_REVIEW"
    reasons = []
    if not skill_ok: reasons.append("Required verified skill missing")
    if not within: reasons.append("Configured working-hour review threshold would be exceeded")
    if not availability: reasons.append("Worker marked unavailable")
    return {"worker_id": worker["worker_id"], "task_id": task["task_id"], "status": status,
            "skill_match": skill_ok, "projected_hours_in_window": projected,
            "configured_review_threshold_hours": max_hours, "reasons": reasons,
            "note": "Advisory screening only; does not establish legal working-time compliance, fitness or authorization."}


def create_ptw_draft(plant: str, area: str, asset_id: str, work_description: str,
                     permit_type: str, issuer: str, receiver: str, procedure_reference: str,
                     checks: dict[str, bool], risk_notes: str = "") -> dict:
    fields = locals()
    _required_text(fields, ["plant", "area", "asset_id", "work_description", "permit_type", "issuer", "receiver", "procedure_reference"])
    missing = [k for k in REQUIRED_PTW_CHECKS if checks.get(k) is not True]
    return {"permit_draft_id": str(uuid.uuid4()), "created_at": datetime.now(timezone.utc).isoformat(),
            "plant": plant, "area": area, "asset_id": asset_id, "work_description": work_description,
            "permit_type": permit_type, "issuer": issuer, "receiver": receiver,
            "procedure_reference": procedure_reference, "checks": {k: bool(checks.get(k, False)) for k in REQUIRED_PTW_CHECKS},
            "incomplete_checks": missing, "risk_notes": risk_notes,
            "status": "DRAFT_INCOMPLETE" if missing else "READY_FOR_AUTHORIZED_SITE_REVIEW",
            "authorization": None,
            "warning": "This is not a permit. Only the site's authorized PTW system and competent permit issuer can issue, suspend or close a permit."}


def create_loto_verification_draft(asset_id: str, isolation_plan_reference: str,
                                  authorized_person: str, verifier: str,
                                  checks: dict[str, bool], energy_sources: list[str] | str) -> dict:
    _required_text(locals(), ["asset_id", "isolation_plan_reference", "authorized_person", "verifier"])
    if isinstance(energy_sources, str): energy_sources = [x.strip() for x in energy_sources.splitlines() if x.strip()]
    missing = [k for k in REQUIRED_LOTO_CHECKS if checks.get(k) is not True]
    return {"loto_record_id": str(uuid.uuid4()), "created_at": datetime.now(timezone.utc).isoformat(),
            "asset_id": asset_id, "isolation_plan_reference": isolation_plan_reference,
            "authorized_person": authorized_person, "verifier": verifier,
            "energy_sources": [str(x) for x in energy_sources if str(x).strip()],
            "checks": {k: bool(checks.get(k, False)) for k in REQUIRED_LOTO_CHECKS},
            "incomplete_checks": missing,
            "status": "DRAFT_INCOMPLETE" if missing else "READY_FOR_AUTHORIZED_INDEPENDENT_SITE_VERIFICATION",
            "warning": "This record does not isolate equipment or prove a zero-energy state. Follow current site LOTO procedure; only authorized personnel perform and verify isolation."}


def detect_schedule_conflicts(jobs: list[dict]) -> list[dict]:
    """Detect overlapping same-resource windows; input timestamps must be ISO-8601."""
    parsed = []
    for job in jobs:
        _required_text(job, ["job_id", "resource_id", "start", "end"])
        start, end = datetime.fromisoformat(job["start"]), datetime.fromisoformat(job["end"])
        if end <= start: raise ValueError(f"Job {job['job_id']} end must be after start")
        parsed.append((job, start, end))
    conflicts = []
    for i, (a, sa, ea) in enumerate(parsed):
        for b, sb, eb in parsed[i+1:]:
            if a["resource_id"] == b["resource_id"] and max(sa, sb) < min(ea, eb):
                conflicts.append({"job_a": a["job_id"], "job_b": b["job_id"], "resource_id": a["resource_id"], "overlap": True})
    return conflicts


def summarize_shift_backlog(items: list[dict]) -> dict:
    statuses = {"open": 0, "overdue": 0, "blocked": 0, "completed": 0}
    for item in items:
        status = str(item.get("status", "open")).lower()
        if status in statuses: statuses[status] += 1
        elif status not in statuses: statuses["open"] += 1
    total = len(items)
    return {"total": total, **statuses, "completion_pct": round(statuses["completed"] / total * 100, 2) if total else 0.0}
