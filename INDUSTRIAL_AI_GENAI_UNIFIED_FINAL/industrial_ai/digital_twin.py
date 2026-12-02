"""Lightweight offline asset relationship graph and digital-twin snapshot."""
from collections import defaultdict, deque
import pandas as pd

def build_asset_graph(equipment_rows, relationship_rows):
    nodes = {}
    for row in equipment_rows:
        nodes[row["equipment_id"]] = {
            "equipment_id": row["equipment_id"],
            "equipment_type": row.get("equipment_type", "Unknown"),
            "department": row.get("department", "Unknown"),
            "status": row.get("status", "UNKNOWN")
        }
    edges = []
    for rel in relationship_rows:
        source, target = rel["source_id"], rel["target_id"]
        if source in nodes and target in nodes:
            edges.append({
                "source": source, "target": target,
                "relationship": rel.get("relationship", "CONNECTED_TO"),
                "evidence_ref": rel.get("evidence_ref", "UNVERIFIED")
            })
    return {"nodes": nodes, "edges": edges}

def graph_neighbors(graph, equipment_id):
    result = []
    for edge in graph["edges"]:
        if edge["source"] == equipment_id:
            result.append({"equipment_id": edge["target"], "direction": "OUT", **edge})
        elif edge["target"] == equipment_id:
            result.append({"equipment_id": edge["source"], "direction": "IN", **edge})
    return result

def twin_snapshot(equipment_rows, latest_readings, active_alarms):
    reading_map = defaultdict(list)
    for row in latest_readings:
        reading_map[row["equipment_id"]].append(row)
    alarm_map = defaultdict(int)
    for alarm in active_alarms:
        alarm_map[alarm["equipment_id"]] += 1
    snapshots = []
    for eq in equipment_rows:
        eqid = eq["equipment_id"]
        readings = reading_map.get(eqid, [])
        states = [r.get("status", "UNKNOWN") for r in readings]
        if "OUTSIDE_MAXIMUM" in states or "OUTSIDE_MINIMUM" in states:
            state = "LIMIT_VIOLATION"
        elif any(s.startswith(("WARNING", "ABNORMAL")) for s in states):
            state = "ATTENTION"
        elif not readings:
            state = "NO_DATA"
        elif any(s in ("BAD_QUALITY", "UNCONFIGURED") for s in states):
            state = "DATA_QUALITY_OR_CONFIGURATION"
        else:
            state = "MONITORED"
        snapshots.append({
            **eq,
            "twin_status": state,
            "active_alarm_count": alarm_map[eqid],
            "latest_parameter_count": len(readings)
        })
    return snapshots

def relationship_template():
    return pd.DataFrame([
        {"source_id": "P-101", "target_id": "M-201", "relationship": "DRIVEN_BY", "evidence_ref": "DEMO_ONLY"},
        {"source_id": "T-301", "target_id": "M-201", "relationship": "SUPPLIES_POWER_TO", "evidence_ref": "DEMO_ONLY"}
    ])
