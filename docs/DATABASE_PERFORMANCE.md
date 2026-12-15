# Database Performance Analysis

## 1. Benchmark design

- Database: PostgreSQL 16
- Benchmark table: `public.delivery_benchmark`
- Required size: 500,000 rows
- Source: full seeded synthetic dataset from `scripts/generate_data.py`
- Purpose: compare the historical lookup query plans before and after adding two composite B-tree indexes.
- Isolation: this table is benchmark-only. It is not read by model training, API serving, SQL feature generation or sealed-test replay.

Completion timestamps in this benchmark are synthetic:
- `delivery_completed_at = order_timestamp + actual_delivery_time_min`
- `prep_completed_at = order_timestamp + prep_time_min`

The preparation timestamp assumes preparation starts when the order is placed. This is a dataset assumption, not an observed operational event.

## 2. Reproduce the benchmark

Start the Compose database and configure the root `.env` file as described in the README. Generate the raw 500K dataset if it does not already exist:

```bash
python scripts/generate_data.py
```

Run:

```bash
python scripts/benchmark_database_500k.py
```

The script:
1. Verifies the source contains exactly 500,000 rows.
2. Rebuilds the isolated `delivery_benchmark` table.
3. Drops only the two benchmark indexes before the baseline run.
4. Runs each lookup once as warm-up and records three `EXPLAIN (ANALYZE, BUFFERS, VERBOSE)` executions.
5. Creates the two composite indexes and runs `ANALYZE`.
6. Repeats the same queries and saves the actual output to `docs/benchmark_500k_explain_analyze.txt`.

The script does not write to `delivery_orders`, `validation_orders` or `order_history_all`.

## 3. Indexes evaluated

| Index | Columns | Access pattern |
|---|---|---|
| `idx_benchmark_rider_completed` | `(rider_id, delivery_completed_at DESC)` | Latest completed deliveries for a rider |
| `idx_benchmark_restaurant_prep_completed` | `(restaurant_id, prep_completed_at DESC)` | Latest completed preparations for a restaurant |

The leading column supports equality filtering by rider or restaurant. The descending completion timestamp matches the requested latest-event ordering.

## 4. 500K-row results

**Pending execution.** No 500K-row benchmark timing or query plan is claimed until the script has been run against PostgreSQL.

| Query | Before indexes | After indexes |
|---|---:|---:|
| Latest 20 rider deliveries | Pending | Pending |
| Latest 20 restaurant preparations | Pending | Pending |

After execution, inspect and commit `docs/benchmark_500k_explain_analyze.txt`. Use the actual `Execution Time`, scan type, sort operations, and buffer statistics from the output to complete this table and the analysis.

### Before indexes

```text
Pending benchmark execution.
```

### After indexes

```text
Pending benchmark execution.
```

## 5. Earlier 350K-row measurements

An earlier experiment on `delivery_orders`, containing 350,000 training records, observed the following single-run timings:

| Query | With index | Without index |
|---|---:|---:|
| Rider lookup | 5.809 ms | 46.915 ms |
| Restaurant lookup | 9.623 ms | 33.895 ms |

These historical results are included for context only. They are not 500K-row benchmark results and must not be described as such.

Repeated measurements can vary with cache state, database load, PostgreSQL settings, and the selected entity. The new benchmark records three measured executions per query after a warm-up so the observed plans and timing variation can be reviewed.

## 6. Why these indexes

The two query patterns filter on one entity identifier and request the newest completion events. Composite B-tree indexes with the entity identifier first and completion timestamp descending match those access patterns.

The actual planner choice must be confirmed from the captured plans. PostgreSQL may legitimately choose a sequential scan for some distributions or cache conditions; the benchmark should report what the database actually does rather than assume an index scan.
