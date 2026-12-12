"""Posts simulated sensor readings to the API at a configurable interval."""
import os, random, time
import requests

API_URL = os.getenv("API_URL", "http://localhost:8000")
INTERVAL = float(os.getenv("SENSOR_INTERVAL", "2"))

def main():
    while True:
        # Occasional abnormal conditions make the demo dashboard and alerts visible.
        stressed = random.random() < 0.18
        payload = {
            "temperature": random.gauss(101 if stressed else 72, 5),
            "vibration": max(0, random.gauss(7.0 if stressed else 2.2, 0.8)),
            "pressure": random.gauss(40 if stressed else 30, 2.5),
            "rpm": random.gauss(1250 if stressed else 1500, 90),
            "humidity": random.gauss(55 if stressed else 45, 6)
        }
        try:
            response = requests.post(f"{API_URL}/predict", json=payload, timeout=5)
            response.raise_for_status()
            result = response.json()
            print(f"p(failure)={result['failure_probability']:.3f} alert={result['alert']}")
        except requests.RequestException as exc:
            print(f"API unavailable: {exc}")
        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()
