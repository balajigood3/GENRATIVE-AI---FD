from datetime import datetime, timezone, timedelta
from db import get_connection, audit


def classify(value, limits):
    if value is None:
        return "BAD_QUALITY", "Missing value"
    required = ("normal_low", "normal_high", "min_limit", "max_limit")
    if any(limits.get(k) is None for k in required):
        return "UNCONFIGURED", "Engineering limits are not configured"
    if value < limits["min_limit"]:
        return "OUTSIDE_MINIMUM", "Below configured minimum"
    if value > limits["max_limit"]:
        return "OUTSIDE_MAXIMUM", "Above configured maximum"
    if limits.get("warning_low") is not None and value < limits["warning_low"]:
        return "WARNING_LOW", "Below warning threshold"
    if limits.get("warning_high") is not None and value > limits["warning_high"]:
        return "WARNING_HIGH", "Above warning threshold"
    if value < limits["normal_low"] or value > limits["normal_high"]:
        return "ABNORMAL", "Outside normal operating band"
    return "NORMAL", "Within configured normal band"

def process_reading(db_path, reading, config):
    now = reading.get("timestamp") or datetime.now(timezone.utc).isoformat()
    eq = config.get("equipment", {}).get(reading["equipment_id"])
    if not eq:
        status, message = "UNKNOWN_EQUIPMENT", "Equipment is not registered"
        limits = {}
    else:
        limits = eq.get("parameters", {}).get(reading["parameter"], {})
        status, message = classify(reading.get("value"), limits)
    if reading.get("quality", "GOOD") != "GOOD":
        status, message = "BAD_QUALITY", f"Data quality: {reading.get('quality')}"
    with get_connection(db_path) as con:
        con.execute("""INSERT INTO readings
            (equipment_id, parameter, value, unit, timestamp, quality, status, message)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (reading["equipment_id"], reading["parameter"], reading.get("value"),
             reading.get("unit", ""), now, reading.get("quality", "GOOD"), status, message))
        # Alarm persistence is measured using elapsed time between first and latest
        # qualifying observations; it is not a safety trip delay.
        if status.startswith(("WARNING", "ABNORMAL", "OUTSIDE")):
            severity = "CRITICAL" if status.startswith("OUTSIDE") else (
                "HIGH" if status == "ABNORMAL" else "WARNING")
            duration = int(limits.get("persistence_seconds", 0) or 0)
            row = con.execute("""SELECT * FROM alarms WHERE equipment_id=? AND parameter=?
                AND state='PENDING' ORDER BY id DESC LIMIT 1""",
                (reading["equipment_id"], reading["parameter"])).fetchone()
            if row is None:
                con.execute("""INSERT INTO alarms
                    (equipment_id, parameter, severity, state, message, first_seen, last_seen)
                    VALUES (?, ?, ?, 'PENDING', ?, ?, ?)""",
                    (reading["equipment_id"], reading["parameter"], severity, message, now, now))
            else:
                con.execute("UPDATE alarms SET last_seen=?, severity=?, message=? WHERE id=?",
                            (now, severity, message, row["id"]))
                try:
                    elapsed = (datetime.fromisoformat(now) - datetime.fromisoformat(row["first_seen"])).total_seconds()
                except Exception:
                    elapsed = 0
                if elapsed >= duration:
                    con.execute("UPDATE alarms SET state='ACTIVE' WHERE id=?", (row["id"],))
        elif status == "NORMAL":
            # Clear only pending/active advisory alarms after a normal validated reading.
            con.execute("""UPDATE alarms SET state='CLEARED', cleared_at=?
                WHERE equipment_id=? AND parameter=? AND state IN ('PENDING','ACTIVE')""",
                (now, reading["equipment_id"], reading["parameter"]))
    return {"status": status, "message": message}

def get_equipment_status(db_path, equipment_id):
    with get_connection(db_path) as con:
        return [dict(r) for r in con.execute("""
            SELECT * FROM readings WHERE equipment_id=?
            ORDER BY timestamp DESC LIMIT 100
        """, (equipment_id,)).fetchall()]
