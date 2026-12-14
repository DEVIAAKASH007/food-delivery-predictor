
import numpy as np
import pandas as pd
from pathlib import Path

# ==========================================
# CONFIGURATION
# ==========================================

SEED = 42
N_ORDERS = 500_000

rng = np.random.default_rng(SEED)

OUTPUT_DIR = Path("data/raw")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# 1. ORDER TIMESTAMPS
# ==========================================

start_date = pd.Timestamp("2025-01-01")
end_date = pd.Timestamp("2026-01-01")

random_seconds = rng.integers(
    0,
    int((end_date - start_date).total_seconds()),
    N_ORDERS
)

timestamps = (
    start_date + pd.to_timedelta(random_seconds, unit="s")
)

df = pd.DataFrame({
    "order_id": np.arange(1, N_ORDERS + 1),
    "order_timestamp": timestamps
})

# ==========================================
# 2. CALENDAR FEATURES
# ==========================================

hour = df["order_timestamp"].dt.hour.to_numpy()
month = df["order_timestamp"].dt.month.to_numpy()
day_of_week = df["order_timestamp"].dt.dayofweek.to_numpy()

# Festival season: illustrative simulated periods
festival = (
    ((month == 10) & (df["order_timestamp"].dt.day.to_numpy() >= 18))
    |
    ((month == 11) & (df["order_timestamp"].dt.day.to_numpy() <= 2))
    |
    ((month == 12) & (df["order_timestamp"].dt.day.to_numpy() >= 20))
)

df["festival_period"] = festival.astype(int)

# Peak hours
peak_hour = (
    ((hour >= 12) & (hour <= 14))
    |
    ((hour >= 19) & (hour <= 22))
)

weekend = day_of_week >= 5

# ==========================================
# 3. DISTANCE
# ==========================================

distance = rng.gamma(
    shape=2.5,
    scale=2.0,
    size=N_ORDERS
)

distance = np.clip(distance, 0.5, 20)

df["distance_km"] = distance.round(2)

# ==========================================
# 4. WEATHER
# ==========================================

weather_categories = ["Clear", "Cloudy", "Rainy", "Stormy"]

weather = rng.choice(
    weather_categories,
    size=N_ORDERS,
    p=[0.45, 0.30, 0.20, 0.05]
)

df["weather"] = weather

weather_multiplier = np.select(
    [
        weather == "Clear",
        weather == "Cloudy",
        weather == "Rainy",
        weather == "Stormy"
    ],
    [1.0, 1.05, 1.25, 1.50]
)

# ==========================================
# 5. TRAFFIC
# ==========================================

traffic_score = (
    0.7 * peak_hour
    + 0.4 * weekend
    + 0.9 * festival
    + rng.normal(0, 0.6, N_ORDERS)
)

traffic = np.where(
    traffic_score < 0.3,
    "Low",
    np.where(traffic_score < 1.1, "Medium", "High")
)

df["traffic_level"] = traffic

traffic_multiplier = np.select(
    [
        traffic == "Low",
        traffic == "Medium",
        traffic == "High"
    ],
    [1.0, 1.25, 1.65]
)

# ==========================================
# 6. RESTAURANT PREPARATION TIME
# ==========================================

prep_time = (
    rng.gamma(3.0, 4.0, N_ORDERS)
    + 3 * peak_hour
    + 5 * festival
    + rng.normal(0, 2, N_ORDERS)
)

prep_time = np.clip(prep_time, 5, 60)

df["prep_time_min"] = prep_time.round(2)

# ==========================================
# 7. RIDER DETAILS
# ==========================================

rider_rating = rng.normal(
    loc=4.2,
    scale=0.35,
    size=N_ORDERS
)

rider_rating = np.clip(rider_rating, 2.5, 5.0)

df["rider_rating"] = rider_rating.round(2)

# Rider workload
active_orders = rng.poisson(
    lam=1.0 + 0.7 * peak_hour + 0.8 * festival,
    size=N_ORDERS
)

active_orders = np.clip(active_orders, 0, 8)

df["active_orders"] = active_orders

# ==========================================
# 8. VEHICLE TYPE
# ==========================================

vehicles = rng.choice(
    ["Bike", "Scooter", "Bicycle"],
    size=N_ORDERS,
    p=[0.40, 0.45, 0.15]
)

df["vehicle_type"] = vehicles

vehicle_multiplier = np.select(
    [
        vehicles == "Bike",
        vehicles == "Scooter",
        vehicles == "Bicycle"
    ],
    [1.0, 1.05, 1.45]
)

# ==========================================
# 9. CITY ZONE
# ==========================================

zones = rng.choice(
    ["Central", "North", "South", "East", "West"],
    size=N_ORDERS,
    p=[0.30, 0.15, 0.20, 0.15, 0.20]
)

df["city_zone"] = zones

zone_multiplier = np.select(
    [
        zones == "Central",
        zones == "North",
        zones == "South",
        zones == "East",
        zones == "West"
    ],
    [1.15, 1.0, 1.05, 1.10, 1.0]
)

# ==========================================
# 10. RESTAURANT AND RIDER IDS
# ==========================================

df["restaurant_id"] = rng.integers(
    1, 1001, N_ORDERS
)

df["rider_id"] = rng.integers(
    1, 5001, N_ORDERS
)

# ==========================================
# 11. TARGET GENERATION
# ==========================================

# Estimated travel time before random noise
travel_time = (
    distance
    * 3.0
    * traffic_multiplier
    * weather_multiplier
    * vehicle_multiplier
    * zone_multiplier
)

# Extra time due to rider workload
workload_delay = active_orders * 2.0

# Small benefit from experienced/high-rated riders
rider_effect = (4.5 - rider_rating) * 2.0

# Total delivery time
delivery_time = (
    prep_time
    + travel_time
    + workload_delay
    + rider_effect
    + rng.normal(0, 4, N_ORDERS)
)

# Occasional unexpected delays
unexpected_delay = rng.random(N_ORDERS) < 0.02

delivery_time += (
    unexpected_delay
    * rng.uniform(10, 25, N_ORDERS)
)

delivery_time = np.clip(
    delivery_time, 5, 180
)

df["actual_delivery_time_min"] = delivery_time.round(2)

# ==========================================
# 12. INTRODUCE MISSING VALUES
# ==========================================

for column, missing_rate in {
    "weather": 0.01,
    "traffic_level": 0.01,
    "rider_rating": 0.005,
    "prep_time_min": 0.005
}.items():

    mask = rng.random(N_ORDERS) < missing_rate
    df.loc[mask, column] = np.nan

# ==========================================
# 13. SAVE DATASET
# ==========================================

df = df.sort_values(
    ["order_timestamp", "order_id"]
).reset_index(drop=True)

output_path = OUTPUT_DIR / "food_delivery_orders.csv"

df.to_csv(output_path, index=False)

print("\nDATASET GENERATED SUCCESSFULLY")
print("--------------------------------")
print("Rows:", len(df))
print("Columns:", len(df.columns))
print("Missing values:")
print(df.isnull().sum())
print("\nTarget statistics:")
print(df["actual_delivery_time_min"].describe())
print("\nFestival orders:", df["festival_period"].sum())
print("\nSaved to:", output_path)
