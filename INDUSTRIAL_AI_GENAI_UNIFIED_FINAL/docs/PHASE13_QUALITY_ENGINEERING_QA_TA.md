# Phase 13 – Industrial Quality Engineering, Process Quality Intelligence & QA

## நோக்கம் / Purpose

Provide offline-first quality engineering decision support for power generation, oil & gas, LNG/GTL, refining, petrochemical and manufacturing operations. The module uses site-entered measurements and controlled specification references. It does not release products, certify welds, approve deviations or replace quality authorities.

## Modules

1. Statistical Process Control: Individuals/moving-range chart with center line, estimated within-process sigma, 3-sigma limits and point-signal screening.
2. Process capability: Cp, Cpk, Pp and Ppk from user-entered LSL/USL and measured samples.
3. Defect Pareto: frequency, percentage and cumulative percentage by defect category.
4. Six Sigma DPMO conversion: yield and sigma level with explicit shift assumption.
5. NCR preparation: objective non-conformance record with requirement reference and review status.
6. CAPA preparation: containment, root-cause method, owner, due date and effectiveness-verification requirement.
7. ITP checkpoint screening: compares a numeric measurement only against explicitly entered limits and controlled reference.
8. Weld visual observation: structured human-labelled record for indications; no NDT interpretation or weld certification.
9. Quality workflow SVG and Streamlit dashboard.

## Tamil quick guide

- SPC: செயல்முறை அளவீடுகளின் மாறுபாட்டை கண்காணிக்கும் புள்ளியியல் கட்டுப்பாட்டு முறை.
- Cp/Cpk: செயல்முறை பரவல் மற்றும் மையநிலையை specification வரம்புகளுடன் ஒப்பிடும் குறியீடுகள்.
- NCR: தேவைக்குப் பொருந்தாத நிலையை ஆதாரத்துடன் பதிவு செய்யும் அறிக்கை.
- CAPA: உடனடி கட்டுப்பாடு, மூலக்காரணம், திருத்த நடவடிக்கை, தடுப்பு நடவடிக்கை மற்றும் விளைவு சரிபார்ப்பு.
- ITP: ஆய்வு மற்றும் சோதனைத் திட்டத்தின் ஒவ்வொரு checkpoint-க்கும் ஆதாரம் மற்றும் அங்கீகாரம்.

## Required input data

- Approved drawing/specification/code and revision.
- LSL/USL, tolerance and units from controlled documents.
- Calibrated measurement equipment and measurement-system suitability evidence.
- Timestamped, traceable samples and rational subgroup definition.
- Product/heat/lot/serial/joint identity and inspection stage.
- Defect catalogue, sampling plan and customer-specific acceptance criteria.
- NCR/CAPA owner, containment, disposition authority and closure evidence.

## Formulas

- Individuals chart: MR-bar = average absolute successive difference; sigma estimate = MR-bar / 1.128; UCL/LCL = mean ± k × sigma.
- Cp = (USL − LSL) / (6s).
- Cpk = min((USL − mean)/(3s), (mean − LSL)/(3s)).
- Pp/Ppk use overall population standard deviation in place of within-process sample standard deviation.
- DPMO = defects / opportunities × 1,000,000. Sigma conversion is explicitly dependent on the stated shift assumption.

## Safety, quality and compliance boundaries

- No universal limits are embedded. Do not use sample values as acceptance criteria.
- Cp/Cpk is meaningful only after process stability, representativeness, distribution and measurement-system assumptions are reviewed.
- A point beyond 3-sigma is a signal for investigation, not automatic proof of a defect or process failure.
- Product disposition, concession, repair, rework, scrap, hold/witness release and final acceptance require authorized sign-off.
- Visual image analysis and observation records do not replace qualified NDT, metrology, laboratory testing or code-based inspection.
- Welding acceptance must follow the governing code, approved WPS/PQR, project specification and qualified inspector/NDT requirements.
- Maintain revision control, traceability, role-based access, tamper-evident audit, calibration evidence and customer/site approval before production use.

## Run

```bash
streamlit run app.py
pytest -q
```
