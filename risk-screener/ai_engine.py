"""Image comparison and environmental risk prediction."""
from __future__ import annotations

import base64
import io
import json
import os
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
try:
    import requests
except ImportError:  # Local fallback remains usable before optional dependencies are installed.
    requests = None
try:
    from dotenv import load_dotenv
except ImportError:
    def load_dotenv(*args, **kwargs):
        return False
from PIL import Image, ImageChops, ImageEnhance, ImageStat

ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "risk_model.joblib"
load_dotenv(ROOT / ".env")


def _open_image(source) -> Image.Image:
    if isinstance(source, Image.Image):
        image = source.copy()
    elif isinstance(source, (str, Path)):
        image = Image.open(source)
    elif isinstance(source, bytes):
        image = Image.open(io.BytesIO(source))
    elif hasattr(source, "read"):
        if hasattr(source, "seek"):
            source.seek(0)
        image = Image.open(source)
    else:
        raise TypeError("Image must be a path, PIL image, bytes, or file-like object")
    image = image.convert("RGB")
    image.thumbnail((512, 512), Image.Resampling.LANCZOS)
    return image


def _local_difference(before: Image.Image, after: Image.Image) -> tuple[int, str]:
    before = before.resize((256, 256), Image.Resampling.BILINEAR)
    after = after.resize((256, 256), Image.Resampling.BILINEAR)
    a = np.asarray(before, dtype=np.float32) / 255.0
    b = np.asarray(after, dtype=np.float32) / 255.0
    pixel_delta = np.mean(np.abs(a - b))
    # Include coarse structural change while reducing sensitivity to small color shifts.
    gray_a = np.asarray(before.convert("L").resize((32, 32)), dtype=np.float32) / 255.0
    gray_b = np.asarray(after.convert("L").resize((32, 32)), dtype=np.float32) / 255.0
    structure_delta = float(np.mean(np.abs(gray_a - gray_b)))
    score = int(np.clip(round((0.72 * pixel_delta + 0.28 * structure_delta) * 4000), 0, 100))
    if score < 18:
        note = "The follow-up image shows little visible change from baseline."
    elif score < 48:
        note = "The follow-up image shows a moderate surface or moisture change."
    else:
        note = "The follow-up image shows substantial terrain or water change."
    return score, note


def _data_uri(image: Image.Image) -> str:
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=82)
    return "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


def analyze_visual_change(before_img, after_img) -> tuple[int, str]:
    before, after = _open_image(before_img), _open_image(after_img)
    fallback = _local_difference(before, after)
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    mock = os.getenv("USE_MOCK_VISION", "false").strip().lower() == "true"
    if mock or requests is None or not api_key or api_key == "your_openrouter_api_key_here":
        return fallback
    prompt = ('Compare the two terrain images. Return only a JSON object with '
              '"change_score" as an integer from 0 to 100 and "visual_note" as one short sentence. '
              'The first image is baseline; the second is follow-up.')
    payload = {
        "model": os.getenv("OPENROUTER_MODEL", "openrouter/free"),
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": prompt},
            {"type": "text", "text": "Baseline image:"},
            {"type": "image_url", "image_url": {"url": _data_uri(before)}},
            {"type": "text", "text": "Follow-up image:"},
            {"type": "image_url", "image_url": {"url": _data_uri(after)}},
        ]}],
        "response_format": {"type": "json_object"},
        "temperature": 0,
    }
    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json=payload,
            timeout=12,
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        if isinstance(content, list):
            content = "".join(part.get("text", "") for part in content if isinstance(part, dict))
        result = json.loads(content)
        score = int(result["change_score"])
        note = str(result["visual_note"]).strip()
        if not 0 <= score <= 100 or not note:
            raise ValueError("Invalid vision response")
        return score, note[:240]
    except Exception:
        return fallback


def predict_danger(
    before_img,
    after_img,
    humidity: float,
    rainfall_mm: float,
    temperature_c: float,
    preset_change_score: int | None = None,
) -> dict:
    """Compare images and predict level/type using the bundled trained classifiers."""
    if preset_change_score is None:
        change_score, visual_note = analyze_visual_change(before_img, after_img)
    else:
        change_score = int(np.clip(int(preset_change_score), 0, 100))
        _, visual_note = _local_difference(_open_image(before_img), _open_image(after_img))
        if change_score < 18:
            visual_note = "The follow-up image shows little visible change from baseline."
        elif change_score < 48:
            visual_note = "The follow-up image shows a moderate surface or moisture change."
        else:
            visual_note = "The follow-up image shows substantial terrain or water change."
    if not MODEL_PATH.exists():
        from train_model import main as train
        train()
    bundle = joblib.load(MODEL_PATH)
    row = pd.DataFrame([[change_score, float(humidity), float(rainfall_mm), float(temperature_c)]], columns=bundle["features"])
    level = str(bundle["level_model"].predict(row)[0])
    danger_type = str(bundle["type_model"].predict(row)[0])
    probabilities = bundle["level_model"].predict_proba(row)[0]
    classes = bundle["level_model"].classes_
    confidence = float(probabilities[list(classes).index(level)])
    return {
        "change_score": change_score,
        "visual_note": visual_note,
        "danger_level": level,
        "danger_type": danger_type,
        "confidence": confidence,
    }
