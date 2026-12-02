"""Phase 12: offline procurement, warehouse and spare-parts decision support.

All outputs are drafts/advisories. No purchase orders, stock movements or SAP writes occur.
"""
from __future__ import annotations
from datetime import datetime, timezone
from math import ceil
from statistics import mean, pstdev
from typing import Iterable


def _positive(value, name: str, allow_zero: bool = False) -> float:
    try:
        x = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be numeric")
    if x < 0 or (x == 0 and not allow_zero):
        raise ValueError(f"{name} must be {'non-negative' if allow_zero else 'positive'}")
    return x


def classify_stock(on_hand: float, minimum: float, maximum: float) -> str:
    on_hand = _positive(on_hand, "on_hand", True)
    minimum = _positive(minimum, "minimum", True)
    maximum = _positive(maximum, "maximum", True)
    if maximum < minimum:
        raise ValueError("maximum must be >= minimum")
    if on_hand <= 0:
        return "STOCKOUT"
    if on_hand <= minimum:
        return "REORDER"
    if on_hand >= maximum:
        return "AT_OR_ABOVE_MAX"
    return "NORMAL"


def calculate_reorder_policy(daily_usage: float, lead_time_days: float,
                             safety_stock: float, on_hand: float,
                             on_order: float = 0, minimum_order_qty: float = 1,
                             pack_size: float = 1) -> dict:
    """Deterministic reorder point and draft order quantity from user-approved inputs."""
    usage = _positive(daily_usage, "daily_usage", True)
    lead = _positive(lead_time_days, "lead_time_days", True)
    safety = _positive(safety_stock, "safety_stock", True)
    hand = _positive(on_hand, "on_hand", True)
    inbound = _positive(on_order, "on_order", True)
    moq = _positive(minimum_order_qty, "minimum_order_qty")
    pack = _positive(pack_size, "pack_size")
    rop = usage * lead + safety
    inventory_position = hand + inbound
    shortage = max(0.0, rop - inventory_position)
    qty = 0 if shortage == 0 else max(moq, ceil(shortage / pack) * pack)
    return {
        "reorder_point": round(rop, 3),
        "inventory_position": round(inventory_position, 3),
        "net_requirement": round(shortage, 3),
        "suggested_order_qty": int(qty) if float(qty).is_integer() else round(qty, 3),
        "status": "REORDER_REQUIRED" if shortage > 0 else "NO_REORDER",
        "decision": "DRAFT_ONLY",
        "formula": "daily_usage × lead_time_days + safety_stock",
    }


def estimate_safety_stock(daily_usage_history: Iterable[float], lead_time_days: float,
                          service_factor: float = 1.65) -> dict:
    """Simple demand-variability safety stock; lead-time variability is not modelled."""
    vals = [_positive(v, "usage_history", True) for v in daily_usage_history]
    lead = _positive(lead_time_days, "lead_time_days", True)
    z = _positive(service_factor, "service_factor", True)
    if len(vals) < 2:
        raise ValueError("At least two daily usage observations are required")
    avg = mean(vals)
    sd = pstdev(vals)
    safety = z * sd * (lead ** 0.5)
    return {"observations": len(vals), "average_daily_usage": round(avg, 4),
            "population_sd": round(sd, 4), "service_factor": z,
            "lead_time_days": lead, "estimated_safety_stock": round(safety, 3),
            "assumption": "Constant lead time; normal-demand approximation; validate against service history."}


def criticality_score(safety_impact: int, production_impact: int,
                      replacement_lead_days: float, redundancy: int) -> dict:
    """Transparent screening score; scores are not a formal RBI/RCM or safety assessment."""
    for n, v in (("safety_impact", safety_impact), ("production_impact", production_impact)):
        if isinstance(v, bool) or int(v) != v or not 1 <= int(v) <= 5:
            raise ValueError(f"{n} must be an integer from 1 to 5")
    lead = _positive(replacement_lead_days, "replacement_lead_days", True)
    if isinstance(redundancy, bool) or int(redundancy) != redundancy or not 0 <= int(redundancy) <= 3:
        raise ValueError("redundancy must be an integer from 0 to 3")
    raw = int(safety_impact) * 8 + int(production_impact) * 6 + min(lead, 90) / 10 - int(redundancy) * 5
    score = round(max(0, min(100, raw)), 1)
    band = "HIGH" if score >= 70 else "MEDIUM" if score >= 40 else "LOW"
    return {"score": score, "band": band, "method": "transparent screening heuristic",
            "warning": "Not a safety integrity, RBI or formal asset criticality determination; obtain multidisciplinary approval."}


def assess_bom_compatibility(bom_item: dict, candidate: dict) -> dict:
    """Exact identity checks; missing fields never count as a match."""
    fields = ("manufacturer", "part_number", "equipment_model")
    checks = {k: bool(str(bom_item.get(k, "")).strip()) and
                 str(bom_item.get(k, "")).strip().casefold() == str(candidate.get(k, "")).strip().casefold()
              for k in fields}
    all_match = all(checks.values())
    return {"checks": checks, "compatible": all_match,
            "status": "IDENTITY_MATCH_REQUIRES_ENGINEERING_VERIFICATION" if all_match else "NOT_VERIFIED",
            "warning": "Confirm revision, materials, ratings, dimensions, certifications and OEM/site engineering approval before use."}


def score_vendor(on_time_pct: float, quality_acceptance_pct: float,
                 responsiveness_pct: float, weight_on_time: float = .4,
                 weight_quality: float = .4, weight_response: float = .2) -> dict:
    values = [("on_time_pct", on_time_pct), ("quality_acceptance_pct", quality_acceptance_pct),
              ("responsiveness_pct", responsiveness_pct)]
    for name, value in values:
        if not 0 <= float(value) <= 100:
            raise ValueError(f"{name} must be between 0 and 100")
    weights = [float(weight_on_time), float(weight_quality), float(weight_response)]
    if any(w < 0 for w in weights) or abs(sum(weights) - 1) > 1e-6:
        raise ValueError("Vendor weights must be non-negative and sum to 1")
    score = sum(float(v) * w for (_, v), w in zip(values, weights))
    return {"score": round(score, 2), "band": "A" if score >= 90 else "B" if score >= 75 else "C",
            "weights": {"on_time": weights[0], "quality": weights[1], "responsiveness": weights[2]},
            "note": "Historical KPI score only; not a vendor qualification or award decision."}


def create_purchase_requisition_draft(item: dict, quantity: float, need_by: str,
                                      justification: str, requester: str) -> dict:
    qty = _positive(quantity, "quantity")
    if not str(item.get("item_id", "")).strip() or not str(item.get("description", "")).strip():
        raise ValueError("item_id and description are required")
    try:
        datetime.fromisoformat(need_by.replace("Z", "+00:00"))
    except Exception as exc:
        raise ValueError("need_by must be ISO date or datetime") from exc
    if not justification.strip() or not requester.strip():
        raise ValueError("justification and requester are required")
    return {"document_type": "PURCHASE_REQUISITION_DRAFT", "status": "DRAFT_NOT_SUBMITTED",
            "created_at": datetime.now(timezone.utc).isoformat(), "item": item,
            "quantity": qty, "need_by": need_by, "justification": justification.strip(),
            "requester": requester.strip(), "approval_required": True,
            "external_transaction_performed": False}


def inventory_readiness(items: list[dict]) -> dict:
    """Summarize a shutdown/maintenance material list without assuming substitutions."""
    if not items:
        return {"total_lines": 0, "ready_lines": 0, "blocked_lines": 0, "readiness_pct": 0,
                "lines": [], "status": "NO_DATA"}
    lines = []
    for item in items:
        required = _positive(item.get("required_qty", 0), "required_qty", True)
        available = _positive(item.get("available_qty", 0), "available_qty", True)
        reserved = _positive(item.get("reserved_qty", 0), "reserved_qty", True)
        usable = max(0, available - reserved)
        short = max(0, required - usable)
        lines.append({"item_id": item.get("item_id", "UNKNOWN"), "required_qty": required,
                      "usable_qty": usable, "shortage_qty": short,
                      "status": "READY" if short == 0 else "SHORTAGE"})
    ready = sum(x["status"] == "READY" for x in lines)
    return {"total_lines": len(lines), "ready_lines": ready, "blocked_lines": len(lines)-ready,
            "readiness_pct": round(100 * ready / len(lines), 1), "lines": lines,
            "status": "READY_FOR_REVIEW" if ready == len(lines) else "MATERIAL_GAPS_IDENTIFIED",
            "warning": "Readiness is a quantity check only; verify identity, condition, certification, location and reservation ownership."}
