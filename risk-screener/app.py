"""Streamlit interface for the Visual Change + Threshold Risk Screener."""
from pathlib import Path

import streamlit as st
from PIL import Image

from ai_engine import predict_danger

ROOT = Path(__file__).resolve().parent
DEMO = ROOT / "demo_images"

st.set_page_config(page_title="Visual Change Risk Screener", page_icon="🌿", layout="wide")
st.markdown("""
<style>
.stApp { background: #f4f7f2; }
.block-container { max-width: 1180px; padding-top: 2rem; }
.hero { padding: 1.6rem 2rem; border-radius: 18px; background: linear-gradient(120deg,#173f35,#28765e); color: white; margin-bottom: 1.4rem; }
.hero h1 { margin: 0; color: white; }
.hero p { margin: .45rem 0 0; color: #e0f0e8; }
.result { padding: 1.2rem 1.4rem; background: white; border-radius: 14px; border-left: 6px solid #27805e; box-shadow: 0 3px 18px #183a2910; }
</style>
<div class="hero"><h1>Visual Change + Threshold Risk Screener</h1><p>Compare terrain imagery, combine observed change with weather conditions, and review a rapid risk estimate.</p></div>
""", unsafe_allow_html=True)

st.caption("Decision support only. Review the imagery and local conditions before taking action.")
with st.sidebar:
    st.header("Assessment inputs")
    source = st.radio("Image source", ["Try a demo", "Upload images"], horizontal=False)
    if source == "Try a demo":
        scenario = st.selectbox("Demo scenario", ["Safe", "Watch", "Action Needed"])
        key = scenario.lower().replace(" ", "_")
        before = DEMO / f"{key}_before.jpg"
        after = DEMO / f"{key}_after.jpg"
        preset = None
        humidity_default, rainfall_default, temperature_default = {
            "Safe": (45, 4.0, 25.0),
            "Watch": (68, 35.0, 22.0),
            "Action Needed": (88, 105.0, 19.0),
        }[scenario]
    else:
        before = st.file_uploader("Baseline image", type=["jpg", "jpeg", "png"])
        after = st.file_uploader("Follow-up image", type=["jpg", "jpeg", "png"])
        preset = None
        humidity_default, rainfall_default, temperature_default = (68, 24.0, 22.0)
    humidity = st.slider("Relative humidity (%)", 0, 100, humidity_default)
    rainfall = st.number_input("Recent rainfall (mm)", min_value=0.0, max_value=500.0, value=rainfall_default, step=1.0)
    temperature = st.number_input("Temperature (°C)", min_value=-40.0, max_value=60.0, value=temperature_default, step=0.5)

left, right = st.columns(2)
with left:
    st.subheader("Baseline")
    if source == "Try a demo":
        st.image(Image.open(before), use_container_width=True)
    elif before:
        st.image(before, use_container_width=True)
with right:
    st.subheader("Follow-up")
    if source == "Try a demo":
        st.image(Image.open(after), use_container_width=True)
    elif after:
        st.image(after, use_container_width=True)

ready = source == "Try a demo" or (before is not None and after is not None)
if st.button("Assess change and risk", type="primary", disabled=not ready, use_container_width=True):
    try:
        with st.spinner("Comparing images and estimating risk…"):
            result = predict_danger(before, after, humidity, rainfall, temperature, preset)
        color = {"Safe": "#27805e", "Watch": "#bd7a13", "Action Needed": "#b33e38"}.get(result["danger_level"], "#53636a")
        st.markdown(f'<div class="result" style="border-color:{color}"><h2 style="margin:0;color:{color}">{result["danger_level"]}</h2><p style="margin:.35rem 0">Likely change type: <b>{result["danger_type"]}</b></p></div>', unsafe_allow_html=True)
        a, b, c = st.columns(3)
        a.metric("Visual change score", f'{result["change_score"]}/100')
        b.metric("Model confidence", f'{result["confidence"]:.0%}')
        c.metric("Rainfall input", f"{rainfall:g} mm")
        st.info(result["visual_note"])
    except Exception as exc:
        st.error(f"Assessment could not be completed: {exc}")

with st.expander("How to interpret this result"):
    st.write("The bundled random forest uses the visual change score, humidity, recent rainfall, and temperature. Treat the category as a screening signal; confirm with field observations and local hazard guidance.")
