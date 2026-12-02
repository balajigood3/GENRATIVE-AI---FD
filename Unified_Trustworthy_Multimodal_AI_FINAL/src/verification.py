"""Output quality checks and reproducible evaluation hooks."""
from rag import tokens

def verify_answer(answer: str, evidence: list[dict]) -> dict:
    if not answer.strip():
        return {"passed":False,"reason":"empty_answer","evidence_overlap":0.0}
    ev=set(tokens(" ".join(x.get("text","") for x in evidence)))
    ans=set(tokens(answer))
    overlap=len(ans & ev)/(len(ans) or 1)
    return {"passed":bool(evidence) and overlap >= 0.12,
            "reason":"lexical_evidence_overlap_heuristic",
            "evidence_overlap":round(overlap,3),
            "warning":"Heuristic only; not formal verification or factual truth proof."}
