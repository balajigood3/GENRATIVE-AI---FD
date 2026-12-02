# Phase 8 – Process Safety, Hazard Analysis & Emergency Readiness

## நோக்கம் / Purpose
Power, oil & gas, LNG/GTL, refinery, petrochemical and manufacturing facilities-இல் hazard review, process-safety documentation, barrier assurance மற்றும் emergency-readiness evidence-ஐ ஒரே offline Streamlit platform-ல் ஒழுங்குபடுத்துதல்.

## Modules
- HAZID / HAZOP workshop register: node, design intent, parameter, guideword, deviation, causes, consequences, safeguards and actions.
- 5x5 risk screening: likelihood × severity; default bands are illustrative and must be replaced by the approved site matrix.
- LOPA scenario arithmetic worksheet: initiating-event frequency and claimed PFD values are displayed as unverified inputs only. It does not validate IPL independence, determine SIL or establish tolerable risk.
- Bow-tie threat / top-event / consequence and barrier register.
- Emergency-readiness checklist linked to current site emergency command and procedures.
- Tamil + English descriptions and exportable JSON draft records.

## Example HAZOP worksheet (training example only)
- Node: closed cooling-water supply line.
- Parameter / guideword: Flow / NO.
- Deviation: No cooling-water flow.
- Possible causes: upstream isolation, pump unavailable, strainer blockage, instrument fault.
- Possible consequences: dependent equipment temperature rise or protective shutdown.
- Safeguards to verify: approved low-flow alarm, standby pump arrangement, equipment protection and operator response procedure.
- Actions: verify P&ID revision, alarm setpoint provenance, proof-test records and cause/effect against controlled site documents.

## Risk and operating criteria
No universal alarm, trip, SIL, LOPA frequency, risk acceptance or emergency threshold is embedded. Import only current site-approved values with units, equipment scope, operating mode, source document, revision, owner, effective date and approval. Record persistence, voting, bypass/override state and proof-test interval only from approved engineering documents.

## Safety boundary
This software is decision support and documentation assistance. It does not replace formal PHA/HAZOP/LOPA/SIL studies, IEC 61511 lifecycle work, statutory compliance, emergency response plans, MOC, permit-to-work, LOTO or competent engineering approval. Never use the generated worksheet to initiate control-system changes, bypass interlocks, alter trips or direct field intervention. In an actual emergency, follow the site emergency plan, raise the approved alarm and defer to trained emergency command.

## Validation
Run `python -m unittest discover -s tests -v`. Test fixtures are software checks, not plant validation evidence.
