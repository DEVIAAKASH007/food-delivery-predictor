
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


def test_window_features():
    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                SELECT
                    COUNT(*),
                    COUNT(DISTINCT order_id),
                    MAX(previous_delivery_count),
                    MAX(previous_prep_count),
                    MIN(previous_20_delivery_avg),
                    MIN(previous_20_prep_avg)
                FROM public.delivery_features_window_v2;
            """)

            (
                total,
                unique_ids,
                max_delivery_count,
                max_prep_count,
                min_delivery_avg,
                min_prep_avg
            ) = cursor.fetchone()

            assert total == 350000
            assert unique_ids == total
            assert max_delivery_count <= 20
            assert max_prep_count <= 20
            assert min_delivery_avg >= 0
            assert min_prep_avg >= 0

            print("All window feature checks passed!")

    finally:
        conn.close()


if __name__ == "__main__":
    test_window_features()
