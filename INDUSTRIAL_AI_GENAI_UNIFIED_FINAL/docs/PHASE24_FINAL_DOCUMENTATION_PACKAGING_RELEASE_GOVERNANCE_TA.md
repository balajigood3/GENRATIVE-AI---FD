# Phase 24 – Final Documentation, Packaging & Release Governance / இறுதி வெளியீடு

## Scope
Phase 24 records documentation completeness, package verification, release sign-off and known limitations. The application can export its release governance evidence as JSON. ZIP creation, hashing, integrity checks and automated tests are performed by the build/release process and their outputs should be attached as evidence.

## Release checklist
1. Confirm the approved scope and version identifier.
2. Confirm all phase source modules, dashboard pages, schemas, tests and bilingual documentation are included.
3. Run Python compilation and the full automated test suite.
4. Create the ZIP excluding caches, compiled bytecode, local runtime databases, credentials and model binaries unless explicitly approved.
5. Run ZIP integrity verification and record file count, byte size and SHA-256 checksum.
6. Review security, dependency, licensing, known limitations, backup/restore and rollback documentation.
7. Obtain release-owner sign-off and preserve evidence.

## Tamil guidance
Release 1.0-க்கு source code, test result, package hash, documentation, deployment procedure மற்றும் known limitations அனைத்தும் ஒரே release archive-ல் இருக்க வேண்டும். Release sign-off என்பது project governance பதிவு; அது industrial site commissioning அல்லது regulatory certification அல்ல.

## Release boundary
Release 1.0 is a software project package. Actual production deployment and industrial use require site-specific engineering validation, HAZID/HAZOP as applicable, MOC, OT cybersecurity review, PTW/LOTO, management approval and competent human supervision. The application must not issue PLC/DCS/SIS/ESD commands or bypass interlocks.
