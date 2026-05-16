"""
Model loading and inference utilities for EvacAI.
Handles caching, prediction, and anomaly detection using pre-trained models.
"""

import pickle
import warnings
import numpy as np
import pandas as pd
import streamlit as st

warnings.filterwarnings("ignore", category=UserWarning)

# ─── Feature Schema ────────────────────────────────────────────────────────────
FEATURE_NAMES = [
    "building_type", "crowd_size", "vulnerable_population",
    "dead_ends", "junctions", "loops", "turns",
    "path_length", "corridor_density", "exit_distance"
]

BUILDING_TYPES = ["Airport", "Hospital", "Mall", "Metro", "Stadium"]

RISK_CLASSES = ["Easy", "Medium", "Hard", "Critical"]

RISK_ORDER = {"Easy": 0, "Medium": 1, "Hard": 2, "Critical": 3}

RISK_COLORS = {
    "Easy": "#10B981",
    "Medium": "#F59E0B",
    "Hard": "#F97316",
    "Critical": "#EF4444",
}


# ─── Model Loading (Cached) ────────────────────────────────────────────────────

@st.cache_resource(show_spinner=False)
def load_encoder():
    """Load the LabelEncoder for building_type."""
    with open("models/encoder.pkl", "rb") as f:
        return pickle.load(f)


@st.cache_resource(show_spinner=False)
def load_optimized_rf():
    """Load the optimized RandomForest classifier for risk prediction."""
    with open("models/optimized_rf_model.pkl", "rb") as f:
        return pickle.load(f)


@st.cache_resource(show_spinner=False)
def load_rf_time():
    """Load the RandomForest regressor for evacuation time prediction."""
    with open("models/rf_time.pkl", "rb") as f:
        return pickle.load(f)


@st.cache_resource(show_spinner=False)
def load_anomaly_model():
    """Load the IsolationForest anomaly detection model."""
    with open("models/anomaly_detection_model.pkl", "rb") as f:
        return pickle.load(f)


@st.cache_resource(show_spinner=False)
def load_baseline_rf():
    """Load the baseline RandomForest classifier."""
    with open("models/rf_model.pkl", "rb") as f:
        return pickle.load(f)


@st.cache_resource(show_spinner=False)
def load_oob_rf():
    """Load the OOB-scored RandomForest classifier."""
    with open("models/rf_oob_model.pkl", "rb") as f:
        return pickle.load(f)


# ─── Feature Preparation ───────────────────────────────────────────────────────

def prepare_features(inputs: dict) -> pd.DataFrame:
    """
    Transform raw user inputs into a model-ready DataFrame.
    Encodes building_type using the label encoder.
    
    Args:
        inputs: Dictionary with keys matching FEATURE_NAMES (building_type as string).
    
    Returns:
        pd.DataFrame with a single row of encoded features.
    """
    encoder = load_encoder()
    row = inputs.copy()
    row["building_type"] = encoder.transform([row["building_type"]])[0]
    df = pd.DataFrame([row], columns=FEATURE_NAMES)
    return df


# ─── Inference Functions ────────────────────────────────────────────────────────

def predict_risk(features_df: pd.DataFrame) -> dict:
    """
    Predict evacuation risk class and confidence probabilities.
    
    Returns:
        dict with 'predicted_class', 'confidence', and 'probabilities'.
    """
    model = load_optimized_rf()
    pred = model.predict(features_df)[0]
    proba = model.predict_proba(features_df)[0]
    class_labels = model.classes_
    
    prob_dict = {label: float(p) for label, p in zip(class_labels, proba)}
    confidence = float(max(proba))
    
    return {
        "predicted_class": pred,
        "confidence": confidence,
        "probabilities": prob_dict,
    }


def predict_evacuation_time(features_df: pd.DataFrame) -> float:
    """Predict evacuation time in minutes."""
    model = load_rf_time()
    return float(model.predict(features_df)[0])


def detect_anomaly(features_df: pd.DataFrame) -> dict:
    """
    Detect structural anomalies using IsolationForest.
    
    Returns:
        dict with 'is_anomaly' (bool) and 'anomaly_score' (float).
    """
    model = load_anomaly_model()
    prediction = model.predict(features_df)[0]  # 1 = normal, -1 = anomaly
    score = model.decision_function(features_df)[0]
    
    return {
        "is_anomaly": prediction == -1,
        "anomaly_score": float(score),
    }


def compute_safety_score(risk_result: dict, anomaly_result: dict, inputs: dict) -> float:
    """
    Compute a composite safety score (0-100) based on risk, anomaly, and structural features.
    
    Higher is safer.
    """
    # Base from risk class
    risk_base = {
        "Easy": 85,
        "Medium": 60,
        "Hard": 35,
        "Critical": 10,
    }
    base = risk_base.get(risk_result["predicted_class"], 50)
    
    # Confidence adjustment (+/-5)
    conf_adj = (risk_result["confidence"] - 0.5) * 10
    
    # Anomaly penalty
    anomaly_penalty = -15 if anomaly_result["is_anomaly"] else 0
    
    # Structural bonuses
    exits_bonus = min(inputs.get("num_exits", 1) * 3, 12)
    dead_end_penalty = -min(inputs.get("dead_ends", 0) * 2, 10)
    
    # Environmental penalties
    smoke_penalty = -inputs.get("smoke_visibility", 0) * 2
    power_penalty = -inputs.get("power_failure_risk", 0) * 3
    blockage_penalty = -inputs.get("exit_blockage", 0) * 4
    
    score = base + conf_adj + anomaly_penalty + exits_bonus + dead_end_penalty + smoke_penalty + power_penalty + blockage_penalty
    return max(0, min(100, round(score, 1)))


def generate_recommendations(risk_class: str, anomaly: bool, inputs: dict) -> list:
    """Generate context-aware safety recommendations."""
    recs = []
    
    if risk_class in ("Critical", "Hard"):
        recs.append({
            "priority": "CRITICAL",
            "icon": "🚨",
            "text": "Immediate structural review required — high evacuation risk detected.",
        })
    
    if anomaly:
        recs.append({
            "priority": "CRITICAL",
            "icon": "⚠️",
            "text": "Structural anomaly detected. Engage forensic structural engineer for inspection.",
        })
    
    if inputs.get("dead_ends", 0) > 3:
        recs.append({
            "priority": "HIGH",
            "icon": "🔴",
            "text": f"Reduce dead ends from {inputs['dead_ends']} to ≤3. Install emergency breakout panels.",
        })
    
    if inputs.get("num_exits", 1) < 3:
        recs.append({
            "priority": "HIGH",
            "icon": "🚪",
            "text": f"Increase exits from {inputs.get('num_exits', 1)} to ≥3 for code compliance.",
        })
    
    if inputs.get("exit_distance", 0) > 50:
        recs.append({
            "priority": "HIGH",
            "icon": "📏",
            "text": f"Maximum exit distance ({inputs['exit_distance']}m) exceeds threshold. Add intermediate exits.",
        })
    
    if inputs.get("alarm_delay", 0) > 30:
        recs.append({
            "priority": "MEDIUM",
            "icon": "🔔",
            "text": f"Alarm delay of {inputs['alarm_delay']}s is excessive. Target ≤15s for early warning.",
        })
    
    if inputs.get("smoke_visibility", 0) > 5:
        recs.append({
            "priority": "MEDIUM",
            "icon": "💨",
            "text": "High smoke obstruction risk. Install pressurized stairwell ventilation systems.",
        })
    
    if inputs.get("staff_availability", 0) < 3:
        recs.append({
            "priority": "MEDIUM",
            "icon": "👥",
            "text": "Insufficient safety personnel. Deploy trained floor wardens per NFPA standards.",
        })
    
    if inputs.get("power_failure_risk", 0) > 5:
        recs.append({
            "priority": "MEDIUM",
            "icon": "⚡",
            "text": "Elevated power failure risk. Install UPS-backed emergency lighting system.",
        })
    
    if inputs.get("stair_capacity", 0) < 50:
        recs.append({
            "priority": "LOW",
            "icon": "🪜",
            "text": f"Stair capacity ({inputs.get('stair_capacity', 0)}) is limited. Consider widening stairwells.",
        })
    
    if inputs.get("corridor_density", 0) > 0.7:
        recs.append({
            "priority": "LOW",
            "icon": "🏗️",
            "text": "High corridor density. Redesign layout for wider egress paths.",
        })
    
    if not recs:
        recs.append({
            "priority": "INFO",
            "icon": "✅",
            "text": "All parameters within acceptable safety limits. Continue routine monitoring.",
        })
    
    return recs
