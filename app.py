"""Streamlit app: Climapulse site change and risk dashboard."""
from pathlib import Path

import hashlib
import html
import json

import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image, ImageOps

import ai_engine

st.set_page_config(page_title="Climapulse | Site intelligence", page_icon="🌿", layout="wide")

DEMO_DIR = Path(__file__).resolve().parent / "demo_images"
SCENARIOS = {
    # The repository ships one before/after pair; scenarios vary the weather inputs.
    "Stable hillside": {"humidity": 45, "rainfall": 2.0, "temp": 23.0, "summary": "Routine conditions"},
    "Wet season watch": {"humidity": 72, "rainfall": 18.0, "temp": 26.0, "summary": "Wet season conditions"},
    "Heavy rainfall event": {"humidity": 92, "rainfall": 95.0, "temp": 22.0, "summary": "High rainfall conditions"},
}
DEMO_BEFORE = DEMO_DIR / "before_src.jpeg"
DEMO_AFTER = DEMO_DIR / "after_src.jpeg"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500;600&family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root { --ink:#172b27; --muted:#687a75; --green:#16785f; --mint:#e8f4ee; --line:#dce7e1; --surface:#fff; --shadow:0 8px 24px #173c280b; --mono:'DM Mono','Consolas',monospace; }
.stApp { background:#f4f7f5; color:var(--ink); font-family:'DM Sans',sans-serif; }
[data-testid="stAppViewContainer"] > .main .block-container { max-width:1500px; padding:2.1rem 3rem 4rem; }
h1,h2,h3 { font-family:'Manrope',sans-serif !important; color:var(--ink); letter-spacing:-.035em; }
h1 { font-size:2.35rem !important; line-height:1.14 !important; }
h2 { font-size:1.55rem !important; }
h3 { font-size:1.12rem !important; letter-spacing:-.02em !important; }
[data-testid="stSidebar"] { background:#102f2b; border-right:1px solid #24443d; }
[data-testid="stSidebar"] > div:first-child { padding-top:1.5rem; }
[data-testid="stSidebar"] * { color:#eff8f2 !important; }
[data-testid="stSidebar"] [data-baseweb="select"] *, [data-testid="stSidebar"] input { color:#16342d !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label { background:#173d35 !important; border:1px solid #42685a !important; color:#f3faf6 !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label p,
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label span,
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label div { color:#f3faf6 !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:has([aria-checked="true"]) { background:#d8f0e1 !important; border-color:#a4d2b3 !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:has([aria-checked="true"]) p,
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:has([aria-checked="true"]) span,
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:has([aria-checked="true"]) div { color:#17392e !important; }
[data-testid="stSidebar"] [data-testid="stFileUploader"] { background:#f8fbf9; border:1px solid #d5e5dc; border-radius:12px; padding:10px; }
[data-testid="stSidebar"] [data-testid="stFileUploader"] * { color:#29483d !important; }
[data-testid="stSidebar"] [data-testid="stFileUploader"] button { background:#e7f0eb; border:1px solid #c9d9d0; }
[data-testid="stMetric"] { background:var(--surface); border:1px solid var(--line); border-radius:14px; padding:14px 17px; box-shadow:0 3px 12px #173c2808; }
[data-testid="stMetricLabel"] { color:var(--muted); }
[data-testid="stMetricValue"] { color:var(--ink); font-family:'Manrope',sans-serif; }
.hero { background:radial-gradient(ellipse at 92% 8%,#56a88355,transparent 35%),linear-gradient(112deg,#123b34 0%,#176d57 70%,#248363 100%); color:white; border-radius:20px; padding:28px 32px; margin:4px 0 26px; box-shadow:0 10px 28px #1245351b; border:1px solid #ffffff1f; }
.hero-top { display:flex; align-items:center; justify-content:space-between; gap:16px; }
.hero h1 { color:white !important; margin:0 0 8px; }
.hero p { color:#d8eae2; margin:0; font-size:1rem; }
.eyebrow { text-transform:uppercase; letter-spacing:.14em; font-weight:700; color:#b9e1ca; font-size:.68rem; margin-bottom:8px; }
.live-pill { border:1px solid #ffffff42; border-radius:999px; color:#e5f5ec; padding:7px 11px; font-size:.72rem; font-weight:700; white-space:nowrap; }
.hero-context { color:#b9d6c9; font:600 .66rem var(--mono); letter-spacing:.08em; margin-top:16px; }
.section-kicker { text-transform:uppercase; letter-spacing:.1em; color:#758780; font-size:.68rem; font-weight:700; margin:3px 0 5px; }
.hint { background:#edf5f0; border:1px solid #d8e8de; border-radius:12px; padding:13px 16px; color:#315b4c; }
.image-meta { display:flex; justify-content:space-between; color:#758780; font-size:.75rem; margin:-4px 0 8px; }
[data-testid="stImage"] img { border-radius:11px; }
[data-testid="stFileUploader"] { background:#fff; border:1px dashed #78a995; border-radius:12px; padding:8px; }
div.stButton > button[kind="primary"] { background:#16785f; border:0; border-radius:10px; font-weight:700; padding:.72rem 1.3rem; transition:background .15s ease, transform .15s ease; }
div.stButton > button[kind="primary"]:hover { background:#105f4c; transform:translateY(-1px); }
div.stButton > button:disabled { opacity:.55; }
div[data-testid="stProgressBar"] > div > div { background:#2e9a70; }
.risk-banner { border-radius:15px; padding:19px 22px; margin:8px 0 16px; border:1px solid; }
.risk-banner h2 { margin:0 0 5px; color:inherit !important; }
.risk-banner p { margin:0; color:inherit; opacity:.84; }
.risk-safe { background:#eaf5ef; border-color:#cae6d5; color:#185b3e; }
.risk-watch { background:#fff5e3; border-color:#f1ddb0; color:#805514; }
.risk-action { background:#fff0ee; border-color:#f0cfca; color:#8a352d; }
.result-grid { display:grid; grid-template-columns:minmax(0,1.55fr) minmax(210px,.75fr); gap:14px; margin:8px 0 16px; }
.score-card { height:100%; background:linear-gradient(145deg,#fff,#f7fbf8); border:1px solid var(--line); border-radius:15px; padding:20px; box-shadow:0 3px 12px #173c2808; }
.score-label { color:#71827b; font-size:.69rem; letter-spacing:.11em; font-weight:700; text-transform:uppercase; }
.score-value { color:#173b31; font:800 2.8rem 'Manrope',sans-serif; line-height:1.1; margin:9px 0 3px; }
.score-value span { color:#789087; font-size:1rem; font-weight:600; }
.score-track { background:#e6eee9; border-radius:999px; height:10px; overflow:hidden; margin:14px 0 9px; }
.score-fill { height:100%; border-radius:999px; background:linear-gradient(90deg,#39a879,#18775c); }
.score-note { color:#53685f; font-size:.85rem; font-weight:600; }
.threshold-row { background:#fff; border:1px solid var(--line); border-left:4px solid #ddaa52; border-radius:9px; padding:11px 13px; margin:8px 0; color:#43584f; font-size:.9rem; }
.threshold-row.action { border-left-color:#cd625a; }
.threshold-row strong { color:#1d352d; }
.telemetry { background:linear-gradient(145deg,#fff,#fbfdfc); border:1px solid var(--line); border-radius:15px; padding:15px 17px; min-height:108px; box-shadow:0 5px 16px #163b2b08; }
.telemetry-head { display:flex; align-items:center; justify-content:space-between; color:var(--muted); font-size:.72rem; font-weight:700; letter-spacing:.045em; }
.telemetry-icon { display:grid; place-items:center; width:29px; height:29px; border-radius:9px; background:#e9f4ed; color:#17785f; font-size:1rem; }
.telemetry-value { margin-top:8px; color:var(--ink); font:700 1.45rem 'DM Mono',monospace; letter-spacing:-.04em; }
.telemetry-value span { color:#758780; font:600 .8rem 'DM Sans',sans-serif; letter-spacing:0; }
.telemetry-cue { margin-top:2px; color:#71827b; font-size:.67rem; }
.telemetry-cue.elevated { color:#a65a26; font-weight:700; }
.view-radio [role="radiogroup"] { gap:8px; }
[data-testid="stRadio"] [role="radiogroup"] { gap:8px; }
[data-testid="stRadio"] [role="radiogroup"] label { border:1px solid var(--line); border-radius:999px; padding:5px 12px; background:#fff; }
.threshold-escalation { background:#fff1e7; border:1px solid #f3d1b5; border-radius:12px; padding:13px 16px; margin:10px 0; color:#79451e; font-weight:600; }
.report-actions { display:flex; gap:10px; align-items:center; }
.result-caption { color:#71827b; font-size:.8rem; }
@media (max-width: 900px) { [data-testid="stAppViewContainer"] > .main .block-container { padding:1.3rem 1.1rem 3rem; } .hero { padding:23px; } h1 { font-size:1.9rem !important; } }
@media (max-width: 700px) { .hero-top { display:block; } .live-pill { display:inline-block; margin-top:15px; } .result-grid { grid-template-columns:1fr; } }
</style>
""", unsafe_allow_html=True)

def show_image(src, caption: str | None = None) -> bool:
    try:
        img = ai_engine.load_image(src)
        try:
            st.image(img, width="stretch", caption=caption)
        except TypeError:
            st.image(img, use_container_width=True, caption=caption)
        return True
    except Exception as exc:
        st.error(f"This image could not be opened. Please upload a valid JPG or PNG. ({type(exc).__name__})")
        return False


def image_signature(src) -> str:
    if isinstance(src, (str, Path)):
        return hashlib.sha256(Path(src).read_bytes()).hexdigest()
    if hasattr(src, "getvalue"):
        return hashlib.sha256(src.getvalue()).hexdigest()
    return hashlib.sha256(repr(src).encode()).hexdigest()


def image_name(src) -> str:
    if isinstance(src, (str, Path)):
        name = Path(src).name
    else:
        name = getattr(src, "name", "Uploaded image")
    return html.escape(str(name))


def image_bytes(src) -> bytes:
    if isinstance(src, (str, Path)):
        return Path(src).read_bytes()
    if hasattr(src, "getvalue"):
        return src.getvalue()
    if isinstance(src, (bytes, bytearray)):
        return bytes(src)
    raise TypeError("Unsupported image source for preview.")


@st.cache_data(show_spinner=False)
def make_difference_preview(before_data: bytes, after_data: bytes) -> Image.Image:
    """Create a cached, small orange overlay showing pixel changes."""
    size = (384, 384)
    resampling = getattr(Image, "Resampling", Image).LANCZOS
    before = ImageOps.fit(ai_engine.load_image(before_data), size, method=resampling)
    after = ImageOps.fit(ai_engine.load_image(after_data), size, method=resampling)
    before_arr = np.asarray(before, dtype=np.int16)
    after_arr = np.asarray(after, dtype=np.int16)
    delta = np.abs(before_arr - after_arr).max(axis=2)
    intensity = np.clip((delta.astype(np.float32) - 18) * 3.5, 0, 255).astype(np.uint8)

    heat = np.zeros_like(after_arr, dtype=np.float32)
    heat[..., 0] = 255
    heat[..., 1] = 72 + intensity.astype(np.float32) * 0.35
    alpha = intensity.astype(np.float32)[..., None] / 255.0 * 0.68
    overlay = after_arr.astype(np.float32) * (1 - alpha) + heat * alpha
    return Image.fromarray(np.clip(overlay, 0, 255).astype(np.uint8), mode="RGB")


def telemetry_card(label: str, icon: str, value: str, unit: str, cue: str, elevated: bool) -> str:
    cue_class = "elevated" if elevated else ""
    return (
        '<div class="telemetry">'
        f'<div class="telemetry-head"><span>{html.escape(label)}</span><span class="telemetry-icon">{html.escape(icon)}</span></div>'
        f'<div class="telemetry-value">{html.escape(value)} <span>{html.escape(unit)}</span></div>'
        f'<div class="telemetry-cue {cue_class}">{html.escape(cue)}</div>'
        '</div>'
    )


def apply_scenario() -> None:
    selected = SCENARIOS[st.session_state["scenario"]]
    st.session_state["humidity"] = selected["humidity"]
    st.session_state["rainfall"] = selected["rainfall"]
    st.session_state["temp"] = selected["temp"]
    st.session_state.pop("result", None)


if "scenario" not in st.session_state:
    st.session_state["scenario"] = "Stable hillside"
if "humidity" not in st.session_state:
    apply_scenario()

vision_status = ai_engine.vision_mode()
vision_label = "OpenRouter AI" if vision_status == "api" else "Local Fallback"
mode_context = ""
with st.sidebar:
    st.markdown("## 🌿 Climapulse")
    st.caption("SITE INTELLIGENCE · FIELD MONITORING")
    st.divider()
    st.subheader("Assessment setup")
    source = st.radio("Image source", ["Demo scenario", "Upload images"], horizontal=True)
    selected = None
    if source == "Demo scenario":
        st.selectbox("Monitoring case", list(SCENARIOS), key="scenario", on_change=apply_scenario)
        selected = SCENARIOS[st.session_state["scenario"]]
        before_src, after_src = DEMO_BEFORE, DEMO_AFTER
        st.caption(selected["summary"])
        mode_context = f"DEMO SCENARIO  /  {st.session_state['scenario']}"
    else:
        before_src = st.file_uploader("Earlier image", type=["jpg", "jpeg", "png"], key="up_before")
        after_src = st.file_uploader("Latest image", type=["jpg", "jpeg", "png"], key="up_after")
        mode_context = "CUSTOM IMAGE UPLOAD"
    st.markdown("**Weather inputs**")
    st.number_input(
        "Relative humidity (%)",
        min_value=0,
        max_value=100,
        step=1,
        key="humidity",
        format="%d",
        help="Enter relative humidity at the monitoring site, from 0 to 100 percent.",
    )
    st.number_input(
        "Recent rainfall (mm)",
        min_value=0.0,
        max_value=150.0,
        step=0.5,
        key="rainfall",
        format="%.1f",
        help="Enter recent rainfall in millimeters, from 0 to 150 mm.",
    )
    st.number_input(
        "Temperature (°C)",
        min_value=-10.0,
        max_value=50.0,
        step=0.5,
        key="temp",
        format="%.1f",
        help="Enter the current ambient temperature at the site, from -10 to 50 °C.",
    )
    st.divider()
    st.caption("IMAGE ANALYSIS")
    if vision_status == "api":
        st.success("OpenRouter · Muse Ember 1.1")
    else:
        st.info("Local image comparison")
    st.caption("API credentials stay on the server.")

safe_mode_context = html.escape(mode_context)
safe_vision_label = html.escape(vision_label)
st.markdown(
    '<div class="hero"><div class="hero-top"><div>'
    '<div class="eyebrow">Environmental site intelligence · Climapulse</div>'
    '<h1>Monitor change.<br>Know when to act.</h1>'
    '<p>Compare field imagery and site conditions to identify emerging environmental risks.</p>'
    f'<div class="hero-context">{safe_mode_context}</div>'
    f'</div><div class="live-pill">● &nbsp; {safe_vision_label}</div></div></div>',
    unsafe_allow_html=True,
)

st.markdown('<div class="section-kicker">Current conditions</div>', unsafe_allow_html=True)
c1, c2, c3 = st.columns(3, gap="medium")
c1.markdown(telemetry_card("Relative humidity", "◉", f"{st.session_state['humidity']}", "%", "High moisture" if st.session_state["humidity"] >= 90 else "Within typical range", st.session_state["humidity"] >= 90), unsafe_allow_html=True)
c2.markdown(telemetry_card("Recent rainfall", "⛈", f"{st.session_state['rainfall']:.1f}", "mm", "Action threshold" if st.session_state["rainfall"] >= 80 else "Watch threshold" if st.session_state["rainfall"] >= 20 else "Within thresholds", st.session_state["rainfall"] >= 20), unsafe_allow_html=True)
c3.markdown(telemetry_card("Temperature", "♨", f"{st.session_state['temp']:.1f}", "°C", "Heat threshold" if st.session_state["temp"] >= 35 else "Within thresholds", st.session_state["temp"] >= 35), unsafe_allow_html=True)
st.write("")

have_images = before_src is not None and after_src is not None
before_valid = after_valid = False
st.markdown('<div class="section-kicker">Image comparison</div>', unsafe_allow_html=True)
st.markdown('<div class="result-caption">Switch to a highlighted map to inspect where the image pair differs.</div>', unsafe_allow_html=True)
view_mode = st.radio(
    "Comparison view",
    ["Side-by-side", "Highlight changes"],
    horizontal=True,
    key="image_view",
    label_visibility="collapsed",
)
diff_preview = None
if view_mode == "Highlight changes" and have_images:
    try:
        with st.spinner("Preparing visual difference preview…"):
            diff_preview = make_difference_preview(image_bytes(before_src), image_bytes(after_src))
    except Exception as exc:
        st.warning(f"Could not create the difference preview ({type(exc).__name__}). The original images are still available.")
left, right = st.columns(2, gap="large")
with left:
    st.markdown("### Earlier observation")
    st.markdown(f'<div class="image-meta"><span>BASELINE IMAGE</span><span>{image_name(before_src) if before_src is not None else "Awaiting image"}</span></div>', unsafe_allow_html=True)
    if before_src is not None and (not isinstance(before_src, (str, Path)) or Path(before_src).is_file()):
        before_valid = show_image(before_src)
    elif source == "Demo scenario":
        st.error("The bundled demo image is missing. Add before_src.jpeg and after_src.jpeg to demo_images.")
    else:
        st.info("Upload an earlier image from the sidebar.")
with right:
    st.markdown("### Latest observation" if diff_preview is None else "### Highlighted changes")
    st.markdown(f'<div class="image-meta"><span>{"NEWEST IMAGE" if diff_preview is None else "CHANGE MAP · 384 PX"}</span><span>{image_name(after_src) if after_src is not None else "Awaiting image"}</span></div>', unsafe_allow_html=True)
    if diff_preview is not None:
        after_valid = show_image(diff_preview, caption="Orange highlights indicate stronger pixel-level differences.")
    elif after_src is not None and (not isinstance(after_src, (str, Path)) or Path(after_src).is_file()):
        after_valid = show_image(after_src)
    elif source == "Demo scenario":
        st.error("The bundled demo image is missing. Add before_src.jpeg and after_src.jpeg to demo_images.")
    else:
        st.info("Upload a latest image from the sidebar.")

images_valid = bool(have_images and before_valid and after_valid)
st.markdown('<div class="section-kicker">Decision support</div>', unsafe_allow_html=True)
st.markdown("### Site assessment")
can_run = images_valid and (not isinstance(before_src, (str, Path)) or Path(before_src).is_file()) and (not isinstance(after_src, (str, Path)) or Path(after_src).is_file())
input_signature = None
if can_run:
    input_signature = (image_signature(before_src), image_signature(after_src), st.session_state["humidity"], st.session_state["rainfall"], st.session_state["temp"])
if st.button("Analyze site changes  →", type="primary", disabled=not can_run, use_container_width=True):
    try:
        with st.spinner("Comparing imagery and evaluating site conditions…"):
            st.session_state["result"] = ai_engine.predict_danger(
                before_src, after_src, st.session_state["humidity"], st.session_state["rainfall"], st.session_state["temp"]
            )
            st.session_state["result_signature"] = input_signature
    except Exception as exc:
        st.session_state.pop("result", None)
        st.error(f"Analysis failed: {exc}")
elif not can_run:
    st.markdown('<div class="hint">Choose a demo case or upload two valid images to enable the assessment.</div>', unsafe_allow_html=True)

result = st.session_state.get("result") if st.session_state.get("result_signature") == input_signature else None
if st.session_state.get("result") and not result and can_run:
    st.info("Inputs changed. Run the assessment again to refresh this result.")
if result:
    st.divider()
    risk_class = {"Safe": "risk-safe", "Watch": "risk-watch", "Action Needed": "risk-action"}[result["level"]]
    score = int(result["change_score"])
    change_band = "Minimal change" if score < 20 else "Moderate change" if score < 60 else "Major change"
    safe_level = html.escape(str(result["level"]))
    safe_danger = html.escape(str(result["danger_type"]))
    safe_recommendation = html.escape(str(result["recommendation"]))
    score_markup = (
        '<div class="score-card">'
        '<div class="score-label">Visual change score</div>'
        f'<div class="score-value">{score}<span> / 100</span></div>'
        f'<div class="score-track" role="progressbar" aria-valuenow="{score}" aria-valuemin="0" aria-valuemax="100"><div class="score-fill" style="width:{score}%"></div></div>'
        f'<div class="score-note">{change_band}</div>'
        '</div>'
    )
    st.markdown(
        '<div class="result-grid">'
        f'<div class="risk-banner {risk_class}"><div class="eyebrow" style="color:inherit">SCREENING RESULT</div><h2>{safe_level} &nbsp;·&nbsp; {safe_danger}</h2><p>{safe_recommendation}</p></div>'
        f'{score_markup}'
        '</div>',
        unsafe_allow_html=True,
    )
    m1, m2 = st.columns(2)
    m1.metric("Level confidence", f"{result['level_confidence'] * 100:.0f}%")
    m2.metric("Image analysis", "OpenRouter AI" if result["vision_mode"] == "api" else "Local comparison")
    st.caption(result["visual_note"])
    st.markdown('<div class="hint">Screening support only. Review imagery and local site context before taking operational action.</div>', unsafe_allow_html=True)
    if result["vision_mode"] != "api" and ai_engine.vision_mode() == "api":
        st.warning("The OpenRouter request did not complete. Check the key, model access, and account limits; a local image comparison supplied this score.")
    checks, chart = st.columns([1, 1], gap="large")
    with checks:
        st.markdown(f"### Threshold checks <span class='result-caption'>· {len(result['threshold_flags'])} triggered</span>", unsafe_allow_html=True)
        if result["threshold_flags"]:
            for flag in result["threshold_flags"]:
                flag_class = "action" if flag["level"] == "Action Needed" else ""
                safe_flag_level = html.escape(str(flag["level"]))
                safe_flag_message = html.escape(str(flag["message"]))
                st.markdown(f'<div class="threshold-row {flag_class}"><strong>{safe_flag_level}</strong> &nbsp;·&nbsp; {safe_flag_message}</div>', unsafe_allow_html=True)
        else:
            st.success("No safety thresholds were crossed.")
        if result["escalated_by_threshold"]:
            safe_model_level = html.escape(str(result["model_level"]))
            st.markdown(f'<div class="threshold-escalation">Threshold rules escalated the model result from {safe_model_level} to {safe_level}.</div>', unsafe_allow_html=True)
    with chart:
        st.markdown("### Risk level probabilities")
        st.bar_chart(pd.Series(result["level_probabilities"], name="Probability"), color="#238260")
    st.markdown("### Hazard type probabilities")
    type_probs = dict(list(result["type_probabilities"].items())[:5])
    st.bar_chart(pd.Series(type_probs, name="Probability"), color="#4f9f79")
    st.caption(f"Selected hazard: {safe_danger}")
    with st.expander("View complete assessment data"):
        st.json(result)
        report_data = json.dumps(result, indent=2, ensure_ascii=False)
        st.download_button(
            "Download report (JSON)",
            data=report_data,
            file_name="climapulse-assessment.json",
            mime="application/json",
            type="primary",
            key="download_assessment_json",
        )
