
import os
import heapq
from pathlib import Path
from collections import defaultdict
from itertools import count

import joblib
import numpy as np
import pandas as pd
import psycopg2

from dotenv import load_dotenv
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


# ============================================================
# 1. PATHS AND CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

TEST_PATH = (
    BASE_DIR / "data" / "processed" / "sealed_test.csv"
)

MODEL_PATH = (
    BASE_DIR / "models" / "xgboost_sql_enhanced_v2.pkl"
)

RESULT_DIR = (
    BASE_DIR / "data" / "processed" / "results"
)

RESULT_DIR.mkdir(parents=True, exist_ok=True)

PREDICTION_PATH = RESULT_DIR / "festival_test_predictions.csv"
METRICS_PATH = RESULT_DIR / "festival_shift_metrics.csv"

load_dotenv(BASE_DIR / ".env", override=True)


# ============================================================
# 2. MODEL FEATURES
# ============================================================

NUMERIC_FEATURES = [
    "distance_km",
    "rider_rating",
    "active_orders",
    "festival_period",
    "order_hour",
    "day_of_week",
    "month",
    "previous_20_delivery_avg",
    "previous_delivery_count",
    "previous_20_prep_avg",
    "previous_prep_count"
]

CATEGORICAL_FEATURES = [
    "weather",
    "traffic_level",
    "vehicle_type",
    "city_zone"
]

MODEL_FEATURES = (
    NUMERIC_FEATURES + CATEGORICAL_FEATURES
)

TARGET = "actual_delivery_time_min"


# ============================================================
# 3. DATABASE CONNECTION
# ============================================================

def get_db_connection():

    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


# ============================================================
# 4. LOAD INITIAL HISTORICAL EVENTS
# ============================================================

def load_initial_history():

    print("\nLoading training + validation history...")

    connection = get_db_connection()

    try:

        history = pd.read_sql_query(
            """
            SELECT
                rider_id,
                restaurant_id,
                actual_delivery_time_min,
                prep_time_min,
                delivery_completed_at,
                prep_completed_at
            FROM public.order_history_all;
            """,
            connection
        )

    finally:

        connection.close()

    event_queue = []

    event_counter = count()

    # --------------------------------------------------------
    # DELIVERY COMPLETION EVENTS
    # --------------------------------------------------------

    delivery_rows = history.dropna(
        subset=[
            "rider_id",
            "actual_delivery_time_min",
            "delivery_completed_at"
        ]
    )

    for row in delivery_rows.itertuples(index=False):

        heapq.heappush(
            event_queue,
            (
                row.delivery_completed_at,
                next(event_counter),
                "delivery",
                int(row.rider_id),
                float(row.actual_delivery_time_min)
            )
        )

    # --------------------------------------------------------
    # PREPARATION COMPLETION EVENTS
    # --------------------------------------------------------

    prep_rows = history.dropna(
        subset=[
            "restaurant_id",
            "prep_time_min",
            "prep_completed_at"
        ]
    )

    for row in prep_rows.itertuples(index=False):

        heapq.heappush(
            event_queue,
            (
                row.prep_completed_at,
                next(event_counter),
                "prep",
                int(row.restaurant_id),
                float(row.prep_time_min)
            )
        )

    print("Initial historical records:", len(history))
    print("Delivery events:", len(delivery_rows))
    print("Preparation events:", len(prep_rows))
    print("Total queued events:", len(event_queue))

    return event_queue


# ============================================================
# 5. GENERATE CHRONOLOGICAL TEST FEATURES
# ============================================================

def generate_test_features(test_df):

    # Initial events are queued, not immediately activated.
    event_queue = load_initial_history()

    rider_history = defaultdict(list)

    restaurant_history = defaultdict(list)

    event_counter = count()

    feature_rows = []

    total_rows = len(test_df)

    print("\nGenerating chronological test features...")

    for index, row in enumerate(
        test_df.itertuples(index=False),
        start=1
    ):

        order_time = row.order_timestamp

        # ----------------------------------------------------
        # A. ACTIVATE ONLY COMPLETED EVENTS
        # ----------------------------------------------------

        while (
            event_queue
            and event_queue[0][0] < order_time
        ):

            (
                completion_time,
                _,
                event_type,
                entity_id,
                value
            ) = heapq.heappop(event_queue)

            if event_type == "delivery":

                rider_history[entity_id].append(value)

            elif event_type == "prep":

                restaurant_history[entity_id].append(value)

        # ----------------------------------------------------
        # B. GET PREVIOUS 20 RIDER DELIVERIES
        # ----------------------------------------------------

        rider_id = int(row.rider_id)

        restaurant_id = int(row.restaurant_id)

        previous_deliveries = (
            rider_history[rider_id][-20:]
        )

        previous_preparations = (
            restaurant_history[restaurant_id][-20:]
        )

        delivery_avg = (
            float(np.mean(previous_deliveries))
            if previous_deliveries
            else np.nan
        )

        prep_avg = (
            float(np.mean(previous_preparations))
            if previous_preparations
            else np.nan
        )

        # ----------------------------------------------------
        # C. CREATE MODEL FEATURES
        # ----------------------------------------------------

        features = {

            "distance_km": row.distance_km,

            "weather": row.weather,

            "traffic_level": row.traffic_level,

            "rider_rating": row.rider_rating,

            "active_orders": row.active_orders,

            "vehicle_type": row.vehicle_type,

            "city_zone": row.city_zone,

            "festival_period": row.festival_period,

            "order_hour": order_time.hour,

            "day_of_week": order_time.day_of_week,

            "month": order_time.month,

            "previous_20_delivery_avg": delivery_avg,

            "previous_delivery_count": len(
                previous_deliveries
            ),

            "previous_20_prep_avg": prep_avg,

            "previous_prep_count": len(
                previous_preparations
            )
        }

        feature_rows.append(features)

        # ----------------------------------------------------
        # D. SCHEDULE PREPARATION COMPLETION
        # ----------------------------------------------------

        if pd.notna(row.prep_time_min):

            prep_completion = (
                order_time
                + pd.to_timedelta(
                    float(row.prep_time_min),
                    unit="m"
                )
            )

            heapq.heappush(
                event_queue,
                (
                    prep_completion,
                    next(event_counter),
                    "prep",
                    restaurant_id,
                    float(row.prep_time_min)
                )
            )

        # ----------------------------------------------------
        # E. SCHEDULE DELIVERY COMPLETION
        # ----------------------------------------------------

        if pd.notna(row.actual_delivery_time_min):

            delivery_completion = (
                order_time
                + pd.to_timedelta(
                    float(row.actual_delivery_time_min),
                    unit="m"
                )
            )

            heapq.heappush(
                event_queue,
                (
                    delivery_completion,
                    next(event_counter),
                    "delivery",
                    rider_id,
                    float(row.actual_delivery_time_min)
                )
            )

        # ----------------------------------------------------
        # F. PROGRESS
        # ----------------------------------------------------

        if index % 10000 == 0:

            print(
                f"Processed {index:,}/{total_rows:,} "
                f"test orders"
            )

    feature_df = pd.DataFrame(feature_rows)

    print("\nHistorical feature generation completed.")

    return feature_df


# ============================================================
# 6. FESTIVAL SHIFT GROUPS
# ============================================================

def assign_evaluation_groups(test_df):

    dates = test_df["order_timestamp"]

    year = dates.dt.year

    month = dates.dt.month

    day = dates.dt.day

    festival_shift = (

        (test_df["festival_period"] == 1)

        & (year == 2026)

        & (
            ((month == 10) & (day >= 18))
            | (month == 11)
            | ((month == 12) & (day >= 20))
        )
    )

    groups = np.select(
        [
            festival_shift,
            test_df["festival_period"].eq(1)
        ],
        [
            "strong_festival_shift",
            "ordinary_festival"
        ],
        default="normal"
    )

    return groups


# ============================================================
# 7. EVALUATION METRICS
# ============================================================

def calculate_metrics(actual, predicted):

    mae = mean_absolute_error(
        actual,
        predicted
    )

    rmse = np.sqrt(
        mean_squared_error(
            actual,
            predicted
        )
    )

    r2 = r2_score(
        actual,
        predicted
    )

    return {
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2
    }


# ============================================================
# 8. MAIN EVALUATION
# ============================================================

def main():

    print("=" * 65)
    print("FESTIVAL DISTRIBUTION SHIFT EVALUATION")
    print("=" * 65)

    # --------------------------------------------------------
    # A. CHECK FILES
    # --------------------------------------------------------

    if not TEST_PATH.exists():

        raise FileNotFoundError(
            f"Test dataset not found: {TEST_PATH}"
        )

    if not MODEL_PATH.exists():

        raise FileNotFoundError(
            f"Model not found: {MODEL_PATH}"
        )

    # --------------------------------------------------------
    # B. LOAD SEALED TEST DATA
    # --------------------------------------------------------

    test_df = pd.read_csv(TEST_PATH)

    test_df["order_timestamp"] = pd.to_datetime(
        test_df["order_timestamp"]
    )

    required_columns = [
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
        TARGET
    ]

    missing_columns = [
        col
        for col in required_columns
        if col not in test_df.columns
    ]

    if missing_columns:

        raise ValueError(
            f"Missing test columns: {missing_columns}"
        )

    test_df = test_df.sort_values(
        ["order_timestamp", "order_id"]
    ).reset_index(drop=True)

    print("\nSealed test records:", f"{len(test_df):,}")

    print(
        "Test period:",
        test_df["order_timestamp"].min(),
        "to",
        test_df["order_timestamp"].max()
    )

    # --------------------------------------------------------
    # C. GENERATE HISTORICAL FEATURES
    # --------------------------------------------------------

    feature_df = generate_test_features(test_df)

    # --------------------------------------------------------
    # D. VALIDATE AND ORDER FEATURE COLUMNS
    # --------------------------------------------------------

    missing_features = (
        set(MODEL_FEATURES) - set(feature_df.columns)
    )

    extra_features = (
        set(feature_df.columns) - set(MODEL_FEATURES)
    )

    if missing_features or extra_features:

        raise ValueError(
            f"Missing features: {missing_features}\n"
            f"Unexpected features: {extra_features}"
        )

    # Reorder columns to match the training pipeline.
    feature_df = feature_df[MODEL_FEATURES]

    print("\nFeature validation successful!")

    print(
        "Number of model features:",
        len(MODEL_FEATURES)
    )

    # --------------------------------------------------------
    # E. LOAD MODEL
    # --------------------------------------------------------

    print("\nLoading enhanced XGBoost model...")

    model = joblib.load(MODEL_PATH)

    # --------------------------------------------------------
    # F. GENERATE PREDICTIONS
    # --------------------------------------------------------

    print("\nGenerating predictions...")

    X_test = feature_df[MODEL_FEATURES]

    predictions = model.predict(X_test)

    actual = test_df[TARGET].to_numpy()

    # --------------------------------------------------------
    # G. ASSIGN FESTIVAL GROUPS
    # --------------------------------------------------------

    evaluation_groups = assign_evaluation_groups(
        test_df
    )

    results_df = pd.DataFrame({

        "order_id": test_df["order_id"],

        "order_timestamp": test_df["order_timestamp"],

        "festival_period": test_df["festival_period"],

        "evaluation_group": evaluation_groups,

        "actual_delivery_time_min": actual,

        "predicted_delivery_time_min": predictions
    })

    results_df["absolute_error"] = np.abs(
        actual - predictions
    )

    # --------------------------------------------------------
    # H. CALCULATE METRICS
    # --------------------------------------------------------

    metrics = []

    groups = [
        "overall",
        "normal",
        "ordinary_festival",
        "strong_festival_shift"
    ]

    for group in groups:

        if group == "overall":

            subset = results_df

        else:

            subset = results_df[
                results_df["evaluation_group"] == group
            ]

        if len(subset) < 2:

            print(
                f"\nSkipping {group}: "
                f"only {len(subset)} records."
            )

            continue

        scores = calculate_metrics(
            subset["actual_delivery_time_min"],
            subset["predicted_delivery_time_min"]
        )

        metrics.append({

            "evaluation_group": group,

            "records": len(subset),

            **scores
        })

    metrics_df = pd.DataFrame(metrics)

    # --------------------------------------------------------
    # I. SAVE PREDICTIONS
    # --------------------------------------------------------

    results_df.to_csv(
        PREDICTION_PATH,
        index=False
    )

    # --------------------------------------------------------
    # J. SAVE METRICS
    # --------------------------------------------------------

    metrics_df.to_csv(
        METRICS_PATH,
        index=False
    )

    # --------------------------------------------------------
    # K. PRINT RESULTS
    # --------------------------------------------------------

    print("\n" + "=" * 65)
    print("FINAL FESTIVAL EVALUATION RESULTS")
    print("=" * 65)

    print(
        metrics_df.to_string(
            index=False,
            float_format=lambda x: f"{x:.4f}"
        )
    )

    print("\nSaved predictions:", PREDICTION_PATH)

    print("Saved metrics:", METRICS_PATH)

    print("\nFestival evaluation completed!")


# ============================================================
# 9. EXECUTION
# ============================================================

if __name__ == "__main__":

    main()
