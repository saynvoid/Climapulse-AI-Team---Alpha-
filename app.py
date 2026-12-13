"""Visual Change + Threshold Risk Screener dashboard."""

import streamlit as st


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

    .status-placeholder {
        background: #eef4f6;
        border: 1px dashed #becbd1;
        border-radius: 12px;
        min-height: 112px;
        display: flex;
        align-items: center;
        justify-content: center;
        text-align: center;
        color: #71848e;
        font-weight: 700;
        letter-spacing: 0.02em;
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
        '<div style="color:#71848e; min-height:3rem;">Upload a before/after pair and set the environmental conditions.</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="analyze-button">', unsafe_allow_html=True)
    analyze_requested = st.button("Analyze Risk", type="primary", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

if analyze_requested:
    st.session_state["analysis_requested"] = True

st.markdown("<br>", unsafe_allow_html=True)

status_col, score_col = st.columns([1.25, 0.75], gap="large")

with status_col:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Risk Status</div>', unsafe_allow_html=True)
    if st.session_state.get("analysis_requested", False):
        st.markdown(
            """
            <div class="status-placeholder">
                Ready for backend assessment<br><br>
                Safe / Watch / Action Needed
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div class="status-placeholder">NO ANALYSIS RUN</div>',
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)

with score_col:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Visual Change Score</div>', unsafe_allow_html=True)
    st.markdown('<div class="placeholder-label">Change score</div>', unsafe_allow_html=True)
    st.markdown('<div class="placeholder-value">-- / 100</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="placeholder-text">Awaiting visual change analysis.</div>',
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

summary_col, danger_col, advice_col = st.columns(3, gap="large")

with summary_col:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Visual Summary</div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="placeholder-text">Visual changes between the baseline and current image will appear here.</p>',
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

with danger_col:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Danger Type</div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="placeholder-text">The identified hazard category will appear here.</p>',
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

with advice_col:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Targeted Advice</div>', unsafe_allow_html=True)
    st.markdown(
        '<p class="placeholder-text">Specific recommended actions will appear here.</p>',
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)
