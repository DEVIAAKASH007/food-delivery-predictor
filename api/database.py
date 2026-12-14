
import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def get_db_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


def get_historical_features(
    rider_id,
    restaurant_id,
    order_timestamp
):
    connection = get_db_connection()

    try:
        cursor = connection.cursor()

        query = """
            SELECT
                rider_history.previous_20_delivery_avg,
                rider_history.previous_delivery_count,
                restaurant_history.previous_20_prep_avg,
                restaurant_history.previous_prep_count

            FROM (SELECT 1) AS base

            LEFT JOIN LATERAL (
                SELECT
                    AVG(history.actual_delivery_time_min)
                        AS previous_20_delivery_avg,
                    COUNT(*) AS previous_delivery_count
                FROM (
                    SELECT actual_delivery_time_min
                    FROM public.delivery_orders
                    WHERE rider_id = %s
                      AND delivery_completed_at < %s
                    ORDER BY delivery_completed_at DESC
                    LIMIT 20
                ) AS history
            ) AS rider_history ON TRUE

            LEFT JOIN LATERAL (
                SELECT
                    AVG(history.prep_time_min)
                        AS previous_20_prep_avg,
                    COUNT(*) AS previous_prep_count
                FROM (
                    SELECT prep_time_min
                    FROM public.delivery_orders
                    WHERE restaurant_id = %s
                      AND prep_completed_at < %s
                    ORDER BY prep_completed_at DESC
                    LIMIT 20
                ) AS history
            ) AS restaurant_history ON TRUE;
        """

        cursor.execute(
            query,
            (
                rider_id,
                order_timestamp,
                restaurant_id,
                order_timestamp
            )
        )

        result = cursor.fetchone()

        return {
            "previous_20_delivery_avg": (
                float(result[0]) if result[0] is not None else None
            ),
            "previous_delivery_count": int(result[1]),
            "previous_20_prep_avg": (
                float(result[2]) if result[2] is not None else None
            ),
            "previous_prep_count": int(result[3])
        }

    finally:
        connection.close()
