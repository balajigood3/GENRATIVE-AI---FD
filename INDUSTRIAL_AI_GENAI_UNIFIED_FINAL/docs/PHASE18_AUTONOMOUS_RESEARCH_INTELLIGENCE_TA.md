# Phase 18 – Autonomous Research Intelligence & Evidence-Based Innovation

## நோக்கம் / Purpose
A local, offline-first research workspace for organizing engineering standards, OEM manuals, research papers, technical reports, site learning and innovation evidence across industrial domains.

## Capabilities
- Controlled-source register with source type, edition/revision, year, applicability, evidence class and optional SHA-256 file fingerprint.
- Literature synthesis drafts capturing research question, key findings, contradictions, limitations and linked source IDs.
- Cross-domain knowledge-gap register.
- Innovation opportunity pipeline with problem, proposed approach, expected value and risks.
- Reproducible experiment-plan drafts with hypothesis, method, metrics, safeguards and stop criteria.
- SQLite persistence and Streamlit bilingual interface.

## Workflow
1. Register the exact controlled source, edition/revision, publisher and asset/site applicability.
2. Verify copyright, licensing and document-control permissions before storing or extracting content.
3. Create synthesis records with explicit source IDs and contradictions.
4. Convert unresolved questions into knowledge gaps.
5. Capture innovation ideas with measurable value hypotheses and risks.
6. Draft experiments with controls and stop criteria; obtain site approvals before any field trial.
7. Keep records under document control and review status.

## Offline and technology
- Streamlit UI, Python business logic, SQLite persistence.
- No paid APIs, external LLM dependency or internet access is required.
- Optional local OCR / local model extensions may be added later under site governance; none is required for Phase 18 operation.

## Evidence and safety governance
- AI or user-generated summaries are not substitutes for original OEM manuals, controlled standards, approved site procedures or engineering calculations.
- Hashes establish byte-level integrity only, not authenticity, source authority, approval or correctness.
- Respect copyright, standards licensing, confidentiality and retention obligations.
- Research findings and experiments are advisory drafts. Field trials require management of change, risk assessment, permits, isolation controls, competent supervision and formal approvals as applicable.
- No autonomous PLC/DCS/SIS/ESD commands, setpoint changes, equipment operation, internet research or model self-training are implemented.
- This phase is a research-governance prototype, not a validated systematic-review tool or regulatory certification engine.
