"""Loads the trained RandomForest artifact and exposes predict_freshness()."""

import os
import pickle

import pandas as pd

_MODEL_PATH = os.path.join(os.path.dirname(__file__), "freshness_model.pkl")
_artifact = None


def _load():
    global _artifact
    if _artifact is None:
        with open(_MODEL_PATH, "rb") as f:
            _artifact = pickle.load(f)
    return _artifact


def predict_freshness(food_type: str, hours_since_prep: float, storage_temp_c: float):
    """
    Returns (freshness_score: float 0-100, safe_hours_remaining: float)
    """
    artifact = _load()

    row = {"hours_since_prep": hours_since_prep, "storage_temp_c": storage_temp_c}
    for ft in artifact["food_types"]:
        row[f"food_type_{ft}"] = 1 if ft == food_type else 0

    X = pd.DataFrame([row])
    X = X.reindex(columns=artifact["feature_cols"], fill_value=0)

    score = float(artifact["score_model"].predict(X)[0])
    hours = float(artifact["hours_model"].predict(X)[0])

    score = max(0.0, min(100.0, score))
    hours = max(0.0, hours)
    return round(score, 1), round(hours, 1)
