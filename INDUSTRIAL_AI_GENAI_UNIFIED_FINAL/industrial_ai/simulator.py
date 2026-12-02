from datetime import datetime, timezone
import random

def generate_demo_readings(config):
    """Synthetic training data only; never represents validated plant limits."""
    results = []
    for eq_id, eq in config.get("equipment", {}).items():
        for parameter, p in eq.get("parameters", {}).items():
            low = p.get("normal_low")
            high = p.get("normal_high")
            if low is None or high is None:
                continue
            value = random.uniform(low, high)
            # Occasional synthetic excursions demonstrate the alarm path.
            if random.random() < 0.12 and p.get("warning_high") is not None:
                value = p["warning_high"] + max(0.1, (high-low)*0.08)
            results.append({
                "equipment_id": eq_id, "parameter": parameter,
                "value": round(value, 3), "unit": p.get("unit", ""),
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "quality": "GOOD"
            })
    return results
