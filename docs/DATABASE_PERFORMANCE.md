
# Database Performance Analysis

## Dataset

- Database: PostgreSQL 16
- Table: delivery_orders
- Training records: 350,000

## Indexes Evaluated

1. idx_delivery_rider_completed
2. idx_delivery_restaurant_prep_completed

## Benchmark Results

| Query | With Index (ms) | Without Index (ms) | Improvement |
|---|---:|---:|---:|
| Rider lookup | 5.809 | 46.915 | 87.62% |
| Restaurant lookup | 9.623 | 33.895 | 71.61% |

## Query Plan Observations

### Rider lookup

With index:
- Index Scan
- Uses idx_delivery_rider_completed

Without index:
- Parallel Sequential Scan
- Sort
- Gather Merge

### Restaurant lookup

With index:
- Index Scan
- Uses idx_delivery_restaurant_prep_completed

Without index:
- Parallel Sequential Scan
- Top-N heapsort
- Gather Merge

## Conclusion

Both composite indexes substantially reduced the
observed execution times for historical lookups.

The indexes allow PostgreSQL to retrieve the latest
records for a rider or restaurant without scanning
and sorting the entire table.

Note: Results represent individual measured executions.
Repeated warm-cache and cold-cache benchmarks are
needed for more robust performance conclusions.
