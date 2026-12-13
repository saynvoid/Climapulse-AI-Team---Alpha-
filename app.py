"""Visual Change + Threshold Risk Screener dashboard."""

import streamlit as st


DEMO_RESULTS = {
    "Safe": {
        "score": 16,
        "summary": "Demo example: the paired images show only minor visible differences.",
        "danger_type": "Demo example: no prominent hazard identified.",
        "advice": "Demo placeholder: verify conditions with trusted local monitoring.",
    },
    "Watch": {
        "score": 48,
        "summary": "Demo example: the paired images show a moderate visible change.",
        "danger_type": "Demo example: possible surface water or ground change.",
        "advice": "Demo placeholder: monitor the area and check official local alerts.",
    },
    "Action Needed": {
        "score": 82,
        "summary": "Demo example: the paired images show a substantial visible change.",
        "danger_type": "Demo example: possible significant water or ground movement.",
        "advice": "Demo placeholder: follow verified local emergency guidance.",
    },
}


st.set_page_config(
    page_title="Climapulse Risk Screener",
    page_icon="🌦️",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp {
        background: #f4f7f9;
    }

    .block-container {
        max-width: 1280px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    .dashboard-header {
        margin-bottom: 1.25rem;
    }

    .dashboard-header h1 {
        color: #183343;
        font-size: 2.25rem;
        margin-bottom: 0.15rem;
    }

    .dashboard-header p {
        color: #667985;
        font-size: 1rem;
        margin-top: 0;
    }

    .panel {
        background: #ffffff;
        border: 1px solid #dde7ec;
        border-radius: 14px;
        padding: 1.15rem;
        box-shadow: 0 3px 14px rgba(27, 59, 74, 0.05);
        height: 100%;
    }

    .panel-title {
        color: #183343;
        font-size: 1rem;
        font-weight: 700;
        margin-bottom: 0.75rem;
    }

    .risk-card {
        border-radius: 12px;
        padding: 1.1rem 1.25rem;
        border: 1px solid;
    }

    .risk-safe {
        color: #176344;
        background: #e8f5ee;
        border-color: #9bd2b4;
    }

    .risk-watch {
        color: #79500a;
        background: #fff5dc;
        border-color: #e8c66f;
    }

    .risk-action-needed {
        color: #8a2929;
        background: #fdecec;
        border-color: #e4a0a0;
    }

    .demo-label {
        display: inline-block;
        font-size: 0.72rem;
        font-weight: 800;
        letter-spacing: 0.06em;
        margin-bottom: 0.55rem;
    }

    .risk-level {
        font-size: 1.65rem;
        font-weight: 800;
    }

    .placeholder-value {
        color: #183343;
        font-size: 1.35rem;
        font-weight: 700;
        margin: 0.35rem 0 0.15rem 0;
    }

    .placeholder-label {
        color: #81939d;
        font-size: 0.82rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }

    .placeholder-text {
        color: #71848e;
        min-height: 4.5rem;
        line-height: 1.5;
        margin: 0;
    }

    .demo-note {
        color: #71848e;
        font-size: 0.82rem;
        margin-top: 0.6rem;
    }

    .analyze-button button {
        width: 100%;
        min-height: 3.1rem;
        border: 0;
        border-radius: 10px;
        background: #167d75;
        color: #ffffff;
        font-size: 1rem;
        font-weight: 700;
    }

    .analyze-button button:hover,
    .analyze-button button:focus {
        background: #116963;
        color: #ffffff;
        border: 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


st.markdown(
    """
    <div class="dashboard-header">
        <h1>Climapulse Risk Screener</h1>
        <p>Visual Change + Threshold Risk Monitoring</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="panel-title">Visual Comparison</div>', unsafe_allow_html=True)
before_col, after_col = st.columns(2, gap="large")

with before_col:
    st.caption("Baseline image")
    before_image = st.file_uploader(
        "Upload before image",
        type=["jpg", "jpeg", "png", "webp"],
        key="before_image",
        label_visibility="collapsed",
    )
    if before_image:
        st.image(before_image, use_container_width=True)

with after_col:
    st.caption("Current image")
    after_image = st.file_uploader(
        "Upload after image",
        type=["jpg", "jpeg", "png", "webp"],
        key="after_image",
        label_visibility="collapsed",
    )
    if after_image:
        st.image(after_image, use_container_width=True)

st.markdown("<br>", unsafe_allow_html=True)
metrics_col, action_col = st.columns([3, 1], gap="large")

with metrics_col:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Environmental Inputs</div>', unsafe_allow_html=True)
    humidity_col, rainfall_col, temperature_col = st.columns(3)

    with humidity_col:
        humidity = st.slider(
            "Humidity",
            min_value=0.0,
            max_value=100.0,
            value=55.0,
            step=0.5,
            format="%.1f%%",
        )

    with rainfall_col:
        rainfall_mm = st.slider(
            "Rainfall",
            min_value=0.0,
            max_value=125.0,
            value=20.0,
            step=0.5,
            format="%.1f mm",
        )

    with temperature_col:
        temperature_c = st.slider(
            "Temperature",
            min_value=-10.0,
            max_value=50.0,
            value=25.0,
            step=0.5,
            format="%.1f °C",
        )

    st.markdown("</div>", unsafe_allow_html=True)

with action_col:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Risk Assessment</div>', unsafe_allow_html=True)
    st.markdown(
        '<div style="color:#71848e; min-height:3rem;">Choose an illustrative status to preview the result dashboard. This does not analyze your inputs.</div>',
        unsafe_allow_html=True,
    )
    demo_scenario = st.selectbox(
        "Mock demo scenario",
        options=list(DEMO_RESULTS),
        key="demo_scenario",
    )
    st.markdown('<div class="analyze-button">', unsafe_allow_html=True)
    analyze_requested = st.button("Analyze Risk", type="primary", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

if analyze_requested:
    with st.spinner("Preparing clearly labeled mock demo results..."):
        st.session_state["demo_result"] = {
            "status": demo_scenario,
            **DEMO_RESULTS[demo_scenario],
        }

st.markdown("<br>", unsafe_allow_html=True)

status_col, score_col = st.columns([1.25, 0.75], gap="large")
demo_result = st.session_state.get("demo_result")

with status_col:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Risk Status</div>', unsafe_allow_html=True)
    if demo_result:
        status_class = demo_result["status"].lower().replace(" ", "-")
        st.markdown(
            f"""
            <div class="risk-card risk-{status_class}">
                <div class="demo-label">MOCK DEMO RESULT — NOT AN AI PREDICTION</div>
                <div class="risk-level">{demo_result["status"]}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.info(
            "No demo result yet. Choose a mock scenario and select Analyze Risk."
        )
    st.markdown("</div>", unsafe_allow_html=True)

with score_col:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Visual Change Score</div>', unsafe_allow_html=True)
    if demo_result:
        st.markdown(
            f'<div class="placeholder-value">{demo_result["score"]} / 100</div>',
            unsafe_allow_html=True,
        )
        st.progress(demo_result["score"] / 100)
        st.markdown(
            '<div class="demo-note">Illustrative mock score only — not calculated from the uploaded images.</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown('<div class="placeholder-value">-- / 100</div>', unsafe_allow_html=True)
        st.progress(0.0)
        st.markdown(
            '<div class="demo-note">A clearly labeled demo score will appear here.</div>',
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

summary_col, danger_col, advice_col = st.columns(3, gap="large")

with summary_col:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Visual Summary</div>', unsafe_allow_html=True)
    st.markdown(
        f'<p class="placeholder-text">{demo_result["summary"] if demo_result else "A mock visual summary will appear here after you select Analyze Risk."}</p>',
        unsafe_allow_html=True,
    )
    if demo_result:
        st.markdown('<div class="demo-note">Mock/demo text — not image analysis.</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with danger_col:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Danger Type</div>', unsafe_allow_html=True)
    st.markdown(
        f'<p class="placeholder-text">{demo_result["danger_type"] if demo_result else "A mock hazard category will appear here."}</p>',
        unsafe_allow_html=True,
    )
    if demo_result:
        st.markdown('<div class="demo-note">Mock/demo text — not a hazard determination.</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with advice_col:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Targeted Advice</div>', unsafe_allow_html=True)
    st.markdown(
        f'<p class="placeholder-text">{demo_result["advice"] if demo_result else "Mock guidance will appear here."}</p>',
        unsafe_allow_html=True,
    )
    if demo_result:
        st.markdown('<div class="demo-note">Demo placeholder only — follow verified local guidance.</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)
