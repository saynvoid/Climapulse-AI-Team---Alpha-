# Climapulse AI Team Alpha: Visual Change + Threshold Risk Screener

Repository: https://github.com/saynvoid/Climapulse-AI-Team---Alpha-

A small Streamlit app that scores how much a site changed between two photos, combines that score with
humidity, rainfall, and temperature, and returns a danger level (`Safe`, `Watch`, `Action Needed`) plus a
danger type such as `Flood Risk` or `Erosion`.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

`risk_model.joblib` and the demo images are already included, so the app runs right away. The included
`.env` configures the OpenRouter vision model for local use; keep it private and out of source control.

## Project layout

| File | Purpose |
| --- | --- |
| `app.py` | Streamlit interface with demo scenarios, uploads, and a result view |
| `ai_engine.py` | Image scoring, model loading, threshold rules, and `predict_danger()` |
| `train_model.py` | Trains the two RandomForest models and writes `risk_model.joblib` |
| `risk_training_data.csv` | 120 balanced synthetic training rows (40 per level) |
| `risk_model.joblib` | Saved `level_model`, `type_model`, and feature list |
| `demo_images/` | Three before/after pairs: safe, watch, action |
| `.env.example` | Template for local configuration |

## How it works

1. **Visual change score (0-100).** Both images are resized to at most 512x512 RGB. With an OpenRouter key,
   a vision model returns `{"change_score": int, "visual_note": str}`. Without a key, in mock mode, or on any
   error, timeout, or invalid reply, a deterministic Pillow + numpy pixel comparison is used instead.
2. **Model prediction.** The score, humidity, rainfall, and temperature feed two RandomForest classifiers
   (100 trees, `random_state=42`): one for danger level, one for danger type.
3. **Threshold rules.** Fixed rules can raise the level but never lower it:
   - Action Needed: change score 70 or more, rainfall 80 mm or more, or humidity 90% or more with rainfall 40 mm or more.
   - Watch: change score 35 or more, rainfall 20 mm or more, or temperature 35 C or more.

## Using the vision model

```bash
cp .env.example .env
```

Edit `.env`:

```
OPENROUTER_API_KEY=your_openrouter_api_key_here
OPENROUTER_MODEL=meta/muse-ember-1.1:free
USE_MOCK_VISION=false
```

Set `USE_MOCK_VISION=true` to force the local comparison. Never commit `.env`; it is listed in `.gitignore`.

## Using the engine from Python

```python
from ai_engine import predict_danger

result = predict_danger(
    "demo_images/action_before.jpg",
    "demo_images/action_after.jpg",
    humidity=92,
    rainfall_mm=95,
    temperature_c=22,
)
print(result["level"], result["danger_type"], result["change_score"])
```

Pass `preset_change_score=<0-100>` to skip image analysis. Images can be file paths, `PIL.Image` objects,
raw bytes, or file-like objects.

## Retraining

Edit `risk_training_data.csv` and run:

```bash
python train_model.py
```

If the CSV is missing, the script recreates the default 30-row dataset.

## Notes

The training set is synthetic. Treat the output as a screening aid that flags sites for review,
not as a replacement for an on-site assessment.
