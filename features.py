FEATURES = ["temperature", "vibration", "pressure", "rpm", "humidity"]

def clean_sensor_data(data: dict) -> dict:
    defaults = {"temperature": 70.0, "vibration": 2.0, "pressure": 30.0, "rpm": 1500.0, "humidity": 45.0}
    cleaned = {}
    for key in FEATURES:
        value = data.get(key, defaults[key])
        try:
            value = float(value)
        except (TypeError, ValueError):
            value = defaults[key]
        if value != value:  # NaN
            value = defaults[key]
        cleaned[key] = value
    return cleaned
