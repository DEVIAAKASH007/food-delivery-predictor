import os
from io import StringIO
from pathlib import Path

import pandas as pd
import psycopg2
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "processed" / "train.csv"
load_dotenv(BASE_DIR / ".env")


def get_connection():
    required = ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD")
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise RuntimeError(f"Missing database environment variables: {missing}")
    return psycopg2.connect(
        host=os.environ["DB_HOST"], port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"], user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )


def main():
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"{DATA_PATH} not found. Run generate_data.py and create_splits.py first."
        )

    frame = pd.read_csv(DATA_PATH)
    frame["order_timestamp"] = pd.to_datetime(frame["order_timestamp"])
    frame["delivery_completed_at"] = (
        frame["order_timestamp"]
        + pd.to_timedelta(frame["actual_delivery_time_min"], unit="m")
    )
    frame["prep_completed_at"] = (
        frame["order_timestamp"]
        + pd.to_timedelta(frame["prep_time_min"], unit="m")
    )

    columns = [
        "order_id", "order_timestamp", "festival_period", "distance_km",
        "weather", "traffic_level", "prep_time_min", "rider_rating",
        "active_orders", "vehicle_type", "city_zone", "restaurant_id",
        "rider_id", "actual_delivery_time_min", "delivery_completed_at",
        "prep_completed_at",
    ]
    buffer = StringIO()
    frame[columns].to_csv(
        buffer, index=False, header=False, na_rep="\\N",
        date_format="%Y-%m-%d %H:%M:%S.%f"
    )
    buffer.seek(0)

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            # Rebuild this table deterministically when rerunning the loader.
            cur.execute("TRUNCATE TABLE public.delivery_orders;")
            cur.copy_expert(
                """COPY public.delivery_orders (
                    order_id, order_timestamp, festival_period, distance_km,
                    weather, traffic_level, prep_time_min, rider_rating,
                    active_orders, vehicle_type, city_zone, restaurant_id,
                    rider_id, actual_delivery_time_min, delivery_completed_at,
                    prep_completed_at
                ) FROM STDIN WITH (FORMAT CSV, NULL '\\N')""",
                buffer,
            )
            cur.execute("ANALYZE public.delivery_orders;")
            cur.execute("SELECT COUNT(*) FROM public.delivery_orders;")
            loaded = cur.fetchone()[0]
            if loaded != 350_000:
                raise RuntimeError(f"Expected 350,000 training rows; loaded {loaded:,}.")
        conn.commit()
        print(f"Loaded {loaded:,} training rows into delivery_orders.")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
