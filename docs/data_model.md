# Database Design and Data Model

## 1. Overview

PostgreSQL is used to store food delivery orders and historical operational events required for SQL-based feature engineering.

The database is named `food_delivery_db`.

The main database objects are:

- `delivery_orders`
- `validation_orders`
- `order_history_all`
- `delivery_features_v2`
- `validation_features_v2`
- `delivery_benchmark`

## 2. Table Descriptions

### 2.1 delivery_orders

Stores the 350,000 training records.

| Column | Data Type | Description |
|---|---|---|
| order_id | BIGINT | Unique order identifier and primary key |
| order_timestamp | TIMESTAMP | Order placement timestamp |
| festival_period | SMALLINT | Festival indicator (0 or 1) |
| distance_km | NUMERIC(6,2) | Restaurant-to-customer distance |
| weather | VARCHAR(20) | Weather condition |
| traffic_level | VARCHAR(20) | Traffic category |
| prep_time_min | NUMERIC(6,2) | Actual preparation duration |
| rider_rating | NUMERIC(3,2) | Rider rating |
| active_orders | SMALLINT | Rider's active order count |
| vehicle_type | VARCHAR(20) | Delivery vehicle |
| city_zone | VARCHAR(20) | Delivery zone |
| restaurant_id | BIGINT | Restaurant identifier |
| rider_id | BIGINT | Rider identifier |
| actual_delivery_time_min | NUMERIC(7,2) | Actual delivery duration |
| delivery_completed_at | TIMESTAMP | Synthetic delivery completion timestamp |
| prep_completed_at | TIMESTAMP | Synthetic preparation completion timestamp |

### 2.2 validation_orders

Stores 75,000 validation records.

It contains the original order attributes and target, along with synthetic delivery and preparation completion timestamps used for historical feature generation.

### 2.3 order_history_all

Stores historical delivery and preparation events from training and validation data.

It contains:

| Column | Description |
|---|---|
| rider_id | Rider identifier |
| restaurant_id | Restaurant identifier |
| actual_delivery_time_min | Historical delivery duration |
| prep_time_min | Historical preparation duration |
| delivery_completed_at | Synthetic delivery completion timestamp |
| prep_completed_at | Synthetic preparation completion timestamp |

This table contains 425,000 historical records.

It supports historical feature queries for training and validation feature generation.

### 2.4 delivery_features_v2

Stores training feature records generated through SQL historical lookups.

The exported training feature CSV contains the order-time inputs, four historical features and the prediction target.

### 2.5 validation_features_v2

Stores validation feature records generated using historical event lookups.

The exported validation feature CSV contains the same 15 columns as the training feature CSV.

### 2.6 delivery_benchmark

A separate 500,000-row table populated by `scripts/benchmark_database_500k.py` for index and query-plan experiments.

It is not used for machine learning training, API features or sealed-test evaluation. Its timings must be generated on the actual PostgreSQL instance and are recorded in `docs/benchmark_500k_explain_analyze.txt`.

## 3. Data Constraints

The main order table includes the following constraints:

- `order_id` is the primary key.
- `order_timestamp` cannot be NULL.
- `festival_period` must be either 0 or 1.
- `distance_km` must be non-negative when provided.
- `prep_time_min` must be non-negative when provided.
- `rider_rating` must be between 0 and 5 when provided.
- `active_orders` must be non-negative when provided.
- `actual_delivery_time_min` must be positive when provided.

Some feature columns permit NULL values because the synthetic dataset includes missing observations.

## 4. Index Design

The following indexes support historical feature retrieval.

| Index | Columns | Purpose |
|---|---|---|
| `delivery_orders_pkey` | order_id | Unique order lookup |
| `idx_delivery_order_timestamp` | order_timestamp | Timestamp filtering |
| `idx_delivery_rider_completed` | rider_id, delivery_completed_at DESC | Rider delivery history |
| `idx_delivery_restaurant_prep_completed` | restaurant_id, prep_completed_at DESC | Restaurant preparation history |
| `idx_history_restaurant_prep` | restaurant_id, prep_completed_at DESC | Historical restaurant lookup |
| `idx_history_rider_completed` | rider_id, delivery_completed_at DESC | Historical rider lookup |

Indexes are evaluated using PostgreSQL `EXPLAIN ANALYZE`.

## 5. Historical Feature Query Logic

Historical events are selected using strict timestamp conditions:

- Rider delivery completion must be earlier than the current order timestamp.
- Restaurant preparation completion must be earlier than the current order timestamp.

The queries retrieve up to the latest 20 eligible historical events.

The historical features are:

- Previous 20 delivery average.
- Previous delivery count.
- Previous 20 preparation average.
- Previous preparation count.

This ensures that incomplete or future events are not included in the historical feature calculations.

## 6. Synthetic Timestamp Assumptions

The dataset does not contain observed operational completion timestamps.

Instead, timestamps are derived using:

**Delivery completion:**

`order_timestamp + actual_delivery_time_min`

**Preparation completion:**

`order_timestamp + prep_time_min`

The preparation calculation assumes preparation starts at order placement.

These timestamps are synthetic approximations and should not be interpreted as real operational event logs.

## 7. Database Performance

Index performance was evaluated using PostgreSQL query execution plans.

Observed results:

| Query | With Indexes | Without Indexes |
|---|---:|---:|
| Rider history | 5.809 ms | 46.915 ms |
| Restaurant history | 9.623 ms | 33.895 ms |

These are individual observed runs and may vary with database cache state and system load.

## 8. Data Integrity and Leakage Prevention

- Unique order identifiers prevent duplicate primary-key records.
- Check constraints enforce valid numeric ranges.
- Historical features use completion timestamps strictly earlier than the current order.
- Validation data is separate from training data.
- The sealed test set is not loaded into the model-training workflow.
- Benchmark-only records are not used for model evaluation.

## 9. Limitations

- The database contains synthetic records.
- Completion timestamps are derived rather than observed.
- Rider and restaurant identifiers do not represent persistent real-world assignment patterns.
- Historical feature quality depends on the synthetic event-time assumptions.

## 10. Data-layer adaptation\n\nThe schema stores synthetic `delivery_completed_at` and `prep_completed_at` event timestamps in addition to the original order attributes. The loading scripts populate these fields from the documented synthetic timing assumptions. Composite indexes support a new access pattern: retrieve the latest completed events for a rider or restaurant ordered by completion time. The benchmark-only copy allows this access pattern to be evaluated at 500,000 rows without changing the production feature source.\n\n## 11. Reproducible schema and loading

The initial schema is in `sql/schema.sql` and is mounted into the Compose PostgreSQL container during first-time database initialization.

The loading workflow is:

1. `scripts/load_database.py` loads the 350,000 training orders and derives synthetic completion timestamps.
2. `scripts/load_validation_database.py` loads the 75,000 validation orders and derives the same timestamp fields.
3. `scripts/build_order_history.py` rebuilds `order_history_all` from training and validation only, verifying 425,000 unique order IDs.
4. `scripts/benchmark_database_500k.py` loads all 500,000 raw rows into the isolated benchmark table.

The sealed test CSV is intentionally not loaded into `order_history_all`.
