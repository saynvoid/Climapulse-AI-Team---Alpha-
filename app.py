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

NEPALI = {
    "Assessment setup": "मूल्याङ्कन सेटअप",
    "Image source": "तस्बिरको स्रोत",
    "Demo scenario": "डेमो परिदृश्य",
    "Upload images": "तस्बिर अपलोड",
    "Monitoring case": "अनुगमन अवस्था",
    "Earlier image": "अघिल्लो तस्बिर",
    "Latest image": "पछिल्लो तस्बिर",
    "Weather inputs": "मौसम विवरण",
    "Relative humidity (%)": "सापेक्ष आर्द्रता (%)",
    "Recent rainfall (mm)": "हालको वर्षा (मिमि)",
    "Temperature (°C)": "तापक्रम (°C)",
    "Enter relative humidity at the monitoring site, from 0 to 100 percent.": "स्थलको सापेक्ष आर्द्रता ० देखि १०० प्रतिशतसम्म लेख्नुहोस्।",
    "Enter recent rainfall in millimeters, from 0 to 150 mm.": "हालको वर्षा ० देखि १५० मिमिसम्म लेख्नुहोस्।",
    "Enter the current ambient temperature at the site, from -10 to 50 °C.": "स्थलको तापक्रम -१० देखि ५०°C सम्म लेख्नुहोस्।",
    "SITE INTELLIGENCE · FIELD MONITORING": "स्थल अनुगमन · वातावरणीय जोखिम",
    "Environmental site intelligence · Climapulse": "वातावरणीय स्थल जानकारी · Climapulse",
    "Monitor change.": "परिवर्तन पहिचान गर्नुहोस्।",
    "Know when to act.": "कहिले कदम चाल्ने थाहा पाउनुहोस्।",
    "Compare field imagery and site conditions to identify emerging environmental risks.": "तस्बिर र स्थलको अवस्था तुलना गरी सम्भावित वातावरणीय जोखिम पहिचान गर्नुहोस्।",
    "Current conditions": "हालको अवस्था",
    "Relative humidity": "सापेक्ष आर्द्रता",
    "Recent rainfall": "हालको वर्षा",
    "Temperature": "तापक्रम",
    "High moisture": "उच्च आर्द्रता",
    "Within typical range": "सामान्य दायरामा",
    "Action threshold": "तत्काल सतर्कता सीमा",
    "Watch threshold": "निगरानी सीमा",
    "Within thresholds": "सुरक्षा सीमाभित्र",
    "Image comparison": "तस्बिर तुलना",
    "Comparison view": "तुलना दृश्य",
    "Switch to a highlighted map to inspect where the image pair differs.": "तस्बिरमा फरक देखिएका क्षेत्र हेर्न परिवर्तन नक्सा छान्नुहोस्।",
    "Side-by-side": "सँगसँगै",
    "Highlight changes": "परिवर्तन देखाउनुहोस्",
    "Earlier observation": "अघिल्लो अवलोकन",
    "Latest observation": "पछिल्लो अवलोकन",
    "Highlighted changes": "देखाइएका परिवर्तन",
    "BASELINE IMAGE": "आधार तस्बिर",
    "NEWEST IMAGE": "नयाँ तस्बिर",
    "CHANGE MAP · 384 PX": "परिवर्तन नक्सा · ३८४ पिक्सेल",
    "Awaiting image": "तस्बिर पर्खँदै",
    "This image could not be opened. Please upload a valid JPG or PNG.": "यो तस्बिर खोल्न सकिएन। मान्य JPG वा PNG अपलोड गर्नुहोस्।",
    "The bundled demo image is missing. Add before_src.jpeg and after_src.jpeg to demo_images.": "डेमो तस्बिर भेटिएन। demo_images फोल्डरमा before_src.jpeg र after_src.jpeg राख्नुहोस्।",
    "Upload an earlier image from the sidebar.": "साइडबारबाट अघिल्लो तस्बिर अपलोड गर्नुहोस्।",
    "Upload a latest image from the sidebar.": "साइडबारबाट पछिल्लो तस्बिर अपलोड गर्नुहोस्।",
    "Preparing visual difference preview…": "तस्बिरको फरक तयार गर्दै…",
    "Orange highlights indicate stronger pixel-level differences.": "सुन्तला रङले पिक्सेलमा बढी फरक भएका क्षेत्र देखाउँछ।",
    "Decision support": "निर्णय सहयोग",
    "Site assessment": "स्थल मूल्याङ्कन",
    "Analyze site changes  →": "स्थल परिवर्तन विश्लेषण गर्नुहोस्  →",
    "Choose a demo case or upload two valid images to enable the assessment.": "मूल्याङ्कन सुरु गर्न डेमो छान्नुहोस् वा दुई मान्य तस्बिर अपलोड गर्नुहोस्।",
    "Comparing imagery and evaluating site conditions…": "तस्बिर तुलना र स्थल अवस्था मूल्याङ्कन हुँदैछ…",
    "Analysis failed:": "विश्लेषण असफल भयो:",
    "Could not create the difference preview. The original images are still available.": "परिवर्तन पूर्वावलोकन बनाउन सकिएन। मूल तस्बिरहरू उपलब्ध छन्।",
    "Inputs changed. Run the assessment again to refresh this result.": "इनपुट परिवर्तन भयो। नयाँ नतिजाका लागि फेरि मूल्याङ्कन चलाउनुहोस्।",
    "SCREENING RESULT": "मूल्याङ्कनको नतिजा",
    "Visual change score": "दृश्य परिवर्तन स्कोर",
    "Minimal change": "थोरै परिवर्तन",
    "Moderate change": "मध्यम परिवर्तन",
    "Major change": "ठूलो परिवर्तन",
    "Level confidence": "जोखिम तहको विश्वास",
    "Images compared": "तुलना गरिएका तस्बिर",
    "Remote image analysis was unavailable; a local image comparison supplied this score.": "दूरस्थ तस्बिर विश्लेषण उपलब्ध भएन; यो स्कोर स्थानीय तस्बिर तुलनाबाट आएको हो।",
    "No action needed. Keep routine monitoring in place.": "थप कदम आवश्यक छैन। नियमित अनुगमन जारी राख्नुहोस्।",
    "Increase monitoring frequency and re-check the site after the next weather update.": "अनुगमन बढाउनुहोस् र अर्को मौसम अद्यावधिकपछि स्थल पुनः जाँच्नुहोस्।",
    "Dispatch an inspection and prepare protective measures for this site now.": "तुरुन्त निरीक्षण टोली पठाउनुहोस् र सुरक्षात्मक उपाय तयार गर्नुहोस्।",
    "Visual analysis note": "दृश्य विश्लेषण टिप्पणी",
    "Vision-generated notes are shown in the provider's original language.": "दृश्य विश्लेषणबाट आएको टिप्पणी सेवा प्रदायककै मूल भाषामा देखाइन्छ।",
    "Screening support only. Review imagery and local site context before taking operational action.": "यो प्रारम्भिक सहयोग मात्र हो। कदम चाल्नुअघि तस्बिर र स्थानीय अवस्था जाँच्नुहोस्।",
    "Threshold checks": "सुरक्षा सीमा जाँच",
    "triggered": "सक्रिय",
    "No safety thresholds were crossed.": "कुनै सुरक्षा सीमा पार भएको छैन।",
    "Threshold rules escalated the model result from": "सुरक्षा नियमले मोडेलको नतिजा बढायो:",
    "to": "बाट",
    "Risk level probabilities": "जोखिम तहको सम्भाव्यता",
    "Hazard type probabilities": "जोखिम प्रकारको सम्भाव्यता",
    "Probability": "सम्भाव्यता",
    "Selected hazard:": "छानिएको जोखिम:",
    "View complete assessment data": "पूरा मूल्याङ्कन विवरण हेर्नुहोस्",
    "Download report (JSON)": "प्रतिवेदन डाउनलोड (JSON)",
    "Safe": "सुरक्षित",
    "Watch": "निगरानी",
    "Action Needed": "तत्काल कदम",
    "No Hazard": "कुनै जोखिम छैन",
    "Moisture Buildup": "आर्द्रता जमेको",
    "Surface Change": "सतह परिवर्तन",
    "Heat Stress": "अत्यधिक ताप",
    "Flood Risk": "बाढी जोखिम",
    "Erosion": "भूक्षय",
    "Landslide": "पहिरो",
    "Stable hillside": "स्थिर पहाडी क्षेत्र",
    "Wet season watch": "वर्षायाम निगरानी",
    "Heavy rainfall event": "भारी वर्षा घटना",
    "Routine conditions": "सामान्य अवस्था",
    "Wet season conditions": "वर्षायामको अवस्था",
    "High rainfall conditions": "भारी वर्षाको अवस्था",
    "Appearance": "रूपरङ",
    "Language": "भाषा",
    "Light": "उज्यालो",
    "Dark": "गाढा",
    "Vision status": "दृश्य विश्लेषण",
    "DEMO SCENARIO": "डेमो परिदृश्य",
    "CUSTOM IMAGE UPLOAD": "आफ्नै तस्बिर अपलोड",
    "Visual change score is 70 or higher.": "दृश्य परिवर्तन स्कोर ७० वा बढी छ।",
    "Visual change score is 35 or higher.": "दृश्य परिवर्तन स्कोर ३५ वा बढी छ।",
    "Rainfall ≥ 80 mm is Action Needed.": "वर्षा ८० मिमि वा बढी छ।",
    "Rainfall ≥ 20 mm is Watch.": "वर्षा २० मिमि वा बढी छ।",
    "Humidity ≥ 90% with rainfall ≥ 40 mm indicates saturated ground.": "आर्द्रता ९०% वा बढी र वर्षा ४० मिमि वा बढी छ।",
    "Temperature ≥ 35 °C is Watch.": "तापक्रम ३५°C वा बढी छ।",
}


def tr(text: str) -> str:
    return NEPALI.get(text, text) if st.session_state.get("language", "English") == "Nepali" else text


def localized_threshold(message: str) -> str:
    if "Visual change score" in message:
        return tr("Visual change score is 70 or higher." if "70 or higher" in message else "Visual change score is 35 or higher.")
    if "Rainfall" in message and "80 mm or higher" in message:
        return tr("Rainfall ≥ 80 mm is Action Needed.")
    if "Rainfall" in message and "20 mm or higher" in message:
        return tr("Rainfall ≥ 20 mm is Watch.")
    if "saturated ground" in message:
        return tr("Humidity ≥ 90% with rainfall ≥ 40 mm indicates saturated ground.")
    if "Temperature" in message:
        return tr("Temperature ≥ 35 °C is Watch.")
    return message

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500;600&family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&family=Noto+Sans+Devanagari:wght@400;500;600;700&display=swap');
:root { --ink:#172b27; --muted:#687a75; --green:#16785f; --mint:#e8f4ee; --line:#dce7e1; --surface:#fff; --shadow:0 8px 24px #173c280b; --mono:'DM Mono','Consolas',monospace; }
.stApp { background:#f4f7f5; color:var(--ink); font-family:'DM Sans','Noto Sans Devanagari',sans-serif; }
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
.hero-context { color:#b9d6c9; font:600 .66rem var(--mono); letter-spacing:.08em; margin-top:16px; }
.brand-lockup { display:flex; align-items:center; gap:12px; margin:0 0 16px; }
.brand-symbol { width:45px; height:45px; flex:none; }
.brand-name { color:#f2f9f5; font:800 1.85rem 'Manrope','Noto Sans Devanagari',sans-serif; letter-spacing:-.06em; line-height:1; }
.brand-caption { color:#a9c1b7; font-size:.62rem; letter-spacing:.12em; text-transform:uppercase; margin-top:6px; }
.hero-brand-row { display:flex; align-items:center; gap:13px; margin-bottom:15px; }
.hero-brand-symbol { width:47px; height:47px; flex:none; }
.hero-brand { color:#fff; font:800 3.15rem 'Manrope','Noto Sans Devanagari',sans-serif; letter-spacing:-.075em; line-height:1; }
.hero-tagline { color:#e0f0e7; font:600 1.04rem 'DM Sans','Noto Sans Devanagari',sans-serif; margin:0 0 6px !important; }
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
.dark-switch { margin:7px 0 0; }
@media (max-width: 900px) { [data-testid="stAppViewContainer"] > .main .block-container { padding:1.3rem 1.1rem 3rem; } .hero { padding:23px; } h1 { font-size:1.9rem !important; } }
@media (max-width: 700px) { .hero-top { display:block; } .result-grid { grid-template-columns:1fr; } .hero-brand { font-size:2.55rem; } }
</style>
""", unsafe_allow_html=True)

DARK_THEME_CSS = """
<style>
:root { --ink:#e8f1ed; --muted:#a1b2aa; --line:#30443c; --surface:#1a2924; --mint:#20372d; --shadow:0 8px 24px #00000028; }
.stApp, [data-testid="stAppViewContainer"], [data-testid="stAppViewContainer"] > .main { background:#111b18 !important; color:#e8f1ed !important; }
[data-testid="stAppViewContainer"] > .main .block-container { color:#e8f1ed; }
h1,h2,h3, [data-testid="stMarkdownContainer"] p { color:#e8f1ed; }
[data-testid="stCaptionContainer"], .section-kicker, .image-meta, .result-caption { color:#a1b2aa !important; }
[data-testid="stMetric"] { background:#1a2924 !important; border-color:#30443c !important; box-shadow:0 4px 14px #00000024 !important; }
[data-testid="stMetricLabel"], [data-testid="stMetricValue"] { color:#e8f1ed !important; }
.telemetry, .score-card { background:linear-gradient(145deg,#1c2c26,#192722) !important; border-color:#30443c !important; }
.telemetry-head, .telemetry-value, .score-value, .score-note, .score-label { color:#e8f1ed !important; }
.telemetry-value span, .score-value span, .telemetry-cue { color:#a1b2aa !important; }
.telemetry-cue.elevated { color:#ffc17d !important; }
.threshold-row { background:#1a2924 !important; border-color:#30443c !important; border-left-color:#dfad58 !important; color:#e8f1ed !important; }
.threshold-row.action { border-left-color:#eb776f !important; }
.threshold-row strong { color:#f4faf7 !important; }
.hint { background:#1b3027 !important; border-color:#355344 !important; color:#dcece3 !important; }
.threshold-escalation { background:#392b20 !important; border-color:#684b30 !important; color:#ffe0bd !important; }
.risk-safe { background:#193329 !important; border-color:#2c6047 !important; color:#b9ebcc !important; }
.risk-watch { background:#372e1d !important; border-color:#67542d !important; color:#ffe1a4 !important; }
.risk-action { background:#3b2422 !important; border-color:#713b37 !important; color:#ffc2ba !important; }
[data-testid="stExpander"] { background:#192722 !important; border-color:#30443c !important; }
[data-testid="stAlert"] { background:#1a2924; border-color:#30443c; }
[data-testid="stAppViewContainer"] [data-testid="stRadio"] [role="radiogroup"] label { background:#1a2924 !important; border-color:#3a5147 !important; }
[data-testid="stAppViewContainer"] [data-testid="stRadio"] [role="radiogroup"] label p,
[data-testid="stAppViewContainer"] [data-testid="stRadio"] [role="radiogroup"] label span { color:#e8f1ed !important; }
[data-testid="stAppViewContainer"] [data-testid="stFileUploader"] { background:#1a2924 !important; border-color:#3a5147 !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label { background:#173d35 !important; border-color:#42685a !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label p,
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label span,
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label div { color:#f3faf6 !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:has([aria-checked="true"]) { background:#d8f0e1 !important; border-color:#a4d2b3 !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:has([aria-checked="true"]) p,
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:has([aria-checked="true"]) span,
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:has([aria-checked="true"]) div { color:#17392e !important; }
</style>
"""

LOGO_SVG = (
    '<svg class="brand-symbol" viewBox="0 0 48 48" role="img" aria-label="Climapulse logo">'
    '<defs><linearGradient id="climaLeaf" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#b8ea7b"/><stop offset="1" stop-color="#38b980"/>'
    '</linearGradient></defs><rect x="1" y="1" width="46" height="46" rx="15" fill="#1b5142" stroke="#6bb28c"/>'
    '<path d="M12 31c8 0 14-7 15-17-9 1-16 7-15 17Z" fill="url(#climaLeaf)"/>'
    '<path d="M17 34c5-7 10-11 19-14M10 37h28" fill="none" stroke="#e7f7ed" stroke-width="2.4" stroke-linecap="round"/>'
    '<path d="M10 37h9l3-5 4 8 4-7 2 4h6" fill="none" stroke="#69d2a0" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
    '</svg>'
)


HERO_LOGO_SVG = LOGO_SVG.replace('class="brand-symbol"', 'class="hero-brand-symbol"')

def show_image(src, caption: str | None = None) -> bool:
    try:
        img = ai_engine.load_image(src)
        try:
            st.image(img, width="stretch", caption=caption)
        except TypeError:
            st.image(img, use_container_width=True, caption=caption)
        return True
    except Exception as exc:
        st.error(f"{tr('This image could not be opened. Please upload a valid JPG or PNG.')} ({type(exc).__name__})")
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
if "source_mode" not in st.session_state:
    st.session_state["source_mode"] = "Demo scenario"
if "image_view_mode" not in st.session_state:
    st.session_state["image_view_mode"] = "Side-by-side"
if "humidity" not in st.session_state:
    apply_scenario()

mode_context = ""
with st.sidebar:
    st.markdown(
        f'<div class="brand-lockup">{LOGO_SVG}<div><div class="brand-name">Climapulse</div>'
        f'<div class="brand-caption">{html.escape(tr("SITE INTELLIGENCE · FIELD MONITORING"))}</div></div></div>',
        unsafe_allow_html=True,
    )
    language_choice = st.selectbox("Language / भाषा", ["English", "नेपाली"], key="language_choice")
    st.session_state["language"] = "Nepali" if language_choice == "नेपाली" else "English"
    theme_options = {name: tr(name) for name in ("Light", "Dark")}
    if st.session_state.get("appearance_choice") not in theme_options.values():
        st.session_state["appearance_choice"] = theme_options.get(st.session_state.get("theme", "Light"), tr("Light"))
    appearance_choice = st.selectbox(tr("Appearance"), list(theme_options.values()), key="appearance_choice")
    st.session_state["theme"] = next(name for name, label in theme_options.items() if label == appearance_choice)
    st.divider()
    st.subheader(tr("Assessment setup"))
    source_options = {name: tr(name) for name in ("Demo scenario", "Upload images")}
    if st.session_state.get("source_choice") not in source_options.values():
        st.session_state["source_choice"] = source_options[st.session_state["source_mode"]]
    source_choice = st.radio(tr("Image source"), list(source_options.values()), horizontal=True, key="source_choice")
    source = next(name for name, label in source_options.items() if label == source_choice)
    st.session_state["source_mode"] = source
    selected = None
    if source == "Demo scenario":
        scenario_options = {name: tr(name) for name in SCENARIOS}
        if st.session_state.get("scenario_choice") not in scenario_options.values():
            st.session_state["scenario_choice"] = scenario_options[st.session_state["scenario"]]
        scenario_choice = st.selectbox(tr("Monitoring case"), list(scenario_options.values()), key="scenario_choice")
        chosen_scenario = next(name for name, label in scenario_options.items() if label == scenario_choice)
        if st.session_state["scenario"] != chosen_scenario:
            st.session_state["scenario"] = chosen_scenario
            apply_scenario()
        selected = SCENARIOS[chosen_scenario]
        before_src, after_src = DEMO_BEFORE, DEMO_AFTER
        st.caption(tr(selected["summary"]))
        mode_context = f"{tr('DEMO SCENARIO')}  /  {tr(chosen_scenario)}"
    else:
        before_src = st.file_uploader(tr("Earlier image"), type=["jpg", "jpeg", "png"], key="up_before")
        after_src = st.file_uploader(tr("Latest image"), type=["jpg", "jpeg", "png"], key="up_after")
        mode_context = tr("CUSTOM IMAGE UPLOAD")
    st.markdown(f"**{tr('Weather inputs')}**")
    st.number_input(
        tr("Relative humidity (%)"),
        min_value=0,
        max_value=100,
        step=1,
        key="humidity",
        format="%d",
        help=tr("Enter relative humidity at the monitoring site, from 0 to 100 percent."),
    )
    st.number_input(
        tr("Recent rainfall (mm)"),
        min_value=0.0,
        max_value=150.0,
        step=0.5,
        key="rainfall",
        format="%.1f",
        help=tr("Enter recent rainfall in millimeters, from 0 to 150 mm."),
    )
    st.number_input(
        tr("Temperature (°C)"),
        min_value=-10.0,
        max_value=50.0,
        step=0.5,
        key="temp",
        format="%.1f",
        help=tr("Enter the current ambient temperature at the site, from -10 to 50 °C."),
    )
if st.session_state.get("theme") == "Dark":
    st.markdown(DARK_THEME_CSS, unsafe_allow_html=True)

safe_mode_context = html.escape(mode_context)
st.markdown(
    '<div class="hero"><div class="hero-top"><div>'
    f'<div class="hero-brand-row">{HERO_LOGO_SVG}<div class="hero-brand">Climapulse</div></div>'
    f'<div class="hero-tagline">{html.escape(tr("Monitor change."))} {html.escape(tr("Know when to act."))}</div>'
    f'<p>{html.escape(tr("Compare field imagery and site conditions to identify emerging environmental risks."))}</p>'
    f'<div class="hero-context">{safe_mode_context}</div>'
    '</div></div></div>',
    unsafe_allow_html=True,
)

st.markdown(f'<div class="section-kicker">{html.escape(tr("Current conditions"))}</div>', unsafe_allow_html=True)
c1, c2, c3 = st.columns(3, gap="medium")
c1.markdown(telemetry_card(tr("Relative humidity"), "◉", f"{st.session_state['humidity']}", "%", tr("High moisture" if st.session_state["humidity"] >= 90 else "Within typical range"), st.session_state["humidity"] >= 90), unsafe_allow_html=True)
c2.markdown(telemetry_card(tr("Recent rainfall"), "⛈", f"{st.session_state['rainfall']:.1f}", "mm", tr("Action threshold" if st.session_state["rainfall"] >= 80 else "Watch threshold" if st.session_state["rainfall"] >= 20 else "Within thresholds"), st.session_state["rainfall"] >= 20), unsafe_allow_html=True)
c3.markdown(telemetry_card(tr("Temperature"), "♨", f"{st.session_state['temp']:.1f}", "°C", tr("Heat threshold" if st.session_state["temp"] >= 35 else "Within thresholds"), st.session_state["temp"] >= 35), unsafe_allow_html=True)
st.write("")

have_images = before_src is not None and after_src is not None
before_valid = after_valid = False
st.markdown(f'<div class="section-kicker">{html.escape(tr("Image comparison"))}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="result-caption">{html.escape(tr("Switch to a highlighted map to inspect where the image pair differs."))}</div>', unsafe_allow_html=True)
view_options = {name: tr(name) for name in ("Side-by-side", "Highlight changes")}
if st.session_state.get("image_view") not in view_options.values():
    st.session_state["image_view"] = view_options[st.session_state["image_view_mode"]]
view_choice = st.radio(
    tr("Comparison view"),
    list(view_options.values()),
    horizontal=True,
    key="image_view",
    label_visibility="collapsed",
)
view_mode = next(name for name, label in view_options.items() if label == view_choice)
st.session_state["image_view_mode"] = view_mode
diff_preview = None
if view_mode == "Highlight changes" and have_images:
    try:
        with st.spinner(tr("Preparing visual difference preview…")):
            diff_preview = make_difference_preview(image_bytes(before_src), image_bytes(after_src))
    except Exception as exc:
        st.warning(f"{tr('Could not create the difference preview. The original images are still available.')} ({type(exc).__name__})")
left, right = st.columns(2, gap="large")
with left:
    st.markdown(f"### {tr('Earlier observation')}")
    st.markdown(f'<div class="image-meta"><span>{html.escape(tr("BASELINE IMAGE"))}</span><span>{image_name(before_src) if before_src is not None else html.escape(tr("Awaiting image"))}</span></div>', unsafe_allow_html=True)
    if before_src is not None and (not isinstance(before_src, (str, Path)) or Path(before_src).is_file()):
        before_valid = show_image(before_src)
    elif source == "Demo scenario":
        st.error(tr("The bundled demo image is missing. Add before_src.jpeg and after_src.jpeg to demo_images."))
    else:
        st.info(tr("Upload an earlier image from the sidebar."))
with right:
    st.markdown(f"### {tr('Latest observation' if diff_preview is None else 'Highlighted changes')}")
    image_label = tr("NEWEST IMAGE" if diff_preview is None else "CHANGE MAP · 384 PX")
    st.markdown(f'<div class="image-meta"><span>{html.escape(image_label)}</span><span>{image_name(after_src) if after_src is not None else html.escape(tr("Awaiting image"))}</span></div>', unsafe_allow_html=True)
    if diff_preview is not None:
        after_valid = show_image(diff_preview, caption=tr("Orange highlights indicate stronger pixel-level differences."))
    elif after_src is not None and (not isinstance(after_src, (str, Path)) or Path(after_src).is_file()):
        after_valid = show_image(after_src)
    elif source == "Demo scenario":
        st.error(tr("The bundled demo image is missing. Add before_src.jpeg and after_src.jpeg to demo_images."))
    else:
        st.info(tr("Upload a latest image from the sidebar."))

images_valid = bool(have_images and before_valid and after_valid)
st.markdown(f'<div class="section-kicker">{html.escape(tr("Decision support"))}</div>', unsafe_allow_html=True)
st.markdown(f"### {tr('Site assessment')}")
can_run = images_valid and (not isinstance(before_src, (str, Path)) or Path(before_src).is_file()) and (not isinstance(after_src, (str, Path)) or Path(after_src).is_file())
input_signature = None
if can_run:
    input_signature = (image_signature(before_src), image_signature(after_src), st.session_state["humidity"], st.session_state["rainfall"], st.session_state["temp"])
if st.button(tr("Analyze site changes  →"), type="primary", disabled=not can_run, use_container_width=True):
    try:
        with st.spinner(tr("Comparing imagery and evaluating site conditions…")):
            st.session_state["result"] = ai_engine.predict_danger(
                before_src, after_src, st.session_state["humidity"], st.session_state["rainfall"], st.session_state["temp"]
            )
            st.session_state["result_signature"] = input_signature
    except Exception as exc:
        st.session_state.pop("result", None)
        st.error(f"{tr('Analysis failed:')} {exc}")
elif not can_run:
    st.markdown(f'<div class="hint">{html.escape(tr("Choose a demo case or upload two valid images to enable the assessment."))}</div>', unsafe_allow_html=True)

result = st.session_state.get("result") if st.session_state.get("result_signature") == input_signature else None
if st.session_state.get("result") and not result and can_run:
    st.info(tr("Inputs changed. Run the assessment again to refresh this result."))
if result:
    st.divider()
    risk_class = {"Safe": "risk-safe", "Watch": "risk-watch", "Action Needed": "risk-action"}[result["level"]]
    score = int(result["change_score"])
    change_band = "Minimal change" if score < 20 else "Moderate change" if score < 60 else "Major change"
    safe_level = html.escape(tr(str(result["level"])))
    safe_danger = html.escape(tr(str(result["danger_type"])))
    safe_recommendation = html.escape(tr(str(result["recommendation"])))
    score_markup = (
        '<div class="score-card">'
        f'<div class="score-label">{html.escape(tr("Visual change score"))}</div>'
        f'<div class="score-value">{score}<span> / 100</span></div>'
        f'<div class="score-track" role="progressbar" aria-valuenow="{score}" aria-valuemin="0" aria-valuemax="100"><div class="score-fill" style="width:{score}%"></div></div>'
        f'<div class="score-note">{html.escape(tr(change_band))}</div>'
        '</div>'
    )
    st.markdown(
        '<div class="result-grid">'
        f'<div class="risk-banner {risk_class}"><div class="eyebrow" style="color:inherit">{html.escape(tr("SCREENING RESULT"))}</div><h2>{safe_level} &nbsp;·&nbsp; {safe_danger}</h2><p>{safe_recommendation}</p></div>'
        f'{score_markup}'
        '</div>',
        unsafe_allow_html=True,
    )
    m1, m2 = st.columns(2)
    m1.metric(tr("Level confidence"), f"{result['level_confidence'] * 100:.0f}%")
    m2.metric(tr("Images compared"), "2")
    st.caption(f"{tr('Visual analysis note')}: {result['visual_note']}")
    if st.session_state.get("language") == "Nepali":
        st.caption(tr("Vision-generated notes are shown in the provider's original language."))
    st.markdown(f'<div class="hint">{html.escape(tr("Screening support only. Review imagery and local site context before taking operational action."))}</div>', unsafe_allow_html=True)
    if result["vision_mode"] != "api" and ai_engine.vision_mode() == "api":
        st.warning(tr("Remote image analysis was unavailable; a local image comparison supplied this score."))
    checks, chart = st.columns([1, 1], gap="large")
    with checks:
        st.markdown(f"### {tr('Threshold checks')} <span class='result-caption'>· {len(result['threshold_flags'])} {tr('triggered')}</span>", unsafe_allow_html=True)
        if result["threshold_flags"]:
            for flag in result["threshold_flags"]:
                flag_class = "action" if flag["level"] == "Action Needed" else ""
                safe_flag_level = html.escape(tr(str(flag["level"])))
                safe_flag_message = html.escape(localized_threshold(str(flag["message"])))
                st.markdown(f'<div class="threshold-row {flag_class}"><strong>{safe_flag_level}</strong> &nbsp;·&nbsp; {safe_flag_message}</div>', unsafe_allow_html=True)
        else:
            st.success(tr("No safety thresholds were crossed."))
        if result["escalated_by_threshold"]:
            safe_model_level = html.escape(tr(str(result["model_level"])))
            st.markdown(f'<div class="threshold-escalation">{html.escape(tr("Threshold rules escalated the model result from"))} {safe_model_level} {html.escape(tr("to"))} {safe_level}.</div>', unsafe_allow_html=True)
    with chart:
        st.markdown(f"### {tr('Risk level probabilities')}")
        level_probs = {tr(name): probability for name, probability in result["level_probabilities"].items()}
        st.bar_chart(pd.Series(level_probs, name=tr("Probability")), color="#238260")
    st.markdown(f"### {tr('Hazard type probabilities')}")
    type_probs = {tr(name): probability for name, probability in list(result["type_probabilities"].items())[:5]}
    st.bar_chart(pd.Series(type_probs, name=tr("Probability")), color="#4f9f79")
    st.caption(f"{tr('Selected hazard:')} {safe_danger}")
    with st.expander(tr("View complete assessment data")):
        st.json(result)
        report_data = json.dumps(result, indent=2, ensure_ascii=False)
        st.download_button(
            tr("Download report (JSON)"),
            data=report_data,
            file_name="climapulse-assessment.json",
            mime="application/json",
            type="primary",
            key="download_assessment_json",
        )
