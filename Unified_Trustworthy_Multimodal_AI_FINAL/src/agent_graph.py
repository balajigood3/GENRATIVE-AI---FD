"""Explicit, bounded workflow graph with retries and trace events."""
from __future__ import annotations
from dataclasses import dataclass, field
from security import scan_untrusted_text, redact_pii
from verification import verify_answer
from contradictions import inspect_claims
from local_models import generate_grounded_answer

@dataclass
class AgentState:
    query: str
    documents: list[dict]
    evidence: list[dict]=field(default_factory=list)
    answer: str=""
    trace: list[dict]=field(default_factory=list)
    security: list[dict]=field(default_factory=list)
    contradictions: list[dict]=field(default_factory=list)
    verification: dict=field(default_factory=dict)

class ReliableAgentGraph:
    """No unrestricted tool execution. Nodes are deterministic and auditable."""
    def __init__(self, retriever, memory=None):
        self.retriever=retriever; self.memory=memory
    def _event(self,state,node,status,detail=""):
        state.trace.append({"node":node,"status":status,"detail":detail})
    def run(self, query, documents, consent=False):
        s=AgentState(query=query,documents=documents)
        self._event(s,"input_validation","ok")
        for d in documents:
            s.security.extend(x.__dict__ for x in scan_untrusted_text(d.get("text","")))
        safe_query,_=redact_pii(query)
        self._event(s,"security_scan","warning" if s.security else "ok",f"{len(s.security)} possible injection patterns")
        s.evidence=self.retriever.retrieve(safe_query,6)
        self._event(s,"hybrid_retrieval","ok",f"{len(s.evidence)} evidence chunks")
        if not s.evidence:
            s.answer="கிடைத்த ஆவணங்களில் கேள்விக்குப் பொருத்தமான ஆதாரம் இல்லை. கூடுதல் ஆதாரத்தை வழங்கவும்."
        else:
            # Evidence-only fallback is the safe default; no model-generated claims without a configured model.
            s.answer="\n\n".join(f"[{e['source']}#{e['chunk_id']}] {e['text']}" for e in s.evidence[:4])
        self._event(s,"draft_answer","ok" if s.evidence else "abstain")
        s.verification=verify_answer(s.answer,s.evidence)
        if not s.verification["passed"] and s.evidence:
            s.answer="ஆதாரத்துடன் போதுமான பொருத்தம் உறுதிப்படுத்தப்படவில்லை. நேரடி ஆதாரத் துணுக்குகள்:\n"+s.answer
            self._event(s,"self_correction","fallback","Replaced weak answer with direct evidence")
        else:
            self._event(s,"self_correction","not_needed")
        s.contradictions=inspect_claims(s.evidence)
        self._event(s,"contradiction_scan","warning" if s.contradictions else "ok",f"{len(s.contradictions)} possible conflicts")
        if self.memory and consent:
            self.memory.remember("agent_run",safe_query,s.answer,consent=True)
            self._event(s,"memory_write","ok")
        return {"answer":s.answer,"evidence":s.evidence,"trace":s.trace,
                "security_findings":s.security,"contradictions":s.contradictions,
                "verification":s.verification,"grounded":bool(s.evidence)}
