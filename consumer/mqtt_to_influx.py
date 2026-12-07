"""
Consommateur MQTT -> InfluxDB
Plateforme de supervision de datacenter.
"""

import argparse
import json
import os

import paho.mqtt.client as mqtt

from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS


MQTT_TOPIC_FILTER = "datacenter/#"


def build_on_connect(topic_filter):

    def on_connect(client, userdata, flags, rc, properties=None):

        if rc == 0:
            print(
                f"Connecté au broker MQTT. "
                f"Abonnement à '{topic_filter}'",
                flush=True
            )

            result, mid = client.subscribe(
                topic_filter,
                qos=1
            )

            print(
                f"Abonnement MQTT : result={result}, mid={mid}",
                flush=True
            )

        else:
            print(
                f"Échec de connexion MQTT, code retour : {rc}",
                flush=True
            )

    return on_connect


def build_on_message(write_api, bucket, org):

    def on_message(client, userdata, msg):

        try:
            raw_payload = msg.payload.decode("utf-8")
        except UnicodeDecodeError:
            raw_payload = "<payload non UTF-8>"

        print(
            f"MQTT reçu : topic={msg.topic}, "
            f"payload={raw_payload}",
            flush=True
        )

        try:
            payload = json.loads(raw_payload)
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            print(
                f"Message ignoré (JSON invalide) "
                f"sur {msg.topic} : {exc}",
                flush=True
            )
            return

        sensor_id = payload.get("sensor_id", "inconnu")

        temperature = payload.get("temperature_c")
        humidity = payload.get("humidity_pct")
        power = payload.get("power_w")
        voltage = payload.get("voltage_v")
        current = payload.get("current_a")
        cpu = payload.get("cpu_pct")
        memory = payload.get("memory_pct")
        disk = payload.get("disk_pct")

        required_fields = {
            "temperature_c": temperature,
            "humidity_pct": humidity,
            "power_w": power,
            "voltage_v": voltage,
            "current_a": current,
            "cpu_pct": cpu,
            "memory_pct": memory,
            "disk_pct": disk,
        }

        missing = [
            name
            for name, value in required_fields.items()
            if value is None
        ]

        if missing:
            print(
                f"Message ignoré (champs manquants) "
                f"sur {msg.topic} : {missing}",
                flush=True
            )
            return

        try:
            temperature = float(temperature)
            humidity = float(humidity)
            power = float(power)
            voltage = float(voltage)
            current = float(current)
            cpu = float(cpu)
            memory = float(memory)
            disk = float(disk)

        except (TypeError, ValueError) as exc:
            print(
                f"Message ignoré (valeurs invalides) "
                f"sur {msg.topic} : {exc}",
                flush=True
            )
            return

        point = (
            Point("mesures_capteurs")
            .tag("sensor_id", str(sensor_id))
            .field("temperature_c", temperature)
            .field("humidity_pct", humidity)
            .field("power_w", power)
            .field("voltage_v", voltage)
            .field("current_a", current)
            .field("cpu_pct", cpu)
            .field("memory_pct", memory)
            .field("disk_pct", disk)
        )

        try:
            write_api.write(
                bucket=bucket,
                org=org,
                record=point
            )

            print(
                f"[{sensor_id}] écrit dans InfluxDB : "
                f"temp={temperature}°C, "
                f"humidité={humidity}%, "
                f"power={power}W, "
                f"voltage={voltage}V, "
                f"current={current}A, "
                f"cpu={cpu}%, "
                f"memory={memory}%, "
                f"disk={disk}%",
                flush=True
            )

        except Exception as exc:
            print(
                f"Erreur écriture InfluxDB : {exc}",
                flush=True
            )

    return on_message


def main():

    parser = argparse.ArgumentParser(
        description="Consommateur MQTT -> InfluxDB"
    )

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
        "--influx-url",
        default="https://localhost:8086"
    )

    parser.add_argument(
        "--influx-tls-ca",
        default=None
    )

    parser.add_argument(
        "--influx-token",
        default=os.getenv("INFLUX_TOKEN")
    )

    parser.add_argument(
        "--influx-org",
        default="datacenter-org"
    )

    parser.add_argument(
        "--influx-bucket",
        default="capteurs"
    )

    args = parser.parse_args()

    if not args.influx_token:
        raise RuntimeError("INFLUX_TOKEN est obligatoire")

    if not args.mqtt_username:
        raise RuntimeError("MQTT_USERNAME est obligatoire")

    if not args.mqtt_password:
        raise RuntimeError("MQTT_PASSWORD est obligatoire")

    if not args.mqtt_tls_ca:
        raise RuntimeError("MQTT_TLS_CA est obligatoire")

    print("Connexion à InfluxDB...", flush=True)

    influx_client = InfluxDBClient(
        url=args.influx_url,
        token=args.influx_token,
        org=args.influx_org,
        ssl_ca_cert=args.influx_tls_ca
    )

    write_api = influx_client.write_api(
        write_options=SYNCHRONOUS
    )

    print(
        f"InfluxDB : {args.influx_url}",
        flush=True
    )

    print(
        f"Bucket : {args.influx_bucket}",
        flush=True
    )

    mqtt_client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2
    )

    mqtt_client.username_pw_set(
        args.mqtt_username,
        args.mqtt_password
    )

    mqtt_client.tls_set(
        ca_certs=args.mqtt_tls_ca
    )

    mqtt_client.on_connect = build_on_connect(
        MQTT_TOPIC_FILTER
    )

    mqtt_client.on_message = build_on_message(
        write_api,
        args.influx_bucket,
        args.influx_org
    )

    print(
        f"Connexion MQTT à "
        f"{args.mqtt_host}:{args.mqtt_port}...",
        flush=True
    )

    mqtt_client.connect(
        args.mqtt_host,
        args.mqtt_port,
        keepalive=60
    )

    mqtt_client.loop_forever()


if __name__ == "__main__":
    main()
