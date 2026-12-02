"""Structured root-cause-analysis helpers; hypotheses are not confirmed facts."""

def five_whys(problem, why_answers):
    chain = []
    previous = problem.strip()
    for i in range(5):
        answer = (why_answers[i] if i < len(why_answers) else "").strip()
        chain.append({"level": i + 1, "question": f"Why {previous}?",
                      "answer": answer or "Not established – investigation required"})
        if answer:
            previous = answer
    return {"method": "5-Why", "problem": problem, "chain": chain,
            "status": "HYPOTHESIS_UNTIL_EVIDENCE_VERIFIED"}

def fishbone(problem, categories=None):
    categories = categories or {
        "People": [], "Method": [], "Machine": [],
        "Material": [], "Measurement": [], "Environment": []
    }
    return {
        "method": "Fishbone / Ishikawa",
        "problem": problem,
        "branches": {k: list(v) for k, v in categories.items()},
        "status": "POTENTIAL_CAUSES_NOT_CONFIRMED"
    }

def fault_tree(top_event, events=None, gate="OR"):
    if gate not in {"OR", "AND"}:
        raise ValueError("Gate must be OR or AND")
    return {
        "method": "Fault Tree Analysis",
        "top_event": top_event,
        "gate": gate,
        "basic_events": list(events or []),
        "status": "QUALITATIVE_SCREENING_ONLY"
    }

def build_case_report(problem, equipment_id, symptoms, evidence, safety_checks,
                      five_why_answers=None, fishbone_categories=None,
                      fault_events=None, fault_gate="OR"):
    return {
        "equipment_id": equipment_id,
        "problem_statement": problem,
        "symptoms": symptoms,
        "evidence": evidence,
        "five_whys": five_whys(problem, five_why_answers or []),
        "fishbone": fishbone(problem, fishbone_categories),
        "fault_tree": fault_tree(problem, fault_events, fault_gate),
        "safety_verification": safety_checks,
        "conclusion": "No root cause is confirmed unless supported by verified evidence.",
        "approval_required": True
    }
