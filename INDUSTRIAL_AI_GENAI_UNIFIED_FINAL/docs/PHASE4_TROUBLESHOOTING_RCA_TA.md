# Phase 4 – Industrial GenAI Troubleshooting, RCA & Technical Procedure Intelligence

## நோக்கம்
Phase 1–3-ஐ மாற்றாமல், offline document intelligence, evidence retrieval, structured RCA மற்றும் safety-gated troubleshooting workflow சேர்க்கப்பட்டுள்ளது.

## ஆவண ஆதரவு
- PDF: text extraction with page references.
- DOCX: paragraph and table extraction.
- TXT / Markdown / CSV / YAML / JSON: local text ingestion.
- PNG / JPG / TIFF: optional OCR through local Tesseract + pytesseract.
- P&ID மற்றும் electrical drawings: OCR/text retrieval உதவி மட்டுமே; இது certified symbol recognition அல்லது engineering drawing interpretation அல்ல.

## Evidence retrieval
Local TF-IDF retrieval பயன்படுத்தப்படுகிறது. ஒவ்வொரு retrieved chunk-க்கும் source filename, page (கிடைத்தால்), relevance score வழங்கப்படும். Retrieval result என்பது ஆதாரம் கண்டுபிடிக்க உதவும்; அது தனியாக engineering fact verification அல்ல. Original revision-controlled document-ஐ மனிதர் சரிபார்க்க வேண்டும்.

## RCA methods
- 5 Why: ஒவ்வொரு Why-க்கும் ஆதாரத்துடன் பதில் நிரப்ப வேண்டும்.
- Fishbone: People, Method, Machine, Material, Measurement, Environment.
- Fault Tree: qualitative AND / OR gate representation.
- அனைத்து காரணங்களும் evidence-backed confirmation கிடைக்கும் வரை hypothesis மட்டுமே.

## Troubleshooting safety gate
AI procedure composer equipment identity, approved procedure, hazard review, permit, isolation/LOTO, SIS/ESD integrity, competency, emergency readiness ஆகியவற்றை verify செய்ய வேண்டிய checklist ஆகக் காட்டும். இது எந்த isolation point, valve lineup, switching step, trip setting அல்லது repair sequence-ஐயும் உருவாக்காது. Intrusive work மற்றும் return-to-service அங்கீகரிக்கப்பட்ட site/OEM procedure-ன் கீழ் மட்டுமே.

## Illustrations
`assets/illustrations/` உள்ள SVG-கள் generic educational schematics மட்டுமே. அவை actual P&ID, wiring diagram, SLD அல்லது OEM drawing அல்ல.

## Live use முன்
1. Site-approved revision-controlled manuals மற்றும் drawings.
2. Document owner, revision, effective date, asset applicability.
3. OT security review மற்றும் offline storage controls.
4. Qualified process/electrical/mechanical/safety review.
5. Retrieval precision and false-evidence testing.
6. Controlled pilot and formal change management.
