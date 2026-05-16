"""
UI Components — v1 Original Design System
Palantir/Tesla aesthetic: glassmorphism, indigo/violet, glow, animations.
"""
import streamlit as st


def inject_custom_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* ── Base ─────────────────────────────────────────────────────────── */
    html, body, [class*="st-"] {
        font-family: 'Inter', -apple-system, sans-serif !important;
    }
    .stApp {
        background: linear-gradient(135deg, #0a0e1a 0%, #0d1224 50%, #0a0f1e 100%);
        min-height: 100vh;
    }
    #MainMenu, header, footer, .stDeployButton { display: none !important; }
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: #0a0e1a; }
    ::-webkit-scrollbar-thumb { background: linear-gradient(#6366f1, #8b5cf6); border-radius: 6px; }

    /* ── Sidebar ─────────────────────────────────────────────────────── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1224 0%, #0a0e1a 100%) !important;
        border-right: 1px solid rgba(99,102,241,0.2) !important;
    }
    section[data-testid="stSidebar"] label {
        color: #94a3b8 !important;
        font-size: 11px !important;
        font-weight: 600 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.08em !important;
    }
    section[data-testid="stSidebar"] input,
    section[data-testid="stSidebar"] .stSelectbox > div > div {
        background: rgba(15,20,40,0.8) !important;
        border: 1px solid rgba(99,102,241,0.3) !important;
        border-radius: 8px !important;
        color: #e2e8f0 !important;
    }
    section[data-testid="stSidebar"] input:focus {
        border-color: #6366f1 !important;
        box-shadow: 0 0 0 2px rgba(99,102,241,0.2) !important;
    }

    /* ── Tabs ────────────────────────────────────────────────────────── */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(15,20,40,0.6) !important;
        border: 1px solid rgba(99,102,241,0.2) !important;
        border-radius: 12px !important;
        padding: 4px !important;
        gap: 4px !important;
        backdrop-filter: blur(10px);
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 10px 20px !important;
        color: #64748b !important;
        font-size: 13px !important;
        font-weight: 500 !important;
        transition: all 0.2s ease !important;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(99,102,241,0.1) !important;
        color: #a5b4fc !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        color: #fff !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 15px rgba(99,102,241,0.4) !important;
    }
    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [data-baseweb="tab-border"] { display: none !important; }
    .stTabs [data-baseweb="tab-panel"] { padding: 0 !important; }

    /* ── Buttons ─────────────────────────────────────────────────────── */
    .stButton > button {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%) !important;
        color: #fff !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 12px 24px !important;
        font-size: 14px !important;
        font-weight: 600 !important;
        letter-spacing: 0.02em !important;
        box-shadow: 0 4px 20px rgba(99,102,241,0.4) !important;
        transition: all 0.2s ease !important;
        width: 100%;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 30px rgba(99,102,241,0.5) !important;
    }
    .stButton > button:active { transform: translateY(0px) !important; }

    /* ── Inputs (main) ───────────────────────────────────────────────── */
    input[type="number"], .stSelectbox > div > div {
        background: rgba(15,20,40,0.6) !important;
        border: 1px solid rgba(99,102,241,0.2) !important;
        border-radius: 8px !important;
        color: #e2e8f0 !important;
    }
    input:focus {
        border-color: #6366f1 !important;
        box-shadow: 0 0 0 2px rgba(99,102,241,0.2) !important;
    }
    label {
        color: #94a3b8 !important;
        font-size: 11px !important;
        font-weight: 600 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.07em !important;
    }

    /* ── Sliders ─────────────────────────────────────────────────────── */
    .stSlider [data-baseweb="slider"] > div {
        background: rgba(99,102,241,0.2) !important;
    }

    /* ── Expander ────────────────────────────────────────────────────── */
    details {
        background: rgba(15,20,40,0.4) !important;
        border: 1px solid rgba(99,102,241,0.15) !important;
        border-radius: 10px !important;
        padding: 4px !important;
    }
    summary {
        color: #94a3b8 !important;
        font-size: 12px !important;
        font-weight: 600 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.06em !important;
    }

    /* ── Dataframe ───────────────────────────────────────────────────── */
    .stDataFrame {
        border: 1px solid rgba(99,102,241,0.2) !important;
        border-radius: 12px !important;
        overflow: hidden !important;
    }

    /* ── Plotly ──────────────────────────────────────────────────────── */
    .stPlotlyChart { border-radius: 12px !important; overflow: hidden !important; }

    /* ════════════════════════════════════════════════════════════════════
       CUSTOM COMPONENTS
       ════════════════════════════════════════════════════════════════════ */

    /* Animated hero header */
    @keyframes gradientShift {
        0%   { background-position: 0% 50%; }
        50%  { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(20px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50%       { opacity: 0.5; }
    }

    .hero-container {
        background: linear-gradient(135deg,
            rgba(99,102,241,0.15) 0%,
            rgba(139,92,246,0.10) 50%,
            rgba(16,185,129,0.08) 100%);
        border: 1px solid rgba(99,102,241,0.25);
        border-radius: 20px;
        padding: 36px 40px;
        margin-bottom: 28px;
        position: relative;
        overflow: hidden;
        backdrop-filter: blur(10px);
        animation: fadeInUp 0.6s ease;
    }
    .hero-container::before {
        content: '';
        position: absolute;
        top: -50%; left: -50%;
        width: 200%; height: 200%;
        background: radial-gradient(circle at 30% 50%, rgba(99,102,241,0.08) 0%, transparent 60%);
        pointer-events: none;
    }
    .hero-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(99,102,241,0.15);
        border: 1px solid rgba(99,102,241,0.3);
        border-radius: 20px;
        padding: 4px 12px;
        font-size: 11px;
        font-weight: 600;
        color: #a5b4fc;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 14px;
    }
    .hero-badge .pulse-dot {
        width: 6px; height: 6px; border-radius: 50%;
        background: #22c55e;
        animation: pulse 2s infinite;
    }
    .hero-title {
        font-size: 36px;
        font-weight: 800;
        background: linear-gradient(135deg, #e2e8f0 0%, #a5b4fc 50%, #c4b5fd 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        letter-spacing: -0.03em;
        line-height: 1.1;
        margin-bottom: 10px;
    }
    .hero-subtitle {
        font-size: 15px;
        color: #64748b;
        font-weight: 400;
        margin-bottom: 20px;
    }
    .hero-tags {
        display: flex;
        gap: 8px;
        flex-wrap: wrap;
    }
    .hero-tag {
        background: rgba(15,20,40,0.5);
        border: 1px solid rgba(99,102,241,0.2);
        border-radius: 6px;
        padding: 4px 10px;
        font-size: 11px;
        color: #64748b;
        font-weight: 500;
    }

    /* Sidebar brand */
    .sb-brand {
        padding: 24px 0 18px 0;
        border-bottom: 1px solid rgba(99,102,241,0.2);
        margin-bottom: 20px;
    }
    .sb-logo {
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 4px;
    }
    .sb-logo-icon {
        width: 28px; height: 28px;
        background: linear-gradient(135deg, #6366f1, #8b5cf6);
        border-radius: 7px;
        display: flex; align-items: center; justify-content: center;
        font-size: 14px;
    }
    .sb-logo-text {
        font-size: 16px;
        font-weight: 800;
        background: linear-gradient(135deg, #e2e8f0, #a5b4fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    .sb-logo-sub { font-size: 10px; color: #475569; margin-top: 2px; }

    /* Sidebar section heading */
    .sb-section {
        font-size: 10px;
        font-weight: 700;
        color: rgba(99,102,241,0.6);
        text-transform: uppercase;
        letter-spacing: 0.1em;
        padding: 16px 0 8px 0;
        border-top: 1px solid rgba(99,102,241,0.1);
        margin-top: 8px;
        display: flex;
        align-items: center;
        gap: 8px;
    }

    /* KPI metric card */
    .metric-card {
        background: linear-gradient(135deg,
            rgba(15,20,40,0.9) 0%,
            rgba(20,28,50,0.8) 100%);
        border: 1px solid rgba(99,102,241,0.2);
        border-radius: 16px;
        padding: 22px 24px;
        position: relative;
        overflow: hidden;
        transition: all 0.3s ease;
        animation: fadeInUp 0.5s ease;
        height: 100%;
    }
    .metric-card::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        border-radius: 16px 16px 0 0;
    }
    .metric-card:hover {
        border-color: rgba(99,102,241,0.4);
        transform: translateY(-2px);
        box-shadow: 0 8px 32px rgba(99,102,241,0.15);
    }
    .metric-icon {
        font-size: 22px;
        margin-bottom: 12px;
    }
    .metric-label {
        font-size: 10px;
        font-weight: 700;
        color: #475569;
        text-transform: uppercase;
        letter-spacing: 0.09em;
        margin-bottom: 6px;
    }
    .metric-value {
        font-size: 32px;
        font-weight: 800;
        letter-spacing: -0.03em;
        line-height: 1;
        margin-bottom: 6px;
    }
    .metric-sub {
        font-size: 12px;
        color: #475569;
        font-weight: 400;
    }
    .metric-badge {
        display: inline-block;
        margin-top: 10px;
        font-size: 10px;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 20px;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    /* Section heading */
    .section-head {
        display: flex;
        align-items: center;
        gap: 12px;
        margin: 32px 0 16px 0;
    }
    .section-head-text {
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        color: #475569;
        white-space: nowrap;
    }
    .section-head-line {
        flex: 1;
        height: 1px;
        background: linear-gradient(90deg, rgba(99,102,241,0.3), transparent);
    }

    /* Chart card wrapper */
    .chart-wrap {
        background: linear-gradient(135deg, rgba(15,20,40,0.9), rgba(20,28,50,0.8));
        border: 1px solid rgba(99,102,241,0.15);
        border-radius: 16px;
        padding: 20px 18px 8px 18px;
        animation: fadeInUp 0.5s ease;
    }
    .chart-wrap-title {
        font-size: 13px;
        font-weight: 600;
        color: #e2e8f0;
        margin-bottom: 2px;
    }
    .chart-wrap-sub {
        font-size: 11px;
        color: #475569;
        margin-bottom: 6px;
    }

    /* Recommendation card */
    .rec-item {
        display: flex;
        align-items: flex-start;
        gap: 12px;
        background: rgba(15,20,40,0.6);
        border: 1px solid rgba(99,102,241,0.12);
        border-radius: 10px;
        padding: 14px 16px;
        margin-bottom: 8px;
        transition: all 0.2s ease;
    }
    .rec-item:hover {
        border-color: rgba(99,102,241,0.25);
        background: rgba(20,28,55,0.7);
    }
    .rec-bar {
        width: 3px;
        border-radius: 3px;
        align-self: stretch;
        min-height: 32px;
        flex-shrink: 0;
    }
    .rec-pill {
        font-size: 10px;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 20px;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        flex-shrink: 0;
        margin-top: 1px;
    }
    .rec-body {
        font-size: 13px;
        color: #94a3b8;
        line-height: 1.55;
        flex: 1;
    }

    /* Comparison card */
    .cmp-card {
        background: linear-gradient(135deg, rgba(15,20,40,0.9), rgba(20,28,50,0.8));
        border: 1px solid rgba(99,102,241,0.2);
        border-radius: 16px;
        padding: 22px 24px;
        animation: fadeInUp 0.4s ease;
    }
    .cmp-title {
        font-size: 10px;
        font-weight: 700;
        color: #475569;
        text-transform: uppercase;
        letter-spacing: 0.09em;
        margin-bottom: 16px;
    }
    .cmp-row { display: flex; align-items: center; gap: 16px; }
    .cmp-block { flex: 1; }
    .cmp-cap { font-size: 10px; color: #374151; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 4px; }
    .cmp-val { font-size: 28px; font-weight: 800; letter-spacing: -0.03em; }
    .cmp-arrow { color: rgba(99,102,241,0.5); font-size: 18px; }
    .cmp-delta {
        font-size: 12px;
        color: #10b981;
        margin-top: 12px;
        padding-top: 12px;
        border-top: 1px solid rgba(99,102,241,0.1);
        font-weight: 500;
    }

    /* Empty state */
    .empty-state {
        background: linear-gradient(135deg, rgba(15,20,40,0.9), rgba(20,28,50,0.8));
        border: 1px solid rgba(99,102,241,0.15);
        border-radius: 20px;
        padding: 60px 32px;
        text-align: center;
        animation: fadeInUp 0.4s ease;
    }
    .empty-icon { font-size: 40px; margin-bottom: 16px; opacity: 0.3; }
    .empty-title { font-size: 16px; font-weight: 600; color: #475569; margin-bottom: 6px; }
    .empty-sub { font-size: 13px; color: #374151; }

    /* Input group card */
    .input-group {
        background: linear-gradient(135deg, rgba(15,20,40,0.9), rgba(20,28,50,0.8));
        border: 1px solid rgba(99,102,241,0.2);
        border-radius: 16px;
        padding: 20px 22px 14px 22px;
        margin-bottom: 20px;
    }
    .input-group-title {
        font-size: 11px;
        font-weight: 700;
        color: rgba(99,102,241,0.7);
        text-transform: uppercase;
        letter-spacing: 0.09em;
        margin-bottom: 16px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    </style>
    """, unsafe_allow_html=True)


# ─── Component helpers ────────────────────────────────────────────────────────

RISK_COLORS = {
    "Easy":     "#10b981",
    "Medium":   "#f59e0b",
    "Hard":     "#f97316",
    "Critical": "#ef4444",
}
RISK_BG = {
    "Easy":     "rgba(16,185,129,0.12)",
    "Medium":   "rgba(245,158,11,0.12)",
    "Hard":     "rgba(249,115,22,0.12)",
    "Critical": "rgba(239,68,68,0.12)",
}


def render_hero():
    st.markdown("""
    <div class="hero-container">
        <div class="hero-badge">
            <span class="pulse-dot"></span>
            AI-Powered · Real-time Inference
        </div>
        <div class="hero-title">Emergency Infrastructure<br>Intelligence Platform</div>
        <div class="hero-subtitle">
            Predict evacuation risk, detect structural anomalies, and simulate redesign scenarios
            using production-grade Random Forest models.
        </div>
        <div class="hero-tags">
            <span class="hero-tag">⚡ RF Classifier</span>
            <span class="hero-tag">⏱ RF Regressor</span>
            <span class="hero-tag">🔍 IsolationForest</span>
            <span class="hero-tag">📊 SHAP Explanations</span>
            <span class="hero-tag">🔄 Digital Twin</span>
            <span class="hero-tag">🎲 Monte Carlo</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_sidebar_brand():
    st.markdown("""
    <div class="sb-brand">
        <div class="sb-logo">
            <div class="sb-logo-icon">◈</div>
            <div>
                <div class="sb-logo-text">EvacAI</div>
                <div class="sb-logo-sub">Infrastructure Intelligence</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_sb_section(label: str, icon: str = ""):
    st.markdown(f'<div class="sb-section">{icon} {label}</div>', unsafe_allow_html=True)


def render_metric_card(icon: str, label: str, value: str, sub: str,
                       accent: str = "#6366f1", badge: str = "", badge_class: str = ""):
    badge_html = ""
    if badge:
        bc = RISK_COLORS.get(badge, accent)
        bb = RISK_BG.get(badge, "rgba(99,102,241,0.12)")
        badge_html = f'<div class="metric-badge" style="background:{bb};color:{bc};">{badge}</div>'
    st.markdown(f"""
    <div class="metric-card">
        <div style="position:absolute;top:0;left:0;right:0;height:3px;
             background:{accent};border-radius:16px 16px 0 0;"></div>
        <div class="metric-icon">{icon}</div>
        <div class="metric-label">{label}</div>
        <div class="metric-value" style="color:{accent};">{value}</div>
        <div class="metric-sub">{sub}</div>
        {badge_html}
    </div>
    """, unsafe_allow_html=True)


def render_section_head(label: str):
    st.markdown(f"""
    <div class="section-head">
        <div class="section-head-text">{label}</div>
        <div class="section-head-line"></div>
    </div>
    """, unsafe_allow_html=True)


def render_chart_header(title: str, sub: str = ""):
    st.markdown(f"""
    <div class="chart-wrap-title">{title}</div>
    <div class="chart-wrap-sub">{sub}</div>
    """, unsafe_allow_html=True)


def render_recommendation(rec: dict):
    p = rec["priority"].lower()
    color_map = {
        "critical": ("#ef4444", "rgba(239,68,68,0.12)"),
        "high":     ("#f97316", "rgba(249,115,22,0.12)"),
        "medium":   ("#f59e0b", "rgba(245,158,11,0.12)"),
        "low":      ("#10b981", "rgba(16,185,129,0.12)"),
        "info":     ("#6366f1", "rgba(99,102,241,0.12)"),
    }
    bar_c, pill_bg = color_map.get(p, ("#6366f1", "rgba(99,102,241,0.12)"))
    st.markdown(f"""
    <div class="rec-item">
        <div class="rec-bar" style="background:{bar_c};"></div>
        <span class="rec-pill" style="background:{pill_bg};color:{bar_c};">{rec['priority']}</span>
        <div class="rec-body">{rec['icon']}&nbsp; {rec['text']}</div>
    </div>
    """, unsafe_allow_html=True)


def render_comparison_card(label: str, bval: str, aval: str,
                           bcol: str, acol: str, delta: str = ""):
    delta_html = f'<div class="cmp-delta">↑ {delta}</div>' if delta else ""
    st.markdown(f"""
    <div class="cmp-card">
        <div class="cmp-title">{label}</div>
        <div class="cmp-row">
            <div class="cmp-block">
                <div class="cmp-cap">Current</div>
                <div class="cmp-val" style="color:{bcol};">{bval}</div>
            </div>
            <div class="cmp-arrow">→</div>
            <div class="cmp-block">
                <div class="cmp-cap">Improved</div>
                <div class="cmp-val" style="color:{acol};">{aval}</div>
            </div>
        </div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)


def render_empty_state(title: str, sub: str = ""):
    st.markdown(f"""
    <div class="empty-state">
        <div class="empty-icon">⚡</div>
        <div class="empty-title">{title}</div>
        <div class="empty-sub">{sub}</div>
    </div>
    """, unsafe_allow_html=True)
