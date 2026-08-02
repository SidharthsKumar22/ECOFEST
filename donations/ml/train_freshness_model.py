"""
Trains a small RandomForest model that predicts a food-freshness score (0-100)
and estimated "safe hours remaining" from:
    - food_type
    - hours since preparation
    - storage temperature (C)

The dataset here is synthetically generated using simple food-safety heuristics
(perishables decay faster and are more temperature-sensitive than dry goods).
In a production setting this would be replaced with real spoilage/lab data,
but it is enough to produce a working, explainable model for the EcoFeast demo.

Run:
    python donations/ml/train_freshness_model.py
Produces:
    donations/ml/freshness_model.pkl
"""

import os
import pickle

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error

FOOD_TYPES = ["cooked", "bakery", "produce", "dairy", "packaged"]

# Base safe-hours at 4C refrigeration, and spoilage-rate multiplier per food type.
BASE_SAFE_HOURS = {
    "cooked": 4,
    "bakery": 48,
    "produce": 72,
    "dairy": 24,
    "packaged": 720,
}
TEMP_SENSITIVITY = {
    "cooked": 0.35,
    "bakery": 0.08,
    "produce": 0.15,
    "dairy": 0.30,
    "packaged": 0.02,
}


def simulate_row(rng):
    food_type = rng.choice(FOOD_TYPES)
    hours_since_prep = rng.uniform(0, BASE_SAFE_HOURS[food_type] * 1.5)
    storage_temp = rng.uniform(-2, 35)

    base_hours = BASE_SAFE_HOURS[food_type]
    sensitivity = TEMP_SENSITIVITY[food_type]

    # Every degree above 4C shortens safe storage life exponentially.
    temp_penalty = np.exp(sensitivity * max(0, storage_temp - 4) / 5)
    adjusted_safe_hours = base_hours / temp_penalty

    hours_remaining = max(0, adjusted_safe_hours - hours_since_prep)
    freshness_score = float(np.clip(100 * (hours_remaining / adjusted_safe_hours), 0, 100))

    # small noise for realism
    freshness_score = float(np.clip(freshness_score + rng.normal(0, 3), 0, 100))
    hours_remaining = float(max(0, hours_remaining + rng.normal(0, 0.5)))

    return {
        "food_type": food_type,
        "hours_since_prep": hours_since_prep,
        "storage_temp_c": storage_temp,
        "freshness_score": freshness_score,
        "safe_hours_remaining": hours_remaining,
    }


def build_dataset(n=6000, seed=42):
    rng = np.random.default_rng(seed)
    rows = [simulate_row(rng) for _ in range(n)]
    return pd.DataFrame(rows)


def main():
    df = build_dataset()
    df_encoded = pd.get_dummies(df, columns=["food_type"])

    feature_cols = [c for c in df_encoded.columns if c not in ("freshness_score", "safe_hours_remaining")]
    X = df_encoded[feature_cols]
    y_score = df_encoded["freshness_score"]
    y_hours = df_encoded["safe_hours_remaining"]

    X_train, X_test, y_train_s, y_test_s, y_train_h, y_test_h = train_test_split(
        X, y_score, y_hours, test_size=0.2, random_state=42
    )

    score_model = RandomForestRegressor(n_estimators=60, max_depth=6, random_state=42)
    score_model.fit(X_train, y_train_s)

    hours_model = RandomForestRegressor(n_estimators=60, max_depth=6, random_state=42)
    hours_model.fit(X_train, y_train_h)

    mae_score = mean_absolute_error(y_test_s, score_model.predict(X_test))
    mae_hours = mean_absolute_error(y_test_h, hours_model.predict(X_test))
    print(f"Freshness score MAE: {mae_score:.2f} (0-100 scale)")
    print(f"Safe-hours-remaining MAE: {mae_hours:.2f} hours")

    artifact = {
        "score_model": score_model,
        "hours_model": hours_model,
        "feature_cols": feature_cols,
        "food_types": FOOD_TYPES,
    }

    out_path = os.path.join(os.path.dirname(__file__), "freshness_model.pkl")
    with open(out_path, "wb") as f:
        pickle.dump(artifact, f)
    print(f"Saved model -> {out_path}")


if __name__ == "__main__":
    main()
