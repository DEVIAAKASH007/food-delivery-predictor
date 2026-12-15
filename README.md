# Food Delivery Time Prediction

An end-to-end Machine Learning system that predicts food delivery time using order information, traffic, weather, rider workload, and historical delivery patterns.

## Live Demo

**[Open the Food Delivery Predictor application](https://food-delivery-predictor-aakash-web.onrender.com)**

| Resource | Link |
|---|---|
| Live application | https://food-delivery-predictor-aakash-web.onrender.com |
| Backend API | https://food-delivery-predictor-aakash-api.onrender.com |
| API health check | https://food-delivery-predictor-aakash-api.onrender.com/health |
| Interactive API documentation | https://food-delivery-predictor-aakash-api.onrender.com/docs |

The application is deployed on Render with a React frontend, FastAPI backend, XGBoost model, and PostgreSQL database. The free-tier backend may take a short time to wake up after a period of inactivity.

## Application Screenshots

## 📸 Project Screenshots

![Screenshot 1](screenshots/Screenshot%202026-12-15%20172202.png)

![Screenshot 2](screenshots/Screenshot%202026-12-15%20172221.png)

![Screenshot 3](screenshots/Screenshot%202026-12-15%20172235.png)

![Screenshot 4](screenshots/Screenshot%202026-12-15%20172245.png)

### Dashboard Overview
![DeliveryAI dashboard overview]("C:\Users\aakas\OneDrive\Pictures\Screenshots\Screenshot 2026-12-15 172202.png")

### Delivery Time Prediction
![Delivery time prediction form](screenshots/02-predict-delivery.webp)

### Analytics Dashboard
![DeliveryAI analytics dashboard](screenshots/03-analytics.webp)

### Prediction History
![Saved delivery predictions](screenshots/04-prediction-history.webp)

## 1. Project Overview

Food delivery platforms need accurate delivery-time estimates to improve customer experience and delivery operations.

This project develops a machine learning-based delivery time prediction system that:

- Predicts delivery time in minutes.
- Identifies important factors influencing delivery time.
- Uses SQL-based historical features to capture rider and restaurant patterns.
- Evaluates model performance under normal and festival-season distribution shifts.
- Exposes predictions through a FastAPI service.
- Uses PostgreSQL for data storage and Docker for deployment.

**Dataset:** 500,000 synthetically generated delivery records.

## 2. System Architecture

```text
Synthetic Data Generation
         |
         v
Chronological Data Splitting
         |
         v
Exploratory Data Analysis
         |
         v
PostgreSQL Database
         |
         v
SQL Historical Feature Engineering
         |
         v
Machine Learning Model Training
         |
         v
Model Evaluation and SHAP Analysis
         |
         v
FastAPI Prediction Service
         |
         v
Docker Deployment
```

## 3. Dataset

The project uses a synthetic dataset containing 500,000 delivery records.

### Features

| Feature | Description |
|---|---|
| Distance | Restaurant-to-customer distance |
| Weather | Weather conditions |
| Traffic | Traffic level |
| Preparation Time | Restaurant preparation duration |
| Rider Rating | Rider rating |
| Active Orders | Number of active rider orders |
| Vehicle Type | Delivery vehicle |
| City Zone | Customer delivery zone |
| Festival Period | Indicates festival periods |
| Restaurant ID | Restaurant identifier |
| Rider ID | Rider identifier |

**Target:** `actual_delivery_time_min`

### Data Split

The dataset is split chronologically to simulate predictions on future orders.

| Dataset | Records | Percentage |
|---|---:|---:|
| Training | 350,000 | 70% |
| Validation | 75,000 | 15% |
| Sealed Test | 75,000 | 15% |
| **Total** | **500,000** | **100%** |

The split uses a fixed random seed of 42 and chronological ordering. The sealed test set is reserved for final evaluation and is not used for model tuning.

## 4. Exploratory Data Analysis

Important patterns observed in the synthetic training data:

- Delivery distance has a strong positive relationship with delivery time.
- High traffic is associated with longer delivery times.
- Rainy and stormy conditions are associated with increased delivery times.
- Higher rider workload is associated with longer delivery times.
- Festival-period orders have higher average delivery times than non-festival orders.

These are patterns in the generated dataset and should not be interpreted as proven real-world causal relationships.

## 5. Feature Engineering

### Order-Time Features

- Order hour
- Day of week
- Month
- Distance
- Weather
- Traffic
- Rider rating
- Active orders
- Vehicle type
- City zone
- Festival indicator

### SQL Historical Features

PostgreSQL is used to generate historical features:

- Average of the previous 20 completed deliveries for a rider.
- Number of previous completed deliveries used.
- Average preparation time from the previous 20 completed restaurant preparations.
- Number of previous completed preparations used.

Historical features use completion timestamps strictly earlier than the current order timestamp.

The SQL feature engineering process uses lateral joins and explicit preceding-only window frames:

```sql
ROWS BETWEEN 20 PRECEDING AND 1 PRECEDING
```

This prevents the current order and subsequent orders from contributing to their own historical features.

The synthetic preparation completion timestamp assumes preparation starts at order placement. This assumption is documented as a dataset limitation.

### 5.1 PostgreSQL Index Benchmark

The isolated `delivery_benchmark` table was populated with exactly 500,000 records to measure two historical lookup queries. Before indexing, both queries used parallel sequential scans; after indexing, they used their intended composite indexes.

| Query | Median before | Median after | Approximate speedup |
|---|---:|---:|---:|
| Latest 20 rider deliveries | 31.711 ms | 0.083 ms | 382.1× |
| Latest 20 restaurant preparations | 37.097 ms | 0.087 ms | 426.4× |

These timings are from three measured runs per query and phase after warm-up in the local PostgreSQL benchmark environment. See [Database Performance](docs/DATABASE_PERFORMANCE.md) for the run-level results and limitations.

## 6. Machine Learning Models

The project compares:

- Naive Median Baseline
- Linear Regression
- Random Forest
- XGBoost

An additional order-time comparison evaluates XGBoost with and without SQL historical features.

### Order-Time Model Comparison

| Model | MAE | RMSE | R² |
|---|---:|---:|---:|
| Naive Median | 14.4132 | 19.5288 | -0.0269 |
| XGBoost Baseline | 6.6203 | 8.5436 | 0.8035 |
| XGBoost + SQL History | 6.6169 | 8.5392 | 0.8037 |

The historical features produced a small improvement over the order-time baseline.

The final deployed model is XGBoost + SQL History.

## 7. Model Explainability

SHAP is used to understand the influence of model features on predictions.

Important features observed in the analysis include:

1. Distance
2. Traffic conditions
3. Vehicle type
4. Active orders
5. Order hour
6. Festival period
7. Weather

Distance was the most influential feature in the analyzed validation samples.

SHAP importance describes model behavior, not causality.

## 8. Festival Distribution Shift Evaluation

The final evaluation uses the chronological sealed test set containing 75,000 orders.

A stronger synthetic festival-season distribution shift was introduced in late 2026 to evaluate model robustness under changing demand and traffic patterns.

The model was evaluated across:

- Normal orders
- Strong festival-shift orders

### Final Evaluation Results

| Evaluation Group | Orders | MAE | RMSE | R² |
|---|---:|---:|---:|---:|
| Overall | 75,000 | 6.9254 | 9.0797 | 0.8262 |
| Normal | 56,504 | 6.5806 | 8.4870 | 0.7876 |
| Strong Festival Shift | 18,496 | 7.9785 | 10.6886 | 0.7854 |

The strong festival-shift group has higher prediction error than the normal group, indicating that the model is more challenged by the simulated festival-season distribution shift.

### Chronological Test Evaluation and Leakage Prevention

The complete dataset contains 500,000 records, divided into:

| Dataset | Records | Purpose |
|---|---:|---|
| Training | 350,000 | Model training |
| Validation | 75,000 | Model selection and validation |
| Sealed Test | 75,000 | Final evaluation |
| **Total** | **500,000** | |

The PostgreSQL `order_history_all` table contains 425,000 training and validation records. These records provide the initial historical events for the sealed-test simulation.

The remaining 75,000 sealed-test orders are not preloaded into the historical feature store. Instead, they are evaluated chronologically using an event-driven simulation implemented in:

`scripts/evaluate_festival_shift.py`

**Evaluation procedure:**

1. Load the initial 425,000 historical records and add their delivery and preparation completion events to a priority queue.
2. Sort sealed-test orders by `order_timestamp` and `order_id`.
3. Before processing each test order, activate only events whose completion timestamps are strictly earlier than the current order timestamp.
4. Retrieve the rider's previous 20 completed deliveries and the restaurant's previous 20 completed preparations.
5. Calculate historical averages and construct the model input features.
6. Schedule the current order's preparation and delivery completion events in the priority queue. These events become available to subsequent predictions only after their completion timestamps.

**Leakage Prevention**

The simulation uses the following strict timestamp condition:

```python
while event_queue and event_queue[0][0] < order_time:
```

This ensures that:

- An order cannot use its own actual delivery outcome when generating its prediction features.
- Incomplete deliveries and preparations are excluded from historical averages.
- Future completion events remain inactive until their completion timestamps.
- Earlier test orders can contribute to the history of later test orders only after their simulated completion events occur.

This approach preserves chronological evaluation without exposing future test outcomes to earlier predictions.

The 500,000 records are therefore handled as 425,000 initial historical records and 75,000 chronologically simulated test records.

### Evaluation Conclusion

The model achieves an overall sealed-test MAE of 6.9254 minutes. However, its MAE increases to 7.9785 minutes under the stronger festival-season shift, highlighting an opportunity to improve robustness during unusual demand conditions.

## 9. Technology Stack

| Component | Technology |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn, XGBoost |
| Explainability | SHAP |
| Database | PostgreSQL |
| Query Optimization | SQL, PostgreSQL Indexes |
| API | FastAPI |
| Validation | Pydantic |
| Deployment | Docker, Docker Compose |
| Version Control | Git, GitHub |

## 10. API Endpoints

The FastAPI service exposes:

| Endpoint | Method | Purpose |
|---|---|---|
| `/health` | GET | Health check |
| `/version` | GET | Model and API version |
| `/predict` | POST | Predict delivery time |
| `/history` | GET | Retrieve prediction history |
| `/analytics` | GET | Retrieve prediction analytics |

For the deployed API, use the [live interactive API documentation](https://food-delivery-predictor-aakash-api.onrender.com/docs). For local development, the documentation is available at:

```text
http://localhost:8000/docs
```

## 11. Running the Project

### Clone the Repository

```bash
git clone https://github.com/DEVIAAKASH007/food-delivery-predictor.git

cd food-delivery-predictor
```

### Create a Virtual Environment

```bash
python -m venv venv
```

Activate on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment Variables

Copy the safe example file and set a strong local password:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and replace `DB_PASSWORD`. Do not commit `.env`.

The Compose PostgreSQL service is published on host port `5434` to avoid colliding with an existing local PostgreSQL instance on port `5433`. Host-side Python scripts use `localhost:5434`; the API container connects to the Compose database using the internal hostname `postgres:5432`.

### Start PostgreSQL and the API

On the first run, Docker initializes the database from `sql/schema.sql`:

```bash
$env:GIT_COMMIT_SHA = (git rev-parse HEAD)
docker compose up -d --build
docker compose ps
```

The PostgreSQL data is stored in the named Docker volume `food_delivery_postgres_data`. The initialization schema runs only when that volume is first created.

### Generate and Load the Development Data

Run these commands from the repository root in an activated Python environment:

```bash
python scripts/generate_data.py
python scripts/create_splits.py
python scripts/load_database.py
python scripts/load_validation_database.py
python scripts/build_order_history.py
```

The history-building script combines only the 350,000 training and 75,000 validation records. It does not load the sealed test set into the initial historical feature store.

To populate and benchmark the isolated 500,000-row performance table, run:

```bash
python scripts/benchmark_database_500k.py
```

This writes the actual before/after `EXPLAIN ANALYZE` output to `docs/benchmark_500k_explain_analyze.txt`. Review the generated plans and commit that output after the run. Do not present the previous 350K timings as 500K benchmark results.

### Run the API

```bash
uvicorn api.main:app --reload --port 8000
```

The API will be available at:

```text
http://127.0.0.1:8000
```

### Run the Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

The frontend will be available at:

```text
http://localhost:5173
```

## Deployment

The project is deployed on Render:

- **[Live application](https://food-delivery-predictor-aakash-web.onrender.com)**
- [Backend API](https://food-delivery-predictor-aakash-api.onrender.com)
- [API health check](https://food-delivery-predictor-aakash-api.onrender.com/health)
- [Interactive API documentation](https://food-delivery-predictor-aakash-api.onrender.com/docs)

Render deployment configuration is provided in [`render.yaml`](render.yaml). See the [Render deployment guide](docs/deployment_render.md) for deployment details. The hosted free-tier database is a small synthetic demo database; the full training/evaluation history and benchmark remain reproducible locally.

## Documentation

- [System Architecture](docs/architecture.md)
- [API Reference](docs/API.md)
- [Model Evaluation and Error Analysis](docs/evaluation.md)
- [Runbook](docs/runbook.md)
- [Database Design and Data Model](docs/data_model.md)
- [Database Performance and 500K-Row Benchmark](docs/DATABASE_PERFORMANCE.md)
- [Operations Recommendations](docs/operations_recommendations.md)
- [Data Generation and Split Details](DATA.md)
- [AI Usage Disclosure](AI_USAGE.md)

## 12. Project Structure

```text
food-delivery-predictor/
│
├── api/
│   ├── main.py
│   ├── schemas.py
│   ├── database.py
│   └── middleware.py
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── predictions/
│
├── models/
│
├── scripts/
│   ├── generate_data.py
│   ├── create_splits.py
│   ├── eda.py
│   ├── delay_analysis.py
│   ├── load_database.py
│   ├── load_validation_database.py
│   ├── build_order_history.py
│   ├── benchmark_database_500k.py
│   ├── export_features.py
│   ├── export_features_v2.py
│   ├── audit_sql_features.py
│   ├── train_sql_models.py
│   └── evaluate_festival_shift.py
│
├── src/
│   ├── preprocessing.py
│   ├── train.py
│   ├── feature_importance.py
│   ├── shap_analysis.py
│   ├── train_sql_models.py
│   └── shap_sql_analysis.py
│
├── frontend/
│   └── src/
│       ├── components/
│       ├── pages/
│       └── services/
│
├── sql/
│   └── schema.sql
├── tests/
├── docs/
│   ├── architecture.md
│   ├── API.md
│   ├── evaluation.md
│   ├── runbook.md
│   ├── data_model.md
│   └── DATABASE_PERFORMANCE.md
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── DATA.md
├── AI_USAGE.md
└── README.md
```

## 13. Limitations

- The dataset is synthetically generated and does not represent actual delivery-platform records.
- Synthetic completion timestamps are derived from generated delivery and preparation durations.
- The model's performance on real-world delivery data has not been established.
- Historical features depend on the availability and correctness of completion events.
- Festival distribution shift represents a controlled synthetic scenario.
- Historical SQL features provide only a small incremental improvement over the order-time baseline.
- The analytics dashboard currently summarizes prediction history rather than actual completed delivery outcomes.

## 14. Future Improvements

- Evaluate on real-world delivery datasets.
- Explore online feature updates and streaming historical data.
- Introduce automated model monitoring and drift detection.
- Improve performance under festival-season distribution shifts.
- Enhance the frontend dashboard with additional operational insights.
- Explore model retraining strategies for changing demand patterns.

## 15. Author

**Kondapalli Aakash**

B.Tech – Artificial Intelligence

GitHub: [DEVIAAKASH007](https://github.com/DEVIAAKASH007)

---

*This project was developed as an end-to-end machine learning engineering project covering data generation, SQL feature engineering, model development, explainability, API development, database optimization, and containerized deployment.*
