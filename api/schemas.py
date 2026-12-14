
from pydantic import BaseModel, Field
from typing import Literal
from datetime import datetime


class DeliveryRequest(BaseModel):

    rider_id: int = Field(gt=0)
    restaurant_id: int = Field(gt=0)

    order_timestamp: datetime

    distance_km: float = Field(gt=0, le=100)
    rider_rating: float = Field(ge=0, le=5)
    active_orders: int = Field(ge=0, le=50)
    festival_period: int = Field(ge=0, le=1)

    weather: Literal[
        "Clear", "Cloudy", "Rainy", "Stormy"
    ]

    traffic_level: Literal[
        "Low", "Medium", "High"
    ]

    vehicle_type: Literal[
        "Bike", "Scooter", "Bicycle"
    ]

    city_zone: Literal[
        "Central", "North", "South", "East", "West"
    ]


class DeliveryResponse(BaseModel):

    predicted_delivery_time_min: float
    model_name: str
    model_version: str
