import json
from datetime import datetime, timezone
import pandas as pd
from .db import get_connection

def init_case_tables(db_path):
    with get_connection(db_path) as con:
        con.executescript("""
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
        """)

def save_chunks(db_path, records):
    with get_connection(db_path) as con:
        for r in records:
            con.execute("""INSERT OR IGNORE INTO knowledge_chunks
            (source, page, chunk_index, content, content_hash)
            VALUES (?, ?, ?, ?, ?)""",
            (r["source"], r["page"], r["chunk_index"], r["content"], r["content_hash"]))

def load_chunks(db_path):
    with get_connection(db_path) as con:
        return [dict(r) for r in con.execute("SELECT * FROM knowledge_chunks ORDER BY id").fetchall()]

def save_case(db_path, equipment_id, problem, report):
    with get_connection(db_path) as con:
        con.execute("""INSERT INTO troubleshooting_cases
        (created_at, equipment_id, problem, report_json, status)
        VALUES (?, ?, ?, ?, 'DRAFT')""",
        (datetime.now(timezone.utc).isoformat(), equipment_id, problem,
         json.dumps(report, ensure_ascii=False)))

def cases_frame(db_path):
    with get_connection(db_path) as con:
        return pd.read_sql_query(
            "SELECT id, created_at, equipment_id, problem, status FROM troubleshooting_cases ORDER BY id DESC",
            con
        )
