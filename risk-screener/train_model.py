"""Train and save the visual change risk classifiers."""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "risk_training_data.csv"
MODEL_PATH = ROOT / "risk_model.joblib"
FEATURES = ["change_score", "humidity", "rainfall_mm", "temperature_c"]


def make_training_data() -> pd.DataFrame:
    rows = []
    for i in range(10):
        rows.append((3 + i * 2.7, 38 + (i * 7) % 22, (i * 3) % 13, 19 + (i * 3) % 11, "Safe", "No significant change"))
    watch_types = ["Moisture shift", "Surface erosion", "Moisture shift", "Vegetation loss", "Surface erosion", "Moisture shift", "Vegetation loss", "Surface erosion", "Moisture shift", "Vegetation loss"]
    for i in range(10):
        rows.append((30 + i * 3.3, 55 + (i * 5) % 25, 18 + (i * 4) % 28, 18 + (i * 3) % 10, "Watch", watch_types[i]))
    action_types = ["Flooding", "Surface erosion", "Flooding", "Landslide risk", "Surface erosion", "Flooding", "Landslide risk", "Flooding", "Landslide risk", "Surface erosion"]
    for i in range(10):
        rows.append((62 + i * 4, 76 + (i * 3) % 20, 55 + i * 9, 16 + (i * 3) % 9, "Action Needed", action_types[i]))
    return pd.DataFrame(rows, columns=[*FEATURES, "danger_level", "danger_type"])


def main() -> None:
    if not DATA_PATH.exists():
        make_training_data().to_csv(DATA_PATH, index=False)
    data = pd.read_csv(DATA_PATH)
    missing = set([*FEATURES, "danger_level", "danger_type"]) - set(data.columns)
    if missing:
        raise ValueError(f"Training data is missing columns: {', '.join(sorted(missing))}")
    level_model = RandomForestClassifier(n_estimators=100, random_state=42)
    type_model = RandomForestClassifier(n_estimators=100, random_state=42)
    level_model.fit(data[FEATURES], data["danger_level"])
    type_model.fit(data[FEATURES], data["danger_type"])
    joblib.dump({"level_model": level_model, "type_model": type_model, "features": FEATURES}, MODEL_PATH)
    print(f"Saved trained models to {MODEL_PATH}")


if __name__ == "__main__":
    main()
