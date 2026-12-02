from datetime import datetime, timezone
import json
from .db import get_connection

def init_predictive_tables(db_path):
    with get_connection(db_path) as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS predictive_assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            assessment_time TEXT NOT NULL,
            equipment_id TEXT NOT NULL,
            asset_type TEXT NOT NULL,
            failure_probability_30d REAL NOT NULL,
            estimated_rul_hours REAL NOT NULL,
            risk_band TEXT NOT NULL,
            model_status TEXT NOT NULL,
            input_features TEXT NOT NULL,
            disclaimer TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_predictive_equipment_time
            ON predictive_assessments(equipment_id, assessment_time);
        CREATE TABLE IF NOT EXISTS model_validation_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_time TEXT NOT NULL,
            model_version TEXT NOT NULL,
            dataset_type TEXT NOT NULL,
            metrics_json TEXT NOT NULL
        );
        """)

def save_assessment(db_path, equipment_id, result, features):
    with get_connection(db_path) as con:
        con.execute("""INSERT INTO predictive_assessments
        (assessment_time, equipment_id, asset_type, failure_probability_30d,
         estimated_rul_hours, risk_band, model_status, input_features, disclaimer)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (datetime.now(timezone.utc).isoformat(), equipment_id, result["asset_type"],
         result["failure_probability_30d"], result["estimated_rul_hours"],
         result["risk_band"], result["model_status"], json.dumps(features),
         result["disclaimer"]))

def save_validation(db_path, metrics):
    with get_connection(db_path) as con:
        con.execute("""INSERT INTO model_validation_runs
        (run_time, model_version, dataset_type, metrics_json)
        VALUES (?, ?, ?, ?)""",
        (datetime.now(timezone.utc).isoformat(), "phase3-rf-v1",
         metrics.get("dataset", "unknown"), json.dumps(metrics)))

def assessments_frame(db_path):
    import pandas as pd
    with get_connection(db_path) as con:
        return pd.read_sql_query(
            "SELECT * FROM predictive_assessments ORDER BY id DESC", con
        )
