
import os
import joblib
import shap
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from scipy import sparse


# =====================================================
# 1. CONFIGURATION
# =====================================================

MODEL_PATH = "models/xgboost_sql_enhanced_v2.pkl"

DATA_PATH = "data/processed/validation_features_v2.csv"

OUTPUT_DIR = "data/processed/shap_analysis"

SAMPLE_SIZE = 1000
RANDOM_STATE = 42

os.makedirs(OUTPUT_DIR, exist_ok=True)


# =====================================================
# 2. LOAD MODEL AND VALIDATION DATA
# =====================================================

print("Loading enhanced model...")

pipeline = joblib.load(MODEL_PATH)

print("Model loaded successfully!")

print("\nLoading validation dataset...")

df = pd.read_csv(DATA_PATH)

print("Dataset shape:", df.shape)


# =====================================================
# 3. FEATURE ENGINEERING
# =====================================================

df["order_timestamp"] = pd.to_datetime(
    df["order_timestamp"]
)

df["order_hour"] = df["order_timestamp"].dt.hour

df["day_of_week"] = (
    df["order_timestamp"].dt.day_of_week
)

df["month"] = df["order_timestamp"].dt.month


# =====================================================
# 4. SELECT MODEL INPUT FEATURES
# =====================================================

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

history_num = [
    "previous_20_delivery_avg",
    "previous_delivery_count",
    "previous_20_prep_avg",
    "previous_prep_count"
]

features = base_num + base_cat + history_num

X = df[features]


# =====================================================
# 5. SAMPLE VALIDATION DATA
# =====================================================

sample_size = min(SAMPLE_SIZE, len(X))

X_sample = X.sample(
    n=sample_size,
    random_state=RANDOM_STATE
)

print("\nSHAP sample shape:", X_sample.shape)


# =====================================================
# 6. TRANSFORM FEATURES
# =====================================================

preprocessor = pipeline.named_steps["preprocessor"]

xgb_model = pipeline.named_steps["model"]

X_transformed = preprocessor.transform(X_sample)

# Convert sparse matrix into dense array
if sparse.issparse(X_transformed):
    X_transformed = X_transformed.toarray()

feature_names = preprocessor.get_feature_names_out()

print(
    "Transformed feature shape:",
    X_transformed.shape
)

print(
    "Number of transformed features:",
    len(feature_names)
)


# =====================================================
# 7. CALCULATE SHAP VALUES
# =====================================================

print("\nCalculating SHAP values...")

explainer = shap.TreeExplainer(xgb_model)

shap_values = explainer.shap_values(
    X_transformed
)

print("SHAP calculation completed!")


# =====================================================
# 8. GLOBAL FEATURE IMPORTANCE
# =====================================================

print("\nCalculating global feature importance...")

importance_df = pd.DataFrame({
    "Feature": feature_names,
    "Mean_Absolute_SHAP": np.abs(shap_values).mean(axis=0)
})

importance_df = importance_df.sort_values(
    by="Mean_Absolute_SHAP",
    ascending=False
)

importance_path = os.path.join(
    OUTPUT_DIR,
    "shap_feature_importance.csv"
)

importance_df.to_csv(
    importance_path,
    index=False
)

print("\nTop 15 Important Features:")
print(importance_df.head(15).to_string(index=False))


# =====================================================
# 9. SHAP SUMMARY PLOT
# =====================================================

print("\nGenerating SHAP summary plot...")

plt.figure(figsize=(12, 8))

shap.summary_plot(
    shap_values,
    X_transformed,
    feature_names=feature_names,
    max_display=20,
    show=False
)

plt.tight_layout()

plt.savefig(
    os.path.join(
        OUTPUT_DIR,
        "shap_summary.png"
    ),
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# =====================================================
# 10. SHAP BAR PLOT
# =====================================================

print("Generating SHAP bar plot...")

plt.figure(figsize=(12, 8))

shap.summary_plot(
    shap_values,
    X_transformed,
    feature_names=feature_names,
    plot_type="bar",
    max_display=20,
    show=False
)

plt.tight_layout()

plt.savefig(
    os.path.join(
        OUTPUT_DIR,
        "shap_bar_plot.png"
    ),
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# =====================================================
# 11. INDIVIDUAL PREDICTION EXPLANATION
# =====================================================

print("\nGenerating individual prediction explanation...")

expected_value = np.asarray(
    explainer.expected_value
).item()

individual_explanation = shap.Explanation(
    values=shap_values[0],
    base_values=expected_value,
    data=X_transformed[0],
    feature_names=feature_names
)

shap.plots.waterfall(
    individual_explanation,
    max_display=15,
    show=False
)

plt.tight_layout()

plt.savefig(
    os.path.join(
        OUTPUT_DIR,
        "individual_waterfall.png"
    ),
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# =====================================================
# 12. SAVE SAMPLE PREDICTIONS
# =====================================================

predictions = pipeline.predict(X_sample)

sample_results = pd.DataFrame({
    "Actual_Delivery_Time": df.loc[
        X_sample.index,
        "actual_delivery_time_min"
    ].values,
    "Predicted_Delivery_Time": predictions
})

sample_results["Absolute_Error"] = np.abs(
    sample_results["Actual_Delivery_Time"]
    - sample_results["Predicted_Delivery_Time"]
)

sample_results.to_csv(
    os.path.join(
        OUTPUT_DIR,
        "sample_predictions.csv"
    ),
    index=False
)


# =====================================================
# 13. COMPLETION
# =====================================================

print("\n" + "=" * 55)
print("SHAP ANALYSIS COMPLETED")
print("=" * 55)

print("Output directory:", OUTPUT_DIR)

print("\nGenerated files:")
print("1. shap_feature_importance.csv")
print("2. shap_summary.png")
print("3. shap_bar_plot.png")
print("4. individual_waterfall.png")
print("5. sample_predictions.csv")
