
import numpy as np
import pandas as pd
import joblib
import time

from pathlib import Path
from scipy.sparse import load_npz, issparse

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

from xgboost import XGBRegressor

# ==========================================
# CONFIGURATION
# ==========================================

DATA_DIR = Path("data/processed/ml_ready")
MODEL_DIR = Path("models")
RESULT_DIR = Path("data/processed/results")

MODEL_DIR.mkdir(parents=True, exist_ok=True)
RESULT_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# 1. LOAD PREPROCESSED DATA
# ==========================================

def load_features(name):

    sparse_path = DATA_DIR / f"{name}.npz"
    dense_path = DATA_DIR / f"{name}.npy"

    if sparse_path.exists():
        return load_npz(sparse_path)

    return np.load(dense_path)

X_train = load_features("X_train")
X_val = load_features("X_val")

y_train = np.load(DATA_DIR / "y_train.npy")
y_val = np.load(DATA_DIR / "y_val.npy")

print("Training shape:", X_train.shape)
print("Validation shape:", X_val.shape)

# ==========================================
# 2. EVALUATION FUNCTION
# ==========================================

results = []

def evaluate_model(name, model, predictions, training_time):

    mae = mean_absolute_error(
        y_val, predictions
    )

    rmse = np.sqrt(
        mean_squared_error(y_val, predictions)
    )

    r2 = r2_score(
        y_val, predictions
    )

    results.append({
        "model": name,
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2,
        "training_time_seconds": training_time
    })

    print(f"\n{name}")
    print("-" * 40)
    print(f"MAE: {mae:.4f}")
    print(f"RMSE: {rmse:.4f}")
    print(f"R2: {r2:.4f}")
    print(f"Training time: {training_time:.2f} seconds")

# ==========================================
# 3. NAIVE BASELINE
# ==========================================

print("\nTRAINING NAIVE BASELINE")

start = time.time()

median_prediction = np.full(
    len(y_val),
    np.median(y_train)
)

evaluate_model(
    "Naive Median",
    None,
    median_prediction,
    0
)

# ==========================================
# 4. LINEAR REGRESSION
# ==========================================

print("\nTRAINING LINEAR REGRESSION")

model = LinearRegression()

start = time.time()

model.fit(X_train, y_train)

training_time = time.time() - start

predictions = model.predict(X_val)

evaluate_model(
    "Linear Regression",
    model,
    predictions,
    training_time
)

joblib.dump(
    model,
    MODEL_DIR / "linear_regression.pkl"
)

# ==========================================
# 5. RANDOM FOREST
# ==========================================

print("\nTRAINING RANDOM FOREST")

model = RandomForestRegressor(
    n_estimators=150,
    max_depth=20,
    min_samples_leaf=2,
    max_features=0.8,
    n_jobs=-1,
    random_state=42
)

start = time.time()

model.fit(X_train, y_train)

training_time = time.time() - start

predictions = model.predict(X_val)

evaluate_model(
    "Random Forest",
    model,
    predictions,
    training_time
)

joblib.dump(
    model,
    MODEL_DIR / "random_forest.pkl"
)

# ==========================================
# 6. XGBOOST
# ==========================================

print("\nTRAINING XGBOOST")

model = XGBRegressor(
    n_estimators=500,
    max_depth=8,
    learning_rate=0.05,
    subsample=0.8,
    colsample_bytree=0.8,
    objective="reg:squarederror",
    eval_metric="mae",
    tree_method="hist",
    n_jobs=-1,
    random_state=42
)

start = time.time()

model.fit(
    X_train,
    y_train,
    eval_set=[(X_val, y_val)],
    verbose=False
)

training_time = time.time() - start

predictions = model.predict(X_val)

evaluate_model(
    "XGBoost",
    model,
    predictions,
    training_time
)

joblib.dump(
    model,
    MODEL_DIR / "xgboost.pkl"
)

# ==========================================
# 7. MODEL COMPARISON
# ==========================================

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="MAE"
).reset_index(drop=True)

print("\nFINAL MODEL COMPARISON")
print("=" * 65)

print(results_df.to_string(index=False))

results_df.to_csv(
    RESULT_DIR / "model_comparison.csv",
    index=False
)

print("\nBest model:", results_df.iloc[0]["model"])

print("\nAll models trained successfully.")
print("Models saved in:", MODEL_DIR)
print("Results saved in:", RESULT_DIR)
