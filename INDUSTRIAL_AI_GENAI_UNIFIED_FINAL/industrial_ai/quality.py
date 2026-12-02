"""Phase 13: offline quality engineering and QA decision-support utilities.

Calculations use user-supplied specifications and observations. They do not certify
product acceptance, weld integrity, safety, or regulatory compliance.
"""
from __future__ import annotations
from collections import Counter
from datetime import datetime, timezone
from math import sqrt
from statistics import mean, stdev, NormalDist
from typing import Iterable


def _numbers(values: Iterable[float], name: str, minimum: int = 2) -> list[float]:
    try:
        vals = [float(v) for v in values]
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must contain numeric values") from exc
    if len(vals) < minimum:
        raise ValueError(f"{name} requires at least {minimum} observations")
    if any(v != v or v in (float('inf'), float('-inf')) for v in vals):
        raise ValueError(f"{name} contains non-finite values")
    return vals


def _positive(value: float, name: str) -> float:
    x = float(value)
    if x <= 0 or x != x or x in (float('inf'), float('-inf')):
        raise ValueError(f"{name} must be a finite positive number")
    return x


def individuals_control_chart(values: Iterable[float], sigma_multiplier: float = 3.0) -> dict:
    """Individuals/moving-range chart using MR-bar/d2 (d2=1.128)."""
    x = _numbers(values, "values", 3)
    k = _positive(sigma_multiplier, "sigma_multiplier")
    moving_ranges = [abs(x[i] - x[i-1]) for i in range(1, len(x))]
    mr_bar = mean(moving_ranges)
    sigma = mr_bar / 1.128
    center = mean(x)
    lcl, ucl = center - k * sigma, center + k * sigma
    outside = [i + 1 for i, value in enumerate(x) if value < lcl or value > ucl]
    return {"chart": "INDIVIDUALS_MR", "count": len(x), "center_line": center,
            "estimated_within_sigma": sigma, "lcl": lcl, "ucl": ucl,
            "out_of_control_point_numbers": outside,
            "status": "SIGNAL_REVIEW_REQUIRED" if outside else "NO_3SIGMA_POINT_SIGNAL",
            "method": "Individuals chart; sigma estimated as average moving range / 1.128",
            "caution": "This checks only 3-sigma point signals; assess runs, trends, autocorrelation, rational subgrouping and process context before declaring stability."}


def process_capability(values: Iterable[float], lsl: float, usl: float) -> dict:
    x = _numbers(values, "values", 2)
    lower, upper = float(lsl), float(usl)
    if lower >= upper:
        raise ValueError("LSL must be lower than USL")
    s = stdev(x)
    if s == 0:
        raise ValueError("Capability is undefined for zero sample standard deviation")
    mu = mean(x)
    cp = (upper - lower) / (6 * s)
    cpk = min((upper - mu) / (3 * s), (mu - lower) / (3 * s))
    overall = sqrt(sum((v - mu) ** 2 for v in x) / len(x))
    pp = (upper - lower) / (6 * overall) if overall else None
    ppk = min((upper - mu) / (3 * overall), (mu - lower) / (3 * overall)) if overall else None
    return {"n": len(x), "mean": mu, "sample_sd": s, "lsl": lower, "usl": upper,
            "cp": cp, "cpk": cpk, "pp": pp, "ppk": ppk,
            "observed_out_of_spec": sum(v < lower or v > upper for v in x),
            "status": "CAPABILITY_REVIEW_REQUIRED",
            "caution": "Cp/Cpk interpretation requires a stable, suitable process and representative data. Capability indices are not acceptance criteria; use customer/site-approved requirements."}


def defect_pareto(defect_labels: Iterable[str]) -> dict:
    labels = [str(v).strip() for v in defect_labels if str(v).strip()]
    if not labels:
        return {"total": 0, "categories": [], "status": "NO_DATA"}
    counts = Counter(labels)
    rows, cumulative = [], 0
    for label, count in counts.most_common():
        cumulative += count
        rows.append({"defect": label, "count": count,
                     "percentage": round(count * 100 / len(labels), 2),
                     "cumulative_percentage": round(cumulative * 100 / len(labels), 2)})
    return {"total": len(labels), "categories": rows, "status": "ANALYSIS_ONLY"}


def sigma_level_from_dpmo(dpmo: float, shift: float = 1.5) -> dict:
    d = float(dpmo)
    sh = float(shift)
    if not 0 <= d <= 1_000_000:
        raise ValueError("DPMO must be between 0 and 1,000,000")
    if not -3 <= sh <= 3:
        raise ValueError("shift assumption must be between -3 and 3")
    yield_rate = 1 - d / 1_000_000
    if yield_rate == 1:
        sigma = float('inf')
    elif yield_rate == 0:
        sigma = float('-inf')
    else:
        sigma = NormalDist().inv_cdf(yield_rate) + sh
    return {"dpmo": d, "yield_pct": yield_rate * 100, "shift_assumption": sh,
            "sigma_level": sigma, "caution": "Sigma level depends on the explicitly stated shift convention; do not compare results using different conventions."}


def create_ncr(record: dict) -> dict:
    required = ("ncr_id", "item_or_equipment", "description", "requirement_reference", "raised_by")
    missing = [key for key in required if not str(record.get(key, "")).strip()]
    if missing:
        raise ValueError("Missing required NCR fields: " + ", ".join(missing))
    severity = str(record.get("severity", "MINOR")).upper()
    if severity not in {"MINOR", "MAJOR", "CRITICAL"}:
        raise ValueError("severity must be MINOR, MAJOR or CRITICAL")
    return {"document_type": "NCR_DRAFT", "status": "OPEN_FOR_QUALITY_REVIEW",
            "created_at": datetime.now(timezone.utc).isoformat(), **record,
            "severity": severity, "disposition": "PENDING_AUTHORIZED_REVIEW",
            "external_transaction_performed": False}


def create_capa(record: dict) -> dict:
    required = ("capa_id", "problem_statement", "containment", "root_cause_method", "owner", "due_date")
    missing = [key for key in required if not str(record.get(key, "")).strip()]
    if missing:
        raise ValueError("Missing required CAPA fields: " + ", ".join(missing))
    try:
        datetime.fromisoformat(str(record["due_date"]).replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("due_date must be an ISO date or datetime") from exc
    return {"document_type": "CAPA_DRAFT", "status": "DRAFT_FOR_APPROVAL",
            "created_at": datetime.now(timezone.utc).isoformat(), **record,
            "effectiveness_verification_required": True,
            "closure_requires_evidence": True, "external_transaction_performed": False}


def evaluate_itp_checkpoint(checkpoint: dict, measured_value: float | None = None,
                            observed_result: str | None = None) -> dict:
    """Compare an inspection result with explicit user-supplied criteria only."""
    required = ("checkpoint_id", "description", "acceptance_reference", "inspector")
    missing = [key for key in required if not str(checkpoint.get(key, "")).strip()]
    if missing:
        raise ValueError("Missing ITP fields: " + ", ".join(missing))
    if measured_value is not None:
        if checkpoint.get("lsl") is None or checkpoint.get("usl") is None:
            raise ValueError("Numeric evaluation requires explicit LSL and USL")
        lsl, usl = float(checkpoint["lsl"]), float(checkpoint["usl"])
        if lsl > usl:
            raise ValueError("LSL must be <= USL")
        value = float(measured_value)
        result = "WITHIN_ENTERED_CRITERIA" if lsl <= value <= usl else "OUTSIDE_ENTERED_CRITERIA"
    elif observed_result is not None:
        value = None
        result = "RECORDED_FOR_REVIEW: " + str(observed_result).strip()
    else:
        raise ValueError("Provide measured_value or observed_result")
    return {"checkpoint_id": checkpoint["checkpoint_id"], "measured_value": value,
            "acceptance_reference": checkpoint["acceptance_reference"], "result": result,
            "inspector": checkpoint["inspector"], "status": "INSPECTION_RECORD_DRAFT",
            "caution": "Final acceptance, hold/witness release and sign-off require the authorized ITP authority and controlled revision."}


def welding_visual_observation(observation: dict) -> dict:
    """Capture human-labelled visual observations; does not interpret radiography/UT/PAUT."""
    required = ("joint_id", "weld_process", "observation", "inspector", "procedure_reference")
    missing = [k for k in required if not str(observation.get(k, "")).strip()]
    if missing:
        raise ValueError("Missing weld observation fields: " + ", ".join(missing))
    category = str(observation.get("category", "UNCLASSIFIED")).upper()
    allowed = {"CRACK", "POROSITY", "UNDERCUT", "LACK_OF_FUSION_SUSPECTED", "SPATTER", "PROFILE", "OTHER", "UNCLASSIFIED"}
    if category not in allowed:
        raise ValueError("Unsupported observation category")
    return {"document_type": "WELD_VISUAL_OBSERVATION", "status": "REQUIRES_QUALIFIED_INSPECTOR_REVIEW",
            **observation, "category": category,
            "caution": "Visual observation only. Apply approved code, WPS/PQR, acceptance criteria and qualified NDT personnel; AI does not certify weld integrity."}
