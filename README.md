# Predictive Maintenance Dashboard

A runnable educational demo for streaming industrial sensor telemetry, 24-hour failure-risk classification, dashboard visualization, and threshold-based alerts.

## Architecture

```text
Simulated sensors (5 metrics)
          |
          v  HTTP POST /predict
     FastAPI model service -----> Random Forest classifier
          |                              |
          v                              v
      SQLite history <------------- failure probability
          |
          +----> Streamlit dashboard (live polling)
          |
          +----> Webhook / SMTP email when risk >= 0.70
```

### Metrics ingested
- Temperature (°C)
- Vibration (mm/s)
- Pressure (bar)
- RPM
- Humidity (%)

The simulator emits a reading every two seconds. Missing values are imputed using safe defaults in the ingestion layer; the ML pipeline also includes a median imputer.

## Requirements

- Docker Desktop with Docker Compose
- Alternatively, Python 3.11+

## Run with Docker (recommended)

1. Extract the ZIP.
2. Open a terminal in the extracted `predictive_maintenance_dashboard` folder.
3. Build and start all services:

   ```bash
   docker compose up --build
   ```

4. Open:
   - Dashboard: http://localhost:8501
   - API documentation: http://localhost:8000/docs
   - Health check: http://localhost:8000/health

5. Stop the application with `Ctrl+C`, then optionally run `docker compose down`.

The API trains the Random Forest model on startup if `model.joblib` is not present. The simulator then streams synthetic readings to the API.

## Run locally without Docker

Use Python 3.11.

```bash
python -m venv .venv
```

Windows:
```powershell
.venv\Scripts\activate
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Install and start the API:
```bash
pip install -r requirements.txt
python -m app.train_model
uvicorn app.api:app --reload --port 8000
```

In a second terminal, start the simulator:
```bash
python -m app.simulator
```

In a third terminal, start the dashboard:
```bash
streamlit run dashboard.py
```

## Alert configuration

Copy `.env.example` to `.env`, fill in the webhook or SMTP settings, and restart Docker Compose. Do not commit real credentials to source control.

The default alert threshold is `0.70`. Change `ALERT_THRESHOLD` in `docker-compose.yml` to adjust the API threshold. Webhook and email notifications are attempted only when a newly ingested reading crosses the configured threshold. The dashboard has its own display threshold slider.

## API example

```bash
curl -X POST http://localhost:8000/predict ^
  -H "Content-Type: application/json" ^
  -d "{\"temperature\":105,\"vibration\":8.5,\"pressure\":42,\"rpm\":1200,\"humidity\":60}"
```

Useful endpoints:
- `GET /health`
- `POST /predict`
- `GET /readings?limit=200`

## Model and evaluation

`app/train_model.py` creates a reproducible synthetic historical dataset with binary labels, performs a stratified train/test split, trains a Random Forest pipeline, prints accuracy and a classification report, and saves `model.joblib`.

**Important academic/production caveat:** the generated labels are simulated and are not a validated representation of a real asset's 24-hour failure outcome. The probability is a demonstration score, not a calibrated real-world failure probability. For a genuine deployment, replace `make_training_data()` with historical asset records and labels indicating whether a failure occurred within the next 24 hours. Use chronological, asset-aware validation; assess precision, recall, PR-AUC, calibration, false-alert rate, and lead time. Avoid random splits when they would leak information across time or assets.

## Robustness and production extensions

Included:
- Five independent sensor features.
- Missing and non-numeric values handled at ingestion.
- Median imputation in the model pipeline.
- Configurable risk threshold.
- Persistent SQLite reading history.
- Containerized API, simulator, and dashboard.

Recommended before production:
- Replace the simulator with Kafka or an industrial IoT broker (Kafka is intentionally not required for this simulated-stream version).
- Add schema validation, event timestamps, duplicate/out-of-order handling, and dead-letter queues.
- Monitor sensor distributions and drift; retrain with versioned datasets and model registry.
- Add authentication, TLS, secrets management, structured logs, metrics, retries, and alert deduplication/cooldowns.
- Use a production database and load testing for high-velocity streams.
- Calibrate model probabilities and define maintenance response procedures with domain experts.

## Project structure

```text
predictive_maintenance_dashboard/
├── app/
│   ├── api.py
│   ├── alerts.py
│   ├── features.py
│   ├── simulator.py
│   ├── storage.py
│   └── train_model.py
├── data/                 # created at runtime
├── dashboard.py
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

## Troubleshooting

- If Docker commands are not recognized, install/start Docker Desktop and reopen the terminal.
- If ports 8000 or 8501 are occupied, change the host-side port mapping in `docker-compose.yml`.
- If the dashboard says the API is unavailable, check `docker compose ps` and `docker compose logs api`.
- If no alert appears, wait for high-risk simulated readings or send a high-value test payload to `/predict`. Configure a webhook or SMTP server to receive external notifications.
