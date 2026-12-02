"""Append-only local JSONL audit events; avoid storing raw source contents."""
from __future__ import annotations
import json, time, uuid
from pathlib import Path

class AuditLog:
    def __init__(self, path="data/audit/events.jsonl"):
        self.path=Path(path)
        self.path.parent.mkdir(parents=True,exist_ok=True)
    def write(self, event_type: str, metadata: dict | None = None):
        event={"event_id":str(uuid.uuid4()),"timestamp":time.time(),
               "event_type":event_type,"metadata":metadata or {}}
        with self.path.open("a",encoding="utf-8") as f:
            f.write(json.dumps(event,ensure_ascii=False)+"\n")
        return event["event_id"]
    def recent(self, limit=100):
        if not self.path.exists(): return []
        lines=self.path.read_text(encoding="utf-8").splitlines()[-limit:]
        result=[]
        for line in lines:
            try: result.append(json.loads(line))
            except json.JSONDecodeError: continue
        return list(reversed(result))
