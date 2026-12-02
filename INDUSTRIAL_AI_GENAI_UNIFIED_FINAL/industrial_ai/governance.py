"""Phase 15: offline ESG governance, sustainability and audit evidence utilities."""
from __future__ import annotations
from datetime import datetime, timezone
from hashlib import sha256
from math import isfinite

def _num(v, name, minimum=None):
    try: x=float(v)
    except (TypeError,ValueError) as exc: raise ValueError(f"{name} must be numeric") from exc
    if not isfinite(x): raise ValueError(f"{name} must be finite")
    if minimum is not None and x < minimum: raise ValueError(f"{name} must be >= {minimum}")
    return x

def calculate_esg_kpi(name, numerator, denominator, unit, period, boundary, direction="lower_is_better"):
    n=_num(numerator,"numerator",0); d=_num(denominator,"denominator",0)
    if d == 0: raise ValueError("denominator must be > 0")
    if direction not in {"lower_is_better","higher_is_better","informational"}: raise ValueError("invalid direction")
    return {"kpi_name":str(name),"value":n/d,"unit":str(unit),"period":str(period),
            "organizational_boundary":str(boundary),"direction":direction,
            "numerator":n,"denominator":d,"status":"CALCULATED_INDICATOR",
            "caution":"Validate source systems, consolidation boundary, exclusions, restatements and methodology before external reporting."}

def calculate_scope_inventory(scope, activity_amount, emission_factor, activity_unit, factor_source, period, boundary):
    if scope not in {"Scope 1","Scope 2","Scope 3"}: raise ValueError("scope must be Scope 1, Scope 2 or Scope 3")
    amount=_num(activity_amount,"activity_amount",0); factor=_num(emission_factor,"emission_factor",0)
    kg=amount*factor
    return {"scope":scope,"activity_amount":amount,"activity_unit":str(activity_unit),
            "factor_kg_co2e_per_unit":factor,"factor_source":str(factor_source),
            "period":str(period),"boundary":str(boundary),"emissions_kg_co2e":kg,
            "emissions_t_co2e":kg/1000,"status":"INVENTORY_ESTIMATE",
            "caution":"Ensure factor geography, vintage, GWP basis, unit, market/location method and consolidation approach are documented. Avoid double counting across scopes."}

def assess_materiality(impact_score, financial_score, stakeholder_score=None, rationale=""):
    scores=[_num(impact_score,"impact_score",1),_num(financial_score,"financial_score",1)]
    if any(x>5 or int(x)!=x for x in scores): raise ValueError("impact and financial scores must be integers 1–5")
    stakeholder=None
    if stakeholder_score is not None:
        stakeholder=_num(stakeholder_score,"stakeholder_score",1)
        if stakeholder>5 or int(stakeholder)!=stakeholder: raise ValueError("stakeholder_score must be integer 1–5")
    impact,financial=map(int,scores)
    band="PRIORITY_MATERIALITY_REVIEW" if max(impact,financial)>=4 or impact*financial>=16 else "STANDARD_REVIEW"
    return {"impact_materiality_score":impact,"financial_materiality_score":financial,
            "stakeholder_input_score":stakeholder,"screening_band":band,"rationale":str(rationale),
            "status":"DRAFT_ASSESSMENT_REQUIRES_STAKEHOLDER_VALIDATION",
            "caution":"Illustrative scoring only; not a formal double-materiality assessment or assurance conclusion."}

def create_regulatory_obligation(reference, jurisdiction, topic, obligation, owner, due_date,
                                 applicability="REVIEW_REQUIRED", source_url_or_document=""):
    vals={"reference":reference,"jurisdiction":jurisdiction,"topic":topic,"obligation":obligation,"owner":owner,"due_date":due_date}
    missing=[k for k,v in vals.items() if not str(v).strip()]
    if missing: raise ValueError("Missing fields: "+", ".join(missing))
    if applicability not in {"APPLICABLE","NOT_APPLICABLE","REVIEW_REQUIRED"}: raise ValueError("invalid applicability")
    return {"obligation_id":"REG-OBLIGATION-DRAFT",**vals,"applicability":applicability,
            "source_reference":str(source_url_or_document),"created_at":datetime.now(timezone.utc).isoformat(),
            "status":"DRAFT_REQUIRES_LEGAL_OR_COMPLIANCE_REVIEW",
            "caution":"Confirm current law, effective date, jurisdiction, facility scope, amendments and authoritative source with qualified counsel/compliance owner."}

def create_evidence_record(content: bytes, filename, evidence_type, source_system, period,
                           owner, confidentiality="INTERNAL", related_requirement=""):
    if not isinstance(content,(bytes,bytearray)) or len(content)==0: raise ValueError("evidence content must be non-empty bytes")
    fields={"filename":filename,"evidence_type":evidence_type,"source_system":source_system,"period":period,"owner":owner}
    missing=[k for k,v in fields.items() if not str(v).strip()]
    if missing: raise ValueError("Missing fields: "+", ".join(missing))
    if confidentiality not in {"PUBLIC","INTERNAL","CONFIDENTIAL","RESTRICTED"}: raise ValueError("invalid confidentiality")
    return {"evidence_id":"ESG-EVIDENCE-DRAFT","filename":str(filename),"evidence_type":str(evidence_type),
            "source_system":str(source_system),"period":str(period),"owner":str(owner),
            "confidentiality":confidentiality,"related_requirement":str(related_requirement),
            "sha256":sha256(bytes(content)).hexdigest(),"size_bytes":len(content),
            "created_at":datetime.now(timezone.utc).isoformat(),"status":"HASHED_METADATA_RECORD",
            "caution":"Hash supports integrity checking only; it does not prove source authenticity, approval, completeness or retention compliance. Store the source file in an approved repository."}

def create_audit_finding(finding, criterion, evidence_ids, owner, due_date, severity="Medium"):
    if severity not in {"Low","Medium","High","Critical"}: raise ValueError("invalid severity")
    vals={"finding":finding,"criterion":criterion,"owner":owner,"due_date":due_date}
    missing=[k for k,v in vals.items() if not str(v).strip()]
    if missing: raise ValueError("Missing fields: "+", ".join(missing))
    if not isinstance(evidence_ids,(list,tuple)) or len(evidence_ids)==0 or not all(str(x).strip() for x in evidence_ids):
        raise ValueError("evidence_ids must be a list of non-empty identifiers")
    return {"finding_id":"ESG-AUDIT-FINDING-DRAFT",**vals,"evidence_ids":[str(x) for x in evidence_ids],
            "severity":severity,"status":"OPEN_DRAFT","created_at":datetime.now(timezone.utc).isoformat(),
            "required_follow_up":["root cause analysis","corrective action owner and due date","objective evidence","effectiveness verification","authorized closure"],
            "caution":"Finding classification and closure require an authorized auditor and applicable audit procedure."}

def track_sustainability_initiative(name, baseline_value, target_value, current_value, unit,
                                    baseline_period, target_period, investment_cost=0,
                                    annual_savings=0, annual_avoided_tco2e=0):
    base=_num(baseline_value,"baseline_value",0); target=_num(target_value,"target_value",0)
    current=_num(current_value,"current_value",0); cost=_num(investment_cost,"investment_cost",0)
    savings=_num(annual_savings,"annual_savings",0); avoided=_num(annual_avoided_tco2e,"annual_avoided_tco2e",0)
    if target_period.strip()=="" or baseline_period.strip()=="": raise ValueError("periods are required")
    improvement=None if base==0 else (base-current)/abs(base)*100
    payback=None if savings<=0 else cost/savings
    return {"initiative":str(name),"baseline_value":base,"target_value":target,"current_value":current,
            "unit":str(unit),"baseline_period":str(baseline_period),"target_period":str(target_period),
            "improvement_percent_vs_baseline":improvement,"target_gap":target-current,
            "investment_cost":cost,"annual_savings":savings,"simple_payback_years":payback,
            "annual_avoided_tco2e_estimate":avoided,"status":"MANAGEMENT_TRACKING_ESTIMATE",
            "caution":"Check whether higher or lower is better for this metric; savings and avoided emissions require an approved baseline and measurement/verification plan."}

def create_management_review_record(period, chair, attendees, decisions, risks, actions):
    vals={"period":period,"chair":chair}
    missing=[k for k,v in vals.items() if not str(v).strip()]
    if missing: raise ValueError("Missing fields: "+", ".join(missing))
    if not isinstance(attendees,(list,tuple)) or not attendees: raise ValueError("attendees must be a non-empty list")
    if not isinstance(actions,(list,tuple)): raise ValueError("actions must be a list")
    return {"review_id":"ESG-MANAGEMENT-REVIEW-DRAFT","period":str(period),"chair":str(chair),
            "attendees":[str(x) for x in attendees],"decisions":str(decisions),"risks":str(risks),
            "actions":[str(x) for x in actions],"created_at":datetime.now(timezone.utc).isoformat(),
            "status":"DRAFT_REQUIRES_MANAGEMENT_APPROVAL"}
