
from pathlib import Path
import os
import subprocess

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException

from api.schemas import DeliveryRequest, DeliveryResponse
from api.database import get_historical_features
from api.middleware import request_logging_middleware


# --------------------------------------------------
# Application configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "models" / "xgboost_sql_enhanced_v2.pkl"

MODEL_NAME = "XGBoost + SQL History"
MODEL_VERSION = "2.0.0"
API_VERSION = "1.0.0"


# --------------------------------------------------
# Git commit SHA
# --------------------------------------------------

def get_git_commit_sha():
    """
    Retrieve the Git commit SHA.

    Priority:
    1. GIT_COMMIT_SHA environment variable (Docker/production)
    2. Local Git repository
    """

    commit_sha = os.getenv("GIT_COMMIT_SHA")

    if commit_sha:
        return commit_sha

    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=BASE_DIR,
            capture_output=True,
            text=True,
            check=True
        )

        return result.stdout.strip()

    except (subprocess.SubprocessError, FileNotFoundError):
        return "unknown"


# --------------------------------------------------
# Initialize FastAPI
# --------------------------------------------------

app = FastAPI(
    title="Food Delivery Time Prediction API",
    description=(
        "Predicts food delivery time using machine learning "
        "and historical SQL features."
    ),
    version=MODEL_VERSION
)

# Register request logging middleware
app.middleware("http")(request_logging_middleware)


# --------------------------------------------------
# Load trained model
# --------------------------------------------------

try:
    model = joblib.load(MODEL_PATH)
    print("Model loaded successfully!")

except Exception as e:
    raise RuntimeError(f"Could not load model: {e}")


# --------------------------------------------------
# Health endpoint
# --------------------------------------------------

@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "model_loaded": model is not None
    }


# --------------------------------------------------
# Version endpoint
# --------------------------------------------------

@app.get("/version")
def get_version():

    return {
        "model_name": MODEL_NAME,
        "model_version": MODEL_VERSION,
        "api_version": API_VERSION,
        "git_commit_sha": get_git_commit_sha()
    }


# --------------------------------------------------
# Prediction endpoint
# --------------------------------------------------

@app.post("/predict", response_model=DeliveryResponse)
def predict_delivery_time(request: DeliveryRequest):

    try:

        # 1. Retrieve historical features from PostgreSQL

        historical_features = get_historical_features(
            rider_id=request.rider_id,
            restaurant_id=request.restaurant_id,
            order_timestamp=request.order_timestamp
        )

        # 2. Convert request into dictionary

        input_data = request.model_dump()

        # 3. Automatically derive time-based features

        order_timestamp = request.order_timestamp

        input_data["order_hour"] = order_timestamp.hour
        input_data["day_of_week"] = order_timestamp.weekday()
        input_data["month"] = order_timestamp.month

        # 4. Remove fields not required by ML model

        input_data.pop("rider_id")
        input_data.pop("restaurant_id")
        input_data.pop("order_timestamp")

        # 5. Add historical features

        input_data.update(historical_features)

        # 6. Convert into DataFrame

        input_df = pd.DataFrame([input_data])

        # 7. Generate prediction

        prediction = model.predict(input_df)[0]

        # 8. Return response

        return DeliveryResponse(
            predicted_delivery_time_min=round(float(prediction), 2),
            model_name=MODEL_NAME,
            model_version=MODEL_VERSION
        )

    except Exception as e:

        print(f"Prediction error: {e}")

        raise HTTPException(
            status_code=500,
            detail="Prediction failed."
        )
