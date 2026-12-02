"""Phase 16: enterprise digital operations and governed workflow decision support."""
from __future__ import annotations
from datetime import datetime, timezone, date
from math import isfinite

def _number(value, name, minimum=None):
    try: x=float(value)
    except (TypeError,ValueError) as exc: raise ValueError(f"{name} must be numeric") from exc
    if not isfinite(x): raise ValueError(f"{name} must be finite")
    if minimum is not None and x < minimum: raise ValueError(f"{name} must be >= {minimum}")
    return x

def validate_site_snapshot(snapshot):
    required=("site_id","site_name","period","production","energy_mwh","water_m3","emissions_tco2e","availability_pct","safety_events","open_critical_actions")
    missing=[k for k in required if k not in snapshot or snapshot[k] is None or str(snapshot[k]).strip()==""]
    if missing: raise ValueError("Missing site fields: "+", ".join(missing))
    out=dict(snapshot)
    for k in ("production","energy_mwh","water_m3","emissions_tco2e","safety_events","open_critical_actions"):
        out[k]=_number(snapshot[k],k,0)
    out["availability_pct"]=_number(snapshot["availability_pct"],"availability_pct",0)
    if out["availability_pct"]>100: raise ValueError("availability_pct must be <= 100")
    if out["production"]<=0: raise ValueError("production must be > 0")
    out["energy_intensity_mwh_per_unit"]=out["energy_mwh"]/out["production"]
    out["water_intensity_m3_per_unit"]=out["water_m3"]/out["production"]
    out["emissions_intensity_tco2e_per_unit"]=out["emissions_tco2e"]/out["production"]
    out["status"]="SITE_REPORTED_DATA_NOT_INDEPENDENTLY_VERIFIED"
    return out

def enterprise_rollup(snapshots):
    if not isinstance(snapshots,(list,tuple)) or not snapshots: raise ValueError("At least one site snapshot is required")
    sites=[validate_site_snapshot(s) for s in snapshots]
    ids=[s["site_id"] for s in sites]
    if len(ids)!=len(set(ids)): raise ValueError("site_id values must be unique")
    production=sum(s["production"] for s in sites)
    totals={k:sum(s[k] for s in sites) for k in ("energy_mwh","water_m3","emissions_tco2e","safety_events","open_critical_actions")}
    return {"site_count":len(sites),"periods":sorted(set(str(s["period"]) for s in sites)),
            "sites":sites,"totals":totals,"production":production,
            "weighted_energy_intensity":totals["energy_mwh"]/production,
            "weighted_water_intensity":totals["water_m3"]/production,
            "weighted_emissions_intensity":totals["emissions_tco2e"]/production,
            "average_availability_pct":sum(s["availability_pct"] for s in sites)/len(sites),
            "status":"CONSOLIDATED_REPORTED_DATA_REQUIRES_RECONCILIATION",
            "caution":"Only aggregate comparable periods, boundaries, units and definitions. Site data is user-entered and not independently validated."}

def benchmark_sites(snapshots, metric, lower_is_better=True):
    if metric not in {"energy_intensity_mwh_per_unit","water_intensity_m3_per_unit","emissions_intensity_tco2e_per_unit","availability_pct"}:
        raise ValueError("Unsupported benchmark metric")
    sites=[validate_site_snapshot(s) for s in snapshots]
    ordered=sorted(sites,key=lambda s:s[metric],reverse=not lower_is_better)
    return {"metric":metric,"direction":"lower_is_better" if lower_is_better else "higher_is_better",
            "ranking":[{"rank":i+1,"site_id":s["site_id"],"site_name":s["site_name"],"value":s[metric],"period":s["period"]} for i,s in enumerate(ordered)],
            "caution":"Benchmark only comparable sites and periods with consistent boundaries, production mix, data quality and normalization."}

def score_strategic_scenario(name, expected_benefit, implementation_cost, risk_score,
                             strategic_alignment, confidence_pct=50, time_to_value_months=12):
    benefit=_number(expected_benefit,"expected_benefit",0)
    cost=_number(implementation_cost,"implementation_cost",0)
    risk=_number(risk_score,"risk_score",1)
    alignment=_number(strategic_alignment,"strategic_alignment",1)
    confidence=_number(confidence_pct,"confidence_pct",0)
    months=_number(time_to_value_months,"time_to_value_months",0)
    if risk>5 or int(risk)!=risk or alignment>5 or int(alignment)!=alignment: raise ValueError("risk_score and strategic_alignment must be integers 1–5")
    if confidence>100: raise ValueError("confidence_pct must be <= 100")
    if months<=0: raise ValueError("time_to_value_months must be > 0")
    net=benefit-cost
    # Transparent heuristic, not a financial valuation or autonomous selection.
    score=(max(-100.0,min(100.0,net/(cost if cost else max(benefit,1))*100))*0.35
           + alignment*10*0.35 + (6-risk)*10*0.20 + confidence*0.10 - min(months,60)*0.10)
    return {"scenario_name":str(name),"expected_benefit":benefit,"implementation_cost":cost,
            "net_benefit_before_risk":net,"risk_score_1_to_5":int(risk),
            "strategic_alignment_1_to_5":int(alignment),"confidence_pct":confidence,
            "time_to_value_months":months,"heuristic_priority_score":round(score,2),
            "status":"DECISION_SUPPORT_ONLY","caution":"Heuristic ranking is not an NPV/IRR calculation, investment recommendation or approval. Validate assumptions, risk appetite, cash flows and alternatives."}

def create_enterprise_action(title, description, site_id, owner, due_date, priority="Medium", source_reference=""):
    vals={"title":title,"description":description,"site_id":site_id,"owner":owner,"due_date":due_date}
    missing=[k for k,v in vals.items() if not str(v).strip()]
    if missing: raise ValueError("Missing fields: "+", ".join(missing))
    if priority not in {"Low","Medium","High","Critical"}: raise ValueError("Invalid priority")
    try: date.fromisoformat(str(due_date))
    except ValueError as exc: raise ValueError("due_date must be YYYY-MM-DD") from exc
    return {"action_id":"ENT-ACTION-DRAFT","title":str(title),"description":str(description),
            "site_id":str(site_id),"owner":str(owner),"due_date":str(due_date),"priority":priority,
            "source_reference":str(source_reference),"status":"Draft",
            "created_at":datetime.now(timezone.utc).isoformat(),
            "caution":"Draft only; assign accountable owner and approve through site governance before execution."}

WORKFLOW_TRANSITIONS={
    "Draft":{"Submitted"},
    "Submitted":{"Approved","Rejected"},
    "Approved":{"In Progress","Cancelled"},
    "In Progress":{"Completed","Blocked"},
    "Blocked":{"In Progress","Cancelled"},
    "Completed":{"Closed","Reopened"},
    "Reopened":{"In Progress","Cancelled"},
    "Rejected":set(),"Closed":set(),"Cancelled":set()
}
ROLE_PERMISSIONS={
    "Initiator":{"Submitted"},
    "Approver":{"Approved","Rejected"},
    "Owner":{"In Progress","Completed","Blocked","Reopened"},
    "Governance Admin":{"Cancelled","Closed","Reopened","In Progress"}
}
def transition_workflow(current_status, new_status, actor_role, actor, reason=""):
    if current_status not in WORKFLOW_TRANSITIONS: raise ValueError("Unknown current status")
    if new_status not in WORKFLOW_TRANSITIONS[current_status]: raise ValueError(f"Transition {current_status} -> {new_status} is not allowed")
    if new_status not in ROLE_PERMISSIONS.get(actor_role,set()): raise PermissionError(f"Role {actor_role} cannot perform transition to {new_status}")
    if not str(actor).strip(): raise ValueError("actor is required")
    if new_status in {"Rejected","Blocked","Cancelled","Reopened"} and not str(reason).strip():
        raise ValueError(f"reason is required for {new_status}")
    return {"from_status":current_status,"to_status":new_status,"actor_role":actor_role,
            "actor":str(actor),"reason":str(reason),"timestamp":datetime.now(timezone.utc).isoformat(),
            "status":"TRANSITION_PROPOSAL_REQUIRES_PERSISTENT_AUDIT"}

def prioritize_action(priority, due_date, status="Open", today=None):
    if priority not in {"Low","Medium","High","Critical"}: raise ValueError("Invalid priority")
    try: due=date.fromisoformat(str(due_date))
    except ValueError as exc: raise ValueError("due_date must be YYYY-MM-DD") from exc
    today=today or date.today()
    days=(due-today).days
    if status in {"Closed","Completed","Cancelled"}: band="NOT_OPEN"
    elif days<0: band="OVERDUE"
    elif priority=="Critical" or (priority=="High" and days<=2): band="URGENT"
    elif days<=7: band="DUE_SOON"
    else: band="ON_TRACK"
    return {"priority":priority,"due_date":str(due_date),"days_to_due":days,"status":status,"attention_band":band}

def executive_brief(rollup, top_risks=None, strategic_decisions=None):
    if not isinstance(rollup,dict) or "totals" not in rollup: raise ValueError("valid enterprise rollup required")
    risks=list(top_risks or [])
    decisions=list(strategic_decisions or [])
    return {"periods":rollup.get("periods",[]),"site_count":rollup.get("site_count"),
            "production":rollup.get("production"),"enterprise_totals":rollup["totals"],
            "weighted_energy_intensity":rollup.get("weighted_energy_intensity"),
            "weighted_water_intensity":rollup.get("weighted_water_intensity"),
            "weighted_emissions_intensity":rollup.get("weighted_emissions_intensity"),
            "average_availability_pct":rollup.get("average_availability_pct"),
            "top_risks":risks,"decisions_requiring_executive_review":decisions,
            "generated_at":datetime.now(timezone.utc).isoformat(),
            "status":"EXECUTIVE_BRIEF_DRAFT",
            "caution":"Management briefing from reported inputs; reconcile source systems, definitions, periods and approvals before executive or external use."}
