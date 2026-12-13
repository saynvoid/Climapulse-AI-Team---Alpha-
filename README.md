# Climapulse

### Visual Change + Threshold Risk Screener

**See the change. Know when to act.** Climapulse is a field-monitoring prototype that compares site imagery with local weather conditions and turns the result into a clear first-pass risk assessment.

**Team:** Climapulse AI Team Alpha · **Members:** Subarna Pathak, Shreyansh Thakur, Sanjay Tamang, and Biraj Sharma

> **Prototype scope:** Climapulse is a screening aid, not a validated early-warning system. Its training examples are synthetic, weather values are entered manually or supplied by illustrative demo presets, and every result needs human review.

## The problem

Field teams, local authorities, and infrastructure or watershed managers may have before-and-after site images and weather observations but no quick way to review them together. Changes such as widened channels, standing water, exposed soil, or vegetation loss can be hard to spot consistently, especially when teams must triage many locations.

Climapulse explores a lightweight first-pass workflow: compare two images, add current site conditions, surface possible risk signals, and give reviewers a concise starting point for deciding where to investigate.

## Product preview

### Inspect image change

Compare the baseline and latest images side by side, or switch on the pixel-difference highlight to inspect areas with stronger visual changes.

![Climapulse comparing a baseline satellite image with a highlighted change map](docs/screenshots/change-highlight.png)

### Review risk signals

The assessment summarizes the risk level, likely hazard type, visual-change score, model probabilities, triggered safety rules, and a recommended next step.

![Climapulse assessment showing risk level, visual-change score, threshold checks, and probability chart](docs/screenshots/assessment-result.png)

### Bring your own images

Upload an earlier and latest JPG or PNG image, enter site conditions, and run the same assessment workflow.

![Climapulse image-upload workflow with editable weather inputs](docs/screenshots/upload-workflow.png)

## What the prototype does

- **Compares imagery:** OpenRouter vision analysis when configured; otherwise a local Pillow and NumPy pixel comparison. The interactive difference preview is a lightweight visual aid.
- **Combines site conditions:** relative humidity, recent rainfall, and temperature are entered by the user or set by a demo scenario.
- **Predicts a risk level and hazard type:** two scikit-learn Random Forest classifiers use the visual-change score and weather values.
- **Applies transparent safety rules:** fixed thresholds can raise the model's risk level, never lower it.
- **Explains the result:** shows confidence, visual-change score, triggered rules, risk-level and hazard-type probabilities, and recommended action.
- **Exports the assessment:** download the full result as JSON.

### Prototype flow

```mermaid
flowchart LR
    A[Earlier and latest images] --> B[Vision model or local pixel comparison]
    B --> C[Visual change score]
    D[Humidity, rainfall, temperature] --> E[Random Forest risk models]
    C --> E
    E --> F[Predicted risk and hazard]
    G[Fixed safety thresholds] --> H[Final screening level]
    F --> H
    H --> I[Assessment, charts, recommendation, JSON]
```

## Run locally

### Requirements

- Python 3.11 or later
- Git (to clone the repository)
- An OpenRouter API key only if you want to use remote vision analysis; local comparison works without one

### Windows PowerShell

```powershell
git clone https://github.com/saynvoid/Climapulse-AI-Team---Alpha-.git
cd Climapulse-AI-Team---Alpha-
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app.py
```

### macOS or Linux

```bash
git clone https://github.com/saynvoid/Climapulse-AI-Team---Alpha-.git
cd Climapulse-AI-Team---Alpha-
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app.py
```

Streamlit prints a local URL in the terminal and opens the app in your browser. No OpenRouter key is required for the demo: without a usable key, Climapulse automatically uses local image comparison.

## Configure OpenRouter vision

1. Copy `.env.example` to `.env`.
2. Put your own OpenRouter key in `OPENROUTER_API_KEY` and choose a model in `OPENROUTER_MODEL`.
3. Set `USE_MOCK_VISION=false` to allow remote vision requests.
4. Restart the app after changing environment values.

The `.env.example` template uses `openrouter/free`. If `OPENROUTER_MODEL` is unset, the engine's code fallback is `meta/muse-ember-1.1:free`. OpenRouter credentials are read by the backend and must not be committed or placed in `app.py`.

To always use local pixel comparison, set:

```dotenv
USE_MOCK_VISION=true
```

The app falls back to local comparison if an OpenRouter request fails. Remote vision requests send the two selected images to the configured OpenRouter model; do not upload images unless you are allowed to share them with that service.

## Risk rules

Thresholds can escalate a classifier result:

| Minimum level | Trigger |
| --- | --- |
| **Watch** | Visual-change score ≥ 35; rainfall ≥ 20 mm; or temperature ≥ 35 °C |
| **Action Needed** | Visual-change score ≥ 70; rainfall ≥ 80 mm; or humidity ≥ 90% together with rainfall ≥ 40 mm |

The `Watch` recommendation is to increase monitoring and re-check conditions. `Action Needed` recommends an inspection and preparation of protective measures. These are prototype prompts for human review, not operational instructions.

## Data sources and provenance

| Data | Source and use |
| --- | --- |
| Risk-model training examples | [`risk_training_data.csv`](risk_training_data.csv) contains synthetic examples for the prototype classifiers. The default examples are defined in [`train_model.py`](train_model.py). No public risk-label dataset or live weather feed is used. |
| Demo satellite image pair | The included before/after image shows Betrawati and Gerkhu, Nepal, with imagery dated **12 and 27 August 2026**, around the 26 August flood. Credit: **European Union, Copernicus Sentinel-2 imagery**. [EU Space Support Office — Aftermath of Nepal flash flood](https://eu-space.europa.eu/components/earth-observation-copernicus/image-of-the-day/aftermath-nepal-flash-flood). See the source page for its credit and usage details. |
| Demo weather values | The three presets in `app.py` are illustrative inputs, not measurements pulled from a weather station. Uploaded-image mode also uses manually entered conditions. |

The demo pair is useful for demonstrating the interface; it is not a labeled training example or evidence that the model detects real-world hazards reliably. The difference preview is pixel-based, not a geospatial registration or remote-sensing classification workflow. Image alignment, lighting, season, resolution, and compression can all affect it.

## Tools and credits

| Tool | Role |
| --- | --- |
| [Python](https://www.python.org/) | Application and model code |
| [Streamlit](https://streamlit.io/) | Interactive web dashboard |
| [scikit-learn](https://scikit-learn.org/) | Random Forest classifiers |
| [NumPy](https://numpy.org/), [pandas](https://pandas.pydata.org/), [Pillow](https://python-pillow.org/) | Data handling and image comparison |
| [Joblib](https://joblib.readthedocs.io/), [Requests](https://requests.readthedocs.io/), [python-dotenv](https://github.com/theskumar/python-dotenv) | Model persistence, HTTP requests, and local configuration |
| [Google Fonts](https://fonts.google.com/) | DM Sans, Manrope, and DM Mono typography |
| [OpenRouter](https://openrouter.ai/docs) | Optional remote vision-model API; model selected through `OPENROUTER_MODEL` |
| [OpenAI Codex](https://openai.com/codex/) | AI-assisted development and documentation |
| [Copernicus Sentinel-2](https://eu-space.europa.eu/components/earth-observation-copernicus/image-of-the-day/aftermath-nepal-flash-flood) | Credited source for the bundled demo satellite image pair |

## Project files

| Path | Purpose |
| --- | --- |
| `app.py` | Streamlit interface, image comparison, and JSON report |
| `ai_engine.py` | Vision analysis, risk-model loading, predictions, and thresholds |
| `train_model.py` | Training script for the two classifiers |
| `risk_training_data.csv` | Synthetic training examples |
| `risk_model.joblib` | Saved model bundle |
| `demo_images/` | Bundled before/after demo imagery |
| `docs/screenshots/` | Screenshots used in this README |
| `.env.example` | Safe configuration template |

## Retrain the classifiers

After editing the training CSV, run:

```bash
python train_model.py
```

The script writes a new `risk_model.joblib` in the project directory.
