# Phase 16 – Enterprise Digital Operations & Executive Command Center
# நிறுவன டிஜிட்டல் செயல்பாடுகள் மற்றும் நிர்வாகக் கட்டுப்பாட்டு மையம்

## Scope / செயல்பாட்டு வரம்பு
- Multi-site reported KPI consolidation with weighted energy, water and emissions intensities.
- Cross-plant benchmarking with explicit metric direction and comparability warnings.
- Executive brief drafts with risks and decisions requiring review.
- Strategic scenario screening using transparent benefit, cost, risk, alignment, confidence and time-to-value inputs.
- Local SQLite workflow drafts with state transitions, role checks and append-only transition-event records.
- Action due-date and priority screening.
- Tamil + English Streamlit workspace, JSON exports and local persistence.

## Tamil quick guide / தமிழ் வழிகாட்டி
1. **Executive Command Center:** ஒவ்வொரு plant-க்கும் ஒரே reporting period, unit மற்றும் boundary அடிப்படையில் தரவை உள்ளிடவும்.
2. **Cross-Plant Benchmark:** energy/water/emissions intensity அல்லது availability metric தேர்வு செய்து ஒப்பிடவும்; process mix வேறுபாடுகளை சரிசெய்யவும்.
3. **Strategic Scenarios:** benefit, cost, risk, strategic alignment, confidence மற்றும் time-to-value உள்ளிட்டு screening score பெறவும்.
4. **Workflow:** action draft உருவாக்கி Initiator மூலம் submit செய்யவும்; Approver approval/rejection வழங்கலாம்; Owner execution progress பதிவு செய்யலாம்.
5. **Action Prioritization:** priority மற்றும் due date மூலம் overdue/urgent/due-soon screening செய்யவும்.
6. **Audit Trail:** ஒவ்வொரு status transition-மும் local SQLite event table-இல் பதிவு செய்யப்படும்.

## Workflow state model
Draft → Submitted → Approved → In Progress → Completed → Closed.
Additional governed branches: Submitted → Rejected; Approved → Cancelled; In Progress → Blocked → In Progress; Completed → Reopened → In Progress. Role-based transition checks are enforced in the application service. The UI role selector is a demo authorization input, not enterprise identity.

## Deployment and integration boundaries
- Local SQLite persistence; no cloud service, paid API, FastAPI or Flask.
- Use SSO/identity provider, RBAC, separation of duties, tamper-evident audit storage, backups, retention policy and security testing before production deployment.
- OT integrations must be read-only and mediated through approved DMZ/data historians; never route workflow orchestration to PLC/DCS/SIS/ESD control networks.
- No automatic plant commands, setpoint changes, safety bypasses, purchase orders, permit filings or external transactions.

## Data quality and decision limitations
Cross-plant KPIs are valid only when periods, boundaries, units, definitions and denominators are comparable. Benchmarking must normalize process/product mix, capacity utilization and relevant external conditions. Scenario priority is a heuristic only, not NPV/IRR, investment advice or approval. Executive briefs are drafts from reported data and require reconciliation and management sign-off.
