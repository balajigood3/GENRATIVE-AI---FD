# Phase 7 – Industrial Reliability Engineering & Asset Integrity

## நோக்கம் / Purpose

Phase 7 extends the unified Industrial AI platform with transparent, offline reliability calculations and asset-integrity screening. It is decision support only; it is not a certified safety, inspection, fitness-for-service or maintenance authorization system.

## சேர்க்கப்பட்ட அம்சங்கள் / Included capabilities

1. MTBF, MTTR and technical availability calculations from explicitly defined operating exposure, verified failure count and repair hours.
2. OEE decomposition into availability, performance and quality using planned time, run time, ideal cycle time and production counts.
3. FMEA Risk Priority Number (RPN) using 1–10 severity, occurrence and detection scores.
4. Weighted asset criticality screening with transparent illustrative weights for safety, environment, production and financial consequence, multiplied by likelihood.
5. Linear corrosion remaining-life screening using current measured wall thickness, approved minimum required thickness and verified corrosion rate.
6. Maintenance readiness checklist for scope, permits, isolation plan, competent personnel, spares, tools and current procedure revision.
7. Tamil/English Streamlit user interface and unit tests.

## கணக்கீடுகள் / Calculations

- MTBF = operating exposure hours / verified failure count. If no failures are recorded, MTBF is reported as unavailable rather than infinite.
- MTTR = repair hours / verified failure count.
- Technical availability = operating hours / (operating hours + repair hours) × 100.
- OEE = availability × performance × quality. Performance above 100% is flagged in the raw metric and capped only for the displayed OEE calculation; investigate inconsistent time/cycle definitions.
- FMEA RPN = severity × occurrence × detection. RPN must not mask high severity; severity is reviewed independently.
- Corrosion remaining-life screening = (current thickness − minimum required thickness) / verified corrosion rate.

## முக்கியமான வரம்புகள் / Critical engineering limitations

- No universal normal/minimum/maximum equipment values are embedded. Site/OEM/code-approved limits must be configured per asset, service, material, design conditions, operating mode and measurement method.
- MTBF comparisons require consistent failure definitions, operating exposure, repair boundary and asset population.
- FMEA score bands and criticality weights are illustrative screening conventions and must be approved by the site risk/reliability team.
- Corrosion calculation assumes a uniform linear rate. It is not a pressure-vessel/piping code calculation, API 579/ASME FFS assessment, RBI interval determination or remaining-strength evaluation.
- No inspection interval, maintenance interval, restart permission or fitness-for-service status is issued by this module.
- Maintenance readiness is a checklist, not a permit, LOTO certificate, isolation verification or work authorization.

## செயல்முறை / Operational use

1. Import verified equipment register, historian events, maintenance work orders and inspection measurements through approved read-only data paths.
2. Reconcile asset tags, units, timestamps, failure codes, operating exposure and work-order close-out status.
3. Record source document/report, revision, inspection method, date, measurement location and responsible authority.
4. Run calculations as screening indicators and review anomalies with reliability/integrity engineers.
5. Document decisions, approvals, action owner and due date in the site's authorized CMMS/SAP workflow.
6. Verify completed work under approved permit, isolation, inspection and return-to-service processes.

## தமிழ் – பயன்பாட்டு வழிகாட்டி

- MTBF: இரண்டு உறுதிப்படுத்தப்பட்ட தோல்விகளுக்கிடையிலான சராசரி செயல்பாட்டு நேரம்.
- MTTR: பழுதைச் சரிசெய்ய எடுத்த சராசரி நேரம்.
- OEE: கிடைப்புத் திறன், செயல்திறன் மற்றும் தரத்தின் ஒருங்கிணைந்த அளவீடு.
- FMEA: தோல்வி முறை, அதன் விளைவு, நிகழ்தகவு மற்றும் கண்டறிதல் திறன் மதிப்பீடு.
- Asset Criticality: பாதுகாப்பு, சுற்றுச்சூழல், உற்பத்தி மற்றும் நிதி விளைவுகளின் அடிப்படையிலான முன்னுரிமை மதிப்பீடு.
- Corrosion life: அளவிடப்பட்ட தடிமன் மற்றும் உறுதிப்படுத்தப்பட்ட அரிப்பு வீதத்தை வைத்து செய்யப்படும் ஆரம்ப நிலை கணிப்பு மட்டுமே.
- எந்த AI முடிவும் அங்கீகரிக்கப்பட்ட SOP, OEM ஆவணம், சட்ட விதி அல்லது தகுதியான பொறியாளர் முடிவை மாற்றாது.

## Tests

```bash
python -m unittest discover -s tests -v
```
