
import os
import time
import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

from xgboost import XGBRegressor


# =====================================================
# 1. CONFIGURATION
# =====================================================

RANDOM_STATE = 42
TARGET = "actual_delivery_time_min"

TRAIN_PATH = "data/processed/sql_features_v2.csv"
VAL_PATH = "data/processed/validation_features_v2.csv"

MODEL_DIR = "models"
RESULT_DIR = "data/processed/results"

os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(RESULT_DIR, exist_ok=True)


# =====================================================
# 2. LOAD DATA
# =====================================================

print("\nLoading datasets...")

train_df = pd.read_csv(TRAIN_PATH)
val_df = pd.read_csv(VAL_PATH)

print("Train shape:", train_df.shape)
print("Validation shape:", val_df.shape)


# =====================================================
# 3. FEATURE ENGINEERING
# =====================================================

for df in [train_df, val_df]:

    df["order_timestamp"] = pd.to_datetime(
        df["order_timestamp"]
    )

    df["order_hour"] = df["order_timestamp"].dt.hour

    df["day_of_week"] = (
        df["order_timestamp"].dt.day_of_week
    )

    df["month"] = df["order_timestamp"].dt.month


# =====================================================
# 4. DEFINE FEATURES
# =====================================================

# Features available when an order is placed

base_num = [
    "distance_km",
    "rider_rating",
    "active_orders",
    "festival_period",
    "order_hour",
    "day_of_week",
    "month"
]

base_cat = [
    "weather",
    "traffic_level",
    "vehicle_type",
    "city_zone"
]

# Historical features generated using PostgreSQL

history_num = [
    "previous_20_delivery_avg",
    "previous_delivery_count",
    "previous_20_prep_avg",
    "previous_prep_count"
]

# Model A: Without SQL historical features

baseline_features = base_num + base_cat

# Model B: With SQL historical features

enhanced_features = (
    base_num + base_cat + history_num
)


# =====================================================
# 5. SEPARATE TARGET
# =====================================================

y_train = train_df[TARGET]
y_val = val_df[TARGET]

print("\nTarget statistics:")
print("Training mean:", round(y_train.mean(), 2))
print("Validation mean:", round(y_val.mean(), 2))


# =====================================================
# 6. PREPROCESSING PIPELINE
# =====================================================

def build_preprocessor(
    numeric_features,
    categorical_features
):

    numeric_pipeline = Pipeline([
        (
            "imputer",
            SimpleImputer(strategy="median")
        )
    ])

    categorical_pipeline = Pipeline([
        (
            "imputer",
            SimpleImputer(strategy="most_frequent")
        ),
        (
            "encoder",
            OneHotEncoder(
                handle_unknown="ignore"
            )
        )
    ])

    preprocessor = ColumnTransformer([
        (
            "num",
            numeric_pipeline,
            numeric_features
        ),
        (
            "cat",
            categorical_pipeline,
            categorical_features
        )
    ])

    return preprocessor


# =====================================================
# 7. XGBOOST CONFIGURATION
# =====================================================

def create_xgboost():

    return XGBRegressor(
        n_estimators=500,
        max_depth=8,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        objective="reg:squarederror",
        eval_metric="mae",
        tree_method="hist",
        n_jobs=-1,
        random_state=RANDOM_STATE
    )


# =====================================================
# 8. TRAIN AND EVALUATE MODEL
# =====================================================

def train_and_evaluate(
    model_name,
    features
):

    print("\n" + "=" * 55)
    print("Training:", model_name)
    print("=" * 55)

    X_train = train_df[features]
    X_val = val_df[features]

    numeric_features = [
        col for col in features
        if col not in base_cat
    ]

    categorical_features = [
        col for col in features
        if col in base_cat
    ]

    preprocessor = build_preprocessor(
        numeric_features,
        categorical_features
    )

    model = create_xgboost()

    pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("model", model)
    ])

    start_time = time.time()

    pipeline.fit(
        X_train,
        y_train
    )

    training_time = time.time() - start_time

    predictions = pipeline.predict(X_val)

    mae = mean_absolute_error(
        y_val,
        predictions
    )

    rmse = np.sqrt(
        mean_squared_error(
            y_val,
            predictions
        )
    )

    r2 = r2_score(
        y_val,
        predictions
    )

    print("\nEvaluation results:")
    print("MAE:", round(mae, 4))
    print("RMSE:", round(rmse, 4))
    print("R2:", round(r2, 4))
    print(
        "Training time:",
        round(training_time, 2),
        "seconds"
    )

    result = {
        "Model": model_name,
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2,
        "Training_Time": training_time
    }

    return result, pipeline


# =====================================================
# 9. NAIVE MEDIAN BASELINE
# =====================================================

print("\n" + "=" * 55)
print("NAIVE MEDIAN BASELINE")
print("=" * 55)

naive_prediction = np.full(
    len(y_val),
    y_train.median()
)

naive_mae = mean_absolute_error(
    y_val,
    naive_prediction
)

naive_rmse = np.sqrt(
    mean_squared_error(
        y_val,
        naive_prediction
    )
)

naive_r2 = r2_score(
    y_val,
    naive_prediction
)

print("MAE:", round(naive_mae, 4))
print("RMSE:", round(naive_rmse, 4))
print("R2:", round(naive_r2, 4))

naive_result = {
    "Model": "Naive Median",
    "MAE": naive_mae,
    "RMSE": naive_rmse,
    "R2": naive_r2,
    "Training_Time": 0
}


# =====================================================
# 10. MODEL A: BASELINE XGBOOST
# =====================================================

baseline_result, baseline_model = train_and_evaluate(
    "XGBoost Baseline",
    baseline_features
)


# =====================================================
# 11. MODEL B: XGBOOST + SQL HISTORY
# =====================================================

enhanced_result, enhanced_model = train_and_evaluate(
    "XGBoost + SQL History",
    enhanced_features
)


# =====================================================
# 12. SAVE TRAINED MODELS
# =====================================================

print("\nSaving models...")

joblib.dump(
    baseline_model,
    os.path.join(
        MODEL_DIR,
        "xgboost_baseline_v2.pkl"
    )
)

joblib.dump(
    enhanced_model,
    os.path.join(
        MODEL_DIR,
        "xgboost_sql_enhanced_v2.pkl"
    )
)

print("Baseline model saved!")
print("Enhanced model saved!")


# =====================================================
# 13. FINAL MODEL COMPARISON
# =====================================================

results = pd.DataFrame([
    naive_result,
    baseline_result,
    enhanced_result
])

results = results.sort_values(
    by="MAE"
).reset_index(drop=True)

print("\n" + "=" * 70)
print("FINAL MODEL COMPARISON")
print("=" * 70)

print(
    results.to_string(
        index=False,
        float_format=lambda x: f"{x:.4f}"
    )
)


# =====================================================
# 14. CALCULATE IMPROVEMENTS
# =====================================================

baseline_mae = baseline_result["MAE"]
enhanced_mae = enhanced_result["MAE"]

naive_improvement = (
    (naive_mae - enhanced_mae)
    / naive_mae
) * 100

sql_improvement = (
    (baseline_mae - enhanced_mae)
    / baseline_mae
) * 100

print("\nPerformance improvements:")

print(
    "Enhanced model improvement over naive:",
    round(naive_improvement, 4),
    "%"
)

print(
    "SQL history improvement over XGBoost baseline:",
    round(sql_improvement, 4),
    "%"
)


# =====================================================
# 15. SAVE COMPARISON RESULTS
# =====================================================

output_path = os.path.join(
    RESULT_DIR,
    "sql_model_comparison.csv"
)

results.to_csv(
    output_path,
    index=False
)

print("\nComparison saved to:", output_path)

print("\nAll experiments completed successfully!")
