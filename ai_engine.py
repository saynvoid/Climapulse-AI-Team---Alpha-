"""Visual change comparison and threshold risk prediction helpers."""
from __future__ import annotations

import base64
import io
import json
import os
import re
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import requests
from dotenv import load_dotenv
from PIL import Image, ImageChops, ImageStat, UnidentifiedImageError

ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "risk_model.joblib"
FEATURES = ["change_score", "humidity", "rainfall_mm", "temperature_c"]
load_dotenv(ROOT / ".env")


def _read_image(source: Any) -> Image.Image:
    if isinstance(source, Image.Image):
        image = source.copy()
    elif isinstance(source, (str, Path)):
        image = Image.open(source)
    elif isinstance(source, (bytes, bytearray)):
        image = Image.open(io.BytesIO(source))
    elif hasattr(source, "read"):
        if hasattr(source, "seek"):
            source.seek(0)
        image = Image.open(source)
    else:
        raise ValueError("Unsupported image input")
    image.thumbnail((512, 512), Image.Resampling.LANCZOS)
    return image.convert("RGB")


def _fallback_visual_diff(before_img: Any, after_img: Any) -> dict[str, Any]:
    if before_img is None or after_img is None:
        return {"change_score": 0, "visual_note": "No image pair provided; using environmental thresholds."}
    try:
        before = _read_image(before_img).convert("L").resize((256, 256))
        after = _read_image(after_img).convert("L").resize((256, 256))
        diff = ImageChops.difference(before, after)
        mean_difference = ImageStat.Stat(diff).mean[0] / 255.0
        change_score = int(round(np.clip(mean_difference * 250, 0, 100)))
        if change_score < 10:
            note = "The images appear mostly similar, with little visible surface change."
        elif change_score < 35:
            note = "The images show some visible surface or vegetation changes."
        elif change_score < 65:
            note = "The images show a noticeable change across the visible area."
        else:
            note = "The images show extensive visible changes across the scene."
        return {"change_score": change_score, "visual_note": note}
    except (OSError, ValueError, TypeError, UnidentifiedImageError):
        return {"change_score": 0, "visual_note": "Images could not be compared; using environmental thresholds."}


def _to_data_uri(source: Any) -> str:
    image = _read_image(source)
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=80, optimize=True)
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"


def _valid_api_key(value: str | None) -> bool:
    return bool(value and value.strip() and "your_openrouter_api_key_here" not in value.lower() and value.strip().lower() not in {"none", "null", "changeme"})


def analyze_visual_change(before_img: Any, after_img: Any) -> dict[str, Any]:
    """Return a visual change score and a short note; fall back locally on any service issue."""
    api_key = os.getenv("OPENROUTER_API_KEY")
    if before_img is None or after_img is None:
        return _fallback_visual_diff(before_img, after_img)
    if os.getenv("USE_MOCK_VISION", "false").strip().lower() == "true" or not _valid_api_key(api_key):
        return _fallback_visual_diff(before_img, after_img)
    try:
        before_uri, after_uri = _to_data_uri(before_img), _to_data_uri(after_img)
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": os.getenv("OPENROUTER_MODEL", "openrouter/free"),
                "messages": [
                    {"role": "system", "content": "Compare the two images for physical surface, water, or vegetation change. Return only valid JSON with keys change_score (integer 0-100) and visual_note (one short sentence)."},
                    {"role": "user", "content": [
                        {"type": "text", "text": "Compare before and after in that order."},
                        {"type": "image_url", "image_url": {"url": before_uri}},
                        {"type": "image_url", "image_url": {"url": after_uri}},
                    ]},
                ],
                "temperature": 0,
            },
            timeout=12,
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        if isinstance(content, list):
            content = " ".join(part.get("text", "") for part in content if isinstance(part, dict))
        content = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", str(content), flags=re.IGNORECASE)
        result = json.loads(content)
        score = int(np.clip(int(result["change_score"]), 0, 100))
        note = str(result["visual_note"]).strip()
        return {"change_score": score, "visual_note": note[:300] or "Visual comparison completed."}
    except Exception:
        return _fallback_visual_diff(before_img, after_img)


def _number(value: Any, default: float = 0.0) -> float:
    try:
        number = float(value)
        return number if np.isfinite(number) else default
    except (TypeError, ValueError):
        return default


def _threshold_prediction(values: list[float]) -> tuple[str, str, float]:
    change, humidity, rainfall, temperature = values
    if change >= 60 or rainfall >= 120 or temperature >= 40:
        level = "Action Needed"
    elif change >= 20 or rainfall >= 35 or temperature >= 34 or humidity >= 85:
        level = "Watch"
    else:
        level = "Safe"
    if rainfall >= 35:
        kind = "Heavy rain and ground shift"
    elif temperature >= 34:
        kind = "Extreme heat and severe dry ground shift"
    elif change >= 20:
        kind = "Visible ground or vegetation change"
    else:
        kind = "None"
    return level, kind, 0.0


def predict_danger(
    before_img,
    after_img,
    humidity: float,
    rainfall_mm: float,
    temperature_c: float,
    preset_change_score: int | None = None,
) -> dict:
    """Combine visual comparison and model/threshold prediction into a UI-safe result."""
    visual = analyze_visual_change(before_img, after_img)
    change_score = int(np.clip(_number(preset_change_score, visual["change_score"]) if preset_change_score is not None else visual["change_score"], 0, 100))
    values = [change_score, _number(humidity), _number(rainfall_mm), _number(temperature_c)]
    danger_level, danger_type, confidence = _threshold_prediction(values)
    try:
        if MODEL_PATH.exists() and MODEL_PATH.stat().st_size > 0:
            bundle = joblib.load(MODEL_PATH)
            row = np.array([values], dtype=float)
            level_model, type_model = bundle["level_model"], bundle["type_model"]
            danger_level = str(level_model.predict(row)[0])
            danger_type = str(type_model.predict(row)[0])
            try:
                confidence = float(np.max(level_model.predict_proba(row)[0]))
            except (AttributeError, ValueError):
                confidence = 0.0
    except Exception:
        danger_level, danger_type, confidence = _threshold_prediction(values)
    return {
        "change_score": change_score,
        "visual_note": visual["visual_note"],
        "danger_level": danger_level,
        "danger_type": danger_type,
        "confidence": float(np.clip(confidence, 0.0, 1.0)),
    }
