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
... (74 lines left)