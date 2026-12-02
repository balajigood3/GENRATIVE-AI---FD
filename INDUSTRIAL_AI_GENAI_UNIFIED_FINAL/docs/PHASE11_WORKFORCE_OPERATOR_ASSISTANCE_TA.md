# Phase 11 – Industrial Workforce Intelligence & Operator Assistance

## நோக்கம் / Purpose

Offline-first workforce and operator decision-support tools for power plants, oil & gas, LNG/GTL, refineries, petrochemicals and manufacturing. The phase supports shift continuity, work planning, competency evidence, PTW preparation, LOTO record preparation and maintenance schedule conflict screening.

## Modules

1. **Shift handover intelligence** – plant, area, outgoing/incoming shifts, handover/receiver names, start time, operating summary, active alarms, abnormal conditions, outstanding jobs and safety/environment notes. Records remain drafts until the receiver acknowledgement is recorded. Reconcile with the official control-room log.
2. **Competency validity** – checks required skills against user-entered verification and expiry dates. Missing, expired or unverified evidence is flagged. This is not a statutory qualification database or work authorization.
3. **Work allocation screening** – compares a task's required skill with worker-entered verified skills, availability and a configurable hours-review threshold. Threshold is a site configuration input, not a universal legal limit or fatigue/fitness assessment.
4. **Permit-to-Work preparation** – checklist for task scope, risk assessment, isolation references, LOTO reference, gas test status, SIMOPS, competent persons, PPE/tools, emergency arrangements and issuer/receiver review. Output is a draft only; it cannot issue, extend, suspend or close a permit.
5. **LOTO verification record preparation** – prompts for energy-source identification, approved plan reference, authorized isolator, independent verifier, locks/tags, stored energy, try-test and zero-energy verification records. The software neither isolates equipment nor proves zero energy.
6. **Maintenance schedule conflict check** – detects overlapping ISO-8601 time windows assigned to the same named resource. It does not optimize a plant schedule or account for all permit, outage, travel, competence or equipment dependencies.
7. **Shift backlog summary** – counts open, overdue, blocked and completed items from user-supplied JSON.
8. **Tamil/English operator assistant** – accepts typed questions or a transcript from an approved local speech-to-text system and returns conservative procedural reminders. This release does not include microphone capture or a speech recognition model.

## Suggested operational workflow

1. Outgoing operator drafts handover and lists all alarms, abnormal conditions and outstanding work.
2. Incoming operator cross-checks the official control-room record and acknowledges receipt through the site-approved process.
3. Planner enters the work scope, required skills, proposed resources and schedule window.
4. Competency evidence and availability are checked by the responsible supervisor; hours threshold is set from applicable site policy and law.
5. PTW/LOTO draft checklists are completed using current controlled site procedures and reviewed by authorized personnel.
6. Schedule conflict report is reconciled with permits, SIMOPS, isolation boundaries, outage plans and resource constraints.
7. All issued permits, isolation certificates, SAP/CMMS work orders and statutory records remain in their authoritative systems.

## Required data for production integration

- Site/plant/area and equipment tag master data.
- Shift roster, time zone and official handover timestamps.
- Authorized role, competency evidence, issuer and verifier identity.
- Current approved PTW, LOTO, isolation and emergency procedures with revision control.
- Maintenance job, work order, resource, crane/scaffold/tool and outage calendars.
- Local labor law, collective agreement and site working-hour/fatigue policy reviewed by legal/HSE specialists.
- SAP PM/MM or CMMS interface contracts and an approved security design.

## Safety, privacy and governance boundaries

- PTW/LOTO features create preparation and evidence records only; they do not authorize work, isolate energy, prove absence of energy, or replace physical verification.
- No direct PLC/DCS/SCADA/SIS/ESD writes, control commands, interlock bypass, valve/breaker operation, switching or process isolation.
- No live SAP/CMMS transaction, payroll, contractor gate access or personnel decision is executed.
- Workforce information is personal data: minimize collection, restrict access, define retention, encrypt backups and follow applicable privacy and employment rules.
- Fatigue/working-hours flags are screening prompts, not medical diagnosis, fitness determination or legal compliance certification.
- The voice assistant is transcript-based in this release; speech-to-text must run locally, be validated for Tamil/English industrial vocabulary and be approved for the device environment.
- Production deployment requires identity, role-based access, audit integrity, backup/restore tests, cybersecurity review, site validation and competent human approval.

## Run tests

```bash
python -m unittest tests.test_phase11 -v
```
