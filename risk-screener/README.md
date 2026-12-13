# Visual Change + Threshold Risk Screener

A small Streamlit application that compares baseline and follow-up terrain images, estimates a visual change score, and combines it with weather inputs in two bundled random forest classifiers.

## Run it

From this directory, install dependencies and launch the app:

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

The checked-in demo scenarios work without credentials. To enable OpenRouter image analysis, copy `.env.example` to `.env`, set `OPENROUTER_API_KEY`, and optionally set `OPENROUTER_MODEL`. Keep `.env` private; it is ignored by Git. Set `USE_MOCK_VISION=true` to force local image comparison.

## Use the screener

Choose a demo scenario or upload a baseline and follow-up image. Enter humidity, recent rainfall, and temperature, then select **Assess change and risk**. The result includes a 0–100 change score, a predicted risk level, likely change type, model confidence, and a short visual note.

The local vision fallback compares resized RGB pixels and coarse grayscale structure. The model is trained on the balanced, synthetic 30-row dataset in `risk_training_data.csv`; its output is a screening aid and is not a field inspection or official hazard determination.

## Retrain

```bash
python train_model.py
```

This writes `risk_model.joblib` next to the source files. If the CSV is missing, the training script creates the 30-row dataset first.
