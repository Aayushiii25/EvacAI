"""
Plotly chart builders for the EvacAI platform.
Enterprise dark theme — steel blue accent, slate grid lines.
"""

import plotly.graph_objects as go
import plotly.express as px
import numpy as np
import pandas as pd


# ─── Shared Layout Config ──────────────────────────────────────────────────────

CHART_BG   = "rgba(0,0,0,0)"
PAPER_BG   = "rgba(0,0,0,0)"
GRID_COLOR = "rgba(99,102,241,0.07)"
FONT_COLOR = "#94a3b8"
ACCENT     = "#6366f1"

ACCENT_INDIGO = "#6366f1"
ACCENT_VIOLET = "#8b5cf6"

RISK_COLOR_MAP = {
    "Easy":     "#10b981",
    "Medium":   "#f59e0b",
    "Hard":     "#f97316",
    "Critical": "#ef4444",
}

BASE_LAYOUT = dict(
    plot_bgcolor=CHART_BG,
    paper_bgcolor=PAPER_BG,
    font=dict(family="Inter, sans-serif", color=FONT_COLOR, size=12),
    margin=dict(l=40, r=40, t=50, b=40),
    xaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR),
    yaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR),
)


def _apply_base(fig, **kwargs):
    """Apply base dark layout to a figure."""
    layout = {**BASE_LAYOUT, **kwargs}
    fig.update_layout(**layout)
    return fig


# ─── Risk Probability Radar ────────────────────────────────────────────────────

def risk_probability_radar(probabilities: dict) -> go.Figure:
    """Radar chart showing probability distribution across risk classes."""
    categories = list(probabilities.keys())
    values = [probabilities[c] * 100 for c in categories]
    colors = [RISK_COLOR_MAP.get(c, ACCENT_INDIGO) for c in categories]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values + [values[0]],
        theta=categories + [categories[0]],
        fill="toself",
        fillcolor="rgba(99,102,241,0.15)",
        line=dict(color=ACCENT_INDIGO, width=2),
        marker=dict(size=8, color=colors + [colors[0]]),
        name="Risk Distribution",
    ))

    fig.update_layout(
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(
                visible=True, range=[0, 100],
                gridcolor="rgba(99,102,241,0.1)",
                tickfont=dict(size=10, color="#64748b"),
                ticksuffix="%",
            ),
            angularaxis=dict(
                gridcolor="rgba(99,102,241,0.1)",
                tickfont=dict(size=13, color="#e2e8f0", family="Inter"),
            ),
        ),
        paper_bgcolor=PAPER_BG,
        font=dict(family="Inter", color=FONT_COLOR),
        showlegend=False,
        margin=dict(l=60, r=60, t=40, b=40),
        height=350,
    )
    return fig


# ─── Confidence Gauge ──────────────────────────────────────────────────────────

def confidence_gauge(confidence: float, risk_class: str) -> go.Figure:
    """Semi-circular gauge showing model confidence."""
    color = RISK_COLOR_MAP.get(risk_class, ACCENT)

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=confidence * 100,
        number=dict(suffix="%", font=dict(size=36, color="#F8FAFC", family="Inter")),
        gauge=dict(
            axis=dict(
                range=[0, 100],
                tickcolor="#334155",
                tickfont=dict(size=10, color="#475569"),
                nticks=5,
            ),
            bar=dict(color=color, thickness=0.6),
            bgcolor="rgba(30, 41, 59, 0.3)",
            borderwidth=0,
            steps=[
                dict(range=[0, 40],  color="rgba(30, 41, 59, 0.2)"),
                dict(range=[40, 70], color="rgba(30, 41, 59, 0.2)"),
                dict(range=[70, 100],color="rgba(30, 41, 59, 0.2)"),
            ],
        ),
        title=dict(text="Confidence", font=dict(size=12, color="#475569")),
    ))

    fig.update_layout(
        paper_bgcolor=PAPER_BG,
        font=dict(family="Inter"),
        height=280,
        margin=dict(l=30, r=30, t=60, b=20),
    )
    return fig


# ─── Safety Score Ring ──────────────────────────────────────────────────────────

def safety_score_donut(score: float) -> go.Figure:
    """Donut chart visualizing the safety score."""
    if score >= 70:
        color = "#22C55E"
    elif score >= 40:
        color = "#EAB308"
    else:
        color = "#EF4444"

    fig = go.Figure(go.Pie(
        values=[score, 100 - score],
        hole=0.78,
        marker=dict(colors=[color, "#1E293B"], line=dict(width=0)),
        textinfo="none",
        hoverinfo="skip",
        sort=False,
    ))

    fig.add_annotation(
        text=f"<b>{score:.0f}</b><br><span style='font-size:11px;color:#475569'>/ 100</span>",
        x=0.5, y=0.5, showarrow=False,
        font=dict(size=30, color="#F8FAFC", family="Inter"),
    )

    fig.update_layout(
        paper_bgcolor=PAPER_BG,
        showlegend=False,
        height=280,
        margin=dict(l=20, r=20, t=20, b=20),
    )
    return fig


# ─── Monte Carlo Histogram ─────────────────────────────────────────────────────

def monte_carlo_histogram(results_df: pd.DataFrame) -> go.Figure:
    """Stacked histogram of Monte Carlo risk class distributions."""
    fig = go.Figure()

    for risk_class in ["Easy", "Medium", "Hard", "Critical"]:
        subset = results_df[results_df["risk_class"] == risk_class]
        fig.add_trace(go.Histogram(
            x=subset["safety_score"],
            name=risk_class,
            marker_color=RISK_COLOR_MAP[risk_class],
            opacity=0.85,
            nbinsx=30,
        ))

    _apply_base(fig,
        barmode="stack",
        title=dict(text="Safety Score Distribution", font=dict(size=16, color="#e2e8f0")),
        xaxis_title="Safety Score",
        yaxis_title="Frequency",
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
            font=dict(size=12, color="#94a3b8"),
            bgcolor="rgba(0,0,0,0)",
        ),
        height=400,
    )
    return fig


def monte_carlo_pie(class_counts: dict) -> go.Figure:
    """Pie chart of Monte Carlo risk class percentages."""
    labels = list(class_counts.keys())
    values = list(class_counts.values())
    colors = [RISK_COLOR_MAP.get(l, ACCENT_INDIGO) for l in labels]

    fig = go.Figure(go.Pie(
        labels=labels,
        values=values,
        hole=0.55,
        marker=dict(colors=colors, line=dict(color="rgba(15, 23, 42, 0.8)", width=2)),
        textfont=dict(size=13, color="#e2e8f0"),
        textinfo="label+percent",
        hovertemplate="<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<extra></extra>",
    ))

    _apply_base(fig,
        title=dict(text="Risk Class Distribution", font=dict(size=16, color="#e2e8f0")),
        showlegend=False,
        height=400,
    )
    return fig


def monte_carlo_box(results_df: pd.DataFrame) -> go.Figure:
    """Box plot of evacuation times grouped by risk class."""
    fig = go.Figure()

    for risk_class in ["Easy", "Medium", "Hard", "Critical"]:
        subset = results_df[results_df["risk_class"] == risk_class]
        if len(subset) > 0:
            fig.add_trace(go.Box(
                y=subset["evac_time"],
                name=risk_class,
                marker_color=RISK_COLOR_MAP[risk_class],
                line_color=RISK_COLOR_MAP[risk_class],
                fillcolor=f"rgba({int(RISK_COLOR_MAP[risk_class][1:3], 16)}, {int(RISK_COLOR_MAP[risk_class][3:5], 16)}, {int(RISK_COLOR_MAP[risk_class][5:7], 16)}, 0.2)",
            ))

    _apply_base(fig,
        title=dict(text="Evacuation Time by Risk Class", font=dict(size=16, color="#e2e8f0")),
        yaxis_title="Evacuation Time (min)",
        showlegend=False,
        height=400,
    )
    return fig


# ─── Feature Importance ────────────────────────────────────────────────────────

def feature_importance_chart(importances: np.ndarray, feature_names: list) -> go.Figure:
    """Horizontal bar chart of feature importances."""
    sorted_idx = np.argsort(importances)
    sorted_names = [feature_names[i] for i in sorted_idx]
    sorted_vals = importances[sorted_idx]

    max_v = max(sorted_vals) if max(sorted_vals) > 0 else 1
    colors = [f"rgba(59, 130, 246, {0.3 + 0.7 * v / max_v})" for v in sorted_vals]

    fig = go.Figure(go.Bar(
        x=sorted_vals,
        y=sorted_names,
        orientation="h",
        marker=dict(color=colors, line=dict(width=0)),
        hovertemplate="<b>%{y}</b><br>Importance: %{x:.4f}<extra></extra>",
    ))

    _apply_base(fig,
        title=dict(text="Feature Importance", font=dict(size=13, color="#CBD5E1")),
        xaxis_title="Gini importance",
        height=380,
    )
    return fig


# ─── Confusion Matrix ──────────────────────────────────────────────────────────

def confusion_matrix_heatmap(cm: np.ndarray, labels: list) -> go.Figure:
    """Heatmap of the confusion matrix."""
    # Normalize for display
    cm_norm = cm.astype(float) / cm.sum(axis=1, keepdims=True)
    
    text = [[f"{cm[i][j]}<br>({cm_norm[i][j]:.1%})" for j in range(len(labels))] for i in range(len(labels))]

    fig = go.Figure(go.Heatmap(
        z=cm_norm,
        x=labels,
        y=labels,
        text=text,
        texttemplate="%{text}",
        colorscale=[
            [0,   "#111827"],
            [0.5, "rgba(59, 130, 246, 0.4)"],
            [1,   "rgba(59, 130, 246, 0.85)"],
        ],
        showscale=True,
        colorbar=dict(
            title=dict(
                text="Ratio",
                font=dict(color="#64748B", size=11),
                side="right",
            ),
            tickfont=dict(color="#475569", size=10),
        ),
        hovertemplate="Actual: %{y}<br>Predicted: %{x}<br>%{text}<extra></extra>",
    ))

    _apply_base(fig,
        title=dict(text="Confusion Matrix", font=dict(size=13, color="#CBD5E1")),
        xaxis_title="Predicted",
        yaxis_title="Actual",
        yaxis=dict(autorange="reversed", gridcolor=GRID_COLOR),
        height=420,
    )
    return fig


# ─── Comparison Bar Chart ──────────────────────────────────────────────────────

def comparison_bar_chart(metrics: dict) -> go.Figure:
    """Grouped bar chart comparing before/after metrics."""
    labels = list(metrics.keys())
    before_vals = [m["before"] for m in metrics.values()]
    after_vals = [m["after"] for m in metrics.values()]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Current", x=labels, y=before_vals,
        marker_color="rgba(239, 68, 68, 0.7)",
        marker_line=dict(color="#ef4444", width=1),
    ))
    fig.add_trace(go.Bar(
        name="Improved", x=labels, y=after_vals,
        marker_color="rgba(16, 185, 129, 0.7)",
        marker_line=dict(color="#10b981", width=1),
    ))

    _apply_base(fig,
        barmode="group",
        title=dict(text="Before vs After Comparison", font=dict(size=16, color="#e2e8f0")),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
            font=dict(color="#94a3b8"),
            bgcolor="rgba(0,0,0,0)",
        ),
        height=400,
    )
    return fig


# ─── SHAP Waterfall (Plotly-based) ─────────────────────────────────────────────

def shap_waterfall_chart(shap_values: np.ndarray, feature_names: list, base_value: float) -> go.Figure:
    """Waterfall chart showing SHAP contributions for a single prediction."""
    sorted_idx = np.argsort(np.abs(shap_values))
    sorted_names = [feature_names[i] for i in sorted_idx]
    sorted_vals = shap_values[sorted_idx]

    colors = ["#22C55E" if v < 0 else "#EF4444" for v in sorted_vals]

    fig = go.Figure(go.Bar(
        x=sorted_vals,
        y=sorted_names,
        orientation="h",
        marker=dict(color=colors, line=dict(width=0)),
        hovertemplate="<b>%{y}</b><br>SHAP: %{x:.4f}<extra></extra>",
    ))

    _apply_base(fig,
        title=dict(text=f"SHAP Contributions (base: {base_value:.3f})", font=dict(size=13, color="#CBD5E1")),
        xaxis_title="SHAP value",
        height=380,
    )
    return fig
