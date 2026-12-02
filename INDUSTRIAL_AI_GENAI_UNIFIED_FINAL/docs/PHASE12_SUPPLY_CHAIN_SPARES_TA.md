# Phase 12 – Industrial Supply Chain, Procurement, Warehouse & Spare Parts Intelligence
# கட்டம் 12 – தொழில்துறை விநியோகச் சங்கிலி, கொள்முதல், கிடங்கு மற்றும் உதிரிபாக நுண்ணறிவு

## Purpose / நோக்கம்
Provide offline decision support for maintenance materials, spare-parts inventory, reorder calculations, shutdown readiness and procurement preparation across power generation, oil and gas, LNG, refineries and manufacturing. This phase does not execute ERP/SAP transactions.

## Modules / தொகுதிகள்
1. Stock classification against site-approved minimum and maximum values.
2. Reorder-point calculation: average daily usage × lead time + approved safety stock.
3. Demand-variability safety-stock estimate using a documented constant-lead-time approximation.
4. Transparent spare-part criticality screening.
5. Exact manufacturer, part-number and equipment-model identity comparison for BOM candidates.
6. Vendor historical KPI scoring with explicit weights.
7. Purchase requisition JSON draft with requester, justification and need-by date.
8. Shutdown material readiness check accounting for reserved quantities.
9. Tamil + English Streamlit labels and governance guidance.

## Required source data / தேவையான தரவு
Material master, equipment BOM, OEM part catalogues, approved min/max settings, inventory balances, reservations, issue history, supplier lead times, MOQ/pack sizes, vendor delivery and quality records, shelf-life and preservation status, storage-bin and batch/serial traceability.

## Calculation definitions
- Reorder point = average daily usage × supplier lead time in days + approved safety stock.
- Inventory position = on-hand + open inbound quantity. Do not subtract reservations unless the site defines inventory position that way; shutdown readiness separately subtracts reserved quantity.
- Suggested order quantity rounds the net requirement up to supplier pack multiple and enforces MOQ.
- Safety-stock estimate = service factor × population standard deviation of daily demand × square root of constant lead time. This simplified approximation excludes lead-time variability and must be calibrated using actual demand and supply history.
- Vendor score = weighted historical on-time delivery, quality acceptance and responsiveness percentages. It is descriptive only.

## Critical limits and validation
The application does not invent universal minimum/maximum stock values, lead times, service factors, MOQ, reorder thresholds or criticality cutoffs. Values must be sourced from approved plant policy, OEM data, maintenance strategy and procurement governance. Validate units, currency, UOM conversion, duplicate materials, supersession, shelf life, counterfeit risk, preservation, certification, hazardous-area ratings and storage conditions.

## Safety and governance
- A BOM text match is not proof of interchangeability. Verify dimensions, materials, pressure/temperature ratings, electrical ratings, certifications, revisions and OEM/site engineering approval.
- Criticality score is a screening heuristic, not formal RCM, RBI, SIL or safety assessment.
- Vendor scoring cannot make award or qualification decisions.
- Requisition output is a local draft only. No purchase order, goods receipt, stock transfer or SAP MM/ERP/WMS write occurs.
- Shutdown readiness is a quantity check only. Physically verify material identity, condition, location, batch/serial, reservation owner and certification.
- Production integration requires authenticated role-based access, approval workflow, audit logging, data reconciliation, cybersecurity review and controlled read-only interfaces before any separately approved write integration.

## Run / இயக்குதல்
`streamlit run app.py`

All example values are synthetic demonstration inputs. Do not use them as site operating limits or purchasing instructions.
