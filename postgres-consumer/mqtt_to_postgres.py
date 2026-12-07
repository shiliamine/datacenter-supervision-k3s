"""
Consommateur MQTT -> PostgreSQL
Plateforme de supervision Datacenter

Fonctions :
- Réception des données IoT via MQTT
- Validation des mesures
- Stockage historique PostgreSQL
- Détection des anomalies
"""

import argparse
import json
import time
from datetime import datetime

import paho.mqtt.client as mqtt
import psycopg2
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer


MQTT_TOPIC = "datacenter/#"

# ==============================
# Health check HTTP (readiness/liveness reelles)
# ==============================

health_status = {"mqtt_connected": False, "db_connected": False}


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/healthz":
            if health_status["mqtt_connected"] and health_status["db_connected"]:
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"OK")
            else:
                self.send_response(503)
                self.end_headers()
                msg = f"mqtt={health_status['mqtt_connected']} db={health_status['db_connected']}"
                self.wfile.write(msg.encode())
        elif self.path == "/livez":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"ALIVE")
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass


def start_health_server():
    server = HTTPServer(("0.0.0.0", 8080), HealthHandler)
    server.serve_forever()



# ==============================
# Validation des données
# ==============================

def validate_measure(payload):

    required_fields = [
        "sensor_id",
        "temperature_c",
        "humidity_pct",
        "power_w",
        "voltage_v",
        "current_a",
        "equipment_status",
        "cpu_pct",
        "memory_pct",
        "disk_pct"
    ]

    for field in required_fields:
        if field not in payload:
            print(f"Champ manquant : {field}")
            return False

    return True



# ==============================
# Détection anomalies
# ==============================

def detect_anomalies(cursor, sensor_id, temperature,
                     humidity, power, cpu, memory):

    anomalies = []


    # Température
    if temperature > 30:
        anomalies.append(
            (
                "Temperature élevée",
                temperature,
                30,
                "WARNING"
            )
        )


    # Humidité
    if humidity > 70:
        anomalies.append(
            (
                "Humidité élevée",
                humidity,
                70,
                "WARNING"
            )
        )


    # Consommation électrique
    if power > 2000:
        anomalies.append(
            (
                "Consommation électrique élevée",
                power,
                2000,
                "CRITICAL"
            )
        )


    # CPU
    if cpu > 90:
        anomalies.append(
            (
                "CPU élevé",
                cpu,
                90,
                "WARNING"
            )
        )


    # Mémoire
    if memory > 90:
        anomalies.append(
            (
                "Mémoire élevée",
                memory,
                90,
                "WARNING"
            )
        )


    # Insertion anomalies

    for anomalie in anomalies:

        cursor.execute(
            """
            INSERT INTO anomalies
            (
                sensor_id,
                type_anomalie,
                valeur,
                seuil,
                niveau
            )
            VALUES (%s,%s,%s,%s,%s)
            """,
            (
                sensor_id,
                anomalie[0],
                anomalie[1],
                anomalie[2],
                anomalie[3]
            )
        )

        print(
            f"ANOMALIE {sensor_id}: {anomalie[0]} = {anomalie[1]}"
        )



# ==============================
# Callback MQTT
# ==============================

def create_callback(conn):


    def on_message(client, userdata, msg):

        try:

            payload = json.loads(
                msg.payload.decode()
            )


            if not validate_measure(payload):
                return


            sensor_id = payload["sensor_id"]

            temperature = payload["temperature_c"]
            humidity = payload["humidity_pct"]
            power = payload["power_w"]
            voltage = payload["voltage_v"]
            current = payload["current_a"]
            status = payload["equipment_status"]
            cpu = payload["cpu_pct"]
            memory = payload["memory_pct"]
            disk = payload["disk_pct"]


            cursor = conn.cursor()



            # Insertion mesures

            cursor.execute(
                """
                INSERT INTO mesures_capteurs
                (
                sensor_id,
                timestamp,
                temperature_c,
                humidity_pct,
                power_w,
                voltage_v,
                current_a,
                equipment_status,
                cpu_pct,
                memory_pct,
                disk_pct
                )

                VALUES
                (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)

                """,
                (
                    sensor_id,
                    datetime.now(),
                    temperature,
                    humidity,
                    power,
                    voltage,
                    current,
                    status,
                    cpu,
                    memory,
                    disk
                )
            )



            # Détection anomalies

            detect_anomalies(
                cursor,
                sensor_id,
                temperature,
                humidity,
                power,
                cpu,
                memory
            )



            conn.commit()

            cursor.close()


            print(
                f"[{sensor_id}] "
                f"Temp={temperature}°C "
                f"Hum={humidity}% "
                f"Power={power}W"
            )


        except Exception as e:

            print(
                "Erreur traitement message :",
                e
            )

            conn.rollback()



    return on_message




# ==============================
# Connexion MQTT
# ==============================

def on_connect(client, userdata, flags, rc):

    if rc == 0:

        print(
            "Connexion MQTT réussie"
        )

        health_status["mqtt_connected"] = True

        client.subscribe(
            MQTT_TOPIC,
            qos=1
        )

    else:

        print(
            "Erreur MQTT:",
            rc
        )



# ==============================
# Programme principal
# ==============================


def main():

    threading.Thread(target=start_health_server, daemon=True).start()


    parser = argparse.ArgumentParser()


    parser.add_argument(
        "--mqtt-host",
        default="localhost"
    )

    parser.add_argument(
        "--mqtt-port",
        type=int,
        default=8883
    )

    parser.add_argument(
        "--mqtt-username",
        default=os.getenv("MQTT_USERNAME")
    )

    parser.add_argument(
        "--mqtt-password",
        default=os.getenv("MQTT_PASSWORD")
    )

    parser.add_argument(
        "--mqtt-tls-ca",
        default=os.getenv("MQTT_TLS_CA")
    )


    parser.add_argument(
        "--db-host",
        default="localhost"
    )


    parser.add_argument(
        "--db-port",
        type=int,
        default=5432
    )


    parser.add_argument(
        "--db-name",
        default="supervision_db"
    )


    parser.add_argument(
        "--db-user",
        required=True
    )


    parser.add_argument(
        "--db-password",
        default=os.getenv("DB_PASSWORD"),
        required=False
    )


    args = parser.parse_args()

    if not args.db_password:
        parser.error("DB_PASSWORD is not set")

    if not args.mqtt_username:
        parser.error("MQTT_USERNAME is not set")

    if not args.mqtt_password:
        parser.error("MQTT_PASSWORD is not set")

    if not args.mqtt_tls_ca:
        parser.error("MQTT_TLS_CA is not set")

    max_retry_delay = 30

    # ==============================
    # Connexion PostgreSQL (avec retry)
    # ==============================

    print(
        "Connexion PostgreSQL..."
    )

    conn = None
    db_retry_delay = 2

    while conn is None:
        try:
            conn = psycopg2.connect(
                host=args.db_host,
                port=args.db_port,
                database=args.db_name,
                user=args.db_user,
                password=args.db_password
            )
        except psycopg2.OperationalError as e:
            print(f"Echec connexion PostgreSQL : {e}")
            print(f"Nouvelle tentative dans {db_retry_delay}s...")
            time.sleep(db_retry_delay)
            db_retry_delay = min(db_retry_delay * 2, max_retry_delay)

    print(
        "PostgreSQL connecté"
    )

    health_status["db_connected"] = True

    # ==============================
    # Connexion MQTT sécurisée
    # ==============================

    client = mqtt.Client(
        client_id="mqtt-to-postgres",
        protocol=mqtt.MQTTv311
    )

    client.username_pw_set(
        username=args.mqtt_username,
        password=args.mqtt_password
    )

    print(
        f"Activation TLS avec CA : {args.mqtt_tls_ca}"
    )

    client.tls_set(
        ca_certs=args.mqtt_tls_ca
    )

    client.on_connect = on_connect

    client.on_message = create_callback(
        conn
    )

    print(
        f"Connexion MQTT sécurisée "
        f"{args.mqtt_host}:{args.mqtt_port}"
    )

    mqtt_retry_delay = 2
    connected = False
    while not connected:
        try:
            client.connect(args.mqtt_host, args.mqtt_port, 60)
            connected = True
        except (OSError, ConnectionRefusedError) as e:
            print(f"Echec connexion MQTT : {e}")
            print(f"Nouvelle tentative dans {mqtt_retry_delay}s...")
            time.sleep(mqtt_retry_delay)
            mqtt_retry_delay = min(mqtt_retry_delay * 2, max_retry_delay)

    try:

        client.loop_forever()

    except KeyboardInterrupt:

        print(
            "Arrêt du consommateur"
        )

    finally:

        conn.close()

        client.disconnect()

if __name__ == "__main__":
    main()
