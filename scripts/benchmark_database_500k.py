"""Populate and benchmark a separate 500K-row PostgreSQL table.

This table is for query-plan experiments only. It is never a model feature source.
Run from the repository root after applying sql/schema.sql and generating raw data.
"""
import os
from io import StringIO
from pathlib import Path

import pandas as pd
import psycopg2
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "raw" / "food_delivery_orders.csv"
OUTPUT_PATH = ROOT / "docs" / "benchmark_500k_explain_analyze.txt"
COLUMNS = [
    "order_id", "order_timestamp", "festival_period", "distance_km",
    "weather", "traffic_level", "prep_time_min", "rider_rating",
    "active_orders", "vehicle_type", "city_zone", "restaurant_id",
    "rider_id", "actual_delivery_time_min", "delivery_completed_at",
    "prep_completed_at",
]


def connect():
    load_dotenv(ROOT / ".env")
    keys = ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD")
    missing = [key for key in keys if not os.getenv(key)]
    if missing:
        raise RuntimeError(f"Missing database environment variables: {missing}")
    return psycopg2.connect(
        host=os.environ["DB_HOST"], port=os.environ["DB_PORT"],
        dbname=os.environ["DB_NAME"], user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )


def run_explains(conn, label, rider_id, restaurant_id, output):
    queries = [
        (
            "Latest 20 completed rider deliveries",
            """EXPLAIN (ANALYZE, BUFFERS, VERBOSE, FORMAT TEXT)
               SELECT actual_delivery_time_min, delivery_completed_at
               FROM public.delivery_benchmark
               WHERE rider_id = %s AND delivery_completed_at IS NOT NULL
               ORDER BY delivery_completed_at DESC LIMIT 20""",
            (rider_id,),
        ),
        (
            "Latest 20 completed restaurant preparations",
            """EXPLAIN (ANALYZE, BUFFERS, VERBOSE, FORMAT TEXT)
               SELECT prep_time_min, prep_completed_at
               FROM public.delivery_benchmark
               WHERE restaurant_id = %s AND prep_completed_at IS NOT NULL
               ORDER BY prep_completed_at DESC LIMIT 20""",
            (restaurant_id,),
        ),
    ]
    output.append(f"\n===== {label} =====")
    with conn.cursor() as cur:
        for title, query, params in queries:
            cur.execute(query, params)  # warm-up
            cur.fetchall()
            output.append(f"\n--- {title} ---")
            for run in range(1, 4):
                cur.execute(query, params)
                output.append(f"\nRun {run}:")
                output.extend(row[0] for row in cur.fetchall())


def main():
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"{CSV_PATH} not found. Run scripts/generate_data.py first.")
    df = pd.read_csv(CSV_PATH)
    if len(df) != 500_000:
        raise ValueError(f"Expected 500,000 rows; found {len(df):,}.")

    df["order_timestamp"] = pd.to_datetime(df["order_timestamp"])
    df["delivery_completed_at"] = (
        df["order_timestamp"]
        + pd.to_timedelta(df["actual_delivery_time_min"], unit="m")
    )
    df["prep_completed_at"] = (
        df["order_timestamp"]
        + pd.to_timedelta(df["prep_time_min"], unit="m")
    )

    buf = StringIO()
    df[COLUMNS].to_csv(
        buf, index=False, header=False, na_rep="\\N",
        date_format="%Y-%m-%d %H:%M:%S.%f",
    )
    buf.seek(0)

    conn = connect()
    output = [
        "500K-row isolated PostgreSQL benchmark",
        "Source: data/raw/food_delivery_orders.csv",
        "The benchmark table is not used by serving or model evaluation.",
    ]
    try:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE public.delivery_benchmark;")
            cur.execute("DROP INDEX IF EXISTS public.idx_benchmark_rider_completed;")
            cur.execute("DROP INDEX IF EXISTS public.idx_benchmark_restaurant_prep_completed;")
            cur.copy_expert(
                """COPY public.delivery_benchmark (
                    order_id, order_timestamp, festival_period, distance_km,
                    weather, traffic_level, prep_time_min, rider_rating,
                    active_orders, vehicle_type, city_zone, restaurant_id,
                    rider_id, actual_delivery_time_min, delivery_completed_at,
                    prep_completed_at
                ) FROM STDIN WITH (FORMAT CSV, NULL '\\N')""",
                buf,
            )
            cur.execute("ANALYZE public.delivery_benchmark;")
            cur.execute("SELECT COUNT(*) FROM public.delivery_benchmark;")
            rows = cur.fetchone()[0]
            if rows != 500_000:
                raise RuntimeError(f"Expected 500,000 rows; loaded {rows:,}.")
            cur.execute("""
                SELECT rider_id FROM public.delivery_benchmark
                GROUP BY rider_id ORDER BY COUNT(*) DESC LIMIT 1;
            """)
            rider_id = cur.fetchone()[0]
            cur.execute("""
                SELECT restaurant_id FROM public.delivery_benchmark
                GROUP BY restaurant_id ORDER BY COUNT(*) DESC LIMIT 1;
            """)
            restaurant_id = cur.fetchone()[0]

        output.append(f"Verified row count: {rows:,}")
        output.append(f"Most frequent rider_id: {rider_id}")
        output.append(f"Most frequent restaurant_id: {restaurant_id}")
        run_explains(conn, "BEFORE COMPOSITE INDEXES", rider_id, restaurant_id, output)

        with conn.cursor() as cur:
            cur.execute("""
                CREATE INDEX idx_benchmark_rider_completed
                ON public.delivery_benchmark (rider_id, delivery_completed_at DESC);
                CREATE INDEX idx_benchmark_restaurant_prep_completed
                ON public.delivery_benchmark (restaurant_id, prep_completed_at DESC);
                ANALYZE public.delivery_benchmark;
            """)
        conn.commit()
        run_explains(conn, "AFTER COMPOSITE INDEXES", rider_id, restaurant_id, output)

        OUTPUT_PATH.write_text("\n".join(output) + "\n", encoding="utf-8")
        print(f"Benchmark complete. Output: {OUTPUT_PATH}")
        print("Review the output before committing it to Git.")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
