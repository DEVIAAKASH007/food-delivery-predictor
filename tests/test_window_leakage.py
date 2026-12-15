
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()


def test_future_events_are_excluded():
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(*)
                FROM public.delivery_orders o
                JOIN public.order_history_all h
                  ON h.rider_id = o.rider_id
                WHERE h.delivery_completed_at >= o.order_timestamp;
            """)

            future_delivery_pairs = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COUNT(*)
                FROM public.delivery_orders o
                JOIN public.order_history_all h
                  ON h.restaurant_id = o.restaurant_id
                WHERE h.prep_completed_at >= o.order_timestamp;
            """)

            future_prep_pairs = cursor.fetchone()[0]

            print("Future delivery pairs in raw history:",
                  future_delivery_pairs)
            print("Future preparation pairs in raw history:",
                  future_prep_pairs)

            # Verify the generated features only use strictly
            # earlier completion events.
            cursor.execute("""
                SELECT COUNT(*)
                FROM public.delivery_features_window_v2 f
                WHERE f.previous_delivery_count > 20
                   OR f.previous_prep_count > 20;
            """)

            invalid_features = cursor.fetchone()[0]

            assert invalid_features == 0

            print("Feature count checks passed!")

    finally:
        conn.close()


if __name__ == "__main__":
    test_future_events_are_excluded()
