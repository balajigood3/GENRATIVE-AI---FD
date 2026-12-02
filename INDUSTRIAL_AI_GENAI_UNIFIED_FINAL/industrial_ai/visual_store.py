from .db import get_connection
import pandas as pd

def init_visual_tables(db_path):
    with get_connection(db_path) as con:
        con.executescript("""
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
        """)
def relationships_frame(db_path):
    with get_connection(db_path) as con:
        return pd.read_sql_query("SELECT * FROM asset_relationships ORDER BY id", con)
def replace_demo_relationships(db_path, rows):
    with get_connection(db_path) as con:
        con.execute("DELETE FROM asset_relationships WHERE evidence_ref='DEMO_ONLY'")
        for row in rows:
            con.execute("""INSERT INTO asset_relationships
            (source_id,target_id,relationship,evidence_ref,verified)
            VALUES (?,?,?,?,0)""",
            (row["source_id"], row["target_id"], row["relationship"], row["evidence_ref"]))
def visual_evidence_frame(db_path):
    with get_connection(db_path) as con:
        return pd.read_sql_query("SELECT * FROM visual_evidence ORDER BY id DESC", con)
