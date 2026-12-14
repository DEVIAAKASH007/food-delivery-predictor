
import os
import time
import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from xgboost import XGBRegressor


# Load datasets
train_df = pd.read_csv("data/processed/sql_features_v2.csv")
val_df = pd.read_csv("data/processed/validation_features_v2.csv")

print("Train shape:", train_df.shape)
print("Validation shape:", val_df.shape)

TARGET = "actual_delivery_time_min"

# Extract time features
for df in [train_df, val_df]:
    df["order_timestamp"] = pd.to_datetime(df["order_timestamp"])
    df["order_hour"] = df["order_timestamp"].dt.hour
    df["day_of_week"] = df["order_timestamp"].dt.day_of_week
    df["month"] = df["order_timestamp"].dt.month

# Base features available at order placement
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

# Additional SQL historical features
history_num = [
    "previous_20_delivery_avg",
    "previous_delivery_count",
    "previous_20_prep_avg",
    "previous_prep_count"
]

y_train = train_df[TARGET]
y_val = val_df[TARGET]


def build_preprocessor(numeric_features, categorical_features):

    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median"))
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])

    return ColumnTransformer([
        ("num", numeric_pipeline, numeric_features),
        ("cat", categorical_pipeline, categorical_features)
    ])


def train_and_evaluate(name, features):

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

    pipeline = Pipeline([
        ("preprocessor", preprocessor),
        ("model", model)
    ])

    start = time.time()

    pipeline.fit(X_train, y_train)

    training_time = time.time() - start

    predictions = pipeline.predict(X_val)

    mae = mean_absolute_error(y_val, predictions)
    rmse = mean_squared_error(y_val, predictions) ** 0.5
    r2 = r2_score(y_val, predictions)

    print(f"\n{name}")
    print("MAE:", round(mae, 4))
    print("RMSE:", round(rmse, 4))
    print("R2:", round(r2, 4))
    print("Training time:", round(training_time, 2), "seconds")

    return {
        "Model": name,
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2,
        "Training_Time": training_time
    }, pipeline


# Model A: Base features only
baseline_features = base_num + base_cat

baseline_result, baseline_model = train_and_evaluate(
    "XGBoost Baseline",
    baseline_features
)

# Model B: Base + historical SQL features
enhanced_features = base_num + base_cat + history_num

enhanced_result, enhanced_model = train_and_evaluate(
    "XGBoost + SQL History",
    enhanced_features
)

# Save results
results = pd.DataFrame([
    baseline_result,
    enhanced_result
])

os.makedirs("models", exist_ok=True)
os.makedirs("data/processed/results", exist_ok=True)

joblib.dump(baseline_model, "models/xgboost_baseline_v2.pkl")
joblib.dump(enhanced_model, "models/xgboost_sql_enhanced_v2.pkl")

results.to_csv(
    "data/processed/results/sql_model_comparison.csv",
    index=False
)

print("\nFINAL MODEL COMPARISON")
print(results.to_string(index=False))
print("\nResults saved successfully!")
import numpy as np

# Naive baseline: always predict training median
naive_prediction = np.full(
    len(y_val),
    y_train.median()
)

naive_mae = mean_absolute_error(
    y_val,
    naive_prediction
)

naive_rmse = mean_squared_error(
    y_val,
    naive_prediction
) ** 0.5

naive_r2 = r2_score(y_val, naive_prediction)

print("\nNAIVE MEDIAN BASELINE")
print("MAE:", round(naive_mae, 4))
print("RMSE:", round(naive_rmse, 4))
print("R2:", round(naive_r2, 4))