
import os
from pathlib import Path

import psycopg2
from psycopg2.extras import Json, RealDictCursor
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


# --------------------------------------------------
# Database Connection
# --------------------------------------------------

def get_db_connection():
    # Render provides DATABASE_URL for its managed PostgreSQL service.
    # Local Docker Compose continues to use the individual DB_* variables.
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        return psycopg2.connect(database_url)

    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


def initialize_database_schema():
    """Create the application's base tables and indexes on a fresh database."""
    schema_path = BASE_DIR / "sql" / "schema.sql"
    demo_seed_path = BASE_DIR / "sql" / "demo_seed.sql"
    for path in (schema_path, demo_seed_path):
        if not path.is_file():
            raise FileNotFoundError(f"Database setup file not found: {path}")

    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(schema_path.read_text(encoding="utf-8"))
            cursor.execute(demo_seed_path.read_text(encoding="utf-8"))
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


# --------------------------------------------------
# Historical Feature Retrieval
# --------------------------------------------------

def get_historical_features(
    rider_id,
    restaurant_id,
    order_timestamp
):
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:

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
                        FROM public.order_history_all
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
                        FROM public.order_history_all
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


# --------------------------------------------------
# Create Prediction History Table
# --------------------------------------------------

def create_prediction_history_table():

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS public.prediction_history (

                    id BIGSERIAL PRIMARY KEY,

                    rider_id BIGINT NOT NULL,
                    restaurant_id BIGINT NOT NULL,

                    order_timestamp TIMESTAMP NOT NULL,

                    distance_km DOUBLE PRECISION,
                    rider_rating DOUBLE PRECISION,
                    active_orders INTEGER,

                    weather VARCHAR(50),
                    traffic_level VARCHAR(50),
                    vehicle_type VARCHAR(50),
                    city_zone VARCHAR(50),

                    festival_period SMALLINT,

                    predicted_delivery_time_min DOUBLE PRECISION NOT NULL,

                    model_name VARCHAR(100),
                    model_version VARCHAR(50),

                    request_data JSONB,

                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

            connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# --------------------------------------------------
# Save Prediction
# --------------------------------------------------

def save_prediction(request, prediction, model_name, model_version):

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:

            request_data = request.model_dump()

            if request_data.get("order_timestamp"):
                request_data["order_timestamp"] = (
                    request_data["order_timestamp"].isoformat()
                )

            query = """
                INSERT INTO public.prediction_history (

                    rider_id,
                    restaurant_id,
                    order_timestamp,
                    distance_km,
                    rider_rating,
                    active_orders,
                    weather,
                    traffic_level,
                    vehicle_type,
                    city_zone,
                    festival_period,
                    predicted_delivery_time_min,
                    model_name,
                    model_version,
                    request_data

                )
                VALUES (
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s
                )
                RETURNING id;
            """

            cursor.execute(
                query,
                (
                    request.rider_id,
                    request.restaurant_id,
                    request.order_timestamp,
                    request.distance_km,
                    request.rider_rating,
                    request.active_orders,
                    request.weather,
                    request.traffic_level,
                    request.vehicle_type,
                    request.city_zone,
                    request.festival_period,
                    prediction,
                    model_name,
                    model_version,
                    Json(request_data)
                )
            )

            prediction_id = cursor.fetchone()[0]

            connection.commit()

            return prediction_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# --------------------------------------------------
# Retrieve Prediction History
# --------------------------------------------------

def get_prediction_history(limit=50):

    connection = get_db_connection()

    try:
        with connection.cursor(cursor_factory=RealDictCursor) as cursor:

            cursor.execute(
                """
                SELECT
                    id,
                    rider_id,
                    restaurant_id,
                    order_timestamp,
                    distance_km,
                    predicted_delivery_time_min,
                    model_name,
                    model_version,
                    created_at

                FROM public.prediction_history

                ORDER BY created_at DESC

                LIMIT %s;
                """,
                (limit,)
            )

            return cursor.fetchall()

    finally:
        connection.close()


# --------------------------------------------------
# Prediction Analytics
# --------------------------------------------------

def get_prediction_analytics():

    connection = get_db_connection()

    try:
        with connection.cursor(cursor_factory=RealDictCursor) as cursor:

            # 1. Overall Statistics

            cursor.execute("""
                SELECT
                    COUNT(*) AS total_predictions,
                    ROUND(
                        AVG(predicted_delivery_time_min)::numeric, 2
                    ) AS average_delivery_time,
                    ROUND(
                        MIN(predicted_delivery_time_min)::numeric, 2
                    ) AS minimum_delivery_time,
                    ROUND(
                        MAX(predicted_delivery_time_min)::numeric, 2
                    ) AS maximum_delivery_time,
                    ROUND(
                        AVG(distance_km)::numeric, 2
                    ) AS average_distance

                FROM public.prediction_history;
            """)

            summary = cursor.fetchone()

            # 2. Daily Prediction Trends (Last 7 Days)

            cursor.execute("""
                SELECT
                    DATE(created_at) AS prediction_date,
                    COUNT(*) AS total_predictions,
                    ROUND(
                        AVG(predicted_delivery_time_min)::numeric, 2
                    ) AS average_delivery_time

                FROM public.prediction_history

                WHERE created_at >= CURRENT_DATE - INTERVAL '6 days'

                GROUP BY DATE(created_at)

                ORDER BY prediction_date ASC;
            """)

            daily_trends = cursor.fetchall()

            # 3. Vehicle Type Analysis

            cursor.execute("""
                SELECT
                    vehicle_type,
                    COUNT(*) AS total_predictions,
                    ROUND(
                        AVG(predicted_delivery_time_min)::numeric, 2
                    ) AS average_delivery_time

                FROM public.prediction_history

                WHERE vehicle_type IS NOT NULL

                GROUP BY vehicle_type

                ORDER BY total_predictions DESC;
            """)

            vehicle_breakdown = cursor.fetchall()

            # 4. Distance-Based Prediction Analysis

            cursor.execute("""
                SELECT
                    CASE
                        WHEN distance_km <= 2 THEN '0-2 km'
                        WHEN distance_km <= 5 THEN '2-5 km'
                        WHEN distance_km <= 10 THEN '5-10 km'
                        ELSE '10+ km'
                    END AS distance_range,

                    COUNT(*) AS total_predictions,

                    ROUND(
                        AVG(predicted_delivery_time_min)::numeric, 2
                    ) AS average_delivery_time

                FROM public.prediction_history

                WHERE distance_km IS NOT NULL

                GROUP BY
                    CASE
                        WHEN distance_km <= 2 THEN '0-2 km'
                        WHEN distance_km <= 5 THEN '2-5 km'
                        WHEN distance_km <= 10 THEN '5-10 km'
                        ELSE '10+ km'
                    END

                ORDER BY MIN(distance_km) ASC;
            """)

            distance_breakdown = cursor.fetchall()

            # 5. Traffic Level Comparison

            cursor.execute("""
                SELECT
                    traffic_level,
                    COUNT(*) AS total_predictions,
                    ROUND(
                        AVG(predicted_delivery_time_min)::numeric, 2
                    ) AS average_delivery_time

                FROM public.prediction_history

                WHERE traffic_level IS NOT NULL

                GROUP BY traffic_level

                ORDER BY
                    CASE LOWER(traffic_level)
                        WHEN 'low' THEN 1
                        WHEN 'medium' THEN 2
                        WHEN 'high' THEN 3
                        ELSE 4
                    END;
            """)

            traffic_breakdown = cursor.fetchall()

            # 6. Festival vs Non-Festival Comparison

            cursor.execute("""
                SELECT
                    CASE
                        WHEN festival_period = 1 THEN 'Festival'
                        WHEN festival_period = 0 THEN 'Non-Festival'
                        ELSE 'Unknown'
                    END AS festival_category,

                    COUNT(*) AS total_predictions,

                    ROUND(
                        AVG(predicted_delivery_time_min)::numeric, 2
                    ) AS average_delivery_time

                FROM public.prediction_history

                GROUP BY festival_period

                ORDER BY festival_period ASC NULLS LAST;
            """)

            festival_breakdown = cursor.fetchall()

            return {
                "summary": dict(summary),

                "daily_trends": [
                    dict(row) for row in daily_trends
                ],

                "vehicle_breakdown": [
                    dict(row) for row in vehicle_breakdown
                ],

                "distance_breakdown": [
                    dict(row) for row in distance_breakdown
                ],

                "traffic_breakdown": [
                    dict(row) for row in traffic_breakdown
                ],

                "festival_breakdown": [
                    dict(row) for row in festival_breakdown
                ]
            }

    finally:
        connection.close()
