"""User-controlled local SQLite memory with explicit clear operation."""
import sqlite3, json, time
from pathlib import Path
class LocalMemory:
    def __init__(self, path="data/memory/memory.sqlite3"):
        self.path=Path(path); self.path.parent.mkdir(parents=True,exist_ok=True)
        with self._conn() as c:
            c.execute("""CREATE TABLE IF NOT EXISTS memories(
                id INTEGER PRIMARY KEY, category TEXT, query TEXT, response TEXT,
                created_at REAL, consent INTEGER DEFAULT 1)""")
    def _conn(self): return sqlite3.connect(self.path)
    def remember(self, category, query, response, consent=True):
        if not consent: return None
        with self._conn() as c:
            cur=c.execute("INSERT INTO memories(category,query,response,created_at,consent) VALUES(?,?,?,?,1)",
                          (category,query[:4000],response[:8000],time.time()))
            return cur.lastrowid
    def recent(self, limit=20):
        with self._conn() as c:
            rows=c.execute("SELECT id,category,query,response,created_at FROM memories ORDER BY id DESC LIMIT ?",(limit,)).fetchall()
        return [{"id":r[0],"category":r[1],"query":r[2],"response":r[3],"created_at":r[4]} for r in rows]
    def clear(self):
        with self._conn() as c: c.execute("DELETE FROM memories")
