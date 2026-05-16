"""
AI Emergency Infrastructure Intelligence Platform — app.py
Original v1 build: Palantir/Tesla aesthetic, 4 emoji tabs, glassmorphism.
"""
import streamlit as st
import numpy as np
import pandas as pd
import warnings
warnings.filterwarnings("ignore")

st.set_page_config(
    page_title="AI Emergency Infrastructure Intelligence Platform",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

from utils.ui_components import (
    inject_custom_css, render_hero, render_sidebar_brand, render_sb_section,
    render_metric_card, render_section_head, render_chart_header,
    render_recommendation, render_comparison_card, render_empty_state,
    RISK_COLORS,
)
from utils.charts import (
    risk_probability_radar, confidence_gauge, safety_score_donut,
    monte_carlo_histogram, monte_carlo_pie, monte_carlo_box,
    feature_importance_chart, confusion_matrix_heatmap,
    comparison_bar_chart, shap_waterfall_chart, RISK_COLOR_MAP,
)
from utils.models import (
    prepare_features, predict_risk, predict_evacuation_time,
    detect_anomaly, compute_safety_score, generate_recommendations,
    BUILDING_TYPES, load_baseline_rf, load_oob_rf, load_optimized_rf,
)
from utils.simulator import run_monte_carlo, digital_twin_compare

inject_custom_css()

_CFG = {"displayModeBar": False}

# ── Building profiles — realistic defaults per venue type ─────────────────────
BUILDING_PROFILES = {
    "Hospital": {
        "icon": "🏥",
        "description": "Multi-floor medical facility with ICU, ORs, and bedridden patients. High vulnerable population, complex corridors, restricted exits.",
        "crowd_size": 850, "vulnerable_population": 320,
        "dead_ends": 6, "junctions": 14, "loops": 3, "turns": 12,
        "path_length": 80.0, "corridor_density": 0.70, "exit_distance": 55.0,
        "num_exits": 4, "stair_capacity": 60, "alarm_delay": 25,
        "staff_availability": 18, "smoke_visibility": 4,
        "power_failure_risk": 3, "exit_blockage": 3,
    },
    "Airport": {
        "icon": "✈️",
        "description": "Large-scale terminal with multiple concourses, security checkpoints, and international transit zones. High throughput, good exit density.",
        "crowd_size": 4500, "vulnerable_population": 150,
        "dead_ends": 3, "junctions": 22, "loops": 5, "turns": 18,
        "path_length": 200.0, "corridor_density": 0.35, "exit_distance": 90.0,
        "num_exits": 10, "stair_capacity": 200, "alarm_delay": 10,
        "staff_availability": 28, "smoke_visibility": 2,
        "power_failure_risk": 1, "exit_blockage": 2,
    },
    "Mall": {
        "icon": "🛍️",
        "description": "Multi-level shopping centre with anchor stores, food courts, and escalators. Dense weekend crowds, moderate exit availability.",
        "crowd_size": 3200, "vulnerable_population": 200,
        "dead_ends": 4, "junctions": 18, "loops": 6, "turns": 14,
        "path_length": 120.0, "corridor_density": 0.60, "exit_distance": 65.0,
        "num_exits": 8, "stair_capacity": 120, "alarm_delay": 18,
        "staff_availability": 12, "smoke_visibility": 3,
        "power_failure_risk": 2, "exit_blockage": 4,
    },
    "Metro": {
        "icon": "🚇",
        "description": "Underground subway station with platforms, turnstiles, and narrow tunnels. Extreme crowd density during peak hours, limited exits.",
        "crowd_size": 2800, "vulnerable_population": 90,
        "dead_ends": 2, "junctions": 8, "loops": 1, "turns": 6,
        "path_length": 60.0, "corridor_density": 0.85, "exit_distance": 45.0,
        "num_exits": 3, "stair_capacity": 100, "alarm_delay": 8,
        "staff_availability": 8, "smoke_visibility": 7,
        "power_failure_risk": 6, "exit_blockage": 5,
    },
    "Stadium": {
        "icon": "🏟️",
        "description": "Large open-air sports venue with tiered seating, concourse rings, and field-level access. Massive peak crowd, many exits but bottlenecks.",
        "crowd_size": 8500, "vulnerable_population": 250,
        "dead_ends": 5, "junctions": 26, "loops": 8, "turns": 20,
        "path_length": 150.0, "corridor_density": 0.50, "exit_distance": 80.0,
        "num_exits": 12, "stair_capacity": 180, "alarm_delay": 20,
        "staff_availability": 25, "smoke_visibility": 2,
        "power_failure_risk": 2, "exit_blockage": 3,
    },
}

# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    render_sidebar_brand()

    # ── Building type selector ────────────────────────────────────────
    render_sb_section("Venue Type", "🏛️")

    # Reset inputs when building type changes
    prev_type = st.session_state.get("_prev_building_type", None)
    building_type = st.selectbox(
        "Building Type", BUILDING_TYPES,
        help="Select venue — defaults auto-fill from real-world profiles"
    )
    if building_type != prev_type:
        st.session_state["_prev_building_type"] = building_type
        # Clear stale analysis when venue changes
        st.session_state.pop("done", None)
        st.session_state.pop("inputs", None)
        st.session_state.pop("twin", None)

    # Profile card
    prof = BUILDING_PROFILES[building_type]
    st.markdown(f"""
    <div style="background:rgba(99,102,241,0.07);border:1px solid rgba(99,102,241,0.2);
         border-radius:10px;padding:12px 14px;margin:10px 0 4px 0;">
        <div style="font-size:20px;margin-bottom:6px;">{prof['icon']}</div>
        <div style="font-size:11px;color:#94a3b8;line-height:1.5;">{prof['description']}</div>
    </div>
    """, unsafe_allow_html=True)

    # ── Structural ────────────────────────────────────────────────────
    render_sb_section("Structural Parameters", "🏗️")
    c1, c2           = st.columns(2)
    dead_ends        = c1.number_input("Dead Ends",     0,  20,  prof["dead_ends"])
    junctions        = c2.number_input("Junctions",     1,  50,  prof["junctions"])
    c1, c2           = st.columns(2)
    loops            = c1.number_input("Loops",         0,  15,  prof["loops"])
    turns            = c2.number_input("Turns",         0,  30,  prof["turns"])
    c1, c2           = st.columns(2)
    path_length      = c1.number_input("Path (m)",      5.0, 300.0, float(prof["path_length"]),      step=5.0)
    corridor_density = c2.number_input("Corridor ρ",    0.05, 1.0,  float(prof["corridor_density"]), step=0.05)
    c1, c2           = st.columns(2)
    exit_distance    = c1.number_input("Exit Dist (m)", 1.0, 200.0, float(prof["exit_distance"]),    step=5.0)
    num_exits        = c2.number_input("Exits",         1,  12,  prof["num_exits"])
    stair_capacity   = st.number_input("Stair Capacity", 10, 500, prof["stair_capacity"])

    # ── Human factors ─────────────────────────────────────────────────
    render_sb_section("Human Factors", "👥")
    crowd_size            = st.number_input("Crowd Size",       10, 10000, prof["crowd_size"],            step=50)
    vulnerable_population = st.number_input("Vulnerable Pop.",   0, 2000,  prof["vulnerable_population"])
    c1, c2                = st.columns(2)
    alarm_delay           = c1.number_input("Alarm Delay (s)",   0, 120,   prof["alarm_delay"])
    staff_availability    = c2.number_input("Staff",             0, 30,    prof["staff_availability"])

    # ── Environmental ─────────────────────────────────────────────────
    render_sb_section("Environmental", "🌡️")
    smoke_visibility   = st.slider("Smoke Risk",    0, 10, prof["smoke_visibility"])
    power_failure_risk = st.slider("Power Failure", 0, 10, prof["power_failure_risk"])
    exit_blockage      = st.slider("Exit Blockage", 0, 10, prof["exit_blockage"])

    st.markdown("&nbsp;", unsafe_allow_html=True)
    if st.button("⚡ Run Analysis", type="primary", use_container_width=True):
        st.session_state["inputs"] = {
            "building_type": building_type, "crowd_size": crowd_size,
            "vulnerable_population": vulnerable_population, "dead_ends": dead_ends,
            "junctions": junctions, "loops": loops, "turns": turns,
            "path_length": path_length, "corridor_density": corridor_density,
            "exit_distance": exit_distance, "num_exits": num_exits,
            "stair_capacity": stair_capacity, "alarm_delay": alarm_delay,
            "staff_availability": staff_availability, "smoke_visibility": smoke_visibility,
            "power_failure_risk": power_failure_risk, "exit_blockage": exit_blockage,
        }
        st.session_state["done"] = True

done = st.session_state.get("done", False)
inp  = st.session_state.get("inputs", {})

# ═══════════════════════════════════════════════════════════════════════════════
# HERO
# ═══════════════════════════════════════════════════════════════════════════════
render_hero()

# ═══════════════════════════════════════════════════════════════════════════════
# TABS
# ═══════════════════════════════════════════════════════════════════════════════
tab1, tab2, tab3, tab4 = st.tabs([
    "⚡ Live Risk Analysis",
    "🔄 Digital Twin Simulator",
    "🎲 Monte Carlo Stress Test",
    "🔬 Model Diagnostics",
])

# ──────────────────────────────────────────────────────────────────────────────
# TAB 1 — Live Risk Analysis
# ──────────────────────────────────────────────────────────────────────────────
with tab1:
    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    if not done:
        render_empty_state(
            "No analysis yet",
            "Configure parameters in the sidebar and click ⚡ Run Analysis."
        )
    else:
        try:
            features = prepare_features(inp)
            risk     = predict_risk(features)
            evac     = predict_evacuation_time(features)
            anom     = detect_anomaly(features)
            safety   = compute_safety_score(risk, anom, inp)
            recs     = generate_recommendations(risk["predicted_class"], anom["is_anomaly"], inp)

            rc     = risk["predicted_class"]
            rc_col = RISK_COLORS.get(rc, "#6366f1")
            s_col  = "#10b981" if safety >= 70 else "#f59e0b" if safety >= 40 else "#ef4444"
            a_col  = "#ef4444" if anom["is_anomaly"] else "#10b981"

            # ── KPI cards ──────────────────────────────────────────────
            k1, k2, k3, k4 = st.columns(4)
            with k1:
                render_metric_card(
                    "⚠️", "Risk Classification", rc,
                    f"Confidence {risk['confidence']:.1%}", rc_col, badge=rc)
            with k2:
                render_metric_card(
                    "🛡️", "Safety Score", f"{safety:.0f}",
                    "out of 100 composite index", s_col)
            with k3:
                render_metric_card(
                    "⏱️", "Evacuation Time", f"{evac:.1f}m",
                    "RF regressor estimate", "#6366f1")
            with k4:
                render_metric_card(
                    "🔍", "Anomaly Status",
                    "⚠️ Detected" if anom["is_anomaly"] else "✅ Normal",
                    f"Score: {anom['anomaly_score']:.3f}", a_col)

            st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)

            # ── Charts ─────────────────────────────────────────────────
            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
                render_chart_header("Risk Distribution", "RF classifier probabilities")
                st.plotly_chart(risk_probability_radar(risk["probabilities"]),
                                width="stretch", config=_CFG)
                st.markdown('</div>', unsafe_allow_html=True)
            with c2:
                st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
                render_chart_header("Model Confidence", f"Class: {rc}")
                st.plotly_chart(confidence_gauge(risk["confidence"], rc),
                                width="stretch", config=_CFG)
                st.markdown('</div>', unsafe_allow_html=True)
            with c3:
                st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
                render_chart_header("Safety Score", "0–100 composite index")
                st.plotly_chart(safety_score_donut(safety),
                                width="stretch", config=_CFG)
                st.markdown('</div>', unsafe_allow_html=True)

            # ── Recommendations ────────────────────────────────────────
            render_section_head("📋 Safety Recommendations")
            ca, cb = st.columns(2)
            mid = (len(recs) + 1) // 2
            with ca:
                for r in recs[:mid]:
                    render_recommendation(r)
            with cb:
                for r in recs[mid:]:
                    render_recommendation(r)

        except Exception as e:
            st.error(f"Analysis error: {e}")
            import traceback
            st.code(traceback.format_exc(), language="python")

# ──────────────────────────────────────────────────────────────────────────────
# TAB 2 — Digital Twin
# ──────────────────────────────────────────────────────────────────────────────
with tab2:
    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    if not done:
        render_empty_state(
            "Run analysis first",
            "Establish a baseline in the Live Risk Analysis tab first."
        )
    else:
        try:
            current = inp
            st.markdown('<div class="input-group">', unsafe_allow_html=True)
            st.markdown('<div class="input-group-title">🔧 Improved Design Parameters</div>',
                        unsafe_allow_html=True)
            imp = current.copy()
            r1 = st.columns(4)
            imp["dead_ends"]      = r1[0].number_input("Dead Ends",     0,   20,  max(0, current["dead_ends"] - 2),                                                      key="t2_de")
            imp["num_exits"]      = r1[1].number_input("Exits",          1,   12,  min(12, current["num_exits"] + 2),                                                     key="t2_ne")
            imp["exit_distance"]  = r1[2].number_input("Exit Dist (m)",  5.0, 200.0, round(max(5.0, current["exit_distance"] * 0.7) / 5.0) * 5.0, step=5.0,              key="t2_ed")
            imp["stair_capacity"] = r1[3].number_input("Stair Cap",      10,  500, min(500, int(current["stair_capacity"] * 1.5)),                                        key="t2_sc")
            r2 = st.columns(4)
            imp["alarm_delay"]        = r2[0].number_input("Alarm Delay (s)", 0,    120, max(0, current["alarm_delay"] - 10),                                             key="t2_ad")
            imp["staff_availability"] = r2[1].number_input("Staff",            0,    30,  min(30, current["staff_availability"] + 3),                                     key="t2_sa")
            imp["smoke_visibility"]   = r2[2].number_input("Smoke Risk",       0,    10,  max(0, current["smoke_visibility"] - 2),                                        key="t2_sv")
            imp["corridor_density"]   = r2[3].number_input("Corridor ρ",       0.05, 1.0, round(max(0.05, current["corridor_density"] * 0.8) / 0.05) * 0.05, step=0.05, key="t2_cd")
            st.markdown('</div>', unsafe_allow_html=True)

            if st.button("🔄 Run Comparison", type="primary"):
                res = digital_twin_compare(current, imp)
                cur, impr, delta = res["current"], res["improved"], res["improvement"]
                st.session_state["twin"] = (cur, impr, delta)

            if "twin" in st.session_state:
                cur, impr, delta = st.session_state["twin"]
                st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

                m1, m2, m3 = st.columns(3)
                with m1:
                    render_comparison_card("Risk Class",
                        cur["risk_class"], impr["risk_class"],
                        RISK_COLORS.get(cur["risk_class"], "#ef4444"),
                        RISK_COLORS.get(impr["risk_class"], "#10b981"))
                with m2:
                    render_comparison_card("Safety Score",
                        f"{cur['safety_score']:.0f}", f"{impr['safety_score']:.0f}",
                        "#f59e0b", "#10b981",
                        f"{delta['safety_pct']:.1f}% improvement" if delta["safety_delta"] > 0 else "")
                with m3:
                    render_comparison_card("Evacuation Time",
                        f"{cur['evac_time']:.1f}m", f"{impr['evac_time']:.1f}m",
                        "#ef4444", "#10b981",
                        f"{delta['time_pct']:.1f}% faster" if delta["time_delta"] > 0 else "")

                st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
                st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
                render_chart_header("Before vs After", "Key metrics comparison")
                st.plotly_chart(comparison_bar_chart({
                    "Safety Score":    {"before": cur["safety_score"],     "after": impr["safety_score"]},
                    "Evac Time (min)": {"before": cur["evac_time"],         "after": impr["evac_time"]},
                    "Confidence %":    {"before": cur["confidence"] * 100,  "after": impr["confidence"] * 100},
                }), width="stretch", config=_CFG)
                st.markdown('</div>', unsafe_allow_html=True)

        except Exception as e:
            st.error(f"Digital Twin error: {e}")
            import traceback
            st.code(traceback.format_exc(), language="python")

# ──────────────────────────────────────────────────────────────────────────────
# TAB 3 — Monte Carlo
# ──────────────────────────────────────────────────────────────────────────────
with tab3:
    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
    st.markdown('<p style="color:#64748b;font-size:13px;margin-bottom:16px;">Stress-test the model across thousands of randomized configurations.</p>',
                unsafe_allow_html=True)

    n_sims = st.number_input("Number of Simulations", 100, 5000, 1000, step=100)
    if st.button("🎲 Run Monte Carlo Simulations", type="primary"):
        with st.spinner(f"Running {n_sims:,} simulations…"):
            st.session_state["mc"] = run_monte_carlo(n_simulations=n_sims)

    if st.session_state.get("mc") is not None:
        df     = st.session_state["mc"]
        counts = df["risk_class"].value_counts()
        total  = len(df)

        k1, k2, k3, k4 = st.columns(4)
        for col, cls in zip([k1, k2, k3, k4], ["Easy", "Medium", "Hard", "Critical"]):
            ct = counts.get(cls, 0)
            with col:
                render_metric_card(
                    "◉", f"{cls} Risk", f"{ct/total*100:.1f}%",
                    f"{ct:,} of {total:,} simulations",
                    RISK_COLOR_MAP.get(cls, "#6366f1"))

        st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
            render_chart_header("Risk Distribution", "Share of each class")
            st.plotly_chart(monte_carlo_pie(counts.to_dict()),
                            width="stretch", config=_CFG)
            st.markdown('</div>', unsafe_allow_html=True)
        with c2:
            st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
            render_chart_header("Safety Score Distribution", "Histogram by risk class")
            st.plotly_chart(monte_carlo_histogram(df),
                            width="stretch", config=_CFG)
            st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
        st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
        render_chart_header("Evacuation Time by Risk Class", "Box plot distributions")
        st.plotly_chart(monte_carlo_box(df), width="stretch", config=_CFG)
        st.markdown('</div>', unsafe_allow_html=True)

        with st.expander("Raw Statistics"):
            st.dataframe(df.describe().round(2), use_container_width=True)

# ──────────────────────────────────────────────────────────────────────────────
# TAB 4 — Model Diagnostics
# ──────────────────────────────────────────────────────────────────────────────
with tab4:
    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    try:
        baseline  = load_baseline_rf()
        oob_model = load_oob_rf()
        optimized = load_optimized_rf()

        d1, d2, d3 = st.columns(3)
        with d1:
            render_metric_card("🌲", "Baseline Model", "rf_model",
                               f"{baseline.n_estimators} trees · depth {baseline.max_depth}", "#6366f1")
        with d2:
            oob_col = "#10b981" if oob_model.oob_score_ > 0.85 else "#f59e0b"
            render_metric_card("📊", "OOB Score", f"{oob_model.oob_score_:.4f}",
                               "Out-of-bag validation estimate", oob_col)
        with d3:
            render_metric_card("⚡", "Optimized Model", "optimized_rf",
                               f"{optimized.n_estimators} trees · depth {optimized.max_depth}", "#8b5cf6")

        st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)

        from utils.models import load_encoder
        rng     = np.random.RandomState(42)
        encoder = load_encoder()
        n_val   = 500
        syn = pd.DataFrame({
            "building_type":         encoder.transform(rng.choice(BUILDING_TYPES, n_val)),
            "crowd_size":            rng.randint(50, 5000, n_val),
            "vulnerable_population": rng.randint(0, 500,  n_val),
            "dead_ends":             rng.randint(0, 15,   n_val),
            "junctions":             rng.randint(1, 30,   n_val),
            "loops":                 rng.randint(0, 10,   n_val),
            "turns":                 rng.randint(0, 25,   n_val),
            "path_length":           rng.uniform(10, 200, n_val),
            "corridor_density":      rng.uniform(0.1, 1.0,n_val),
            "exit_distance":         rng.uniform(5, 120,  n_val),
        })
        base_preds = baseline.predict(syn)
        opt_preds  = optimized.predict(syn)

        from sklearn.metrics import confusion_matrix, accuracy_score
        cm        = confusion_matrix(base_preds, opt_preds, labels=["Easy","Medium","Hard","Critical"])
        agreement = accuracy_score(base_preds, opt_preds)

        f1, f2 = st.columns(2)
        with f1:
            st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
            render_chart_header("Feature Importance", "Gini impurity — baseline RF")
            st.plotly_chart(
                feature_importance_chart(baseline.feature_importances_,
                                         list(baseline.feature_names_in_)),
                width="stretch", config=_CFG)
            st.markdown('</div>', unsafe_allow_html=True)
        with f2:
            st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
            render_chart_header("Confusion Matrix", f"Baseline vs Optimized · Agreement {agreement:.1%}")
            st.plotly_chart(
                confusion_matrix_heatmap(cm, ["Easy","Medium","Hard","Critical"]),
                width="stretch", config=_CFG)
            st.markdown('</div>', unsafe_allow_html=True)

        render_section_head("⚖️ Fairness Audit — Building Type Bias")
        fd = []
        for bt in BUILDING_TYPES:
            d = syn.copy(); d["building_type"] = encoder.transform([bt])[0]
            preds = optimized.predict(d)
            dist  = pd.Series(preds).value_counts(normalize=True)
            fd.append({"Building Type": bt,
                        **{c: f"{dist.get(c,0):.1%}" for c in ["Easy","Medium","Hard","Critical"]}})
        st.dataframe(pd.DataFrame(fd).set_index("Building Type"), use_container_width=True)

        render_section_head("🧠 SHAP Feature Explanations")
        if st.button("🔬 Generate SHAP Analysis", type="primary"):
            with st.spinner("Computing SHAP values…"):
                try:
                    import shap
                    sample    = syn.iloc[:100]
                    explainer = shap.TreeExplainer(optimized)
                    sv_raw    = explainer.shap_values(sample)
                    if isinstance(sv_raw, list):
                        idx  = np.argmax([np.abs(s).mean() for s in sv_raw])
                        sv   = sv_raw[idx]; base = explainer.expected_value[idx]
                    else:
                        sv, base = sv_raw, explainer.expected_value
                    st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
                    render_chart_header("SHAP Contributions", "Mean |SHAP| · 100 samples")
                    st.plotly_chart(
                        shap_waterfall_chart(np.abs(sv).mean(axis=0),
                                             list(baseline.feature_names_in_), base),
                        width="stretch", config=_CFG)
                    st.markdown('</div>', unsafe_allow_html=True)
                except Exception as e:
                    st.warning(f"SHAP error: {e}")

    except Exception as e:
        st.error(f"Model load error: {e}")

# ── Footer ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; padding:32px 0 16px 0;
     background:linear-gradient(90deg, transparent, rgba(99,102,241,0.05), transparent);
     border-top:1px solid rgba(99,102,241,0.1); margin-top:40px;
     font-size:12px; color:#334155;">
    ⚡ AI Emergency Infrastructure Intelligence Platform &nbsp;·&nbsp; v1.0
    &nbsp;·&nbsp; RF Classifier · RF Regressor · IsolationForest · SHAP
</div>
""", unsafe_allow_html=True)
