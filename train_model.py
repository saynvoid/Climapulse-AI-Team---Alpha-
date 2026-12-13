"""Train the danger level and danger type models and save them to risk_model.joblib.

Run:  python train_model.py
"""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "risk_training_data.csv"
MODEL_PATH = BASE_DIR / "risk_model.joblib"

FEATURES = ["change_score", "humidity", "rainfall_mm", "temperature_c"]
COLUMNS = FEATURES + ["danger_level", "danger_type"]

# (change_score, humidity, rainfall_mm, temperature_c, danger_level, danger_type)
DEFAULT_ROWS = [
    # Safe (10)
    (4, 38, 0.0, 22, "Safe", "No Hazard"),
    (8, 45, 1.2, 24, "Safe", "No Hazard"),
    (12, 52, 2.5, 20, "Safe", "No Hazard"),
    (6, 41, 0.5, 26, "Safe", "No Hazard"),
    (15, 55, 3.8, 19, "Safe", "No Hazard"),
    (3, 34, 0.0, 27, "Safe", "No Hazard"),
    (10, 48, 1.8, 23, "Safe", "No Hazard"),
    (18, 58, 4.5, 21, "Safe", "No Hazard"),
    (7, 36, 0.8, 28, "Safe", "No Hazard"),
    (13, 50, 2.9, 25, "Safe", "No Hazard"),
    # Watch (10)
    (34, 74, 18.0, 24, "Watch", "Moisture Buildup"),
    (38, 76, 22.5, 22, "Watch", "Moisture Buildup"),
    (41, 72, 16.0, 26, "Watch", "Moisture Buildup"),
    (36, 78, 24.0, 21, "Watch", "Moisture Buildup"),
    (50, 60, 8.0, 27, "Watch", "Surface Change"),
    (55, 64, 10.5, 25, "Watch", "Surface Change"),
    (47, 62, 7.0, 29, "Watch", "Surface Change"),
    (33, 42, 1.0, 36, "Watch", "Heat Stress"),
    (40, 38, 0.5, 38, "Watch", "Heat Stress"),
    (44, 46, 2.0, 35, "Watch", "Heat Stress"),
    # Action Needed (10)
    (78, 92, 95.0, 22, "Action Needed", "Flood Risk"),
    (85, 95, 120.0, 21, "Action Needed", "Flood Risk"),
    (72, 90, 85.5, 24, "Action Needed", "Flood Risk"),
    (90, 94, 110.0, 20, "Action Needed", "Flood Risk"),
    (68, 80, 50.0, 28, "Action Needed", "Erosion"),
    (74, 78, 58.0, 30, "Action Needed", "Erosion"),
    (81, 83, 62.5, 27, "Action Needed", "Erosion"),
    (92, 86, 38.0, 16, "Action Needed", "Landslide"),
    (96, 89, 44.0, 15, "Action Needed", "Landslide"),
    (88, 85, 32.5, 18, "Action Needed", "Landslide"),
]


def ensure_dataset() -> pd.DataFrame:
    """Load the CSV, creating the default 30-row dataset if it is missing."""
    if not DATA_PATH.exists():
        pd.DataFrame(DEFAULT_ROWS, columns=COLUMNS).to_csv(DATA_PATH, index=False)
        print(f"Created {DATA_PATH.name} with {len(DEFAULT_ROWS)} rows.")
    return pd.read_csv(DATA_PATH, keep_default_na=False)


def train() -> dict:
    df = ensure_dataset()
    X = df[FEATURES]

    level_model = RandomForestClassifier(n_estimators=100, random_state=42)
    level_model.fit(X, df["danger_level"])

    type_model = RandomForestClassifier(n_estimators=100, random_state=42)
    type_model.fit(X, df["danger_type"])

    bundle = {"level_model": level_model, "type_model": type_model, "features": FEATURES}
    joblib.dump(bundle, MODEL_PATH)

    print(f"Trained on {len(df)} rows.")
    print(f"  danger_level classes: {list(level_model.classes_)}")
    print(f"  danger_type classes:  {list(type_model.classes_)}")
    print(f"  level training accuracy: {level_model.score(X, df['danger_level']):.2f}")
    print(f"  type training accuracy:  {type_model.score(X, df['danger_type']):.2f}")
    print(f"Saved {MODEL_PATH.name}")
    return bundle


if __name__ == "__main__":
    train()
