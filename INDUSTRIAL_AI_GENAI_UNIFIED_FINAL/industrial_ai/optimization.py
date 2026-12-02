"""Phase 6: advisory process, energy, utility and production optimization.

All limits/targets are supplied by the user from approved site/OEM documents.
No control commands are issued by this module.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import math


@dataclass
class OptimizationResult:
    status: str
    metrics: dict[str, float]
    recommendations: list[dict[str, Any]]
    warnings: list[str]


def _num(data: dict, key: str, default=None):
    value = data.get(key, default)
    if value is None or value == "":
        return None
    try:
        value = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{key} must be numeric")
    if not math.isfinite(value):
        raise ValueError(f"{key} must be finite")
    return value


def validate_operating_envelope(reading: dict, envelope: dict) -> dict:
    """Classify one measured value against explicitly supplied approved limits."""
    value = _num(reading, "value")
    required = ("min_limit", "normal_low", "normal_high", "max_limit")
    if value is None or any(envelope.get(k) is None for k in required):
        return {"status": "UNCONFIGURED", "value": value, "message": "Approved operating envelope incomplete"}
    lo, nlo, nhi, hi = (_num(envelope, k) for k in required)
    if not lo <= nlo <= nhi <= hi:
        raise ValueError("Envelope must satisfy min_limit <= normal_low <= normal_high <= max_limit")
    if value < lo or value > hi:
        status = "OUTSIDE_ALLOWABLE_LIMIT"
    elif value < nlo or value > nhi:
        status = "OUTSIDE_NORMAL_ENVELOPE"
    else:
        status = "NORMAL"
    return {"status": status, "value": value, "unit": envelope.get("unit", ""),
            "normal_low": nlo, "normal_high": nhi, "min_limit": lo, "max_limit": hi,
            "persistence_seconds": envelope.get("persistence_seconds"),
            "message": "Advisory classification only; duration logic requires timestamped samples."}


def calculate_energy_kpis(data: dict) -> dict:
    """Calculate auditable energy KPIs from measured inputs, with explicit units."""
    energy = _num(data, "energy_kwh")
    production = _num(data, "production_tonnes")
    fuel = _num(data, "fuel_energy_kwh")
    useful = _num(data, "useful_energy_kwh")
    runtime = _num(data, "runtime_hours")
    if energy is None or production is None or energy < 0 or production <= 0:
        raise ValueError("Provide energy_kwh >= 0 and production_tonnes > 0")
    out = {"specific_energy_kwh_per_tonne": energy / production}
    if fuel is not None and useful is not None:
        if fuel <= 0 or useful < 0:
            raise ValueError("fuel_energy_kwh must be > 0 and useful_energy_kwh >= 0")
        out["energy_efficiency_pct"] = useful / fuel * 100.0
    if runtime is not None:
        if runtime <= 0:
            raise ValueError("runtime_hours must be > 0")
        out["average_power_kw"] = energy / runtime
    return out


def estimate_production_loss(data: dict) -> dict:
    """Estimate lost production from verified rate and downtime inputs."""
    rate = _num(data, "design_rate_tph")
    actual = _num(data, "actual_rate_tph")
    downtime = _num(data, "downtime_hours")
    if rate is None or actual is None or downtime is None or rate <= 0 or actual < 0 or downtime < 0:
        raise ValueError("Valid design_rate_tph > 0, actual_rate_tph >= 0 and downtime_hours >= 0 required")
    return {"rate_shortfall_tph": max(rate - actual, 0.0),
            "estimated_rate_loss_tonnes": max(rate - actual, 0.0) * downtime,
            "assumption": "Constant design and actual rates over entered downtime; verify against historian and production accounting."}


def what_if_energy_scenario(data: dict) -> dict:
    """Scenario calculator; does not claim the proposed change is achievable or safe."""
    baseline = _num(data, "baseline_energy_kwh")
    reduction = _num(data, "assumed_reduction_pct")
    cost = _num(data, "energy_cost_per_kwh", 0.0)
    if baseline is None or reduction is None or baseline < 0 or not 0 <= reduction <= 100 or cost is None or cost < 0:
        raise ValueError("Baseline >= 0, assumed reduction 0..100%, and cost >= 0 required")
    saved = baseline * reduction / 100.0
    return {"baseline_energy_kwh": baseline, "scenario_energy_kwh": baseline - saved,
            "estimated_saving_kwh": saved, "estimated_cost_saving": saved * cost,
            "assumed_reduction_pct": reduction,
            "status": "SCENARIO_ONLY_REQUIRES_ENGINEERING_VALIDATION"}


def build_recommendations(kpis: dict, envelope_status: str | None = None) -> list[dict]:
    """Return bounded decision-support recommendations, never direct control actions."""
    recs = []
    if envelope_status == "OUTSIDE_ALLOWABLE_LIMIT":
        recs.append({"priority": "CRITICAL_REVIEW", "action": "Follow the current site-approved abnormal/emergency operating procedure and notify the authorized control-room supervisor.", "approval": "Immediate authorized human response required"})
    elif envelope_status == "OUTSIDE_NORMAL_ENVELOPE":
        recs.append({"priority": "INVESTIGATE", "action": "Check trend, instrument quality, operating mode and approved operating envelope; compare with current SOP.", "approval": "Operator/engineer review"})
    if "specific_energy_kwh_per_tonne" in kpis:
        recs.append({"priority": "ANALYZE", "action": "Benchmark specific energy against a like-for-like approved baseline by product, load and ambient conditions.", "approval": "Energy/process engineer approval before changes"})
    return recs


def analyze_optimization(inputs: dict, envelope: dict | None = None) -> OptimizationResult:
    metrics = calculate_energy_kpis(inputs)
    warnings = ["Advisory decision support only; no PLC/DCS/SIS/ESD write access.",
                "Targets and envelopes must come from current site-approved/OEM documents."]
    env_status = None
    if envelope:
        env = validate_operating_envelope({"value": inputs.get("process_value")}, envelope)
        env_status = env["status"]
        metrics["process_envelope_status"] = env_status
    recommendations = build_recommendations(metrics, env_status)
    return OptimizationResult("ADVISORY", metrics, recommendations, warnings)
