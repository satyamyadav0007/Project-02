from pathlib import Path
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "model.joblib"
FEATURES = ["temperature", "vibration", "pressure", "rpm", "humidity"]

def make_training_data(n=12000, seed=42):
    rng = np.random.default_rng(seed)
    temperature = rng.normal(72, 13, n).clip(30, 130)
    vibration = rng.gamma(2.0, 1.2, n).clip(0, 15)
    pressure = rng.normal(30, 5, n).clip(8, 55)
    rpm = rng.normal(1500, 220, n).clip(500, 2500)
    humidity = rng.normal(45, 15, n).clip(5, 95)

    # Synthetic label: elevated thermal/vibration/pressure deviation and abnormal RPM
    risk = (
        0.055 * (temperature - 75)
        + 0.72 * (vibration - 3.0)
        + 0.075 * np.abs(pressure - 30)
        + 0.004 * np.abs(rpm - 1500)
        + 0.012 * (humidity - 50)
        - 2.0
    )
    probability = 1 / (1 + np.exp(-risk))
    y = (rng.random(n) < probability).astype(int)
    X = np.column_stack([temperature, vibration, pressure, rpm, humidity])
    return X, y

def train():
    X, y = make_training_data()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    model = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("classifier", RandomForestClassifier(
            n_estimators=180, max_depth=12, min_samples_leaf=3,
            class_weight="balanced", random_state=42, n_jobs=-1
        ))
    ])
    model.fit(X_train, y_train)
    accuracy = accuracy_score(y_test, model.predict(X_test))
    joblib.dump(model, MODEL_PATH)
    print(f"Model saved to {MODEL_PATH}; holdout accuracy={accuracy:.3f}")
    print(classification_report(y_test, model.predict(X_test), zero_division=0))
    return model

if __name__ == "__main__":
    train()
