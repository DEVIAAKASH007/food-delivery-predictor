# Data Documentation

## 1. Dataset Overview

This project uses a synthetically generated food delivery dataset containing **500,000 orders**.

The dataset was created using NumPy and Pandas to simulate food delivery operations across different dates, weather conditions, traffic levels, rider workloads, vehicles and city zones.

No real customer, rider or company data is used.

| Property | Value |
|---|---|
| Dataset | Food Delivery Orders |
| Total Records | 500,000 |
| Total Columns | 14 |
| Data Type | Synthetic |
| Generation Period | January 1, 2025 – December 31, 2026 |
| Random Seed | 42 |
| Generation Library | NumPy, Pandas |
| Target Variable | `actual_delivery_time_min` |
| Output Format | CSV |

**Source:** Generated using `scripts/generate_data.py`.

The random seed is set to 42 using `np.random.default_rng(42)` to make the data generation reproducible.

## 2. Dataset Features

The dataset contains 14 columns.

| Column | Data Type | Description |
|---|---|---|
| `order_id` | Integer | Unique order identifier |
| `order_timestamp` | Datetime | Timestamp when the order was placed |
| `festival_period` | Integer | Indicates whether the order falls within a defined festival period (0 or 1) |
| `distance_km` | Float | Restaurant-to-customer distance in kilometers |
| `weather` | Categorical | Weather condition |
| `traffic_level` | Categorical | Traffic condition |
| `prep_time_min` | Float | Restaurant preparation duration in minutes |
| `rider_rating` | Float | Delivery rider rating |
| `active_orders` | Integer | Number of active orders assigned to the rider |
| `vehicle_type` | Categorical | Delivery vehicle |
| `city_zone` | Categorical | Customer delivery zone |
| `restaurant_id` | Integer | Restaurant identifier |
| `rider_id` | Integer | Rider identifier |
| `actual_delivery_time_min` | Float | Actual delivery duration in minutes (target) |

## 3. Data Generation Methodology

The dataset is generated using seeded random distributions and manually defined relationships between delivery conditions and delivery time.

### 3.1 Order Timestamps

- Start date: January 1, 2025.
- End date: January 1, 2027 (exclusive).
- Random timestamps are generated uniformly over the specified interval.
- Orders are sorted chronologically using `order_timestamp` and `order_id`.

### 3.2 Distance

Restaurant-to-customer distance is generated using a Gamma distribution:

```python
distance = rng.gamma(
    shape=2.5,
    scale=2.0,
    size=N_ORDERS
)

distance = np.clip(distance, 0.5, 20)
```

The generated distance is restricted to the range of 0.5–20 km and rounded to two decimal places.

### 3.3 Weather

Weather conditions are sampled using the following probabilities:

| Weather | Probability |
|---|---:|
| Clear | 45% |
| Cloudy | 30% |
| Rainy | 20% |
| Stormy | 5% |

Weather multipliers used in delivery-time generation:

| Weather | Multiplier |
|---|---:|
| Clear | 1.00 |
| Cloudy | 1.05 |
| Rainy | 1.25 |
| Stormy | 1.50 |

### 3.4 Traffic

Traffic is generated using a traffic score influenced by:

- Peak hours
- Weekends
- Festival periods
- Additional festival-season distribution shift
- Random noise

The traffic score is calculated as:

```python
traffic_score = (
    0.7 * peak_hour
    + 0.4 * weekend
    + 0.9 * festival
    + 0.9 * festival_shift
    + rng.normal(0, 0.6, N_ORDERS)
)
```

Traffic categories are assigned using thresholds:

| Traffic Score | Traffic Level |
|---|---|
| Below 0.3 | Low |
| 0.3 to below 1.1 | Medium |
| 1.1 or above | High |

Traffic multipliers:

| Traffic | Multiplier |
|---|---:|
| Low | 1.00 |
| Medium | 1.25 |
| High | 1.65 |

### 3.5 Restaurant Preparation Time

Preparation time is generated using a Gamma distribution with additional effects from peak hours and festival periods.

```python
prep_time = (
    rng.gamma(3.0, 4.0, N_ORDERS)
    + 3 * peak_hour
    + 5 * festival
    + 4 * festival_shift
    + rng.normal(0, 2, N_ORDERS)
)
```

Preparation time is clipped to 5–60 minutes and rounded to two decimal places.

### 3.6 Rider Details

**Rider rating**

Generated using a normal distribution:

- Mean: 4.2
- Standard deviation: 0.35
- Minimum: 2.5
- Maximum: 5.0

**Active orders**

Generated using a Poisson distribution:

```python
active_orders = rng.poisson(
    lam=(
        1.0
        + 0.7 * peak_hour
        + 0.8 * festival
        + 1.0 * festival_shift
    ),
    size=N_ORDERS
)
```

The generated values are clipped to the range 0–8.

### 3.7 Vehicle Type

Vehicle types are sampled using the following probabilities:

| Vehicle | Probability | Multiplier |
|---|---:|---:|
| Bike | 40% | 1.00 |
| Scooter | 45% | 1.05 |
| Bicycle | 15% | 1.45 |

### 3.8 City Zone

City zones are generated with the following probabilities:

| Zone | Probability | Multiplier |
|---|---:|---:|
| Central | 30% | 1.15 |
| North | 15% | 1.00 |
| South | 20% | 1.05 |
| East | 15% | 1.10 |
| West | 20% | 1.00 |

### 3.9 Restaurant and Rider IDs

- 1,000 restaurant IDs are generated.
- 5,000 rider IDs are generated.
- Restaurant IDs range from 1 to 1,000.
- Rider IDs range from 1 to 5,000.

IDs are sampled independently for each generated order. They do not represent a simulated rider assignment or restaurant scheduling system.

## 4. Target Variable Generation

The target variable is `actual_delivery_time_min`.

It is generated from several simulated delivery components.

### 4.1 Travel Time

```python
travel_time = (
    distance
    * 3.0
    * traffic_multiplier
    * weather_multiplier
    * vehicle_multiplier
    * zone_multiplier
)
```

### 4.2 Workload Delay

```python
workload_delay = active_orders * 2.0
```

### 4.3 Rider Rating Effect

```python
rider_effect = (4.5 - rider_rating) * 2.0
```

### 4.4 Base Delivery Time

```python
delivery_time = (
    prep_time
    + travel_time
    + workload_delay
    + rider_effect
    + rng.normal(0, 4, N_ORDERS)
)
```

### 4.5 Unexpected Delays

A random 2% of orders receive an additional delay between 10 and 25 minutes.

During the stronger festival-season shift, an additional 10% of orders receive a disruption between 5 and 15 minutes.

Finally, delivery time is clipped to the range of 5–180 minutes and rounded to two decimal places.

These equations define the synthetic target-generation process; they are modelling assumptions rather than empirically estimated relationships.

## 5. Festival Periods and Distribution Shift

The dataset contains predefined festival windows.

| Festival Window | Period |
|---|---|
| March 1–15, 2025 | Festival |
| August 1–15, 2025 | Festival |
| October 18–November 2, 2025 | Festival |
| December 20, 2025–January 4, 2026 | Festival |
| March 1–15, 2026 | Festival |
| August 1–15, 2026 | Festival |
| October 18–November 2, 2026 | Festival |
| December 20–31, 2026 | Festival |

The end dates in the generator are exclusive.

### Strong Festival-Season Distribution Shift

A stronger distribution shift is introduced only during the late-2026 festival windows.

The shifted conditions include:

- Additional traffic score of 0.9.
- Additional preparation time of 4 minutes.
- Additional expected active-order workload of 1.0 in the Poisson rate.
- A 10% probability of an additional disruption between 5 and 15 minutes.

The shift is implemented internally using `festival_shift`.

This flag is not included as a model input. The model receives the `festival_period` indicator and observable delivery conditions such as traffic and workload.

The purpose is to evaluate whether a model trained on earlier data experiences increased prediction error when delivery conditions change.

## 6. Missing Values

Missing values are introduced deliberately to simulate imperfect operational data.

| Column | Missing Probability |
|---|---:|
| `weather` | 1.0% |
| `traffic_level` | 1.0% |
| `rider_rating` | 0.5% |
| `prep_time_min` | 0.5% |

Missing values are introduced independently using the seeded random generator.

The exact missing counts depend on the generated sample.

The machine learning preprocessing pipeline handles missing numeric and categorical values using median and most-frequent imputation, respectively.

## 7. Chronological Train, Validation and Test Split

The dataset is sorted by order timestamp before splitting.

The split is performed using row positions rather than random sampling.

| Dataset | Percentage | Records |
|---|---:|---:|
| Training | 70% | 350,000 |
| Validation | 15% | 75,000 |
| Sealed Test | 15% | 75,000 |
| **Total** | **100%** | **500,000** |

### Dataset Date Ranges

| Dataset | Start | End |
|---|---|---|
| Training | January 1, 2025 | May 27, 2026 |
| Validation | May 27, 2026 | September 13, 2026 |
| Sealed Test | September 13, 2026 | December 31, 2026 |

The exact timestamps are recorded in `data/processed/split_metadata.json`.

The split is deterministic because the source dataset is generated with a fixed seed and sorted chronologically. The `random_seed` field in the metadata records the generation seed; the split itself does not perform random sampling.

### Test Set Protection

The sealed test set is reserved for final evaluation.

- It is not used for model training.
- It is not used for preprocessing fitting.
- It is not used for hyperparameter tuning.
- It is used for final performance evaluation.

The festival distribution-shift evaluation uses this later chronological test period.

## 8. Data Processing and Output Files

The main scripts are:

| Script | Purpose |
|---|---|
| `scripts/generate_data.py` | Generates 500,000 synthetic orders |
| `scripts/create_splits.py` | Creates chronological dataset splits |
| `scripts/eda.py` | Performs exploratory data analysis |
| `scripts/delay_analysis.py` | Analyzes delivery delay patterns |
| `scripts/load_database.py` | Loads records into PostgreSQL |
| `scripts/evaluate_festival_shift.py` | Evaluates performance under festival shift |

Generated files:

```text
data/
├── raw/
│   └── food_delivery_orders.csv
│
├── processed/
│   ├── train.csv
│   ├── validation.csv
│   ├── sealed_test.csv
│   └── split_metadata.json
│
└── predictions/
```

The dataset can be recreated by running the generation and split scripts in order:

```bash
python scripts/generate_data.py
python scripts/create_splits.py
```

## 9. Known Limitations and Biases

1. **Synthetic data:** The dataset is generated from predefined distributions and assumptions rather than actual delivery-platform observations.

2. **Simplified delivery relationships:** Travel time, workload, rider rating, weather and traffic effects are represented using manually specified multipliers and additive terms.

3. **Independent entity assignment:** Rider and restaurant IDs are randomly sampled for each order. Actual rider availability, assignment constraints and restaurant-specific operating patterns are not simulated.

4. **Simplified traffic modelling:** Traffic is generated using peak-hour, weekend and festival indicators with random noise. It does not represent real road-network conditions.

5. **Preparation-time assumptions:** Preparation duration is generated independently for each order, rather than from a detailed restaurant queue simulation.

6. **Synthetic completion timestamps:** Historical feature engineering derives delivery completion as order timestamp plus actual delivery duration, and preparation completion as order timestamp plus preparation duration. This assumes preparation starts at order placement.

7. **Controlled distribution shift:** The late-2026 festival shift is deliberately introduced through predefined changes. It does not represent a measured real-world seasonal shift.

8. **Missing-value assumptions:** Missingness is introduced at fixed probabilities rather than based on real operational data collection patterns.

9. **Generalization:** Good performance on this synthetic dataset does not establish equivalent performance on real food delivery data.

## 10. Reproducibility

To regenerate the dataset:

```bash
python scripts/generate_data.py
python scripts/create_splits.py
```

The fixed NumPy random seed is:

```python
SEED = 42
```

The split strategy is chronological and deterministic for the generated dataset.

The generation script, split script and metadata file provide the basis for reproducing the dataset and its partitions.

---

**Data policy:** This project uses synthetic data only. No real customer, rider, restaurant or company records are included.