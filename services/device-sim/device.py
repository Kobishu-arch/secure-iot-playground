import os
import time
import random
import paho.mqtt.client as mqtt

MQTT_HOST = os.getenv("MQTT_HOST", "mosquitto")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
PLANT_CODE = os.getenv("PLANT_CODE", "PLANT01")
TOPIC = f"plants/{PLANT_CODE}/metrics"


def connect_client():
    while True:
        try:
            client = mqtt.Client()
            client.connect(MQTT_HOST, MQTT_PORT, 60)
            print(f"Connected to MQTT at {MQTT_HOST}:{MQTT_PORT}")
            return client
        except Exception as e:
            print(f"MQTT connect failed: {e}. Retry in 5s...")
            time.sleep(5)


def main():
    client = connect_client()

    while True:
        try:
            temperature = round(random.uniform(18.0, 32.0), 2)
            ts = time.time()
            payload = f"{PLANT_CODE};{temperature};{ts}"
            result = client.publish(TOPIC, payload)
            # Optional: Publish-Result checken
            if result.rc != mqtt.MQTT_ERR_SUCCESS:
                print(f"Publish failed with code {result.rc}, reconnecting...")
                client = connect_client()
                continue

            print(f"Sent: {payload}")
            time.sleep(5)
        except Exception as e:
            print(f"Error in main loop: {e}. Reconnecting in 5s...")
            client = connect_client()


if __name__ == "__main__":
    main()