
import joblib
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "xgboost.pkl"
FEATURE_PATH = BASE_DIR / "data" / "processed" / "ml_ready" / "feature_names.csv"
OUTPUT_DIR = BASE_DIR / "data" / "processed" / "results"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load trained model
model = joblib.load(MODEL_PATH)

# Load feature names
feature_names = pd.read_csv(FEATURE_PATH).iloc[:, 0].tolist()

# Extract feature importance
importance = model.feature_importances_

# Create DataFrame
importance_df = pd.DataFrame({
    "feature": feature_names,
    "importance": importance
})

# Sort by importance
importance_df = importance_df.sort_values(
    by="importance",
    ascending=False
)

print("\nFEATURE IMPORTANCE")
print("=" * 45)
print(importance_df.to_string(index=False))

# Save results
importance_df.to_csv(
    OUTPUT_DIR / "feature_importance.csv",
    index=False
)

# Plot top features
plt.figure(figsize=(10, 6))

top_features = importance_df.head(15).sort_values(
    by="importance"
)

plt.barh(
    top_features["feature"],
    top_features["importance"]
)

plt.xlabel("Importance Score")
plt.ylabel("Features")
plt.title("XGBoost Feature Importance")

plt.tight_layout()
plt.savefig(
    OUTPUT_DIR / "feature_importance.png",
    dpi=300
)

plt.show()

print("\nFeature importance analysis completed!")
