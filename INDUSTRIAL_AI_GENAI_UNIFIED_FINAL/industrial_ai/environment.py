"""Phase 14: offline environmental and emissions intelligence utilities.

Calculations are screening aids. Use site-approved factors, permits, methods,
meter data and competent environmental review before regulatory reporting.
"""
from __future__ import annotations
from datetime import datetime, timezone
from math import isfinite

def _finite(value, name):
    try: x = float(value)
    except (TypeError, ValueError) as exc: raise ValueError(f"{name} must be numeric") from exc
    if not isfinite(x): raise ValueError(f"{name} must be finite")
    return x

def _nonnegative(value, name):
    x = _finite(value, name)
    if x < 0: raise ValueError(f"{name} must be >= 0")
    return x

def calculate_emissions(mass_flow_kg_h, concentration_mg_nm3, operating_hours,
                        pollutant="unspecified", permit_limit_mg_nm3=None):
    """Estimate emitted mass from concentration and normalized dry gas flow."""
    flow = _nonnegative(mass_flow_kg_h, "mass_flow_kg_h")
    concentration = _nonnegative(concentration_mg_nm3, "concentration_mg_nm3")
    hours = _nonnegative(operating_hours, "operating_hours")
    # mg/Nm3 * kg/h / 1,000,000 mg/kg = kg pollutant/h
    rate = concentration * flow / 1_000_000
    result = {"pollutant": str(pollutant), "emission_rate_kg_h": rate,
              "estimated_mass_kg": rate * hours, "operating_hours": hours,
              "status": "SCREENING_ESTIMATE",
              "basis": "Requires representative normalized dry gas flow and concentration at matching conditions."}
    if permit_limit_mg_nm3 is not None:
        limit = _nonnegative(permit_limit_mg_nm3, "permit_limit_mg_nm3")
        result.update({"permit_limit_mg_nm3": limit,
                       "concentration_screen": "ABOVE_ENTERED_LIMIT" if concentration > limit else "WITHIN_ENTERED_LIMIT"})
    result["caution"] = "Not a certified CEMS calculation or compliance determination; verify units, reference oxygen, moisture, temperature, pressure, averaging period and permit method."
    return result

def calculate_ghg_activity(activity_amount, emission_factor_kg_co2e_per_unit,
                           activity_unit="unit", factor_source="user-supplied"):
    amount = _nonnegative(activity_amount, "activity_amount")
    factor = _nonnegative(emission_factor_kg_co2e_per_unit, "emission_factor")
    kg = amount * factor
    return {"activity_amount": amount, "activity_unit": str(activity_unit),
            "emission_factor_kg_co2e_per_unit": factor, "factor_source": str(factor_source),
            "emissions_kg_co2e": kg, "emissions_t_co2e": kg / 1000,
            "status": "FACTOR_BASED_ESTIMATE",
            "caution": "Use applicable reporting-boundary, scope, GWP assessment, factor vintage and assurance rules. Do not mix incompatible factor units."}

def calculate_water_intensity(water_m3, production_tonnes):
    water = _nonnegative(water_m3, "water_m3")
    production = _nonnegative(production_tonnes, "production_tonnes")
    if production == 0: raise ValueError("production_tonnes must be > 0")
    return {"water_m3": water, "production_tonnes": production,
            "water_intensity_m3_per_tonne": water / production,
            "status": "INTENSITY_INDICATOR",
            "caution": "Compare equivalent products, boundaries, reuse/recycle definitions and operating periods."}

def assess_effluent_sample(sample, limits, sample_id="SAMPLE-DRAFT"):
    """Compare explicitly entered sample values with explicitly entered permit limits."""
    if not isinstance(sample, dict) or not isinstance(limits, dict) or not sample:
        raise ValueError("sample and limits must be non-empty mappings")
    checks = []
    for parameter, value in sample.items():
        if parameter not in limits: continue
        measured = _nonnegative(value, f"sample.{parameter}")
        limit = _nonnegative(limits[parameter], f"limits.{parameter}")
        checks.append({"parameter": str(parameter), "measured": measured, "entered_limit": limit,
                       "screen": "ABOVE_ENTERED_LIMIT" if measured > limit else "WITHIN_ENTERED_LIMIT"})
    if not checks: raise ValueError("No sample parameters match supplied limits")
    exceed = [c["parameter"] for c in checks if c["screen"] == "ABOVE_ENTERED_LIMIT"]
    return {"sample_id": str(sample_id), "checks": checks,
            "overall_screen": "REVIEW_EXCEEDANCE" if exceed else "NO_ENTERED_LIMIT_EXCEEDANCE",
            "exceedance_parameters": exceed, "status": "SCREENING_ONLY",
            "caution": "Not a laboratory validation or legal compliance conclusion; check sampling, preservation, analytical method, units and permit averaging rules."}

def waste_manifest_record(record):
    required = ("waste_id", "waste_description", "classification_reference", "quantity", "unit", "storage_location", "handler")
    missing = [k for k in required if not str(record.get(k, "")).strip()]
    if missing: raise ValueError("Missing required fields: " + ", ".join(missing))
    quantity = _nonnegative(record["quantity"], "quantity")
    return {**{k: record[k] for k in required}, "quantity": quantity,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "status": "DRAFT_REQUIRES_AUTHORIZED_CLASSIFICATION_AND_MANIFEST",
            "caution": "Waste classification, compatibility, packaging, labeling, transporter and disposal route require applicable law and authorized review."}

def environmental_incident_screen(observation, severity, likelihood, controls_verified=False):
    if not str(observation).strip(): raise ValueError("observation is required")
    if severity not in range(1, 6) or likelihood not in range(1, 6):
        raise ValueError("severity and likelihood must be integers from 1 to 5")
    score = int(severity) * int(likelihood)
    band = "HIGH_REVIEW" if score >= 15 else "MEDIUM_REVIEW" if score >= 6 else "LOW_REVIEW"
    return {"observation": str(observation), "severity": int(severity), "likelihood": int(likelihood),
            "screening_score": score, "screening_band": band, "controls_verified": bool(controls_verified),
            "status": "HUMAN_ENVIRONMENTAL_REVIEW_REQUIRED",
            "caution": "Illustrative prioritization only; use site risk matrix, incident command and applicable notification/escalation procedures."}

def create_environmental_audit_action(finding, requirement_reference, owner, due_date):
    fields = {"finding": finding, "requirement_reference": requirement_reference, "owner": owner, "due_date": due_date}
    missing = [k for k, v in fields.items() if not str(v).strip()]
    if missing: raise ValueError("Missing fields: " + ", ".join(missing))
    return {"action_id": "ENV-ACTION-DRAFT", **fields, "created_at": datetime.now(timezone.utc).isoformat(),
            "status": "DRAFT_OPEN", "evidence_required": ["source record", "measurement/calibration evidence", "approved procedure revision", "effectiveness verification"],
            "caution": "Does not establish legal compliance or close an audit finding; authorized auditor/owner approval required."}
