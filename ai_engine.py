"""Load the trained risk model and return a prediction."""
from pathlib import Path
import joblib

MODEL_PATH = Path(__file__).parent / "risk_model.joblib"

def predict_risk(temperature_c: float, rainfall_mm: float, wind_kmh: float, humidity_pct: float) -> tuple[str, float]:
    if not MODEL_PATH.exists() or MODEL_PATH.stat().st_size == 0:
        raise FileNotFoundError("Model not found. Run `python train_model.py` first.")
    bundle = joblib.load(MODEL_PATH)
    values = [[temperature_c, rainfall_mm, wind_kmh, humidity_pct]]
    model = bundle["model"]
    label = str(model.predict(values)[0])
    confidence = float(max(model.predict_proba(values)[0]))
    return label, confidence
