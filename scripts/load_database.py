
import pandas as pd
import psycopg2
from pathlib import Path
from io import StringIO
import os
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "processed" / "train.csv"

load_dotenv(BASE_DIR / ".env")

# Database connection
conn = psycopg2.connect(
    host=os.getenv("DB_HOST", "localhost"),
    port=os.getenv("DB_PORT", "5433"),
    database=os.getenv("DB_NAME", "food_delivery_db"),
    user=os.getenv("DB_USER", "claimwise"),
    password=os.getenv("DB_PASSWORD")
)

print("Connected to PostgreSQL!")

# Load training dataset
df = pd.read_csv(DATA_PATH)

print("Dataset shape:", df.shape)

# Convert pandas missing values to None
df = df.astype(object).where(pd.notna(df), None)

# Columns in PostgreSQL table
columns = [
    "order_id",
    "order_timestamp",
    "festival_period",
    "distance_km",
    "weather",
    "traffic_level",
    "prep_time_min",
    "rider_rating",
    "active_orders",
    "vehicle_type",
    "city_zone",
    "restaurant_id",
    "rider_id",
    "actual_delivery_time_min"
]

# Prepare CSV data in memory
buffer = StringIO()
df[columns].to_csv(
    buffer,
    index=False,
    header=False,
    na_rep="\\N"
)
buffer.seek(0)

# Bulk load using PostgreSQL COPY
try:
    with conn.cursor() as cursor:
        cursor.copy_expert(
            """
            COPY delivery_orders (
                order_id,
                order_timestamp,
                festival_period,
                distance_km,
                weather,
                traffic_level,
                prep_time_min,
                rider_rating,
                active_orders,
                vehicle_type,
                city_zone,
                restaurant_id,
                rider_id,
                actual_delivery_time_min
            )
            FROM STDIN WITH (FORMAT CSV, NULL '\\N')
            """,
            buffer
        )

    conn.commit()
    print("Training data loaded successfully!")

except Exception:
    conn.rollback()
    raise

finally:
    conn.close()

print("Database loading completed!")
