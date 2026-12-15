
import os
import pandas as pd
import psycopg2
from io import StringIO
from dotenv import load_dotenv

load_dotenv()

def load_validation_data():
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

    df = pd.read_csv("data/processed/validation.csv")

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

    buffer = StringIO()
    df[columns].to_csv(
        buffer,
        index=False,
        header=False,
        na_rep="\\N"
    )
    buffer.seek(0)

    try:
        with conn.cursor() as cursor:
            cursor.copy_expert(
                """
                COPY public.validation_orders (
                    order_id, order_timestamp, festival_period,
                    distance_km, weather, traffic_level,
                    prep_time_min, rider_rating, active_orders,
                    vehicle_type, city_zone, restaurant_id,
                    rider_id, actual_delivery_time_min
                )
                FROM STDIN WITH (FORMAT CSV, NULL '\\N')
                """,
                buffer
            )

        conn.commit()
        print("Validation data loaded successfully!")
        print("Rows loaded:", len(df))

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

if __name__ == "__main__":
    load_validation_data()
