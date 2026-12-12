from datetime import datetime, timezone
from pathlib import Path
import joblib
import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from app.features import FEATURES, clean_sensor_data
from app.storage import initialize, insert_reading, latest_readings
from app.train_model import train, MODEL_PATH
from app.alerts import send_alert

app = FastAPI(title="Predictive Maintenance API", version="1.0.0")
model = None
THRESHOLD = float(__import__("os").getenv("ALERT_THRESHOLD", "0.70"))

class SensorPayload(BaseModel):
    temperature: float | None = Field(default=None)
    vibration: float | None = Field(default=None)
    pressure: float | None = Field(default=None)
    rpm: float | None = Field(default=None)
    humidity: float | None = Field(default=None)

@app.on_event("startup")
def startup():
    global model
    initialize()
    model = joblib.load(MODEL_PATH) if Path(MODEL_PATH).exists() else train()

@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": model is not None, "alert_threshold": THRESHOLD}

@app.post("/predict")
def predict(payload: SensorPayload):
    if model is None:
        raise HTTPException(status_code=503, detail="Model is not ready")
    values = clean_sensor_data(payload.model_dump())
    vector = np.array([[values[name] for name in FEATURES]])
    probability = float(model.predict_proba(vector)[0][1])
    alert = probability >= THRESHOLD
    timestamp = datetime.now(timezone.utc).isoformat()
    insert_reading(timestamp, values, probability, alert)
    if alert:
        send_alert({"timestamp": timestamp, "failure_probability": probability, "sensors": values})
    return {"timestamp": timestamp, "sensors": values,
            "failure_probability": probability, "alert": alert,
            "threshold": THRESHOLD, "prediction_horizon": "24 hours"}

@app.get("/readings")
def readings(limit: int = 200):
    return latest_readings(max(1, min(limit, 1000)))
