
import joblib
import pandas as pd

from pathlib import Path
from fastapi import FastAPI, HTTPException

from api.schemas import DeliveryRequest, DeliveryResponse
from api.database import get_historical_features
from api.middleware import request_logging_middleware


BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = (
    BASE_DIR
    / "models"
    / "xgboost_sql_enhanced_v2.pkl"
)

MODEL_VERSION = "2.0.0"


# Load model
model = joblib.load(MODEL_PATH)


app = FastAPI(
    title="Food Delivery Time Prediction API",
    description="Predicts food delivery time using XGBoost and PostgreSQL.",
    version=MODEL_VERSION
)


@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "model_loaded": model is not None
    }


@app.get("/version")
def get_version():

    return {
        "model_name": "XGBoost + SQL History",
        "model_version": MODEL_VERSION
    }


@app.post("/predict", response_model=DeliveryResponse)
def predict_delivery(request: DeliveryRequest):

    try:

        # Fetch historical features from PostgreSQL
        history = get_historical_features(
            rider_id=request.rider_id,
            restaurant_id=request.restaurant_id,
            order_timestamp=request.order_timestamp
        )

        # Combine request features and database features
        input_data = request.model_dump(
            exclude={
                "rider_id",
                "restaurant_id",
                "order_timestamp"
            }
        )

        input_data.update(history)

        input_df = pd.DataFrame([input_data])

        # Predict
        prediction = model.predict(input_df)

        return DeliveryResponse(
            predicted_delivery_time_min=round(
                float(prediction[0]), 2
            ),
            model_name="XGBoost + SQL History",
            model_version=MODEL_VERSION
        )

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail="Prediction failed."
        ) from exc
        
app.middleware("http")(
    request_logging_middleware
)