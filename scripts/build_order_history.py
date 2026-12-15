"""Rebuild initial chronological event history from train + validation only.

The sealed test split is intentionally not read or inserted here.
"""
import os
from pathlib import Path
import psycopg2
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


def main():
    keys = ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD")
    missing = [key for key in keys if not os.getenv(key)]
    if missing:
        raise RuntimeError(f"Missing database environment variables: {missing}")

    conn = psycopg2.connect(
        host=os.environ["DB_HOST"], port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"], user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )
    try:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE public.order_history_all;")
            cur.execute("""
                INSERT INTO public.order_history_all (
                    order_id, order_timestamp, rider_id, restaurant_id,
                    actual_delivery_time_min, prep_time_min,
                    delivery_completed_at, prep_completed_at
                )
                SELECT order_id, order_timestamp, rider_id, restaurant_id,
                       actual_delivery_time_min, prep_time_min,
                       delivery_completed_at, prep_completed_at
                FROM public.delivery_orders
                UNION ALL
                SELECT order_id, order_timestamp, rider_id, restaurant_id,
                       actual_delivery_time_min, prep_time_min,
                       delivery_completed_at, prep_completed_at
                FROM public.validation_orders;
            """)
            cur.execute("ANALYZE public.order_history_all;")
            cur.execute("""
                SELECT COUNT(*), COUNT(DISTINCT order_id)
                FROM public.order_history_all;
            """)
            total, unique_ids = cur.fetchone()
            if total != 425_000 or unique_ids != 425_000:
                raise RuntimeError(
                    f"Expected 425,000 unique training+validation events; "
                    f"got {total:,} rows and {unique_ids:,} unique IDs."
                )
        conn.commit()
        print("order_history_all rebuilt: 425,000 unique training + validation records.")
        print("The sealed test dataset was not loaded.")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
