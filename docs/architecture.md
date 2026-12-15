# System Architecture

## 1. Overview

The Food Delivery Time Prediction system is an end-to-end machine learning application that predicts delivery duration using order information, operational conditions and historical delivery performance.

The architecture consists of five major layers:

1. Data Generation and Processing
2. PostgreSQL Database
3. Machine Learning
4. Prediction API
5. Containerized Deployment

## 2. Architecture Diagram

```mermaid
flowchart TD
    A[Synthetic Data Generator] --> B[Raw Dataset - 500K Orders]
    B --> C[Chronological Data Split]
    C --> D[Training Data - 350K]
    C --> E[Validation Data - 75K]
    C --> F[Sealed Test Data - 75K]

    D --> G[PostgreSQL]
    E --> G
    G --> H[Historical SQL Feature Engineering]
    H --> I[Feature Export]
    I --> J[XGBoost Training]
    J --> K[Trained Model]
    K --> L[FastAPI Application]

    G --> M[Historical Feature Lookup]
    M --> L

    L --> N[Delivery Time Prediction]
    O[Docker Compose] --> L
```

## 3. Data Generation and Processing Layer

The project generates 500,000 synthetic food delivery orders using a seeded Python data generator.

The dataset contains order timestamps, distance, weather, traffic, preparation duration, rider information, vehicle type, city zone and actual delivery duration.

The generated dataset is sorted chronologically and divided into:

- 350,000 training records
- 75,000 validation records
- 75,000 sealed test records

The sealed test set is reserved for final evaluation.

## 4. Database Layer

PostgreSQL stores training and validation order records and historical event information.

Important tables include:

- `delivery_orders`: Training order records.
- `validation_orders`: Validation order records.
- `order_history_all`: Historical delivery and preparation events.
- `delivery_benchmark`: Separate benchmark table used for database index experiments.

Indexes are created on rider and restaurant completion timestamps to support historical lookups.

## 5. Historical Feature Engineering

Historical features are generated using PostgreSQL LATERAL queries.

For a given order, the system retrieves:

- Average delivery duration across the rider's previous 20 completed deliveries.
- Number of previous completed rider deliveries.
- Average preparation duration across the restaurant's previous 20 completed preparations.
- Number of previous completed restaurant preparations.

Only events with completion timestamps strictly earlier than the current order timestamp are eligible.

The model does not use actual preparation duration as an order-time prediction input.

## 6. Machine Learning Layer

The project uses XGBoost regression for delivery duration prediction.

Two order-time models are compared:

1. XGBoost Baseline
2. XGBoost with SQL Historical Features

The enhanced model is saved as:

`models/xgboost_sql_enhanced_v2.pkl`

The saved artifact includes the preprocessing and prediction pipeline.

SHAP TreeExplainer is used to analyze feature contributions.

## 7. Prediction API Layer

FastAPI exposes the trained model through REST endpoints.

### Endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| `/health` | GET | Health check |
| `/version` | GET | Model name and version |
| `/predict` | POST | Predict delivery duration |

The prediction endpoint:

1. Validates the incoming request.
2. Retrieves historical rider and restaurant features from PostgreSQL.
3. Derives order hour, day of week and month.
4. Builds the model input.
5. Generates the delivery-time prediction.
6. Returns the predicted duration and model metadata.

## 8. Deployment Layer

The application is containerized using Docker.

- Dockerfile defines the Python application environment.
- Docker Compose starts PostgreSQL 16 and the prediction API as separate services.
- PostgreSQL data persists in the named `food_delivery_postgres_data` volume.
- The API waits for the PostgreSQL health check and connects through the Compose service name `postgres` on port `5432`.
- Host-side scripts connect through `localhost:5434` by default to avoid colliding with a separate local PostgreSQL instance.
- The first PostgreSQL initialization mounts and applies `sql/schema.sql`.
- Environment variables provide database connection settings; `.env.example` contains placeholders, not credentials.

The API is exposed on port `8000`.

## 9. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Data Processing | Pandas, NumPy |
| Database | PostgreSQL |
| SQL Feature Engineering | PostgreSQL LATERAL Queries |
| Machine Learning | XGBoost, Scikit-learn |
| Explainability | SHAP |
| API | FastAPI |
| Validation | Pydantic |
| Deployment | Docker, Docker Compose |
| Testing | Pytest |

## 10. Design Considerations

- Chronological splitting prevents random temporal mixing.
- Historical features use completion-time filters to prevent future-event leakage.
- Actual preparation duration is excluded from order-time model inputs.
- API inputs are validated using Pydantic.
- SQL queries use parameterized inputs.
- Database credentials are supplied through environment variables.
- The sealed test dataset is not used for model tuning.

## 11. Limitations

The project uses synthetic data and simplified operational assumptions. Historical completion timestamps are derived from generated durations rather than observed real-world events.

Consequently, the architecture demonstrates an end-to-end prediction workflow, but real-world deployment would require integration with actual restaurant, rider, traffic and delivery event systems.

## 12. Reproducible database bootstrap

From a fresh clone, copy `.env.example` to `.env`, set a local password, and run `docker compose up -d --build`. Generate and split the synthetic dataset, load the training and validation tables, then run `scripts/build_order_history.py` to populate the initial 425,000-event historical store. The sealed test set remains separate and is replayed chronologically by the festival-shift evaluator.

The independent 500,000-row benchmark copy is populated and measured with `scripts/benchmark_database_500k.py`; it is not a source of model features.
