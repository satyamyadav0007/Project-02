import os
import smtplib
import json
from email.message import EmailMessage
from urllib.request import Request, urlopen

def send_alert(payload: dict):
    webhook = os.getenv("ALERT_WEBHOOK_URL")
    if webhook:
        try:
            req = Request(webhook, data=json.dumps(payload).encode(),
                          headers={"Content-Type": "application/json"}, method="POST")
            with urlopen(req, timeout=5):
                print("Webhook alert delivered.")
        except Exception as exc:
            print(f"Webhook alert failed: {exc}")

    host = os.getenv("SMTP_HOST")
    recipient = os.getenv("ALERT_TO")
    if host and recipient:
        try:
            msg = EmailMessage()
            msg["Subject"] = "Predictive maintenance alert"
            msg["From"] = os.getenv("SMTP_FROM", "maintenance-dashboard@example.com")
            msg["To"] = recipient
            msg.set_content(
                f"Equipment risk exceeded threshold.\n"
                f"Failure probability: {payload['failure_probability']:.1%}\n"
                f"Sensor readings: {payload['sensors']}"
            )
            with smtplib.SMTP(host, int(os.getenv("SMTP_PORT", "587")), timeout=10) as server:
                server.starttls()
                server.login(os.getenv("SMTP_USER"), os.getenv("SMTP_PASSWORD"))
                server.send_message(msg)
            print("Email alert delivered.")
        except Exception as exc:
            print(f"Email alert failed: {exc}")
