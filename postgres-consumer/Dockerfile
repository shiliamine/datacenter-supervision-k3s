FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY mqtt_to_postgres.py .

CMD ["python3", "mqtt_to_postgres.py", "--mqtt-host", "mosquitto.ingestion.svc.cluster.local", "--db-host", "postgres.data.svc.cluster.local", "--db-user", "admin", "--db-name", "supervision_db"]
