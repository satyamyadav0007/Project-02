import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "maintenance.db"

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def initialize():
    with connect() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            temperature REAL, vibration REAL, pressure REAL,
            rpm REAL, humidity REAL, failure_probability REAL,
            alert INTEGER DEFAULT 0
        )""")
        conn.commit()

def insert_reading(timestamp, values, probability, alert):
    with connect() as conn:
        conn.execute("""
        INSERT INTO readings
        (timestamp, temperature, vibration, pressure, rpm, humidity, failure_probability, alert)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (timestamp, values["temperature"], values["vibration"], values["pressure"],
              values["rpm"], values["humidity"], probability, int(alert)))
        conn.commit()

def latest_readings(limit=200):
    with connect() as conn:
        rows = conn.execute("SELECT * FROM readings ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [dict(row) for row in reversed(rows)]
