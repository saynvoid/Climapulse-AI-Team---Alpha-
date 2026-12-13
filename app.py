"""Streamlit app: Climapulse site change and risk dashboard."""
from pathlib import Path

import hashlib
import pandas as pd
import streamlit as st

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
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root { --ink:#152c28; --muted:#637873; --green:#16785f; --mint:#dff3e9; --line:#dce9e2; }
.stApp { background:linear-gradient(140deg,#f4faf6 0%,#f7f8f3 55%,#eef6f3 100%); color:var(--ink); font-family:'DM Sans',sans-serif; }
h1,h2,h3 { font-family:'Manrope',sans-serif !important; color:var(--ink); letter-spacing:-.035em; }
h1 { font-size:2.7rem !important; }
[data-testid="stSidebar"] { background:#102f2b; }
[data-testid="stSidebar"] * { color:#eff8f2 !important; }
[data-testid="stSidebar"] [data-baseweb="select"] *, [data-testid="stSidebar"] input { color:#16342d !important; }
[data-testid="stMetric"] { background:#fff; border:1px solid var(--line); border-radius:16px; padding:18px 20px; box-shadow:0 8px 28px #183b2810; }
[data-testid="stMetricLabel"] { color:var(--muted); }
[data-testid="stMetricValue"] { color:var(--ink); font-family:'Manrope',sans-serif; }
.hero { background:linear-gradient(115deg,#123c35,#16785f 62%,#49a777); color:white; border-radius:24px; padding:30px 34px; margin:8px 0 22px; box-shadow:0 16px 38px #12453525; }
.hero h1 { color:white !important; margin:0 0 5px; }
.hero p { color:#dcefe5; margin:0; font-size:1.02rem; }
.eyebrow { text-transform:uppercase; letter-spacing:.15em; font-weight:700; color:#a8dfbe; font-size:.72rem; margin-bottom:9px; }
.panel { background:#fff; border:1px solid var(--line); border-radius:18px; padding:18px; box-shadow:0 8px 28px #183b280a; }
.hint { background:#e8f4ee; border:1px solid #d3e9dc; border-radius:12px; padding:12px 16px; color:#315b4c; }
[data-testid="stImage"] img { border-radius:14px; box-shadow:0 8px 22px #183b2815; }
[data-testid="stFileUploader"] { background:#fff; border:1px dashed #78a995; border-radius:14px; padding:8px; }
div.stButton > button[kind="primary"] { background:#16785f; border:0; border-radius:12px; font-weight:700; padding:.7rem 1.3rem; }
div.stButton > button[kind="primary"]:hover { background:#105f4c; }
div[data-testid="stProgressBar"] > div > div { background:#2e9a70; }
</style>
""", unsafe_allow_html=True)

def show_image(src) -> bool:
    try:
        img = ai_engine.load_image(src)
        try:
            st.image(img, width="stretch")
        except TypeError:
            st.image(img, use_container_width=True)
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

with st.sidebar:
    st.markdown("## 🌿 Climapulse")
    st.caption("FIELD MONITORING · AI SCREENING")
    st.divider()
    st.subheader("Site conditions")
    source = st.radio("Image source", ["Demo scenario", "Upload images"], horizontal=True)
    if source == "Demo scenario":
        st.selectbox("Monitoring case", list(SCENARIOS), key="scenario", on_change=apply_scenario)
        selected = SCENARIOS[st.session_state["scenario"]]
        before_src, after_src = DEMO_BEFORE, DEMO_AFTER
    else:
        before_src = st.file_uploader("Earlier image", type=["jpg", "jpeg", "png"], key="up_before")
        after_src = st.file_uploader("Latest image", type=["jpg", "jpeg", "png"], key="up_after")
    st.slider("Relative humidity", 0, 100, key="humidity", format="%d%%")
    st.slider("Recent rainfall", 0.0, 150.0, step=0.5, key="rainfall", format="%.1f mm")
    st.slider("Temperature", -10.0, 50.0, step=0.5, key="temp", format="%.1f °C")
    st.divider()
    st.caption("Vision provider")
    if ai_engine.vision_mode() == "api":
        st.success("OpenRouter · Muse Ember 1.1")
    else:
        st.info("Local image comparison")
    st.caption("API credentials stay on the server.")

st.markdown('<div class="hero"><div class="eyebrow">Environmental site intelligence</div><h1>See the change.<br>Know when to act.</h1><p>Compare site imagery with weather conditions to surface emerging risks.</p></div>', unsafe_allow_html=True)

have_images = before_src is not None and after_src is not None
before_valid = after_valid = False
left, right = st.columns(2, gap="large")
with left:
    st.markdown("### Earlier observation")
    if before_src is not None and (not isinstance(before_src, (str, Path)) or Path(before_src).is_file()):
        before_valid = show_image(before_src)
    elif source == "Demo scenario":
        st.error("The bundled demo image is missing. Add before_src.jpeg and after_src.jpeg to demo_images.")
    else:
        st.info("Upload an earlier image from the sidebar.")
with right:
    st.markdown("### Latest observation")
    if after_src is not None and (not isinstance(after_src, (str, Path)) or Path(after_src).is_file()):
        after_valid = show_image(after_src)
    elif source == "Demo scenario":
        st.error("The bundled demo image is missing. Add before_src.jpeg and after_src.jpeg to demo_images.")
    else:
        st.info("Upload a latest image from the sidebar.")

images_valid = bool(have_images and before_valid and after_valid)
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
    badge = {"Safe": "🟢", "Watch": "🟠", "Action Needed": "🔴"}[result["level"]]
    st.markdown(f"## {badge} {result['level']} · {result['danger_type']}")
    st.write(result["recommendation"])
    st.markdown('<div class="hint">This is a screening result. Review the imagery and site context before dispatching a response.</div>', unsafe_allow_html=True)
    m1, m2, m3 = st.columns(3)
    m1.metric("Visual change", f"{result['change_score']} / 100")
    m2.metric("Level confidence", f"{result['level_confidence'] * 100:.0f}%")
    m3.metric("Vision source", "OpenRouter AI" if result["vision_mode"] == "api" else "Local fallback")
    st.progress(result["change_score"] / 100)
    st.caption(result["visual_note"])
    if result["vision_mode"] != "api" and ai_engine.vision_mode() == "api":
        st.warning("The OpenRouter request did not complete. Check the key, model access, and account limits; a local image comparison supplied this score.")
    checks, chart = st.columns([1, 1], gap="large")
    with checks:
        st.markdown("### Threshold checks")
        if result["threshold_flags"]:
            for flag in result["threshold_flags"]:
                st.write(f"**{flag['level']}** · {flag['message']}")
        else:
            st.success("No safety thresholds were crossed.")
        if result["escalated_by_threshold"]:
            st.warning(f"Threshold rules raised the model's {result['model_level']} level to {result['level']}.")
    with chart:
        st.markdown("### Model probabilities")
        st.bar_chart(pd.Series(result["level_probabilities"], name="Probability"), color="#238260")
    with st.expander("View complete assessment data"):
        st.json(result)
