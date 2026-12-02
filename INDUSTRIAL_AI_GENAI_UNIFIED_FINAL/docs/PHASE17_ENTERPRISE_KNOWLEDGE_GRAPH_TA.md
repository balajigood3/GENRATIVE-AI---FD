# Phase 17 – Enterprise Knowledge Graph, Decision Lineage & Organizational Memory
# நிறுவன அறிவு வரைபடம், முடிவு தடமறிதல் மற்றும் நிறுவன நினைவகம்

## Scope / செயல்பாட்டு வரம்பு
- Cross-domain entity registry: plant, department, equipment, instrument, process, alarm, work order, incident, risk, control, supplier, material, KPI, decision, action, regulation and evidence.
- Typed relationships with explicit source references, confidence, and temporal validity.
- SQLite graph persistence, filtered entity search and bounded neighborhood traversal.
- Evidence provenance with SHA-256 integrity metadata.
- Decision records with rationale, alternatives, evidence identifiers and residual risks.
- Lineage event history for entity, relationship, evidence and decision proposals.
- Tamil + English Streamlit interface and JSON graph export.

## Tamil quick guide / தமிழ் வழிகாட்டி
1. **Entity Registry:** Plant, equipment, instrument, process, alarm, work order, incident, risk, control மற்றும் document போன்ற entities உருவாக்கவும்.
2. **Relationship Builder:** இரண்டு registered entities இடையே CONTAINS, AFFECTS, CAUSED_BY, MITIGATES, REFERENCES போன்ற தொடர்புகளை evidence reference உடன் பதிவு செய்யவும்.
3. **Graph Explorer:** root entity தேர்வு செய்து 1–5 traversal depth மற்றும் direction அடிப்படையில் தொடர்புடைய nodes/edges பார்க்கவும்.
4. **Evidence Provenance:** ஆதாரக் கோப்பை upload செய்து SHA-256 hash, source system, owner, period மற்றும் classification பதிவு செய்யவும்.
5. **Decision Lineage:** தீர்மானம், காரணம், மாற்று வழிகள், evidence IDs மற்றும் மீதமுள்ள அபாயங்களை பதிவு செய்யவும்.
6. **Organizational Memory:** curated entities மற்றும் அவற்றின் source references, temporal validity, lineage history ஆகியவற்றை தேடவும்.

## Temporal and provenance model
- `valid_from` and `valid_to` represent asserted valid-time boundaries; blank means unspecified, not timeless truth.
- New facts should be appended with explicit source evidence and supersession relationships; do not silently rewrite historical claims.
- Confidence is an operator-entered evidence quality indicator, not model probability.
- SHA-256 detects byte-level changes only; it does not establish source authenticity, approval or legal admissibility.
- Entity and relationship proposals require steward/engineering review before being treated as authoritative.

## Limitations and governance
This is a lightweight local SQLite graph store, not a distributed graph database, semantic ontology reasoner, automated causal discovery engine or self-learning memory system. Protect sensitive operational data through approved classification, least privilege, backups, retention and audit policies. Decision records do not authorize execution. No automatic control actions, regulatory interpretation or model self-training is performed.
