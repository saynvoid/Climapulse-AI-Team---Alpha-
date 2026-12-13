"""Train the two demo danger classifiers from the project CSV."""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "risk_training_data.csv"
MODEL_PATH = ROOT / "risk_model.joblib"
FEATURES = ["change_score", "humidity", "rainfall_mm", "temperature_c"]
REQUIRED = FEATURES + ["danger_level", "danger_type"]


def fallback_data() -> pd.DataFrame:
    """Return a small deterministic sample set for a fresh project checkout."""
    rows = [
        (2, 35, 0, 18, "Safe", "None"), (5, 42, 2, 21, "Safe", "None"),
        (8, 50, 4, 24, "Safe", "None"), (10, 55, 8, 26, "Safe", "None"),
        (12, 60, 12, 22, "Safe", "None"), (16, 65, 18, 25, "Watch", "Heavy rain"),
        (20, 70, 25, 27, "Watch", "Heavy rain"), (24, 75, 35, 28, "Watch", "Heavy rain"),
        (28, 80, 50, 24, "Watch", "Ground shift"), (32, 82, 65, 26, "Watch", "Ground shift"),
        (38, 68, 5, 34, "Watch", "Extreme heat"), (44, 60, 0, 38, "Action Needed", "Extreme heat and dry ground shift"),
        (52, 65, 90, 29, "Action Needed", "Heavy rain and ground shift"), (60, 78, 120, 25, "Action Needed", "Heavy rain and ground shift"),
        (67, 55, 2, 41, "Action Needed", "Extreme heat and dry ground shift"), (72, 88, 140, 23, "Action Needed", "Heavy rain and ground shift"),
        (78, 48, 0, 43, "Action Needed", "Extreme heat and dry ground shift"), (84, 92, 180, 27, "Action Needed", "Heavy rain and ground shift"),
        (90, 70, 110, 36, "Action Needed", "Extreme heat and severe dry ground shift"), (96, 95, 220, 31, "Action Needed", "Heavy rain and ground shift"),
    ]
    return pd.DataFrame(rows, columns=REQUIRED)


def load_training_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        data = fallback_data()
        data.to_csv(DATA_PATH, index=False)
        print(f"Training CSV was missing; created a {len(data)}-row fallback dataset.")
        return data

    try:
        raw = pd.read_csv(DATA_PATH)
    except (OSError, pd.errors.ParserError, UnicodeError) as exc:
        print(f"Could not read training CSV ({exc}); using fallback rows in memory.")
        return fallback_data()

    if not set(REQUIRED).issubset(raw.columns):
        print("Training CSV does not have the required columns; using fallback rows in memory.")
        return fallback_data()

    data = raw[REQUIRED].copy()
    for column in FEATURES:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    data = data.replace([np.inf, -np.inf], np.nan)
    data = data.dropna(subset=["danger_level", "danger_type"])
    if data.empty:
        print("Training CSV has no usable labels; using fallback rows in memory.")
        return fallback_data()
    data[FEATURES] = data[FEATURES].fillna(data[FEATURES].median()).fillna(0)
    data["danger_level"] = data["danger_level"].astype(str).str.strip()
    data["danger_type"] = data["danger_type"].astype(str).str.strip()
    data = data[(data["danger_level"] != "") & (data["danger_type"] != "")]
    return data if not data.empty else fallback_data()


def main() -> None:
    data = load_training_data()
    level_model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight="balanced")
    type_model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight="balanced")
    level_model.fit(data[FEATURES], data["danger_level"])
    type_model.fit(data[FEATURES], data["danger_type"])
    joblib.dump({"level_model": level_model, "type_model": type_model, "feature_columns": FEATURES}, MODEL_PATH)
    print(f"Training rows: {len(data)}")
    print(f"Danger levels learned: {', '.join(map(str, level_model.classes_))}")
    print(f"Danger types learned: {', '.join(map(str, type_model.classes_))}")
    print(f"Saved trained models to {MODEL_PATH.name}.")


if __name__ == "__main__":
    main()
