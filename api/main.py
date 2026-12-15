
from pathlib import Path
import os
import subprocess
import traceback
import logging

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from api.schemas import DeliveryRequest, DeliveryResponse

from api.database import (
    get_historical_features,
    initialize_database_schema,
    create_prediction_history_table,
    save_prediction,
    get_prediction_history,
    get_prediction_analytics
)

from api.middleware import request_logging_middleware


# --------------------------------------------------
# Application Configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "models" / "xgboost_sql_enhanced_v2.pkl"

MODEL_NAME = "XGBoost + SQL History"
MODEL_VERSION = "2.0.0"
API_VERSION = "1.0.0"


# --------------------------------------------------
# Logging Configuration
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# Git Commit SHA
# --------------------------------------------------

def get_git_commit_sha():

    commit_sha = os.getenv("RENDER_GIT_COMMIT") or os.getenv("GIT_COMMIT_SHA")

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
    version=API_VERSION
)


# --------------------------------------------------
# Request Logging Middleware
# --------------------------------------------------

app.middleware("http")(request_logging_middleware)


# --------------------------------------------------
# CORS Configuration
# --------------------------------------------------

configured_origins = os.getenv("CORS_ORIGINS")
default_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]
allowed_origins = (
    [origin.strip() for origin in configured_origins.split(",") if origin.strip()]
    if configured_origins
    else default_origins
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# --------------------------------------------------
# Load Trained Model
# --------------------------------------------------

try:
    model = joblib.load(MODEL_PATH)
    logger.info("Model loaded successfully!")

except Exception as e:
    logger.exception("Could not load model")
    raise RuntimeError(f"Could not load model: {e}")


# --------------------------------------------------
# Initialize Prediction History Table
# --------------------------------------------------

@app.on_event("startup")
def initialize_database():

    try:
        initialize_database_schema()
        create_prediction_history_table()

        logger.info(
            "Prediction history table initialized successfully!"
        )

    except Exception:
        logger.exception(
            "Failed to initialize prediction history table"
        )
        raise


# --------------------------------------------------
# Health Endpoint
# --------------------------------------------------

@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "model_loaded": model is not None
    }


# --------------------------------------------------
# Version Endpoint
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
# Prediction Endpoint
# --------------------------------------------------

@app.post("/predict", response_model=DeliveryResponse)
def predict_delivery_time(request: DeliveryRequest):

    try:

        logger.info("Received delivery prediction request")

        # 1. Retrieve historical SQL features

        historical_features = get_historical_features(
            rider_id=request.rider_id,
            restaurant_id=request.restaurant_id,
            order_timestamp=request.order_timestamp
        )

        logger.info("Historical features retrieved successfully")

        # 2. Convert request into dictionary

        input_data = request.model_dump()

        # 3. Derive time-based features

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

        # 6. Create DataFrame

        input_df = pd.DataFrame([input_data])

        logger.info(
            "Prediction input features: %s",
            list(input_df.columns)
        )

        # 7. Generate prediction

        prediction = float(model.predict(input_df)[0])

        logger.info(
            "Prediction generated successfully: %.2f minutes",
            prediction
        )

        # 8. Save prediction in PostgreSQL

        prediction_id = save_prediction(
            request=request,
            prediction=prediction,
            model_name=MODEL_NAME,
            model_version=MODEL_VERSION
        )

        logger.info(
            "Prediction saved successfully. ID: %s",
            prediction_id
        )

        # 9. Return response

        return DeliveryResponse(
            predicted_delivery_time_min=round(prediction, 2),
            model_name=MODEL_NAME,
            model_version=MODEL_VERSION
        )

    except Exception as e:

        logger.error(
            "Prediction failed: %s",
            repr(e)
        )

        logger.error(traceback.format_exc())

        raise HTTPException(
            status_code=500,
            detail="Prediction failed."
        )


# --------------------------------------------------
# Prediction History Endpoint
# --------------------------------------------------

@app.get("/history")
def prediction_history(limit: int = 50):

    try:

        if limit < 1 or limit > 100:
            raise HTTPException(
                status_code=400,
                detail="Limit must be between 1 and 100."
            )

        records = get_prediction_history(limit)

        # Convert datetime objects into JSON strings

        for record in records:

            if record.get("order_timestamp"):
                record["order_timestamp"] = (
                    record["order_timestamp"].isoformat()
                )

            if record.get("created_at"):
                record["created_at"] = (
                    record["created_at"].isoformat()
                )

        return {
            "total": len(records),
            "predictions": records
        }

    except HTTPException:
        raise

    except Exception:

        logger.exception(
            "Failed to retrieve prediction history"
        )

        raise HTTPException(
            status_code=500,
            detail="Could not retrieve prediction history."
        )


# --------------------------------------------------
# Analytics Endpoint
# --------------------------------------------------

@app.get("/analytics")
def prediction_analytics():

    try:

        logger.info("Received analytics request")

        analytics = get_prediction_analytics()

        logger.info("Analytics retrieved successfully")

        return analytics

    except Exception:

        logger.exception(
            "Failed to retrieve prediction analytics"
        )

        raise HTTPException(
            status_code=500,
            detail="Could not retrieve prediction analytics."
        )
