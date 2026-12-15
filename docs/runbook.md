# Runbook

## Prerequisites

- Git
- Python 3.11
- Docker Desktop with Docker Compose
- Node.js and npm (for the React frontend)
- Enough disk space for the generated CSV files, PostgreSQL volume and model artifacts

## 1. Clone and configure

```bash
git clone https://github.com/DEVIAAKASH007/food-delivery-predictor.git
cd food-delivery-predictor
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and set a strong local `DB_PASSWORD`. Never commit `.env`.

Host-side Python scripts connect to `localhost:5434`. The API container uses the internal Compose hostname `postgres:5432`. Port 5434 is used to avoid a conflict with an existing PostgreSQL instance on host port 5433.

## 2. Start PostgreSQL and API

Set the commit SHA before building so the version endpoint can report it:

```powershell
$env:GIT_COMMIT_SHA = (git rev-parse HEAD)
docker compose up -d --build
docker compose ps
```

The PostgreSQL service has a persistent named volume and a health check. On first initialization, the official PostgreSQL image runs `sql/schema.sql`.

**Important:** PostgreSQL initialization scripts run only when the data directory is empty. Updating `sql/schema.sql` does not automatically alter an existing volume. Apply future schema changes as explicit migrations.

## 3. Rebuild the synthetic development data

Run from the repository root in a Python virtual environment with `requirements.txt` installed:

```bash
python scripts/generate_data.py
python scripts/create_splits.py
```

This creates chronological training, validation and sealed-test files under `data/processed/`.

## 4. Load database tables

```bash
python scripts/load_database.py
python scripts/load_validation_database.py
python scripts/build_order_history.py
```

Expected row counts:

| Table | Rows | Contents |
|---|---:|---|
| `delivery_orders` | 350,000 | Training |
| `validation_orders` | 75,000 | Validation |
| `order_history_all` | 425,000 | Training + validation |
| `sealed_test.csv` | 75,000 | Local evaluation input only; not loaded into the initial history table |

The loaders derive synthetic completion timestamps from order time plus the generated preparation or delivery duration. The preparation timestamp assumes preparation begins at order placement.

The history builder replaces `order_history_all` with training and validation events only. It verifies 425,000 unique order IDs and does not read the sealed test file.

## 5. Run API and frontend

The API is started by Docker Compose at `http://localhost:8000`.

- Swagger: `http://localhost:8000/docs`
- Health: `http://localhost:8000/health`
- Version: `http://localhost:8000/version`

For the frontend:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## 6. Run the 500K-row index benchmark

From the repository root:

```bash
python scripts/benchmark_database_500k.py
```

The script rebuilds only `delivery_benchmark`, verifies exactly 500,000 rows, records three `EXPLAIN (ANALYZE, BUFFERS, VERBOSE)` runs for each query before and after the two benchmark indexes, and writes the evidence to `docs/benchmark_500k_explain_analyze.txt`.

Review the plans and measured times before committing the generated output. The benchmark table is not used by the API or model feature pipeline.

## 7. Run tests

```bash
python -m pytest -v
```

Some database integration tests require the Compose database and the corresponding development tables to have been loaded first.

## 8. Shut down

Stop containers without deleting persisted database data:

```bash
docker compose down
```

To delete the database volume and all data in it, use `docker compose down -v` only when a full reset is intended.
