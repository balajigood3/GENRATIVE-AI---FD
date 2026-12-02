"""Offline predictive-maintenance prototype.

Models are trained only on synthetic demonstration data unless a governed,
validated site dataset is deliberately supplied. Synthetic metrics are NOT
evidence of real-plant predictive performance.
"""
from dataclasses import dataclass
from pathlib import Path
import json
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    mean_absolute_error, mean_squared_error, r2_score,
    confusion_matrix
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
import joblib

FEATURES = [
    "vibration_mm_s", "bearing_temp_c", "winding_temp_c",
    "current_pct", "load_pct", "runtime_hours",
    "starts_per_day", "lubricant_age_days", "temperature_rise_rate"
]
ASSET_TYPES = ["pump", "motor", "transformer", "turbine", "generator", "compressor", "bearing"]

def make_synthetic_dataset(n=2400, random_state=42):
    """Create explicitly synthetic data for pipeline testing, not plant prediction."""
    rng = np.random.default_rng(random_state)
    rows = []
    for _ in range(n):
        asset = rng.choice(ASSET_TYPES)
        vibration = float(np.clip(rng.normal(2.8, 1.5), 0.1, 12))
        bearing_temp = float(np.clip(rng.normal(62, 13), 20, 125))
        winding_temp = float(np.clip(rng.normal(78, 17), 20, 155))
        current_pct = float(np.clip(rng.normal(72, 18), 10, 145))
        load_pct = float(np.clip(rng.normal(70, 20), 5, 120))
        runtime = float(rng.uniform(100, 65000))
        starts = float(np.clip(rng.normal(5, 3), 0, 25))
        lube_age = float(np.clip(rng.normal(35, 25), 0, 180))
        temp_rise = float(np.clip(rng.normal(0.15, 0.16), -0.2, 1.2))

        asset_factor = {
            "pump": 1.0, "motor": 0.9, "transformer": 0.8,
            "turbine": 1.15, "generator": 1.05,
            "compressor": 1.2, "bearing": 1.25
        }[asset]
        stress = (
            max(0, vibration - 2.0) * 0.19
            + max(0, bearing_temp - 65) * 0.012
            + max(0, winding_temp - 85) * 0.008
            + max(0, current_pct - 85) * 0.009
            + max(0, load_pct - 90) * 0.012
            + max(0, lube_age - 30) * 0.004
            + max(0, temp_rise - 0.2) * 0.20
            + max(0, runtime - 30000) / 100000
        ) * asset_factor
        stress = float(np.clip(stress + rng.normal(0, 0.08), 0, 2.5))
        rul_hours = float(np.clip(1800 / (0.35 + stress) + rng.normal(0, 90), 24, 5000))
        failure_30d = int(rul_hours <= 720 or stress > 1.25)
        rows.append({
            "asset_type": asset, "vibration_mm_s": vibration,
            "bearing_temp_c": bearing_temp, "winding_temp_c": winding_temp,
            "current_pct": current_pct, "load_pct": load_pct,
            "runtime_hours": runtime, "starts_per_day": starts,
            "lubricant_age_days": lube_age,
            "temperature_rise_rate": temp_rise,
            "synthetic_stress_index": stress,
            "rul_hours_label": rul_hours,
            "failure_within_30d": failure_30d
        })
    return pd.DataFrame(rows)

def _pipeline(estimator):
    return Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("model", estimator)
    ])

def train_and_validate(output_dir="models", random_state=42):
    """Train local models and return holdout metrics. Dataset is synthetic."""
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    df = make_synthetic_dataset(random_state=random_state)
    X = df[FEATURES]
    y_cls = df["failure_within_30d"]
    y_reg = df["rul_hours_label"]
    X_train, X_test, yc_train, yc_test, yr_train, yr_test = train_test_split(
        X, y_cls, y_reg, test_size=0.25, random_state=random_state,
        stratify=y_cls
    )
    classifier = _pipeline(RandomForestClassifier(
        n_estimators=180, max_depth=10, min_samples_leaf=3,
        class_weight="balanced", random_state=random_state, n_jobs=-1
    ))
    regressor = _pipeline(RandomForestRegressor(
        n_estimators=180, max_depth=12, min_samples_leaf=3,
        random_state=random_state, n_jobs=-1
    ))
    classifier.fit(X_train, yc_train)
    regressor.fit(X_train, yr_train)

    pred_cls = classifier.predict(X_test)
    pred_rul = np.maximum(0, regressor.predict(X_test))
    metrics = {
        "dataset": "synthetic_demo_only",
        "rows": int(len(df)),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "classification": {
            "accuracy": float(accuracy_score(yc_test, pred_cls)),
            "precision": float(precision_score(yc_test, pred_cls, zero_division=0)),
            "recall": float(recall_score(yc_test, pred_cls, zero_division=0)),
            "f1": float(f1_score(yc_test, pred_cls, zero_division=0)),
            "confusion_matrix": confusion_matrix(yc_test, pred_cls).tolist()
        },
        "rul_regression": {
            "mae_hours": float(mean_absolute_error(yr_test, pred_rul)),
            "rmse_hours": float(mean_squared_error(yr_test, pred_rul) ** 0.5),
            "r2": float(r2_score(yr_test, pred_rul))
        },
        "warning": "Synthetic validation metrics are not evidence of real-asset accuracy."
    }
    joblib.dump(classifier, output / "failure_30d_classifier.joblib")
    joblib.dump(regressor, output / "rul_regressor.joblib")
    (output / "validation_metrics.json").write_text(
        json.dumps(metrics, indent=2), encoding="utf-8"
    )
    return classifier, regressor, metrics

def load_models(model_dir="models"):
    d = Path(model_dir)
    c, r = d / "failure_30d_classifier.joblib", d / "rul_regressor.joblib"
    if not c.exists() or not r.exists():
        return None, None
    return joblib.load(c), joblib.load(r)

def assess_asset(features, asset_type="pump", model_dir="models"):
    classifier, regressor = load_models(model_dir)
    if classifier is None or regressor is None:
        classifier, regressor, _ = train_and_validate(model_dir)
    row = {k: float(features.get(k, np.nan)) for k in FEATURES}
    frame = pd.DataFrame([row], columns=FEATURES)
    probability = float(classifier.predict_proba(frame)[0][1])
    rul = float(max(0, regressor.predict(frame)[0]))
    band = "CRITICAL" if probability >= 0.75 else (
        "HIGH" if probability >= 0.50 else (
            "WATCH" if probability >= 0.25 else "LOW"
        )
    )
    return {
        "asset_type": asset_type,
        "failure_probability_30d": probability,
        "estimated_rul_hours": rul,
        "risk_band": band,
        "model_status": "SYNTHETIC_DEMO_MODEL",
        "disclaimer": "Not for operational decisions. Requires site data, validation and reliability-engineer approval."
    }

def model_metrics(model_dir="models"):
    p = Path(model_dir) / "validation_metrics.json"
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))
