import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from contextlib import contextmanager

@contextmanager
def get_connection(db_path):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    try:
        yield con
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()

def init_db(db_path):
    with get_connection(db_path) as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS equipment (
            equipment_id TEXT PRIMARY KEY, plant TEXT, unit TEXT,
            department TEXT, equipment_type TEXT, description TEXT,
            criticality TEXT, demo_data INTEGER DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            equipment_id TEXT NOT NULL, parameter TEXT NOT NULL,
            value REAL, unit TEXT, timestamp TEXT NOT NULL,
            quality TEXT NOT NULL, status TEXT NOT NULL,
            message TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_readings_eq_param_time
            ON readings(equipment_id, parameter, timestamp);
        CREATE TABLE IF NOT EXISTS alarms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            equipment_id TEXT NOT NULL, parameter TEXT NOT NULL,
            severity TEXT NOT NULL, state TEXT NOT NULL,
            message TEXT NOT NULL, first_seen TEXT NOT NULL,
            last_seen TEXT NOT NULL, acknowledged_by TEXT,
            acknowledged_at TEXT, cleared_at TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_alarms_state ON alarms(state);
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
        CREATE TABLE IF NOT EXISTS model_validation_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_time TEXT NOT NULL,
            model_version TEXT NOT NULL,
            dataset_type TEXT NOT NULL,
            metrics_json TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS knowledge_chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL, page INTEGER, chunk_index INTEGER,
            content TEXT NOT NULL, content_hash TEXT UNIQUE
        );
        CREATE TABLE IF NOT EXISTS troubleshooting_cases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL, equipment_id TEXT NOT NULL,
            problem TEXT NOT NULL, report_json TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'DRAFT'
        );
        CREATE TABLE IF NOT EXISTS visual_evidence (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL, source_name TEXT NOT NULL,
            drawing_type TEXT NOT NULL, image_path TEXT,
            extracted_text TEXT, metadata_json TEXT
        );
        CREATE TABLE IF NOT EXISTS asset_relationships (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_id TEXT NOT NULL, target_id TEXT NOT NULL,
            relationship TEXT NOT NULL, evidence_ref TEXT NOT NULL,
            verified INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_time TEXT NOT NULL, actor TEXT, action TEXT NOT NULL,
            details TEXT
        );
        """)

def seed_demo_equipment(db_path, config):
    with get_connection(db_path) as con:
        for eq_id, item in config.get("equipment", {}).items():
            con.execute("""
                INSERT OR IGNORE INTO equipment
                (equipment_id, plant, unit, department, equipment_type, description, criticality, demo_data)
                VALUES (?, ?, ?, ?, ?, ?, ?, 1)
            """, (eq_id, item.get("plant", "DEMO-PLANT"), item.get("unit", "UNIT-1"),
                  item.get("department", "Operations"), item.get("equipment_type", "Unknown"),
                  item.get("description", ""), item.get("criticality", "Unclassified")))

def audit(db_path, actor, action, details):
    from datetime import datetime, timezone
    with get_connection(db_path) as con:
        con.execute("INSERT INTO audit_log(event_time, actor, action, details) VALUES(?,?,?,?)",
                    (datetime.now(timezone.utc).isoformat(), actor, action, details))
