"""Train and save a small demo risk classifier."""
from pathlib import Path
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

ROOT = Path(__file__).parent
DATA = pd.read_csv(ROOT / "risk_training_data.csv")
FEATURES = ["temperature_c", "rainfall_mm", "wind_kmh", "humidity_pct"]
model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight="balanced")
model.fit(DATA[FEATURES], DATA["risk"])
joblib.dump({"model": model, "features": FEATURES}, ROOT / "risk_model.joblib")
print(f"Saved model using {len(DATA)} demo rows.")
