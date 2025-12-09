FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY device.py .

ENV MQTT_HOST=mosquitto
ENV MQTT_PORT=1883
ENV PLANT_CODE=PLANT01

CMD ["python", "-u", "device.py"]