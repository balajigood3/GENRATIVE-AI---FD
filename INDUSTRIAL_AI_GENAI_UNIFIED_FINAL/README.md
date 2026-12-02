# INDUSTRIAL AI GENAI – Unified Industrial Intelligence Platform | Release 1.0

Tamil + English · Integrated Phases 1–24 · Streamlit + Python · Offline-first · No paid API keys.

## Architecture constraints
- Streamlit UI and application runtime.
- Python native modules for business logic.
- No FastAPI.
- No Flask.
- No paid API keys.
- Offline-first local operation.
- SQLite local database by default.
- Industrial connector adapters are placeholders; no live connection is enabled.
- No PLC/DCS/SIS/ESD writes or control commands.

## 1. Install (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Open `http://localhost:8501`.

## 2. Install (Linux)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## 3. Docker

```bash
docker compose up --build
```

Open `http://localhost:8501`.

## 4. Demo workflow
1. Start the app.
2. Select "Generate demo readings" in the sidebar.
3. View Plant Overview, Live Monitoring, Alarm Management and Trend Analysis.
4. Generate multiple readings to observe time-series history.
5. Demo values and thresholds are synthetic only.

## 5. Engineering configuration before live use
Replace every demonstration threshold with documented, asset-specific values from:
- OEM datasheets and manuals.
- Approved site operating envelope.
- Approved engineering design documents.
- Protection coordination and safety studies where applicable.
- Site alarm philosophy and operating procedures.

Record units, normal bands, warning bands, minimum/maximum, alarm criteria, persistence, operating mode, source document, revision, approval authority and effective date. Do not treat null or missing limits as normal.

## 6. Duration logic
The alarm engine records a pending condition on first qualifying sample and activates the advisory alarm after the configured persistence interval has elapsed between qualifying observations. This is not a safety trip timer and must never delay or replace an independent protection system. Production deployment should additionally implement sampling-gap limits, hysteresis, debounce, clock synchronization, event replay and explicit recovery policy.

## 7. Tests

```bash
python -m unittest discover -s tests -v
```

## 8. Current scope and limitations
Included:
- Equipment registry seeded from YAML.
- Threshold classification.
- Persistence-based advisory alarms.
- Local historical readings.
- Alarm acknowledgement audit fields.
- Dashboard and trend views.
- Synthetic data simulator.
- Connector contracts.

Not yet included:
- Certified live SCADA/PLC/DCS integrations.
- Validated plant-specific thresholds.
- Production-grade user authentication/authorization.
- Multi-user concurrency validation.
- SIL/SIS functions or control actions.
- Validated failure prediction models.
- Automatic SAP work-order creation.

## Safety notice
This is an engineering prototype and decision-support application, not a certified industrial control or safety system. Use read-only OT data paths, approved site procedures and qualified engineering review. Never use demo limits for real equipment.


## Phase 3 – Predictive Maintenance Intelligence

Added local machine-learning prototype:
- Pump, motor, transformer, turbine, generator, compressor and bearing asset categories.
- Vibration, bearing temperature, winding temperature, current, load, runtime, starts/day, lubricant age and temperature-rise features.
- Local Random Forest classifier for a synthetic 30-day failure-risk demonstration.
- Local Random Forest regressor for synthetic remaining-useful-life (RUL) demonstration.
- Holdout metrics: accuracy, precision, recall, F1, confusion matrix, MAE, RMSE and R².
- Assessment history persisted in SQLite.
- Predictive Maintenance and Model Validation dashboard pages.

### Train demo models
Use the Predictive Maintenance page and click **Train / refresh local demo models**. This writes model artifacts under `models/`.

### Important model governance
The built-in dataset is generated synthetically. Its performance metrics are strictly pipeline demonstration outputs and must not be represented as real plant accuracy. Do not use the displayed probability or RUL to defer inspection, change maintenance intervals, operate equipment, or make safety decisions.

Before real deployment, replace the synthetic training pipeline with a governed asset-specific dataset containing verified failure events, maintenance actions, operating context, sensor quality, time-to-event/censoring information and data lineage. Use time-based and asset-grouped holdouts, calibration, precision-recall analysis, prediction intervals, drift monitoring and independent reliability-engineering approval. The RUL output is currently a regression estimate, not a validated survival-analysis model.

### Phase 3 tests
```bash
python -m unittest discover -s tests -v
```


## Phase 4 – Troubleshooting, RCA & Technical Procedure Intelligence

Added:
- Local PDF/DOCX/TXT/MD/CSV/YAML/JSON ingestion.
- Optional local image OCR (install `pytesseract` and Tesseract executable separately).
- Local TF-IDF evidence retrieval with source filename and PDF page number.
- 5 Why, Fishbone and qualitative Fault Tree (AND/OR) builders.
- Safety-gated troubleshooting draft composer.
- SQLite knowledge chunk and troubleshooting case storage.
- Streamlit Technical Documents and Troubleshooting & RCA pages.
- Generic educational SVG illustrations; not actual P&ID, SLD, wiring, OEM or isolation drawings.

### Optional OCR installation
Install Tesseract OCR locally and then:
```bash
pip install pytesseract
```
OCR is optional. It is not automatically installed or required for PDF/DOCX text ingestion.

### Evidence and safety boundaries
Retrieved text is a candidate evidence passage, not a verified engineering conclusion. Always inspect the original controlled document, asset applicability, revision and approval. If evidence is missing, the report must remain unconfirmed.

The troubleshooting composer deliberately does not generate switching sequences, valve lineups, LOTO points, trip settings, bypass instructions, live electrical work steps or restart instructions. Those must come from current approved OEM/site procedures and authorized personnel. AI outputs are advisory drafts only.


## Phase 5 – Multimodal Drawing, Image & Digital Twin Intelligence

Added:
- Image metadata and visual feature analysis.
- Optional local OCR for P&ID, SLD, wiring diagrams and equipment photos.
- OCR keyword-based equipment category suggestions requiring human confirmation.
- OCR text indexed into the existing multimodal knowledge retrieval corpus.
- Preliminary color/texture screening for suspected rust-like and dark regions.
- Pixel-based drawing revision comparison with difference map.
- Digital-twin equipment status snapshots using Phase 2 monitoring and alarm data.
- Asset relationship graph with source/evidence reference fields.
- Generic educational SVG illustrations.
- New Streamlit pages: Multimodal Vision and Digital Twin.

Limitations:
- No certified P&ID symbol recognition or electrical topology extraction.
- No pretrained semantic image classifier bundled; OCR keyword matches are candidate suggestions only.
- Surface screening is heuristic and not validated corrosion/leak detection.
- Digital twin is a status/relationship representation, not a physics-based simulator.
- Revision comparison is pixel-level only and requires aligned drawings.
- Verify all findings against controlled drawings and qualified inspection.

Optional OCR: install local Tesseract and `pip install pytesseract`. No external APIs are used.


## Phase 6 – Process, Energy & Production Optimization

- Specific energy, energy efficiency and average-power KPIs from user-entered measured data.
- Approved operating-envelope screening with min/normal/max criteria and source reference.
- Production-rate shortfall and downtime loss estimate.
- Explicit-assumption what-if energy scenarios.
- Human-reviewed recommendations; no automatic control write-back.
- Tamil/English guidance and governance requirements.
- See `docs/PHASE6_PROCESS_ENERGY_OPTIMIZATION_TA.md`.


## Phase 6 safety note
All values and scenario inputs are illustrative until populated from approved site/OEM sources. Single-point envelope checks are not alarm persistence logic. No automated PLC/DCS/SIS/ESD write commands are implemented.

## Phase 7 – Reliability Engineering & Asset Integrity

Added the **Reliability & Asset Integrity** Streamlit page and local Python calculations:
- MTBF, MTTR, technical availability and OEE decomposition.
- FMEA RPN (1–10 severity/occurrence/detection) with explicit caution that severity is reviewed independently.
- Transparent weighted asset-criticality screening.
- Linear corrosion remaining-life screening from verified thickness and corrosion-rate inputs.
- Maintenance readiness checklist with permit/isolation/procedure/resource gates.
- Tamil/English engineering guidance, workflow illustration and Phase 7 unit tests.

See `docs/PHASE7_RELIABILITY_ASSET_INTEGRITY_TA.md`.

**Important:** These are screening calculations, not RBI interval selection, API 579/ASME FFS, statutory inspection determination, safety classification, maintenance authorization or fitness-for-service certification. Use current site/OEM/code-approved criteria and qualified engineering review. The platform remains advisory and does not write to PLC/DCS/SIS/ESD.

## Phase 8 – Process Safety & Emergency Readiness
The integrated Streamlit dashboard includes HAZOP workshop drafts, illustrative 5x5 risk screening, explicitly unverified LOPA arithmetic, bow-tie barrier registers and an emergency-readiness checklist. See `docs/PHASE8_PROCESS_SAFETY_TA.md`. These are documentation/decision-support tools only; they do not perform formal PHA/LOPA/SIL, certify barriers, authorize work, or issue control commands. Follow current site emergency plans and competent engineering approval.

## Phase 10 – Enterprise Multi-Agent Industrial Intelligence
Added a local deterministic multi-specialist incident orchestration workflow:
- Operations, Electrical, Mechanical, Process, Maintenance, Automation, Process Safety, and Materials/Supply specialist routing.
- Incident intake with plant, department, equipment tag, observations and alarm tags.
- Retrieval of locally indexed document passages with source/revision metadata where available.
- Specialist reports with matched terms, evidence excerpts, verification questions and limitations.
- Human-owned review task creation, due date and controlled procedure reference.
- Named reviewer approval/rejection audit events; approval does not execute operational work.
- Export of incident, analysis and workflow as JSON.
- Prohibited control-command-like task text is blocked from approval.

### Phase 10 limitations and safety
Routing is transparent keyword matching, not an autonomous LLM or verified diagnosis. Tamil input is accepted; full Tamil semantic routing is not yet implemented or validated. Evidence retrieval does not prove document authority or asset applicability. No PLC/DCS/SCADA/SIS/ESD writes, control commands, valve/breaker operations, SAP transactions, CMMS work orders, OT scanning or emergency actions are performed. The workflow is advisory and requires competent site review. Production use additionally requires identity and role controls, durable tamper-evident audit, concurrency testing, cybersecurity review and validated integrations.

### Phase 10 tests
```bash
python -m unittest tests.test_phase10 -v
```

## Phase 11 – Workforce & Operator Assistance

Phase 11 adds shift handover drafts, competency expiry checks, workforce assignment screening, PTW preparation checklists, LOTO verification record preparation, maintenance resource overlap checks, shift backlog summaries and a Tamil/English transcript assistant. These are advisory records only; they do not issue permits, isolate equipment, authorize work, execute SAP/CMMS actions or control OT systems. See `docs/PHASE11_WORKFORCE_OPERATOR_ASSISTANCE_TA.md`.

Run Phase 11 tests:

```bash
python -m unittest tests.test_phase11 -v
```

Application navigation: **Workforce & Operator Assistance**.


## Phase 12 – Supply Chain & Spare Parts Intelligence
Includes offline stock classification, reorder-point and safety-stock estimation, spare-part criticality screening, exact BOM identity comparison, vendor KPI scoring, purchase-requisition draft export and shutdown material readiness checks. See `docs/PHASE12_SUPPLY_CHAIN_SPARES_TA.md`.

All purchasing outputs are drafts. No SAP/MM/ERP/WMS transaction is executed. Verify site-approved stock policies, OEM identity, material condition and approvals before operational use.

## Phase 13 – Quality Engineering & QA Intelligence

Added offline quality decision support for SPC Individuals/MR charts, Cp/Cpk and Pp/Ppk, defect Pareto, DPMO-to-sigma conversion with explicit shift convention, NCR and CAPA draft records, ITP checkpoint screening against entered limits, and human-labelled weld visual observation records. Tamil + English guidance and a workflow illustration are included. No product release, weld certification, NDT interpretation, concession approval or external ERP transaction is performed. See `docs/PHASE13_QUALITY_ENGINEERING_QA_TA.md`.


## Phase 14 – Environmental & Emissions Intelligence

Adds offline screening for stack emissions, activity-based GHG/carbon estimates, water intensity, effluent checks against entered permit values, waste manifest drafts, environmental incident prioritization and audit corrective-action drafts. Tamil + English guidance and workflow illustration are included. Permit values and emission factors must be approved and versioned. This is not CEMS certification, laboratory validation, legal compliance determination, ISO 14001 certification or regulatory filing. No regulator notification, waste movement or process control action is executed. See `docs/PHASE14_ENVIRONMENTAL_EMISSIONS_TA.md`.

Run Phase 14 tests: `PYTHONPATH=. python -m pytest tests/test_phase14.py -q`.

Application navigation: **Environmental & Emissions Intelligence**.


## Phase 15 – Enterprise ESG, Sustainability & Governance Intelligence

Adds ESG KPI calculations, separated Scope 1/2/3 activity estimates, materiality workshop screening, regulatory obligation register drafts, SHA-256 evidence integrity metadata, audit findings, sustainability initiative tracking and management review drafts. Includes Tamil + English operating guidance and workflow illustration. This is not a legal opinion, assurance, certification, or automatic regulatory filing system. See `docs/PHASE15_ENTERPRISE_ESG_GOVERNANCE_TA.md`.

Run Phase 15 tests: `PYTHONPATH=. python -m pytest tests/test_phase15.py -q`.

Application navigation: **Enterprise ESG & Governance Intelligence**.


## Phase 16 – Enterprise Digital Operations & Executive Command Center

Adds multi-site KPI consolidation, cross-plant benchmarking, executive brief drafts, strategic scenario screening, role/state-guarded workflow orchestration with local SQLite transition-event history, and action urgency screening. Includes Tamil + English documentation and workflow illustration. Demo role selection is not authentication; production deployment needs SSO/RBAC and hardened audit storage. No OT commands or external transactions are executed. See `docs/PHASE16_ENTERPRISE_DIGITAL_OPERATIONS_TA.md`.

Run Phase 16 tests: `PYTHONPATH=. python -m pytest tests/test_phase16.py -q`.

Application navigation: **Enterprise Digital Operations Command Center**.


## Phase 17 – Enterprise Knowledge Graph & Decision Lineage

Adds a local SQLite cross-domain graph with typed entities and relationships, temporal validity metadata, bounded graph traversal, evidence SHA-256 provenance, decision rationale/alternatives records and lineage event history. Includes Tamil + English Streamlit interface and documentation. All facts remain proposals pending steward/engineering validation. This is not a distributed graph database, causal inference engine or self-training memory system. See `docs/PHASE17_ENTERPRISE_KNOWLEDGE_GRAPH_TA.md`.

Run Phase 17 tests: `PYTHONPATH=. python -m pytest tests/test_phase17.py -q`.

Application navigation: **Enterprise Knowledge Graph & Decision Lineage**.


## Phase 18 – Autonomous Research Intelligence & Evidence-Based Innovation

Added a bilingual offline research workspace:
- OEM manual, engineering standard, research paper, technical report, site procedure, patent and incident-learning source registry.
- Source applicability, revision, evidence class, reference metadata and optional SHA-256 file fingerprint.
- Evidence-linked literature synthesis with contradictions and limitations.
- Cross-domain engineering knowledge-gap register.
- Innovation opportunity pipeline with value hypotheses and risk capture.
- Reproducible experiment-plan drafts with metrics, controls and stop criteria.
- Local SQLite persistence and Streamlit dashboard page.

See `docs/PHASE18_AUTONOMOUS_RESEARCH_INTELLIGENCE_TA.md`.

**Governance:** This module does not autonomously browse the internet or certify standards compliance. Validate all findings against controlled source documents. Respect copyright and standards licensing. Experiments require applicable MOC, risk assessment, PTW/LOTO, management approval and competent supervision. No OT write-back, equipment control or autonomous execution is provided.


## Phase 19 – Engineering Validation, Technology Transfer & Pilot Readiness

Added:
- Evidence-backed engineering validation records for design, functional, performance, cyber, safety, data, model, integration and user acceptance reviews.
- Technology transfer handover package covering technical, operations, maintenance, training, documentation, support, spares/tools and cybersecurity.
- Pilot readiness gates with evidence references and reviewer records.
- Guarded lifecycle transitions and transition audit history.
- Streamlit bilingual dashboard and SQLite persistence.

See `docs/PHASE19_ENGINEERING_VALIDATION_PILOT_READINESS_TA.md`.

**Governance:** Recorded validation acceptance is not certification. Pilot readiness gates are workflow checks, not permits or authorization. Site MOC, risk assessment, OT cyber approval, PTW/LOTO and management authorization remain mandatory where applicable. No autonomous equipment control or field execution is implemented.

# Release 1.0 – Integrated Phases 1–24

This consolidated release preserves the Phase 19 baseline and adds the final five release-governance milestones. The dashboard now includes **Release 1.0 Governance Center**, with evidence-backed registers and audit transitions for:

- **Phase 20:** deployment environment readiness, rollout plans and deployment verification.
- **Phase 21:** cross-domain integration checks, data reconciliation and regression checks.
- **Phase 22:** security reviews, SLI/SLO governance, incidents/postmortems, performance tests, backup/restore and DR exercises.
- **Phase 23:** UAT, operational acceptance, training and support readiness.
- **Phase 24:** documentation completeness, package verification, known limitations and release sign-off.

Release governance records are stored in `data/release_governance.db` and can be exported as JSON from the dashboard. A phase with no records is explicitly shown as **NOT ASSESSED**, not complete. Acceptance requires an evidence reference, named reviewer and rationale. The application records governance evidence; it does not independently certify production readiness.

See `docs/PHASE20_*.md` through `docs/PHASE24_*.md` and `RELEASE_MANIFEST.json` for the final scope. The release package intentionally excludes local runtime databases, secrets, caches and generated model binaries. User/site data should be backed up and migrated under an approved site process.

## Release 1.0 validation

Run from the project root:

```bash
python -m compileall -q app.py industrial_ai tests
python -m pytest -q
streamlit run app.py
```

Industrial safety boundary remains unchanged: advisory only; no PLC/DCS/SIS/ESD writes, autonomous equipment operation, interlock bypass or field execution. Site-specific MOC, engineering, OT cybersecurity, safety and management approvals remain mandatory.
