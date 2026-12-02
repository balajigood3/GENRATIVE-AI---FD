"""Heuristic contradiction and claim support signals; not a truth oracle."""
import re
NEGATIONS={"not","no","never","false","failed","without","cannot","isn't","doesn't"}
def inspect_claims(chunks: list[dict]) -> list[dict]:
    findings=[]
    for i,a in enumerate(chunks):
        wa=set(re.findall(r"\b[\w'-]{3,}\b",a.get("text","").lower()))
        for b in chunks[i+1:]:
            wb=set(re.findall(r"\b[\w'-]{3,}\b",b.get("text","").lower()))
            if not wa or not wb: continue
            common=wa&wb
            if len(common)<5: continue
            na=bool(wa&NEGATIONS); nb=bool(wb&NEGATIONS)
            if na != nb and len(common)>=7:
                findings.append({"type":"possible_contradiction","source_a":a.get("source"),
                  "source_b":b.get("source"),"shared_terms":sorted(common)[:12],
                  "note":"Similar vocabulary with differing negation signals; manual review required."})
    return findings
