"""Phase 7: advisory reliability and asset-integrity calculations.

Inputs must be verified site records and approved engineering criteria. This module
never issues control actions, determines statutory inspection intervals, or certifies fitness for service.
"""
from __future__ import annotations
from typing import Any
import math


def _positive(data: dict, key: str, *, allow_zero: bool = False) -> float:
    try:
        value = float(data[key])
    except (KeyError, TypeError, ValueError):
        raise ValueError(f"{key} must be numeric")
    if not math.isfinite(value) or (value < 0 if allow_zero else value <= 0):
        raise ValueError(f"{key} must be {'>= 0' if allow_zero else '> 0'}")
    return value


def reliability_kpis(data: dict) -> dict[str, float]:
    """Calculate availability, MTBF, MTTR and OEE from explicitly defined periods."""
    operating = _positive(data, "operating_hours", allow_zero=True)
    failures = _positive(data, "failure_count", allow_zero=True)
    repair = _positive(data, "repair_hours", allow_zero=True)
    planned = _positive(data, "planned_production_time_hours")
    run = _positive(data, "run_time_hours", allow_zero=True)
    ideal_cycle = _positive(data, "ideal_cycle_time_hours_per_unit")
    total = _positive(data, "total_units", allow_zero=True)
    good = _positive(data, "good_units", allow_zero=True)
    if failures > 0 and operating <= 0:
        raise ValueError("operating_hours must be > 0 when failures exist")
    if good > total:
        raise ValueError("good_units cannot exceed total_units")
    if run > planned:
        raise ValueError("run_time_hours cannot exceed planned_production_time_hours")
    mtbf = operating / failures if failures else None
    mttr = repair / failures if failures else None
    availability = operating / (operating + repair) * 100 if operating + repair else 0.0
    oee_availability = run / planned
    performance = (ideal_cycle * total / run) if run else 0.0
    quality = good / total if total else 0.0
    # OEE performance is capped for reporting; >100% flags inconsistent inputs.
    raw_performance = performance
    oee = oee_availability * min(performance, 1.0) * quality * 100
    return {
        "mtbf_hours": mtbf if mtbf is not None else float("nan"),
        "mttr_hours": mttr if mttr is not None else float("nan"),
        "technical_availability_pct": availability,
        "oee_pct": oee,
        "oee_availability_pct": oee_availability * 100,
        "oee_performance_pct": raw_performance * 100,
        "oee_quality_pct": quality * 100,
    }


def calculate_fmea_risk(severity: int, occurrence: int, detection: int) -> dict[str, Any]:
    """Traditional 1..10 FMEA RPN; not a substitute for criticality/safety assessment."""
    for name, score in (("severity", severity), ("occurrence", occurrence), ("detection", detection)):
        if isinstance(score, bool) or not isinstance(score, int) or not 1 <= score <= 10:
            raise ValueError(f"{name} score must be an integer from 1 to 10")
    rpn = severity * occurrence * detection
    return {"severity": severity, "occurrence": occurrence, "detection": detection,
            "rpn": rpn, "classification": "HIGH_REVIEW" if rpn >= 200 else "REVIEW" if rpn >= 100 else "ROUTINE_REVIEW",
            "note": "RPN bands are configurable screening conventions, not universal acceptance criteria. Severity must be reviewed independently."}


def asset_criticality(data: dict) -> dict[str, Any]:
    """Transparent weighted screening score; weights and categories require site approval."""
    safety = _positive(data, "safety_consequence", allow_zero=True)
    environment = _positive(data, "environmental_consequence", allow_zero=True)
    production = _positive(data, "production_consequence", allow_zero=True)
    financial = _positive(data, "financial_consequence", allow_zero=True)
    likelihood = _positive(data, "failure_likelihood", allow_zero=True)
    scores = (safety, environment, production, financial, likelihood)
    if any(v > 5 for v in scores):
        raise ValueError("All consequence and likelihood scores must be within 0..5")
    consequence = 0.4*safety + 0.25*environment + 0.2*production + 0.15*financial
    score = consequence * likelihood
    band = "HIGH" if score >= 15 else "MEDIUM" if score >= 7 else "LOW"
    return {"consequence_score": consequence, "screening_score": score, "criticality_band": band,
            "weights": {"safety": .4, "environment": .25, "production": .2, "financial": .15},
            "note": "Illustrative weighted screening only. Site risk matrix, legal obligations and safety-critical classification override this score."}


def corrosion_remaining_life(data: dict) -> dict[str, Any]:
    """Linear screening from measured wall thickness and corrosion rate."""
    current = _positive(data, "current_thickness_mm")
    minimum = _positive(data, "minimum_required_thickness_mm")
    rate = _positive(data, "corrosion_rate_mm_per_year", allow_zero=True)
    if current <= minimum:
        return {"status": "AT_OR_BELOW_MINIMUM", "remaining_life_years": 0.0,
                "message": "Escalate to qualified inspection/integrity engineering under approved procedure."}
    if rate == 0:
        return {"status": "RATE_ZERO_OR_UNCONFIRMED", "remaining_life_years": None,
                "message": "Do not infer infinite life; confirm measurement history and uncertainty."}
    years = (current - minimum) / rate
    return {"status": "SCREENING_ESTIMATE", "remaining_life_years": years,
            "message": "Linear screening estimate only; account for measurement uncertainty, localised corrosion, code rules and inspection strategy."}


def maintenance_readiness(data: dict) -> dict[str, Any]:
    required = ["approved_scope", "permit_plan", "isolation_plan", "competent_person", "spares_verified", "tools_verified", "procedure_revision_verified"]
    missing = [k for k in required if data.get(k) is not True]
    return {"status": "NOT_READY" if missing else "READY_FOR_AUTHORIZED_REVIEW",
            "missing_gates": missing,
            "message": "Readiness checklist only. Does not authorize work, isolation, energization or restart."}
