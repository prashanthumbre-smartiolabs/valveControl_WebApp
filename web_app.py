#!/usr/bin/env python3
"""Flask web app for SmartIOLabs valve control.

Run from PowerShell or console:
    python web_app.py

Install dependencies:
    pip install -r requirements.txt
"""

import json
import re
import ssl
from datetime import datetime
from threading import Lock

from flask import Flask, flash, jsonify, redirect, render_template, request, send_from_directory, url_for
import paho.mqtt.client as mqtt

from mqtt_monitor import BROKER_HOST, BROKER_PORT, PASSWORD, USERNAME

app = Flask(__name__)
app.secret_key = "replace-this-secret"

known_devices = []
device_statuses = {}
device_lock = Lock()

mqtt_client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
mqtt_connected = False


def normalize_mac(mac: str) -> str:
    cleaned = re.sub(r"[^0-9A-Fa-f]", "", mac)
    if len(cleaned) != 12:
        raise ValueError("MAC address must contain 12 hexadecimal characters")
    return ":".join(cleaned[i : i + 2] for i in range(0, 12, 2)).upper()


def status_topic(mac: str) -> str:
    return f"/SmartIOLabs/VC/{mac}/status"


def command_topic(mac: str) -> str:
    return f"/SmartIOLabs/VC/{mac}/cmd"


def format_timestamp(ts: str) -> str:
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00")).strftime("%Y-%m-%d %H:%M:%S UTC")
    except Exception:
        return ts


def on_connect(client, userdata, flags, reason_code, properties=None):
    global mqtt_connected
    if reason_code == 0:
        mqtt_connected = True
        print(f"Connected to MQTT broker {BROKER_HOST}:{BROKER_PORT}")
        with device_lock:
            for mac in known_devices:
                topic = status_topic(mac)
                client.subscribe(topic, qos=0)
                print(f"Subscribed to {topic}")
    else:
        print(f"Failed to connect to MQTT broker, reason_code={reason_code}")


def on_disconnect(client, userdata, reason_code, properties=None):
    global mqtt_connected
    mqtt_connected = False
    print(f"Disconnected from MQTT broker (reason_code={reason_code})")


def on_message(client, userdata, msg):
    payload_text = msg.payload.decode("utf-8", errors="replace")
    try:
        payload = json.loads(payload_text)
    except json.JSONDecodeError:
        payload = {"raw": payload_text}

    topic_parts = msg.topic.strip().split("/")
    mac = topic_parts[3] if len(topic_parts) >= 4 else None
    if not mac:
        return

    summary = {
        "mac_address": payload.get("mac_address", mac),
        "message_type": payload.get("message_type", "status"),
        "timestamp": payload.get("timestamp", datetime.utcnow().isoformat() + "Z"),
        "fw_version": payload.get("fw_version"),
        "hw_version": payload.get("hw_version"),
        "ssid": payload.get("ssid"),
        "rssi": payload.get("rssi"),
        "valve_status": payload.get("valve_status"),
        "temperature": payload.get("temperature"),
        "humidity": payload.get("humidity"),
        "battery_voltage": payload.get("battery_voltage"),
        "uptime_seconds": payload.get("uptime_seconds"),
        "ip_address": payload.get("ip_address"),
        "raw_payload": payload,
        "received_at": datetime.utcnow().isoformat() + "Z",
    }

    with device_lock:
        device_statuses[mac] = summary
        if mac not in known_devices:
            known_devices.append(mac)
            client.subscribe(status_topic(mac), qos=0)
            print(f"Auto-subscribed to new device status topic: {status_topic(mac)}")


def ensure_mqtt_running():
    global mqtt_connected
    if mqtt_connected:
        return
    mqtt_client.username_pw_set(USERNAME, PASSWORD)
    mqtt_client.tls_set_context(ssl.create_default_context())
    mqtt_client.tls_insecure_set(False)
    mqtt_client.on_connect = on_connect
    mqtt_client.on_disconnect = on_disconnect
    mqtt_client.on_message = on_message

    try:
        mqtt_client.connect(BROKER_HOST, BROKER_PORT, keepalive=60)
        mqtt_client.loop_start()
    except Exception as exc:
        print(f"Unable to connect to MQTT broker: {exc}")


@app.before_request
def start_mqtt_client():
    ensure_mqtt_running()


@app.route('/logo.png')
def logo():
    return send_from_directory('templates', 'SmartIOLabs_Logo.png')


@app.route("/")
def index():
    with device_lock:
        devices = [
            {
                "mac": mac,
                "status": device_statuses.get(mac, {}),
            }
            for mac in known_devices
        ]
    return render_template("index.html", devices=devices)


@app.route("/add_device", methods=["POST"])
def add_device():
    mac = request.form.get("mac_address", "")
    try:
        normalized_mac = normalize_mac(mac)
    except ValueError as exc:
        flash(str(exc), "danger")
        return redirect(url_for("index"))

    with device_lock:
        if normalized_mac not in known_devices:
            known_devices.append(normalized_mac)
            if mqtt_connected:
                mqtt_client.subscribe(status_topic(normalized_mac), qos=0)
            flash(f"Added device {normalized_mac}", "success")
        else:
            flash(f"Device {normalized_mac} is already added", "warning")

    ensure_mqtt_running()
    return redirect(url_for("index"))


@app.route("/control", methods=["POST"])
def control_device():
    mac = request.form.get("mac_address", "")
    action = request.form.get("action", "")
    try:
        normalized_mac = normalize_mac(mac)
    except ValueError as exc:
        flash(str(exc), "danger")
        return redirect(url_for("index"))

    if action not in {"ON", "OFF"}:
        flash("Invalid action", "danger")
        return redirect(url_for("index"))

    payload = {
        "mac_address": normalized_mac,
        "message_type": "command",
        "command": action,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "source": "web_app",
    }
    topic = command_topic(normalized_mac)
    mqtt_client.publish(topic, json.dumps(payload), qos=0)
    flash(f"Sent {action} command to {normalized_mac}", "success")
    return redirect(url_for("index"))


@app.route("/api/devices")
def api_devices():
    with device_lock:
        return jsonify({mac: device_statuses.get(mac, {}) for mac in known_devices})


if __name__ == "__main__":
    ensure_mqtt_running()
    app.run(host="0.0.0.0", port=5000)
