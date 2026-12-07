FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY mqtt_to_influx.py .

ENTRYPOINT ["python3", "mqtt_to_influx.py"]
