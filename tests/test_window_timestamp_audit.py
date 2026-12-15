
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

AUDIT_QUERY = """
WITH sampled_orders AS (
    SELECT *
    FROM public.delivery_features_window_v2
    ORDER BY order_timestamp, order_id
    LIMIT 1000
),

expected_features AS (
    SELECT
        o.order_id,

        COALESCE(d.delivery_avg, 0) AS expected_delivery_avg,
        COALESCE(d.delivery_count, 0) AS expected_delivery_count,

        COALESCE(p.prep_avg, 0) AS expected_prep_avg,
        COALESCE(p.prep_count, 0) AS expected_prep_count

    FROM sampled_orders o

    LEFT JOIN LATERAL (
        SELECT
            AVG(x.actual_delivery_time_min) AS delivery_avg,
            COUNT(*) AS delivery_count
        FROM (
            SELECT
                h.actual_delivery_time_min
            FROM public.order_history_all h
            WHERE h.rider_id = (
                SELECT rider_id
                FROM public.delivery_orders
                WHERE order_id = o.order_id
            )
            AND h.delivery_completed_at < o.order_timestamp
            ORDER BY h.delivery_completed_at DESC
            LIMIT 20
        ) x
    ) d ON TRUE

    LEFT JOIN LATERAL (
        SELECT
            AVG(x.prep_time_min) AS prep_avg,
            COUNT(*) AS prep_count
        FROM (
            SELECT
                h.prep_time_min
            FROM public.order_history_all h
            WHERE h.restaurant_id = (
                SELECT restaurant_id
                FROM public.delivery_orders
                WHERE order_id = o.order_id
            )
            AND h.prep_completed_at < o.order_timestamp
            ORDER BY h.prep_completed_at DESC
            LIMIT 20
        ) x
    ) p ON TRUE
)

SELECT
    COUNT(*) AS audited_orders,

    COUNT(*) FILTER (
        WHERE ABS(
            f.previous_20_delivery_avg -
            e.expected_delivery_avg
        ) > 0.000001
    ) AS delivery_average_mismatches,

    COUNT(*) FILTER (
        WHERE f.previous_delivery_count <>
              e.expected_delivery_count
    ) AS delivery_count_mismatches,

    COUNT(*) FILTER (
        WHERE ABS(
            f.previous_20_prep_avg -
            e.expected_prep_avg
        ) > 0.000001
    ) AS prep_average_mismatches,

    COUNT(*) FILTER (
        WHERE f.previous_prep_count <>
              e.expected_prep_count
    ) AS prep_count_mismatches

FROM sampled_orders f
JOIN expected_features e
    ON f.order_id = e.order_id;
"""


def run_audit():
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

    try:
        with conn.cursor() as cursor:
            print("Running timestamp-level feature audit...")

            cursor.execute(AUDIT_QUERY)

            result = cursor.fetchone()

            names = [
                "Audited orders",
                "Delivery average mismatches",
                "Delivery count mismatches",
                "Preparation average mismatches",
                "Preparation count mismatches"
            ]

            for name, value in zip(names, result):
                print(f"{name}: {value}")

            audited, *mismatches = result

            assert audited == 1000
            assert all(value == 0 for value in mismatches), (
                "Historical feature audit failed!"
            )

            print("\nSUCCESS: All sampled historical features match!")

    finally:
        conn.close()


if __name__ == "__main__":
    run_audit()
