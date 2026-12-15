
import os
import pandas as pd
import psycopg2
from dotenv import load_dotenv

load_dotenv()

CREATE_FEATURES_QUERY = """
DROP TABLE IF EXISTS public.delivery_features_window_v2;

CREATE TABLE public.delivery_features_window_v2 AS
WITH current_orders AS (
    SELECT
        order_id,
        order_timestamp,
        rider_id,
        restaurant_id,
        distance_km,
        weather,
        traffic_level,
        rider_rating,
        active_orders,
        vehicle_type,
        city_zone,
        festival_period,
        actual_delivery_time_min
    FROM public.delivery_orders
),

-- Select only the 20 most recent deliveries that
-- were completed strictly before each current order.
delivery_candidates AS (
    SELECT
        o.order_id,
        o.order_timestamp,
        h.delivery_completed_at AS event_timestamp,
        h.actual_delivery_time_min AS event_value
    FROM current_orders o
    JOIN LATERAL (
        SELECT
            delivery_completed_at,
            actual_delivery_time_min
        FROM public.order_history_all h
        WHERE h.rider_id = o.rider_id
          AND h.delivery_completed_at < o.order_timestamp
        ORDER BY h.delivery_completed_at DESC
        LIMIT 20
    ) h ON TRUE
),

-- Add one marker row for every order.
-- The marker represents the time at which the prediction is made.
delivery_timeline AS (
    SELECT
        order_id,
        event_timestamp,
        event_value,
        0 AS is_marker
    FROM delivery_candidates

    UNION ALL

    SELECT
        order_id,
        order_timestamp AS event_timestamp,
        NULL::numeric AS event_value,
        1 AS is_marker
    FROM current_orders
),

-- Explicit preceding-only window frame.
delivery_window AS (
    SELECT
        order_id,
        is_marker,

        AVG(event_value) FILTER (
            WHERE is_marker = 0
        ) OVER (
            PARTITION BY order_id
            ORDER BY event_timestamp, is_marker
            ROWS BETWEEN 20 PRECEDING AND 1 PRECEDING
        ) AS previous_20_delivery_avg,

        COUNT(event_value) FILTER (
            WHERE is_marker = 0
        ) OVER (
            PARTITION BY order_id
            ORDER BY event_timestamp, is_marker
            ROWS BETWEEN 20 PRECEDING AND 1 PRECEDING
        ) AS previous_delivery_count

    FROM delivery_timeline
),

-- Select the 20 most recent preparation events completed
-- strictly before each current order.
prep_candidates AS (
    SELECT
        o.order_id,
        o.order_timestamp,
        h.prep_completed_at AS event_timestamp,
        h.prep_time_min AS event_value
    FROM current_orders o
    JOIN LATERAL (
        SELECT
            prep_completed_at,
            prep_time_min
        FROM public.order_history_all h
        WHERE h.restaurant_id = o.restaurant_id
          AND h.prep_completed_at < o.order_timestamp
        ORDER BY h.prep_completed_at DESC
        LIMIT 20
    ) h ON TRUE
),

prep_timeline AS (
    SELECT
        order_id,
        event_timestamp,
        event_value,
        0 AS is_marker
    FROM prep_candidates

    UNION ALL

    SELECT
        order_id,
        order_timestamp AS event_timestamp,
        NULL::numeric AS event_value,
        1 AS is_marker
    FROM current_orders
),

prep_window AS (
    SELECT
        order_id,
        is_marker,

        AVG(event_value) FILTER (
            WHERE is_marker = 0
        ) OVER (
            PARTITION BY order_id
            ORDER BY event_timestamp, is_marker
            ROWS BETWEEN 20 PRECEDING AND 1 PRECEDING
        ) AS previous_20_prep_avg,

        COUNT(event_value) FILTER (
            WHERE is_marker = 0
        ) OVER (
            PARTITION BY order_id
            ORDER BY event_timestamp, is_marker
            ROWS BETWEEN 20 PRECEDING AND 1 PRECEDING
        ) AS previous_prep_count

    FROM prep_timeline
)

SELECT
    o.order_id,
    o.order_timestamp,
    o.distance_km,
    o.weather,
    o.traffic_level,
    o.rider_rating,
    o.active_orders,
    o.vehicle_type,
    o.city_zone,
    o.festival_period,
    o.actual_delivery_time_min,

    COALESCE(d.previous_20_delivery_avg, 0)
        AS previous_20_delivery_avg,

    COALESCE(d.previous_delivery_count, 0)
        AS previous_delivery_count,

    COALESCE(p.previous_20_prep_avg, 0)
        AS previous_20_prep_avg,

    COALESCE(p.previous_prep_count, 0)
        AS previous_prep_count

FROM current_orders o

LEFT JOIN delivery_window d
    ON o.order_id = d.order_id
   AND d.is_marker = 1

LEFT JOIN prep_window p
    ON o.order_id = p.order_id
   AND p.is_marker = 1

ORDER BY o.order_timestamp, o.order_id;
"""


def get_connection():
    required_vars = [
        "DB_HOST",
        "DB_PORT",
        "DB_NAME",
        "DB_USER",
        "DB_PASSWORD"
    ]

    missing = [var for var in required_vars if not os.getenv(var)]

    if missing:
        raise EnvironmentError(
            f"Missing environment variables: {missing}"
        )

    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


def create_window_features():
    conn = get_connection()

    try:
        print("Connected to PostgreSQL!")

        with conn.cursor() as cursor:
            print("Creating window-function features...")
            cursor.execute(CREATE_FEATURES_QUERY)

            print("Running validation checks...")

            cursor.execute("""
                SELECT
                    COUNT(*),
                    COUNT(DISTINCT order_id),
                    COUNT(*) FILTER (
                        WHERE previous_delivery_count > 20
                    ),
                    COUNT(*) FILTER (
                        WHERE previous_prep_count > 20
                    )
                FROM public.delivery_features_window_v2;
            """)

            total, unique_ids, invalid_delivery, invalid_prep = (
                cursor.fetchone()
            )

            if total != unique_ids:
                raise ValueError(
                    "Duplicate or missing order IDs detected."
                )

            if invalid_delivery or invalid_prep:
                raise ValueError(
                    "Historical feature count exceeds 20."
                )

        conn.commit()

        print("\nFeature table created successfully!")
        print("Total rows:", total)
        print("Unique order IDs:", unique_ids)

        os.makedirs("data/processed", exist_ok=True)

        output_path = (
            "data/processed/sql_window_features_v2.csv"
        )

        df = pd.read_sql_query(
            """
            SELECT *
            FROM public.delivery_features_window_v2
            ORDER BY order_timestamp, order_id;
            """,
            conn
        )

        df.to_csv(output_path, index=False)

        print("\nExport completed!")
        print("Dataset shape:", df.shape)
        print("Saved to:", output_path)
        print("\nColumns:")
        print(df.columns.tolist())

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
        print("\nDatabase connection closed.")


if __name__ == "__main__":
    create_window_features()
