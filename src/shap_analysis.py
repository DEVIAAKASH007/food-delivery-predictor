
import joblib
import numpy as np
import pandas as pd
import shap
import matplotlib.pyplot as plt
from scipy.sparse import load_npz
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "models" / "xgboost.pkl"
FEATURE_PATH = BASE_DIR / "data" / "processed" / "ml_ready" / "feature_names.csv"
DATA_PATH = BASE_DIR / "data" / "processed" / "ml_ready"
OUTPUT_DIR = BASE_DIR / "data" / "processed" / "results"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load model
model = joblib.load(MODEL_PATH)

# Load feature names
feature_names = pd.read_csv(FEATURE_PATH).iloc[:, 0].tolist()

# Load validation data
sparse_path = DATA_PATH / "X_val.npz"
dense_path = DATA_PATH / "X_val.npy"

if sparse_path.exists():
    X_val = load_npz(sparse_path)
else:
    X_val = np.load(dense_path)

# Use a sample for faster SHAP computation
sample_size = min(1000, X_val.shape[0])
X_sample = X_val[:sample_size]

# Convert sparse matrix to dense DataFrame
if hasattr(X_sample, "toarray"):
    X_sample = X_sample.toarray()

X_sample = pd.DataFrame(X_sample, columns=feature_names)

print("Sample shape:", X_sample.shape)

# Create SHAP explainer
explainer = shap.TreeExplainer(model)

# Calculate SHAP values
shap_values = explainer.shap_values(X_sample)

print("SHAP analysis completed!")

# Summary plot
shap.summary_plot(
    shap_values,
    X_sample,
    show=False
)

plt.tight_layout()
plt.savefig(
    OUTPUT_DIR / "shap_summary.png",
    dpi=300,
    bbox_inches="tight"
)
plt.show()

# Mean absolute SHAP importance
importance = np.abs(shap_values).mean(axis=0)

shap_df = pd.DataFrame({
    "feature": feature_names,
    "mean_absolute_shap": importance
}).sort_values(
    by="mean_absolute_shap",
    ascending=False
)

print("\nSHAP FEATURE IMPORTANCE")
print(shap_df.to_string(index=False))

shap_df.to_csv(
    OUTPUT_DIR / "shap_importance.csv",
    index=False
)

print("\nFiles saved successfully!")
