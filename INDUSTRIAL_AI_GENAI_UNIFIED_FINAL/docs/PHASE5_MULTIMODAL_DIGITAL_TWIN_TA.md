# Phase 5 – Multimodal Drawing, Image & Digital Twin Intelligence

## Phase 5 features
- Image metadata and basic visual feature extraction.
- Local OCR for image-based P&ID, electrical SLD, wiring and equipment images (requires Tesseract + pytesseract).
- OCR keyword-based equipment category suggestions; suggestions are unverified and require human confirmation.
- OCR text stored as knowledge chunks so document-image RAG can retrieve it alongside PDF/DOCX/manual text.
- Preliminary rust-color and dark-region screening heuristics; not a validated defect model.
- Pixel-level drawing revision comparison and difference map.
- Equipment digital-twin status snapshot based on Phase 2 readings and alarms.
- Asset relationship graph with evidence reference fields.
- Generic educational SVG diagrams.

## Limitations
1. No certified symbol recognition, wire tracing, topology extraction or semantic CAD revision comparison.
2. No trained semantic equipment-image classifier is bundled. Equipment category suggestions are OCR keyword matches only.
3. Corrosion/leakage output is a heuristic screening indicator, not defect confirmation.
4. Digital twin is a lightweight asset/status representation, not a physics-based dynamic simulator.
5. Relationship edges must come from controlled engineering sources and be verified by an authorized engineer.
6. Drawing comparison requires aligned images with matching scale/orientation; the pixel difference is not a change-control approval.

## Optional OCR setup
Install the Tesseract executable for the operating system and:
```bash
pip install pytesseract
```
The OCR language pack (e.g. English) must be installed locally. No online service is called.

## Safety / engineering governance
- Treat OCR tags, symbols, image findings and graph edges as unverified candidates.
- Verify original controlled drawing number, revision, approval, scale, asset applicability and field condition.
- Corrosion and leakage require approved inspection/NDT/field verification.
- Do not use this tool for switching, isolation, protection settings, interlock bypass or safety decisions.
