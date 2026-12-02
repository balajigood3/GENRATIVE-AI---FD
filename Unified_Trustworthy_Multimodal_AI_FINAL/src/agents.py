"""Bounded deterministic agent workflow. No arbitrary shell or network tools."""
from __future__ import annotations
from security import scan_untrusted_text, redact_pii
from rag import answer_with_correction

class AnalysisAgent:
    def __init__(self, store, memory):
        self.store, self.memory = store, memory
    def run(self, query: str, documents: list[dict]) -> dict:
        findings=[]
        for doc in documents:
            findings.extend(scan_untrusted_text(doc.get("text","")))
        safe_query, pii_counts = redact_pii(query)
        rag = answer_with_correction(safe_query, self.store)
        memory_id = self.memory.remember("analysis", safe_query, rag["answer"])
        return {
            "answer":rag["answer"], "evidence":rag["evidence"],
            "confidence":rag["confidence"], "grounded":rag["grounded"],
            "correction_rounds":rag["correction_rounds"],
            "security_findings":[f.__dict__ for f in findings],
            "pii_redaction_counts":pii_counts, "memory_id":memory_id,
            "steps":["Input safety scan","PII minimization","Evidence retrieval",
                     "Evidence-grounded answer","Grounding check and correction","Audit event"]
        }
