# Deploying the demo on Render

The repository includes a Render Blueprint at the root: `render.yaml`.

## Services created by the Blueprint

- **Frontend:** a Vite/React static site.
- **API:** the existing Dockerized FastAPI service.
- **Database:** a managed PostgreSQL 16 instance in Singapore.

The API reads Render's `DATABASE_URL`, creates the schema on startup, and inserts three clearly synthetic demonstration history events only when the hosted history table is empty. The full 425,000-row training + validation history is still built by the local reproducible data pipeline; the small hosted demo seed is not a replacement for that benchmark or evaluation dataset.

## Deploy

1. Push the latest repository changes to `main`.
2. Sign in to Render and choose **New → Blueprint**.
3. Connect `DEVIAAKASH007/food-delivery-predictor`.
4. Render detects the root `render.yaml`. Review the three resources, keep the free plans for a short-lived demo, and apply the Blueprint.
5. Wait for the API and frontend deploys to finish. The frontend URL is the `food-delivery-predictor-aakash-web` service URL.
6. Check the API at:
   - `/health`
   - `/version`
   - `/docs`
7. Open the frontend, submit a prediction, and verify that the History page records it.

The frontend is configured to call the API service URL through `VITE_API_URL`. The API allows the Render frontend origin through `CORS_ORIGINS`.

## Free-tier caveats

Render's free web services spin down after 15 minutes without inbound traffic and can take about a minute to wake. Free Render Postgres databases have a 1 GB limit and expire 30 days after creation. The free database has no backups; treat it as demo infrastructure, not a permanent production database. Upgrade the database or use another persistent hosted PostgreSQL provider if the app needs to remain available beyond the demo period.

The hosted database starts with only three synthetic demonstration history events for rider 105 and restaurant 205. The model and prediction API are live, but the remote database does not contain the full 425,000-row training + validation history or the 500,000-row benchmark table. Those are reproducible locally using the scripts documented in the README and runbook.
