
import pytest
from fastapi.testclient import TestClient

from api.main import app
from unittest.mock import patch


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["model_loaded"] is True


def test_version_endpoint(client):
    response = client.get("/version")

    assert response.status_code == 200
    assert response.json()["model_version"] == "2.0.0"


def test_prediction_endpoint(client):
    payload = {
        "rider_id": 105,
        "restaurant_id": 205,
        "order_timestamp": "2026-12-15T13:30:00",
        "distance_km": 5.5,
        "rider_rating": 4.5,
        "active_orders": 2,
        "festival_period": 0,
        "order_hour": 13,
        "day_of_week": 1,
        "month": 12,
        "weather": "Clear",
        "traffic_level": "Medium",
        "vehicle_type": "Bike",
        "city_zone": "Central"
    }

    response = client.post("/predict", json=payload)

    assert response.status_code == 200

    result = response.json()

    assert result["predicted_delivery_time_min"] > 0
    assert result["model_name"] == "XGBoost + SQL History"


def test_invalid_prediction_input(client):
    payload = {
        "rider_id": 105,
        "restaurant_id": 205,
        "order_timestamp": "2026-12-15T13:30:00",
        "distance_km": -5,
        "rider_rating": 4.5,
        "active_orders": 2,
        "festival_period": 0,
        "order_hour": 13,
        "day_of_week": 1,
        "month": 12,
        "weather": "Clear",
        "traffic_level": "Medium",
        "vehicle_type": "Bike",
        "city_zone": "Central"
    }

    response = client.post("/predict", json=payload)

    assert response.status_code == 422
def test_prediction_database_failure(client):

    payload = {
        "rider_id": 105,
        "restaurant_id": 205,
        "order_timestamp": "2026-12-15T13:30:00",
        "distance_km": 5.5,
        "rider_rating": 4.5,
        "active_orders": 2,
        "festival_period": 0,
        "order_hour": 13,
        "day_of_week": 1,
        "month": 12,
        "weather": "Clear",
        "traffic_level": "Medium",
        "vehicle_type": "Bike",
        "city_zone": "Central"
    }

    with patch(
        "api.main.get_historical_features",
        side_effect=Exception("Database unavailable")
    ):

        response = client.post("/predict", json=payload)

    assert response.status_code == 500
    assert response.json()["detail"] == "Prediction failed."