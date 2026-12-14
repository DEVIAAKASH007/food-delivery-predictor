
import pandas as pd
import numpy as np
import joblib

from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from scipy.sparse import save_npz, issparse

# ==========================================
# CONFIGURATION
# ==========================================

DATA_DIR = Path("data/processed")
OUTPUT_DIR = Path("data/processed/ml_ready")
MODEL_DIR = Path("models")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
MODEL_DIR.mkdir(parents=True, exist_ok=True)

TARGET = "actual_delivery_time_min"

NUMERICAL_FEATURES = [
    "distance_km",
    "prep_time_min",
    "rider_rating",
    "active_orders",
    "festival_period",
    "order_hour",
    "day_of_week",
    "month"
]

CATEGORICAL_FEATURES = [
    "weather",
    "traffic_level",
    "vehicle_type",
    "city_zone"
]

# ==========================================
# 1. LOAD DATA
# ==========================================

train_df = pd.read_csv(DATA_DIR / "train.csv")
val_df = pd.read_csv(DATA_DIR / "validation.csv")

print("Training shape:", train_df.shape)
print("Validation shape:", val_df.shape)

# ==========================================
# 2. FEATURE EXTRACTION
# ==========================================

def create_features(df):

    df = df.copy()

    df["order_timestamp"] = pd.to_datetime(
        df["order_timestamp"]
    )

    df["order_hour"] = (
        df["order_timestamp"].dt.hour
    )

    df["day_of_week"] = (
        df["order_timestamp"].dt.day_of_week
    )

    df["month"] = (
        df["order_timestamp"].dt.month
    )

    return df


train_df = create_features(train_df)
val_df = create_features(val_df)

# ==========================================
# 3. SEPARATE FEATURES AND TARGET
# ==========================================

FEATURES = (
    NUMERICAL_FEATURES
    + CATEGORICAL_FEATURES
)

X_train = train_df[FEATURES]
y_train = train_df[TARGET]

X_val = val_df[FEATURES]
y_val = val_df[TARGET]

# ==========================================
# 4. NUMERICAL PIPELINE
# ==========================================

numerical_pipeline = Pipeline(
    steps=[
        (
            "imputer",
            SimpleImputer(strategy="median")
        ),
        (
            "scaler",
            StandardScaler()
        )
    ]
)

# ==========================================
# 5. CATEGORICAL PIPELINE
# ==========================================

categorical_pipeline = Pipeline(
    steps=[
        (
            "imputer",
            SimpleImputer(strategy="most_frequent")
        ),
        (
            "encoder",
            OneHotEncoder(handle_unknown="ignore")
        )
    ]
)

# ==========================================
# 6. COLUMN TRANSFORMER
# ==========================================

preprocessor = ColumnTransformer(
    transformers=[
        (
            "numerical",
            numerical_pipeline,
            NUMERICAL_FEATURES
        ),
        (
            "categorical",
            categorical_pipeline,
            CATEGORICAL_FEATURES
        )
    ]
)

# ==========================================
# 7. FIT ONLY ON TRAINING DATA
# ==========================================

X_train_processed = preprocessor.fit_transform(
    X_train
)

# Validation only gets transformed
X_val_processed = preprocessor.transform(
    X_val
)

# ==========================================
# 8. SAVE PREPROCESSOR
# ==========================================

joblib.dump(
    preprocessor,
    MODEL_DIR / "preprocessor.pkl"
)

# ==========================================
# 9. SAVE TRANSFORMED DATA
# ==========================================

def save_features(X, name):

    if issparse(X):
        save_npz(
            OUTPUT_DIR / f"{name}.npz",
            X
        )
    else:
        np.save(
            OUTPUT_DIR / f"{name}.npy",
            X
        )


save_features(X_train_processed, "X_train")
save_features(X_val_processed, "X_val")

np.save(
    OUTPUT_DIR / "y_train.npy",
    y_train.to_numpy()
)

np.save(
    OUTPUT_DIR / "y_val.npy",
    y_val.to_numpy()
)

# ==========================================
# 10. SAVE FEATURE NAMES
# ==========================================

feature_names = preprocessor.get_feature_names_out()

pd.Series(feature_names).to_csv(
    OUTPUT_DIR / "feature_names.csv",
    index=False,
    header=["feature"]
)

# ==========================================
# 11. REPORT
# ==========================================

print("\nPREPROCESSING COMPLETED")
print("=" * 50)

print("Original features:", len(FEATURES))
print("Processed features:", len(feature_names))

print("Training matrix:", X_train_processed.shape)
print("Validation matrix:", X_val_processed.shape)

print("Training target:", y_train.shape)
print("Validation target:", y_val.shape)

print("\nPreprocessor saved to models/preprocessor.pkl")
print("Processed data saved to:", OUTPUT_DIR)
