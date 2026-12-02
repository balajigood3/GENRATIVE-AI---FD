"""Phase 8 process-safety decision-support tools.

Screening and workshop aids only. Not a substitute for approved HAZOP/LOPA/SIL,
PHA, emergency plans, competent engineering judgement or site procedures.
"""
from __future__ import annotations
from typing import Any
import math

HAZOP_GUIDEWORDS = {
    "NO": "Complete negation of the design intent (e.g., no flow)",
    "LESS": "Quantitative decrease (e.g., low flow / low pressure)",
    "MORE": "Quantitative increase (e.g., high pressure / high temperature)",
    "REVERSE": "Flow or action in the reverse direction",
    "AS WELL AS": "Additional material, phase, component or activity present",
    "PART OF": "Only part of the intended composition or operation occurs",
    "OTHER THAN": "A different material, route, timing or operating mode",
    "EARLY": "Event or action occurs earlier than intended",
    "LATE": "Event or action occurs later than intended",
}


def risk_screening(likelihood: int, severity: int, *, matrix: dict | None = None) -> dict[str, Any]:
    """5x5 illustrative risk screen. Site matrix must replace default bands."""
    for name, value in (("likelihood", likelihood), ("severity", severity)):
        if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 5:
            raise ValueError(f"{name} must be an integer from 1 to 5")
    score = likelihood * severity
    bands = (matrix or {"LOW": [1, 4], "MODERATE": [5, 9], "HIGH": [10, 16], "EXTREME": [17, 25]})
    band = next((name for name, limits in bands.items() if int(limits[0]) <= score <= int(limits[1])), "UNMAPPED")
    return {"likelihood": likelihood, "severity": severity, "score": score, "band": band,
            "basis": "Illustrative 5x5 screening only; use approved site risk matrix and consequence definitions."}


def hazop_node_review(node: str, parameter: str, guideword: str, deviation: str,
                      causes: list[str], consequences: list[str], safeguards: list[str],
                      recommendations: list[str] | None = None) -> dict[str, Any]:
    if not node.strip() or not parameter.strip() or not deviation.strip():
        raise ValueError("node, parameter and deviation are required")
    if guideword not in HAZOP_GUIDEWORDS:
        raise ValueError("unsupported HAZOP guideword")
    return {"node": node.strip(), "parameter": parameter.strip(), "guideword": guideword,
            "guideword_meaning": HAZOP_GUIDEWORDS[guideword], "deviation": deviation.strip(),
            "causes": [x.strip() for x in causes if x.strip()],
            "consequences": [x.strip() for x in consequences if x.strip()],
            "existing_safeguards": [x.strip() for x in safeguards if x.strip()],
            "recommendations_for_team_review": [x.strip() for x in (recommendations or []) if x.strip()],
            "status": "WORKSHOP_DRAFT_REQUIRES_MULTIDISCIPLINARY_VALIDATION"}


def lopa_scenario_screening(initiating_event_frequency: float, consequence_severity: str,
                            independent_protection_layers: list[dict]) -> dict[str, Any]:
    """Arithmetic screening only; IPL independence/PFD claims are never validated here."""
    try: freq = float(initiating_event_frequency)
    except (TypeError, ValueError): raise ValueError("initiating_event_frequency must be numeric")
    if not math.isfinite(freq) or freq < 0:
        raise ValueError("initiating_event_frequency must be finite and >= 0")
    if consequence_severity not in {"LOW", "MEDIUM", "HIGH", "SEVERE"}:
        raise ValueError("consequence_severity must be LOW, MEDIUM, HIGH or SEVERE")
    product = freq
    reviewed = []
    for layer in independent_protection_layers:
        name = str(layer.get("name", "")).strip()
        pfd = float(layer.get("claimed_pfd", 1.0))
        if not name or not math.isfinite(pfd) or not 0 < pfd <= 1:
            raise ValueError("each IPL needs a name and claimed_pfd in (0,1]")
        product *= pfd
        reviewed.append({"name": name, "claimed_pfd": pfd, "independence_verified": False})
    return {"initiating_event_frequency_per_year": freq, "consequence_severity": consequence_severity,
            "unverified_screening_frequency_per_year": product, "layers": reviewed,
            "status": "NOT_A_VALIDATED_LOPA_OR_SIL_DETERMINATION",
            "warning": "Do not use claimed PFDs or this arithmetic to assign SIL, claim IPL independence, set test intervals or justify risk acceptance. Formal competent LOPA/SIL assessment is mandatory."}


def bowtie_register(top_event: str, threats: list[str], preventive_barriers: list[str],
                    consequences: list[str], mitigative_barriers: list[str]) -> dict[str, Any]:
    if not top_event.strip(): raise ValueError("top_event is required")
    return {"top_event": top_event.strip(), "threats": threats, "preventive_barriers": preventive_barriers,
            "consequences": consequences, "mitigative_barriers": mitigative_barriers,
            "barrier_assurance": "Each barrier requires owner, performance standard, proof-test/inspection evidence, impairment controls and audit trail.",
            "status": "DRAFT_FOR_HAZARD_REVIEW"}


def emergency_readiness_check(data: dict) -> dict[str, Any]:
    required = ["site_emergency_plan_confirmed", "alarm_and_communications_confirmed",
                "muster_and_evacuation_confirmed", "emergency_team_notified_if_required",
                "process_isolation_by_authorized_team", "external_response_contacts_verified"]
    missing = [k for k in required if data.get(k) is not True]
    return {"status": "INCOMPLETE_ESCALATE_TO_SITE_EMERGENCY_COMMAND" if missing else "CHECKLIST_COMPLETE_FOR_AUTHORIZED_REVIEW",
            "missing_items": missing,
            "message": "Follow the current site emergency response plan and emergency command. This checklist is not an emergency instruction, permission to intervene, or substitute for alarms, evacuation or trained responders."}
