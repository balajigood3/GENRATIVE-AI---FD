# Phase 6 – Industrial Process Optimization, Energy Intelligence & Production Efficiency

## நோக்கம் / Purpose

Phase 6 adds offline, advisory process and energy analytics to the existing Phases 1–5 unified Streamlit application. It does not replace process engineering, operations authority, Management of Change (MOC), safety reviews or approved operating procedures.

## Included capabilities

1. Specific energy consumption: kWh per tonne, using user-supplied metered energy and production quantities.
2. Energy efficiency: useful energy divided by fuel/input energy, only when both boundaries and units are comparable.
3. Average power: energy divided by operating hours.
4. Approved operating-envelope screening: minimum allowable, normal-low, normal-high and maximum allowable values.
5. Production-rate shortfall and downtime-based production-loss estimate.
6. What-if energy scenarios with explicitly assumed reduction percentage and tariff.
7. Human-reviewed recommendations and governance warnings.

## Tamil operator guidance

- முதலில் tag, unit, timestamp, instrument quality மற்றும் operating mode சரிபார்க்கவும்.
- Normal/abnormal/min/max வரம்புகள் OEM datasheet, approved operating envelope மற்றும் தற்போதைய site SOP-இலிருந்து மட்டுமே பதிவு செய்யப்பட வேண்டும்.
- ஒரு single reading அடிப்படையில் trip, shutdown அல்லது process change முடிவு எடுக்கக்கூடாது. Approved alarm logic-இன் persistence, deadband, rate-of-change மற்றும் operating mode விதிகள் தனியாக validate செய்யப்பட வேண்டும்.
- Allowable limit-ஐ மீறினால் தற்போதைய approved abnormal/emergency procedure-ஐ பின்பற்றி control-room supervisor-க்கு தகவல் அளிக்க வேண்டும்.
- Optimization scenario-வை field-ல் செயல்படுத்துவதற்கு முன் process safety, product quality, equipment constraints, MOC மற்றும் authorized approval அவசியம்.

## Operating envelope data contract

Each parameter requires: tag, equipment/unit, engineering unit, minimum allowable, normal low, normal high, maximum allowable, warning/alarm thresholds where approved, persistence duration, recovery/hysteresis criteria, operating mode, source document/revision/page, effective date and approving authority. Missing or contradictory limits must result in UNCONFIGURED/REVIEW, not guessed values.

The current Phase 6 UI implements a single-point envelope screen. Time-series persistence, hysteresis and alarm sequencing must be validated against the plant's approved alarm philosophy before operational use.

## KPI definitions

- Specific energy = measured energy (kWh) / production (tonnes).
- Energy efficiency (%) = useful output energy / fuel input energy × 100.
- Average power (kW) = energy (kWh) / runtime (h).
- Rate shortfall (t/h) = max(design rate − actual rate, 0).
- Estimated rate loss (t) = rate shortfall × entered downtime. This is a simplified estimate and must be reconciled with historian and production accounting.
- Scenario energy saving (kWh) = baseline energy × assumed reduction fraction. It is not a forecast or guarantee.

## Validation and safety boundaries

- Reject invalid envelope ordering and non-finite numeric values.
- Require positive production and runtime denominators.
- Require explicit scenario assumptions and constrain reduction to 0–100%.
- No PLC/DCS/SIS/ESD write access, no setpoint changes, no interlock bypass, no automatic valve/motor commands.
- All optimization recommendations are drafts for authorized human review.
- Demonstration values are illustrative inputs, not plant targets or engineering limits.

## Phase 6 acceptance tests

Run `python -m pytest -q`. Tests cover envelope classification and validation, energy KPI calculations, production-loss arithmetic, what-if calculations and human-gated critical recommendations. Streamlit UI should be smoke-tested using synthetic data before packaging.
