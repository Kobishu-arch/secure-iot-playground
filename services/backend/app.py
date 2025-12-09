import os
import threading
import time
from typing import Dict

import paho.mqtt.client as mqtt
from fastapi import FastAPI
from pydantic import BaseModel

MQTT_HOST = os.getenv("MQTT_HOST", "mosquitto")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TOPIC = "plants/+/metrics"

# sehr einfache "In-Memory-Datenbank"
plant_metrics: Dict[str, dict] = {}

app = FastAPI(title="IoT Plant Backend", version="0.1.0")


class Metric(BaseModel):
    plant: str
    temperature: float
    timestamp: float


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/metrics")
def get_metrics():
    # einfach alles zurückgeben
    return plant_metrics


def on_connect(client, userdata, flags, rc, properties=None):
    print("MQTT connected with result code", rc)
    # alles unter plants/+/metrics abonnieren
    client.subscribe(MQTT_TOPIC)


def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode("utf-8")
        # Format: "PLANTCODE;23.5;1700000000.0"
        plant, temp_str, ts_str = payload.split(";")
        plant_metrics[plant] = {
            "temperature": float(temp_str),
            "timestamp": float(ts_str),
            "topic": msg.topic,
        }
        print(f"Received metric from {plant}: {temp_str}")
    except Exception as e:
        print("Error parsing message:", e)


def mqtt_worker():
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message

    while True:
        try:
            print(f"Connecting to MQTT at {MQTT_HOST}:{MQTT_PORT} ...")
            client.connect(MQTT_HOST, MQTT_PORT, 60)
            client.loop_forever()
        except Exception as e:
            print("MQTT connection error:", e)
            time.sleep(5)


# MQTT-Client in eigenem Thread starten
threading.Thread(target=mqtt_worker, daemon=True).start()