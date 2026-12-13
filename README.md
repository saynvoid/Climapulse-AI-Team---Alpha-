## Visual Change + Threshold Risk Screener   # Climapulse-AI-Team---Alpha- #

## Hackathon Status : Work in Progress

## Overview:
   **Visual Change + Threshold Risk Screener** is a single-screen environmental and climate hazard evaluation tool. 
   It is a AI-powered climate disaster prediction platform featuring real-time environmental datasets, predictive ML models, and an interactive web dashboard.
## How it Works:
    The system evaluates environmental risk in a single-screen flow across two layers:
      1. **Inputs:** Takes paired **before/after** images (or a demo preset) along with local weather metrics (`humidity`, `rainfall_mm`, and `temperature_c`).
      2. **Layer 1 — Visual Change Check (`ai_engine.py`):** Compares the before and after images using the OpenRouter Vision API (with local/cached fallback support) to get a `change_score` (`0–100`) and a short `visual_note`. `[TODO: confirm final fallback/API details]`
      3. **Layer 2 — Risk Prediction (`predict_danger()` & `risk_model.joblib`):** Combines `change_score` with the weather inputs and safety thresholds to output the `danger_level` (**Safe**, **Watch**, or **Action Needed**), `danger_type`, and recommended `advice`.
      4. **Dashboard View (`app.py`):** Displays the status badge, metrics, and visual comparison on screen. 
      
## Risk screener demo

Install dependencies with `python -m pip install -r requirements.txt`, train the model with `python train_model.py`, then start the interface with `streamlit run app.py`.

The demo dataset is synthetic and intended for local demonstration only.

Authors: Subarna Pathak, Shreyansh Thakur, Sanjay Tamang, Biraj Sharma
