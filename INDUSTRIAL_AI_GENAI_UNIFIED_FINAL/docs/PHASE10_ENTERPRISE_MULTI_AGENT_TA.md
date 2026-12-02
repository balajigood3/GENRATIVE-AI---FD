# Phase 10 – Enterprise Multi-Agent Industrial Intelligence

## நோக்கம் / Purpose
A local, deterministic multi-specialist orchestration workflow for cross-department industrial incident triage. Tamil and English issue descriptions are accepted as operator input; keyword routing currently uses English technical vocabulary and does not claim full Tamil semantic understanding.

## Specialist agents
- Operations – process and production observations.
- Electrical – motors, transformers, switchgear and protection observations.
- Mechanical – pumps, compressors, bearings, turbines and lubrication observations.
- Process – boilers, furnaces, columns and process conditions.
- Maintenance – inspection, failure history and maintenance evidence.
- Automation – PLC, SCADA, DCS, instrumentation and industrial protocols.
- Process Safety – hazard-related keyword escalation reminders.
- Materials & Supply – spares, warehouse and material availability.

## Workflow
1. Operator creates an incident with plant, department, asset tag, description, timestamps/observations and alarm tags.
2. Local indexed documents are searched; retrieved passages retain source names and revision metadata where supplied.
3. Transparent keyword routing selects specialist agents. Users may inspect the routed agent names.
4. Each agent returns matched terms, source passages, verification questions and explicit limitations.
5. The user may create a proposed review task with owner, due date and controlled procedure reference.
6. A named reviewer can approve or reject the task. Approval only records governance state; it does not execute the task.
7. Case data can be exported as JSON for a separately approved workflow.

## Tamil operator guidance
- சம்பவத்தை உருவாக்கும்போது equipment tag, நேரம், operating mode, alarm tag மற்றும் உறுதிப்படுத்தப்பட்ட அளவீடுகளைச் சேர்க்கவும்.
- AI முகவர் முடிவுகள் ஆரம்ப triage மட்டுமே; அவை fault diagnosis அல்லது approved operating instruction அல்ல.
- SOP/OEM ஆவணத்தின் சரியான revision மற்றும் equipment applicability-ஐ பொறியாளர் சரிபார்க்க வேண்டும்.
- தீ, வாயு கசிவு, நச்சு வெளியேற்றம் அல்லது அவசரச் சொற்கள் கண்டறியப்பட்டால், தற்போதைய site emergency plan மற்றும் emergency command-ஐப் பின்பற்றவும்.
- அங்கீகாரம் என்பது தனி site workflow-க்கான review record மட்டுமே; செயல்பாட்டு கட்டளை அல்ல.

## Safety and integration boundaries
- No PLC/DCS/SCADA/SIS/ESD writes, control commands, setpoint changes, interlock bypass, valve/breaker operation or trip/reset commands.
- No automatic SAP transaction or CMMS work-order creation.
- No direct OT network scanning or active protocol probing.
- No autonomous switching, isolation, restart or emergency action.
- Control-command-like task text is blocked from approval in this prototype.
- All evidence and agent assessments require competent human review.

## Limitations
- Agent routing is deterministic keyword matching, not an autonomous LLM.
- Tamil text input is accepted, but semantic Tamil routing requires a separately validated local multilingual model and domain evaluation corpus.
- Evidence matching is lexical and does not establish source authority, validity or applicability.
- The workflow is a prototype; user identity, role-based access, tamper-evident audit, multi-user persistence and enterprise integration must be engineered and security-tested before deployment.
