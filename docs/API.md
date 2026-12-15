
# Food Delivery Time Prediction API

## 1. Overview

This API predicts the expected food delivery time in minutes
using a trained XGBoost model and historical features
retrieved from PostgreSQL.

## 2. Base URL

http://127.0.0.1:8000

## 3. Available Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /health | Check API health |
| GET | /version | Get model and API version |
| POST | /predict | Predict delivery time |

## 4. Health Check

GET /health

Example response:

{
  "status": "healthy",
  "model_loaded": true
}

## 5. Model Version

GET /version

Returns the model name, model version, API version and Git commit SHA. Set `GIT_COMMIT_SHA` before building the Docker image (the runbook shows the PowerShell command).

## 6. Predict Delivery Time

POST /predict

### Request Body

{
  "rider_id": 105,
  "restaurant_id": 205,
  "order_timestamp": "2026-12-15T13:30:00",
  "distance_km": 5.5,
  "rider_rating": 4.5,
  "active_orders": 2,
  "festival_period": 0,
  "weather": "Clear",
  "traffic_level": "Medium",
  "vehicle_type": "Bike",
  "city_zone": "Central"
}

### Response

{
  "predicted_delivery_time_min": 43.41,
  "model_name": "XGBoost + SQL History",
  "model_version": "2.0.0"
}

The prediction value above is an illustrative example.

### Automatic Feature Extraction

The API automatically derives:

- order_hour
- day_of_week
- month

These features are extracted from order_timestamp.

### Historical Feature Retrieval

The API retrieves the following features from PostgreSQL:

- previous_20_delivery_avg
- previous_delivery_count
- previous_20_prep_avg
- previous_prep_count

Only historical records completed before the current
order timestamp are considered.

## 7. Error Handling

| Status Code | Description |
|-------------|-------------|
| 200 | Prediction successful |
| 422 | Invalid request data |
| 500 | Prediction processing failed |

## 8. Running the API

Activate the virtual environment:

Windows:

venv\Scripts\activate

Install dependencies:

pip install -r requirements.txt

Start the server:

uvicorn api.main:app --reload

Open Swagger documentation:

http://127.0.0.1:8000/docs


## 9. Prediction History

GET /history?limit=50

Returns saved predictions ordered by creation time. The optional `limit` must be between 1 and 100.

## 10. Analytics

GET /analytics

Returns aggregate statistics and breakdowns from the prediction history table. These are summaries of saved predictions, not actual completed delivery outcomes.

## 11. Database history source

The prediction endpoint retrieves historical rider and restaurant events from `public.order_history_all`. This table is built from the training and validation splits by `scripts/build_order_history.py`; the sealed test set is not inserted into the initial history table. The query filters on completion timestamps strictly earlier than the requested order timestamp.
