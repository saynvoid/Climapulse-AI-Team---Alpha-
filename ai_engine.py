"""Vision + risk engine for the Visual Change + Threshold Risk Screener.

Two stages:
1. analyze_visual_change() scores how much a scene changed between two images
   (0-100) using an OpenRouter vision model, or a local Pillow + numpy
   comparison when no API key is set, mock mode is on, or the call fails.
2. predict_danger() combines that score with humidity, rainfall, and
   temperature, runs the trained RandomForest models, and applies fixed
   safety thresholds that can raise (never lower) the predicted level.
"""
from __future__ import annotations

import base64
import io
import json
import os
import re
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import requests
from dotenv import load_dotenv
from PIL import Image, ImageFilter, ImageOps

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "risk_model.joblib"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "meta/muse-ember-1.1:free"
MAX_SIDE = 512
REQUEST_TIMEOUT = 45

LEVELS = ["Safe", "Watch", "Action Needed"]
NO_HAZARD = "No Hazard"

RECOMMENDATIONS = {
    "Safe": "No action needed. Keep routine monitoring in place.",
    "Watch": "Increase monitoring frequency and re-check the site after the next weather update.",
    "Action Needed": "Dispatch an inspection and prepare protective measures for this site now.",
}


# --------------------------------------------------------------------------
# Image helpers
# --------------------------------------------------------------------------
def load_image(src) -> Image.Image:
    """Load a path, PIL image, bytes, or file-like object as an RGB image."""
    if isinstance(src, Image.Image):
        img = src
    elif isinstance(src, (str, Path)):
        img = Image.open(src)
    elif isinstance(src, (bytes, bytearray)):
        img = Image.open(io.BytesIO(bytes(src)))
    elif hasattr(src, "read"):
        if hasattr(src, "seek"):
            try:
                src.seek(0)
            except Exception:
                pass
        data = src.read()
        if hasattr(src, "seek"):
            try:
                src.seek(0)
            except Exception:
                pass
        if isinstance(data, str):
            raise TypeError("File-like object must return bytes, not text.")
        img = Image.open(io.BytesIO(data))
    else:
        raise TypeError(
            "Image must be a path, PIL.Image, bytes, or file-like object; "
            f"got {type(src).__name__}."
        )
    img.load()
    img = ImageOps.exif_transpose(img)
    return img.convert("RGB")


def _resize_max(img: Image.Image, max_side: int = MAX_SIDE) -> Image.Image:
    out = img.copy()
    out.thumbnail((max_side, max_side), Image.LANCZOS)
    return out


def _to_data_uri(img: Image.Image) -> str:
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


# --------------------------------------------------------------------------
# Vision: local fallback and OpenRouter call
# --------------------------------------------------------------------------
def _local_change_score(before: Image.Image, after: Image.Image) -> tuple[int, str]:
    """Deterministic pixel-difference score from 0 to 100."""
    size = (256, 256)
    a = np.asarray(before.resize(size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5)), dtype=np.float32)
    b = np.asarray(after.resize(size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5)), dtype=np.float32)
    diff = np.abs(a - b).max(axis=2)
    changed = float((diff > 25).mean())
    mean_shift = float(diff.mean()) / 255.0
    score = int(round(min(100.0, 100.0 * (2.2 * changed + 2.0 * mean_shift))))
    if score < 20:
        label = "minimal"
    elif score < 60:
        label = "moderate"
    else:
        label = "major"
    note = (
        f"Local pixel comparison found {label} change: about {changed * 100:.0f}% of the "
        f"scene differs noticeably."
    )
    return score, note


def _api_key() -> str:
    key = (os.getenv("OPENROUTER_API_KEY") or "").strip()
    if key:
        return key
    # Also support Streamlit Cloud's secret manager without requiring a .env file.
    try:
        import streamlit as st

        return str(st.secrets.get("OPENROUTER_API_KEY", "")).strip()
    except Exception:
        return ""


def _key_is_usable(key: str) -> bool:
    return bool(key) and "your_openrouter_api_key" not in key.lower() and not key.lower().startswith("your_")


def vision_mode() -> str:
    """Return 'mock' when the local fallback will be used, otherwise 'api'."""
    if (os.getenv("USE_MOCK_VISION") or "").strip().lower() == "true":
        return "mock"
    if not _key_is_usable(_api_key()):
        return "mock"
    return "api"


def _call_openrouter(before: Image.Image, after: Image.Image) -> tuple[int, str]:
    model = (os.getenv("OPENROUTER_MODEL") or DEFAULT_MODEL).strip() or DEFAULT_MODEL
    prompt = (
        "You are comparing two photos of the same location. The first image is BEFORE and "
        "the second is AFTER. Rate how much the scene visibly changed (surface, soil, "
        "vegetation, standing water, flooding, erosion) on a 0-100 scale, where 0 means "
        "identical and 100 means severe change. Reply with only this JSON and nothing else: "
        '{"change_score": <int 0-100>, "visual_note": "<1 short sentence>"}'
    )
    payload = {
        "model": model,
        "temperature": 0,
        "max_tokens": 200,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": _to_data_uri(before)}},
                    {"type": "image_url", "image_url": {"url": _to_data_uri(after)}},
                ],
            }
        ],
    }
    headers = {
        "Authorization": f"Bearer {_api_key()}",
        "Content-Type": "application/json",
        "X-Title": "Visual Change + Threshold Risk Screener",
    }
    resp = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()
    try:
        content = resp.json()["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise ValueError(f"OpenRouter returned an unexpected response: {resp.text[:300]}") from exc
    if isinstance(content, list):
        content = " ".join(p.get("text", "") for p in content if isinstance(p, dict))
    match = re.search(r"\{.*\}", str(content), re.DOTALL)
    if not match:
        raise ValueError("No JSON object in model reply.")
    obj = json.loads(match.group(0))
    score = int(round(float(obj["change_score"])))
    score = max(0, min(100, score))
    note = str(obj.get("visual_note", "")).strip()[:200] or "The vision model reported the change score."
    return score, note


def analyze_visual_change(before_img, after_img) -> tuple[int, str]:
    """Return (change_score 0-100, visual_note) for a before/after image pair."""
    before = _resize_max(load_image(before_img))
    after = _resize_max(load_image(after_img))

    if vision_mode() == "mock":
        return _local_change_score(before, after)

    try:
        return _call_openrouter(before, after)
    except requests.HTTPError as exc:
        score, note = _local_change_score(before, after)
        detail = ""
        if exc.response is not None:
            detail = f" OpenRouter returned HTTP {exc.response.status_code}. Check the API key, model access, and account limits."
        return score, "OpenRouter analysis failed; local comparison used." + detail + " " + note
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        score, note = _local_change_score(before, after)
        return score, f"OpenRouter analysis failed ({type(exc).__name__}); local comparison used. {note}"


# --------------------------------------------------------------------------
# Model + threshold logic
# --------------------------------------------------------------------------
_MODEL_CACHE: dict | None = None


def get_model() -> dict:
    """Load a runtime-compatible model, rebuilding stale or incompatible artifacts."""
    global _MODEL_CACHE
    if _MODEL_CACHE is None:
        data_path = BASE_DIR / "risk_training_data.csv"
        needs_training = not MODEL_PATH.exists() or (
            data_path.exists() and data_path.stat().st_mtime > MODEL_PATH.stat().st_mtime
        )
        if needs_training:
            import train_model

            train_model.train()
        try:
            _MODEL_CACHE = joblib.load(MODEL_PATH)
        except ModuleNotFoundError as exc:
            # Pickled sklearn estimators are tied to the NumPy module layout used
            # when they were created (for example numpy._core exists in NumPy 2,
            # but not in older runtime versions). Refit from the checked-in CSV
            # with the active environment instead of failing every assessment.
            if not (exc.name or "").startswith("numpy"):
                raise
            import train_model

            try:
                train_model.train()
                _MODEL_CACHE = joblib.load(MODEL_PATH)
            except Exception as rebuild_error:
                raise RuntimeError(
                    "The saved risk model is incompatible with the installed NumPy version, "
                    "and rebuilding it failed. Reinstall the project requirements and restart the app."
                ) from rebuild_error
    return _MODEL_CACHE


def threshold_flags(change_score: float, humidity: float, rainfall_mm: float, temperature_c: float) -> list[dict]:
    """Fixed safety rules. Each triggered rule names the minimum level it requires."""
    rules = [
        ("Action Needed", change_score >= 70, f"Visual change score {change_score:g} is 70 or higher."),
        ("Action Needed", rainfall_mm >= 80, f"Rainfall {rainfall_mm:g} mm is 80 mm or higher."),
        (
            "Action Needed",
            humidity >= 90 and rainfall_mm >= 40,
            f"Humidity {humidity:g}% with rainfall {rainfall_mm:g} mm is saturated ground.",
        ),
        ("Watch", change_score >= 35, f"Visual change score {change_score:g} is 35 or higher."),
        ("Watch", rainfall_mm >= 20, f"Rainfall {rainfall_mm:g} mm is 20 mm or higher."),
        ("Watch", temperature_c >= 35, f"Temperature {temperature_c:g} C is 35 C or higher."),
    ]
    return [{"level": lvl, "message": msg} for lvl, ok, msg in rules if ok]


def predict_danger(
    before_img,
    after_img,
    humidity: float,
    rainfall_mm: float,
    temperature_c: float,
    preset_change_score: int | None = None,
) -> dict:
    """Score the visual change, then predict danger level and type.

    If preset_change_score is given, image analysis is skipped and the images
    may be None.
    """
    humidity = float(humidity)
    rainfall_mm = float(rainfall_mm)
    temperature_c = float(temperature_c)
    if not 0 <= humidity <= 100:
        raise ValueError("humidity must be between 0 and 100.")
    if rainfall_mm < 0:
        raise ValueError("rainfall_mm cannot be negative.")

    if preset_change_score is not None:
        change_score = max(0, min(100, int(round(float(preset_change_score)))))
        visual_note = "Preset change score supplied, so image analysis was skipped."
        mode = "preset"
    else:
        if before_img is None or after_img is None:
            raise ValueError("Provide both before and after images, or a preset_change_score.")
        change_score, visual_note = analyze_visual_change(before_img, after_img)
        mode = "local_fallback" if visual_note.startswith("OpenRouter analysis failed") else vision_mode()

    bundle = get_model()
    level_model, type_model, features = bundle["level_model"], bundle["type_model"], bundle["features"]
    X = pd.DataFrame([[change_score, humidity, rainfall_mm, temperature_c]], columns=features)

    level_proba = dict(zip(level_model.classes_, (float(p) for p in level_model.predict_proba(X)[0])))
    type_proba = dict(zip(type_model.classes_, (float(p) for p in type_model.predict_proba(X)[0])))

    model_level = max(level_proba, key=level_proba.get)

    flags = threshold_flags(change_score, humidity, rainfall_mm, temperature_c)
    floor_idx = max((LEVELS.index(f["level"]) for f in flags), default=0)
    final_idx = max(LEVELS.index(model_level), floor_idx)
    level = LEVELS[final_idx]
    escalated = level != model_level

    if level == "Safe":
        danger_type = NO_HAZARD
    else:
        hazards = {k: v for k, v in type_proba.items() if k != NO_HAZARD}
        danger_type = max(hazards, key=hazards.get)

    return {
        "level": level,
        "model_level": model_level,
        "escalated_by_threshold": escalated,
        "danger_type": danger_type,
        "level_confidence": round(level_proba.get(level, 0.0), 3),
        "type_confidence": round(type_proba.get(danger_type, 0.0), 3),
        "level_probabilities": {k: round(level_proba.get(k, 0.0), 3) for k in LEVELS},
        "type_probabilities": {k: round(v, 3) for k, v in sorted(type_proba.items(), key=lambda kv: -kv[1])},
        "change_score": change_score,
        "visual_note": visual_note,
        "threshold_flags": flags,
        "recommendation": RECOMMENDATIONS[level],
        "vision_mode": mode,
        "inputs": {
            "humidity": humidity,
            "rainfall_mm": rainfall_mm,
            "temperature_c": temperature_c,
        },
    }
