"""Interactive local demo for the climate risk screener."""
import streamlit as st
from ai_engine import predict_risk

st.set_page_config(page_title="Climapulse Risk Screener", page_icon="🌦️")
st.title("Climapulse Risk Screener")
st.caption("Demo estimates only; use verified local alerts for safety decisions.")
with st.form("risk_inputs"):
    temperature = st.slider("Temperature (°C)", -10.0, 50.0, 25.0)
    rainfall = st.slider("Rainfall (mm)", 0.0, 500.0, 20.0)
    wind = st.slider("Wind speed (km/h)", 0.0, 200.0, 15.0)
    humidity = st.slider("Humidity (%)", 0.0, 100.0, 55.0)
    submitted = st.form_submit_button("Assess demo risk")
if submitted:
    try:
        risk, confidence = predict_risk(temperature, rainfall, wind, humidity)
        st.metric("Predicted category", risk.title(), f"{confidence:.0%} model confidence")
    except FileNotFoundError as exc:
        st.warning(str(exc))
