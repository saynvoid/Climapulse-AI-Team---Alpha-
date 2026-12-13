# Climapulse AI Team Alpha: Visual Change + Threshold Risk Screener

Climapulse is a Streamlit dashboard for comparing before/after site images and combining visible change with humidity, rainfall, and temperature to screen for environmental hazards. Results include a risk level (`Safe`, `Watch`, or `Action Needed`), a likely hazard type, and recommended next steps.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The saved risk model and demo before/after image pair are included. The vision stage uses OpenRouter when configured, and falls back to local image comparison when no usable API key is available or the request fails.

## How it works

1. Compare two site images and calculate a visual change score from 0 to 100.
2. Combine that score with weather inputs using two RandomForest classifiers.
3. Apply fixed safety thresholds that can raise the model's risk level.
4. Display the risk assessment, confidence, threshold checks, and recommended response.

The training data is synthetic. Treat the output as a screening aid that flags sites for review, not as a replacement for an on-site assessment.

## Vision model configuration

Copy `.env.example` to `.env` and add an OpenRouter API key. `.env` is ignored by Git and must remain private. Set `USE_MOCK_VISION=true` to force local image comparison.

## Project files

- `app.py`: Streamlit dashboard
- `ai_engine.py`: image scoring, model loading, and risk rules
- `train_model.py`: trains and saves the classifiers
- `risk_training_data.csv`: sample training data
- `demo_images/`: included before/after image pair
