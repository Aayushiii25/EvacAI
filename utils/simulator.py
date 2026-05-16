"""
Monte Carlo simulation and Digital Twin comparison engine.
"""

import numpy as np
import pandas as pd
from utils.models import (
    prepare_features, predict_risk, predict_evacuation_time,
    detect_anomaly, compute_safety_score, BUILDING_TYPES
)


def run_monte_carlo(n_simulations: int = 1000, seed: int = 42) -> pd.DataFrame:
    """Run Monte Carlo stress test with randomized building configurations."""
    rng = np.random.RandomState(seed)
    results = []

    for _ in range(n_simulations):
        inputs = {
            "building_type": rng.choice(BUILDING_TYPES),
            "crowd_size": int(rng.randint(50, 5000)),
            "vulnerable_population": int(rng.randint(0, 500)),
            "dead_ends": int(rng.randint(0, 15)),
            "junctions": int(rng.randint(1, 30)),
            "loops": int(rng.randint(0, 10)),
            "turns": int(rng.randint(0, 25)),
            "path_length": round(float(rng.uniform(10, 200)), 1),
            "corridor_density": round(float(rng.uniform(0.1, 1.0)), 2),
            "exit_distance": round(float(rng.uniform(5, 120)), 1),
            "num_exits": int(rng.randint(1, 8)),
            "stair_capacity": int(rng.randint(20, 200)),
            "alarm_delay": int(rng.randint(5, 60)),
            "staff_availability": int(rng.randint(1, 15)),
            "smoke_visibility": int(rng.randint(0, 10)),
            "power_failure_risk": int(rng.randint(0, 10)),
            "exit_blockage": int(rng.randint(0, 5)),
        }

        features_df = prepare_features(inputs)
        risk = predict_risk(features_df)
        evac_time = predict_evacuation_time(features_df)
        anomaly = detect_anomaly(features_df)
        safety = compute_safety_score(risk, anomaly, inputs)

        results.append({
            "risk_class": risk["predicted_class"],
            "confidence": risk["confidence"],
            "evac_time": evac_time,
            "safety_score": safety,
            "is_anomaly": anomaly["is_anomaly"],
            "building_type": inputs["building_type"],
        })

    return pd.DataFrame(results)


def digital_twin_compare(current_inputs: dict, improved_inputs: dict) -> dict:
    """Compare current vs improved building configurations."""
    results = {}
    for label, inputs in [("current", current_inputs), ("improved", improved_inputs)]:
        features_df = prepare_features(inputs)
        risk = predict_risk(features_df)
        evac_time = predict_evacuation_time(features_df)
        anomaly = detect_anomaly(features_df)
        safety = compute_safety_score(risk, anomaly, inputs)

        results[label] = {
            "risk_class": risk["predicted_class"],
            "confidence": risk["confidence"],
            "evac_time": evac_time,
            "safety_score": safety,
            "is_anomaly": anomaly["is_anomaly"],
            "probabilities": risk["probabilities"],
        }

    # Compute improvements
    results["improvement"] = {
        "safety_delta": results["improved"]["safety_score"] - results["current"]["safety_score"],
        "time_delta": results["current"]["evac_time"] - results["improved"]["evac_time"],
        "safety_pct": ((results["improved"]["safety_score"] - results["current"]["safety_score"]) / max(results["current"]["safety_score"], 1)) * 100,
        "time_pct": ((results["current"]["evac_time"] - results["improved"]["evac_time"]) / max(results["current"]["evac_time"], 0.1)) * 100,
    }

    return results
