# Climapulse AI Team Alpha: Visual Change + Threshold Risk Screener

Climapulse is a Streamlit dashboard for comparing before/after site images and combining visible change with humidity, rainfall, and temperature to screen for environmental hazards. Results include a risk level (Safe, Watch, or Action Needed), a likely hazard type, and recommended next steps.

## Quick start

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py

The saved risk model and demo before/after image pair are included. The vision stage uses OpenRouter when configured, and falls back to local image comparison when no usable API key is available or the request fails.

## What it does

Climapulse AI compares *before and after site images* alongside local weather inputs (*humidity*, *rainfall*, and *temperature*) to screen areas for environmental hazards.

- *Measures visual change:* Scores visible differences between two images from *0 to 100* 
- *Predicts risk level:* Combines the visual change score and weather readings using two *RandomForest*
- *Gives clear output:* Shows a risk level (*Safe*, *Watch*, or *Action Needed*).


## How it works

1. Compare two site images and calculate a visual change score from 0 to 100.
2. Combine that score with weather inputs using two RandomForest classifiers.
3. Apply fixed safety thresholds that can raise the model's risk level.
4. Display the risk assessment, confidence, threshold checks, and recommended response.

The training data is synthetic. Treat the output as a screening aid that flags sites for review, not as a replacement for an on-site assessment.

## Preview of Website:
  <img width="1340" height="617" alt="image" src="https://github.com/user-attachments/assets/69c2c85f-bb75-4467-9950-282c2b92126b" />
  <img width="1693" height="788" alt="image" src="https://github.com/user-attachments/assets/85139149-135b-45be-a2c3-d06d90a8582f" />
  <img width="1911" height="910" alt="957929461_1845339469917083_583476470932175559_n (1)" src="https://github.com/user-attachments/assets/119d3c13-94e9-4c56-be7a-9413516bc089" />
  <img width="1672" height="758" alt="image" src="https://github.com/user-attachments/assets/fabe3187-c182-4cff-8a4a-cc6bd09d02c3" />

## Data and Sources

- **Training Dataset (risk_training_data.csv):** Synthetic/demo data created for hackathon testing and demonstration purposes—not real-world emergency or life-safety records.
- **Demo Imagery (demo_images/):** Sample before/after site images included in the repository for local testing and demo runs. [TODO: Add exact source link or credit if downloaded from an external site]
- *User / Runtime Inputs:* Paired before/after images (uploaded or preset) along with environmental inputs (humidity, rainfall_mm, and temperature_c).
- *Tools & Frameworks:*
  - *Streamlit:* [https://streamlit.io/](https://streamlit.io/) — Interactive web dashboard (app.py).
  - *scikit-learn:* [https://scikit-learn.org/](https://scikit-learn.org/) — RandomForestClassifier training and inference (train_model.py / ai_engine.py).
  - *OpenRouter:* [https://openrouter.ai/](https://openrouter.ai/) — Vision model API when configured, with local image comparison fallback when no API key is set or USE_MOCK_VISION=true.
## Tools and Credits

- *Tools & Frameworks:*
  - *Streamlit:* [https://streamlit.io/](https://streamlit.io/) — Interactive web dashboard (app.py).
  - *scikit-learn:* [https://scikit-learn.org/](https://scikit-learn.org/) — RandomForestClassifier training and risk classification (train_model.py / ai_engine.py).
  - *OpenRouter:* [https://openrouter.ai/](https://openrouter.ai/) — Vision model API when configured, with local image comparison fallback when no API key is set or USE_MOCK_VISION=true.
- *Team Credits (Team Alpha):*
  - Subarna Pathak
  - Shreyansh Thakur
  - Sanjaya Tamang
  - Biraj Sharma


  
## Vision model configuration

Copy .env.example to .env and add an OpenRouter API key. .env is ignored by Git and must remain private. Set USE_MOCK_VISION=true to force local image comparison.

## Project files

- app.py: Streamlit dashboard
- ai_engine.py: image scoring, model loading, and risk rules
- train_model.py: trains and saves the classifiers
- risk_training_data.csv: sample training data
- demo_images/: included before/after image pair
app.py
app.py
