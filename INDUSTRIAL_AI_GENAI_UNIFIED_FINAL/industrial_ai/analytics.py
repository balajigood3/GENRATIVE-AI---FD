import pandas as pd
from .db import get_connection

def latest_readings(db_path):
    with get_connection(db_path) as con:
        q = """SELECT r.equipment_id, e.department, e.equipment_type, r.parameter,
        r.value, r.unit, r.timestamp, r.quality, r.status, r.message
        FROM readings r LEFT JOIN equipment e USING(equipment_id)
        WHERE r.id IN (SELECT MAX(id) FROM readings GROUP BY equipment_id, parameter)
        ORDER BY r.equipment_id, r.parameter"""
        return pd.read_sql_query(q, con)

def alarm_frame(db_path, active_only=False):
    with get_connection(db_path) as con:
        q = "SELECT * FROM alarms"
        if active_only:
            q += " WHERE state IN ('ACTIVE','PENDING')"
        q += " ORDER BY id DESC"
        return pd.read_sql_query(q, con)

def trend_frame(db_path):
    with get_connection(db_path) as con:
        return pd.read_sql_query("SELECT * FROM readings ORDER BY timestamp", con)

def equipment_frame(db_path):
    with get_connection(db_path) as con:
        return pd.read_sql_query("SELECT * FROM equipment ORDER BY equipment_id", con)
