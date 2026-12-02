# Phase 3 – Industrial Predictive Maintenance & Failure Prediction

## நோக்கம்
Phase 1 architecture மற்றும் Phase 2 equipment monitoring-ஐ மாற்றாமல், அதனுடன் local predictive-maintenance module சேர்க்கப்பட்டுள்ளது.

## உள்ளடக்கம்
- Pump, motor, transformer, turbine, generator, compressor, bearing asset classes.
- Vibration, bearing temperature, winding temperature, current %, load %, runtime, starts/day, lubricant age, temperature-rise rate ஆகிய model inputs.
- 30 நாள் failure-risk classification demonstration.
- Remaining Useful Life (RUL) regression demonstration.
- Train/test holdout மற்றும் validation metrics.
- SQLite-ல் prediction history.
- Streamlit Predictive Maintenance மற்றும் Model Validation dashboards.

## முக்கிய வரம்பு
தற்போதைய model synthetic dataset-ல் மட்டுமே பயிற்றுவிக்கப்படுகிறது. இது real plant failure prediction அல்ல. Synthetic metrics-ஐ real-world accuracy எனக் கூறக்கூடாது. RUL மதிப்பு maintenance interval அல்லது safe operating duration அல்ல.

## உண்மையான plant-க்கு முன் தேவை
1. Equipment-specific validated historical sensor data.
2. Confirmed failure and maintenance event labels.
3. Asset ID மற்றும் time-based data split; leakage தடுப்பு.
4. Missing data, sensor quality, operating modes மற்றும் load context.
5. Reliability engineer review மற்றும் model approval.
6. Model calibration, prediction intervals, drift monitoring.
7. Independent site validation மற்றும் change control.

## பாதுகாப்பு எல்லை
இந்த module advisory decision support மட்டுமே. PLC, DCS, SIS, ESD control command, trip logic, interlock bypass அல்லது automatic shutdown செயல்பாடுகள் இல்லை. OEM மற்றும் site-approved procedures-ஐ மாற்றாது.
