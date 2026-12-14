
import numpy as np
import pandas as pd
from pathlib import Path

# =====================================================
# CONFIGURATION
# =====================================================

SEED = 42
N_ORDERS = 500_000

rng = np.random.default_rng(SEED)

OUTPUT_DIR = Path("data/raw")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# =====================================================
# 1. GENERATE ORDER TIMESTAMPS
# =====================================================

start_date = pd.Timestamp("2025-01-01")
end_date = pd.Timestamp("2027-01-01")

random_seconds = rng.integers(
    0,
    int((end_date - start_date).total_seconds()),
    size=N_ORDERS
)

timestamps = (
    start_date
    + pd.to_timedelta(random_seconds, unit="s")
)

df = pd.DataFrame({
    "order_id": np.arange(1, N_ORDERS + 1),
    "order_timestamp": timestamps
})

# =====================================================
# 2. CALENDAR FEATURES
# =====================================================

hour = df["order_timestamp"].dt.hour.to_numpy()
month = df["order_timestamp"].dt.month.to_numpy()
year = df["order_timestamp"].dt.year.to_numpy()
day_of_week = df["order_timestamp"].dt.day_of_week.to_numpy()
day_of_month = df["order_timestamp"].dt.day.to_numpy()

dates = df["order_timestamp"].dt.normalize()

# Lunch and dinner peak hours
peak_hour = (
    ((hour >= 12) & (hour <= 14))
    |
    ((hour >= 19) & (hour <= 22))
)

# Weekend indicator
weekend = (day_of_week >= 5).astype(int)

# =====================================================
# 3. FESTIVAL PERIODS
# =====================================================

festival_windows = [
    ("2025-03-01", "2025-03-15"),
    ("2025-08-01", "2025-08-15"),
    ("2025-10-18", "2025-11-02"),
    ("2025-12-20", "2026-01-05"),

    ("2026-03-01", "2026-03-15"),
    ("2026-08-01", "2026-08-15"),
    ("2026-10-18", "2026-11-02"),
    ("2026-12-20", "2027-01-01")
]

festival = np.zeros(N_ORDERS, dtype=bool)

for start, end in festival_windows:

    festival |= (
        (dates >= pd.Timestamp(start))
        & (dates < pd.Timestamp(end))
    ).to_numpy()

df["festival_period"] = festival.astype(int)

# Stronger shift ONLY during late 2026 festivals
festival_shift = (
    festival
    & (year == 2026)
    & (
        ((month == 10) & (day_of_month >= 18))
        | (month == 11)
        | ((month == 12) & (day_of_month >= 20))
    )
)

# =====================================================
# 4. DISTANCE
# =====================================================

distance = rng.gamma(
    shape=2.5,
    scale=2.0,
    size=N_ORDERS
)

distance = np.clip(distance, 0.5, 20)

df["distance_km"] = distance.round(2)

# =====================================================
# 5. WEATHER
# =====================================================

weather_categories = [
    "Clear",
    "Cloudy",
    "Rainy",
    "Stormy"
]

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

# =====================================================
# 6. TRAFFIC
# =====================================================

traffic_score = (
    0.7 * peak_hour
    + 0.4 * weekend
    + 0.9 * festival
    + 0.9 * festival_shift
    + rng.normal(0, 0.6, N_ORDERS)
)

traffic = np.where(
    traffic_score < 0.3,
    "Low",
    np.where(
        traffic_score < 1.1,
        "Medium",
        "High"
    )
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

# =====================================================
# 7. RESTAURANT PREPARATION TIME
# =====================================================

prep_time = (
    rng.gamma(3.0, 4.0, N_ORDERS)
    + 3 * peak_hour
    + 5 * festival
    + 4 * festival_shift
    + rng.normal(0, 2, N_ORDERS)
)

prep_time = np.clip(prep_time, 5, 60)

df["prep_time_min"] = prep_time.round(2)

# =====================================================
# 8. RIDER DETAILS
# =====================================================

rider_rating = rng.normal(
    loc=4.2,
    scale=0.35,
    size=N_ORDERS
)

rider_rating = np.clip(
    rider_rating,
    2.5,
    5.0
)

df["rider_rating"] = rider_rating.round(2)

# Rider workload
active_orders = rng.poisson(
    lam=(
        1.0
        + 0.7 * peak_hour
        + 0.8 * festival
        + 1.0 * festival_shift
    ),
    size=N_ORDERS
)

active_orders = np.clip(
    active_orders,
    0,
    8
)

df["active_orders"] = active_orders

# =====================================================
# 9. VEHICLE TYPE
# =====================================================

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

# =====================================================
# 10. CITY ZONE
# =====================================================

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

# =====================================================
# 11. RESTAURANT AND RIDER IDS
# =====================================================

df["restaurant_id"] = rng.integers(
    1,
    1001,
    size=N_ORDERS
)

df["rider_id"] = rng.integers(
    1,
    5001,
    size=N_ORDERS
)

# =====================================================
# 12. GENERATE DELIVERY TIME (TARGET)
# =====================================================

# Travel time
travel_time = (
    distance
    * 3.0
    * traffic_multiplier
    * weather_multiplier
    * vehicle_multiplier
    * zone_multiplier
)

# Workload delay
workload_delay = active_orders * 2.0

# Rider rating effect
rider_effect = (4.5 - rider_rating) * 2.0

# Base delivery time
delivery_time = (
    prep_time
    + travel_time
    + workload_delay
    + rider_effect
    + rng.normal(0, 4, N_ORDERS)
)

# Unexpected delays
unexpected_delay = (
    rng.random(N_ORDERS) < 0.02
)

delivery_time += (
    unexpected_delay
    * rng.uniform(10, 25, N_ORDERS)
)

# Additional unexpected disruption during shifted festivals
festival_disruption = (
    festival_shift
    & (rng.random(N_ORDERS) < 0.10)
)

delivery_time += (
    festival_disruption
    * rng.uniform(5, 15, N_ORDERS)
)

delivery_time = np.clip(
    delivery_time,
    5,
    180
)

df["actual_delivery_time_min"] = delivery_time.round(2)

# =====================================================
# 13. INTRODUCE MISSING VALUES
# =====================================================

missing_rates = {
    "weather": 0.01,
    "traffic_level": 0.01,
    "rider_rating": 0.005,
    "prep_time_min": 0.005
}

for column, missing_rate in missing_rates.items():

    mask = rng.random(N_ORDERS) < missing_rate

    df.loc[mask, column] = np.nan

# =====================================================
# 14. SORT DATA
# =====================================================

df = df.sort_values(
    ["order_timestamp", "order_id"]
).reset_index(drop=True)

# =====================================================
# 15. SAVE DATASET
# =====================================================

output_path = OUTPUT_DIR / "food_delivery_orders.csv"

df.to_csv(
    output_path,
    index=False
)

# =====================================================
# 16. GENERATION REPORT
# =====================================================

print("\n" + "=" * 55)
print("FOOD DELIVERY DATASET GENERATED SUCCESSFULLY")
print("=" * 55)

print("Total rows:", len(df))
print("Total columns:", len(df.columns))

print("\nDate range:")
print(df["order_timestamp"].min())
print(df["order_timestamp"].max())

print("\nFestival distribution:")
print(df["festival_period"].value_counts())

print("\nFestival shift orders:")
print(int(festival_shift.sum()))

print("\nDelivery time statistics:")
print(df["actual_delivery_time_min"].describe())

print("\nMissing values:")
print(df.isnull().sum())

print("\nSaved to:", output_path)
print("=" * 55)
