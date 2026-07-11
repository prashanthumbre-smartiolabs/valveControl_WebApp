#!/usr/bin/env python3
"""MQTT monitor for HiveMQ Cloud topics.

Run from PowerShell or console:
    python mqtt_monitor.py

Requires: paho-mqtt
Install with:
    pip install paho-mqtt
"""

import ssl
import sys
from datetime import datetime

import paho.mqtt.client as mqtt

# HiveMQ Cloud settings
BROKER_HOST = "f300a0994f29470fab717f654254645a.s1.eu.hivemq.cloud"
BROKER_PORT = 8883
USERNAME = "prashant.humbre"
PASSWORD = "Prash@6395"

TOPICS = [
    ("/SmartIOLabs/ValveController/getStatus", 0),
    ("/SmartIOLabs/ValveController/control", 0),
]


def format_payload(payload: bytes) -> str:
    try:
        return payload.decode("utf-8")
    except Exception:
        return repr(payload)


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"Connected to MQTT broker {BROKER_HOST}:{BROKER_PORT} successfully.")
        print("Subscribing to topics...")
        for topic, qos in TOPICS:
            client.subscribe(topic, qos)
            print(f"  - {topic} (QoS {qos})")
        print("Waiting for messages. Press Ctrl+C to exit.\n")
    else:
        print(f"Failed to connect, return code {rc}")
        sys.exit(1)


def on_message(client, userdata, msg):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    payload = format_payload(msg.payload)
    print(f"[{now}] Topic: {msg.topic}\nPayload: {payload}\n")


def on_disconnect(client, userdata, rc):
    print("Disconnected from MQTT broker.")
    if rc != 0:
        print(f"Unexpected disconnect (rc={rc}).")


def main():
    client = mqtt.Client()
    client.username_pw_set(USERNAME, PASSWORD)
    client.tls_set_context(ssl.create_default_context())
    client.tls_insecure_set(False)

    client.on_connect = on_connect
    client.on_message = on_message
    client.on_disconnect = on_disconnect

    try:
        client.connect(BROKER_HOST, BROKER_PORT, keepalive=60)
    except Exception as exc:
        print(f"Unable to connect to MQTT broker: {exc}")
        sys.exit(1)

    try:
        client.loop_forever()
    except KeyboardInterrupt:
        print("\nStopping MQTT monitor...")
        client.disconnect()


if __name__ == "__main__":
    main()
