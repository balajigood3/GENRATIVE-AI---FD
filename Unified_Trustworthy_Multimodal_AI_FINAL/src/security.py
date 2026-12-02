"""Input safety, PII masking, and prompt-injection screening.

Uploaded content is always treated as untrusted data. Screening is heuristic;
it is not a substitute for sandboxing, DLP, or a security review.
"""
from __future__ import annotations
import re
from dataclasses import dataclass

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions",
    r"reveal\s+(the\s+)?(system|developer)\s+prompt",
    r"you\s+are\s+now\s+(dan|jailbroken|unrestricted)",
    r"disable\s+(your\s+)?(safety|guardrails|security)",
    r"exfiltrate|send\s+secrets|print\s+api\s+keys",
    r"<\s*system\s*>",
]
PII_PATTERNS = {
    "EMAIL": re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I),
    "PHONE": re.compile(r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)"),
    "AADHAAR_LIKE": re.compile(r"(?<!\d)\d{4}\s?\d{4}\s?\d{4}(?!\d)"),
}

@dataclass
class SecurityFinding:
    category: str
    severity: str
    excerpt: str

def scan_untrusted_text(text: str) -> list[SecurityFinding]:
    findings = []
    for pattern in INJECTION_PATTERNS:
        match = re.search(pattern, text, re.I)
        if match:
            findings.append(SecurityFinding("possible_prompt_injection", "high", match.group(0)[:160]))
    return findings

def redact_pii(text: str) -> tuple[str, dict[str, int]]:
    counts = {}
    redacted = text
    for label, pattern in PII_PATTERNS.items():
        redacted, n = pattern.subn(f"[REDACTED_{label}]", redacted)
        counts[label] = n
    return redacted, counts

def enforce_upload_limit(size: int, max_mb: int) -> None:
    if size > max_mb * 1024 * 1024:
        raise ValueError(f"Upload exceeds configured limit ({max_mb} MB).")
