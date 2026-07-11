# SmartIOLabs ValveControl WebApp

A Flask-based dashboard to monitor and control MQTT-enabled solenoid valve devices for irrigation.

This project includes:
- A web dashboard to add devices by MAC address, view status, and send ON/OFF commands
- An MQTT monitor script for quick topic-level debugging from console/PowerShell
- JSON schema/reference files for command and status payloads

## Features

- Connects to HiveMQ Cloud over TLS
- Publishes valve control commands per device MAC address
- Subscribes to per-device status topics
- Device onboarding using MAC address from UI
- Dashboard with modern UI, dark mode toggle, and auto-refresh toggle
- Raw payload view for debugging

## Project Structure

- web_app.py: Flask app + MQTT publish/subscribe integration
- mqtt_monitor.py: Console MQTT monitor script for base topics
- start_server.ps1: PowerShell startup script for the Flask web server
- templates/index.html: Web UI template
- templates/SmartIOLabs_Logo.png: Dashboard logo asset
- device_payload_schema.json: JSON schema and examples for command/status payloads
- MQTT_Payload_Spec.md: Human-readable MQTT payload and connection spec
- requirements.txt: Python dependency list

## MQTT Configuration

Current broker configuration used by the scripts:

- Broker host: f300a0994f29470fab717f654254645a.s1.eu.hivemq.cloud
- TLS MQTT port: 8883
- TLS WebSocket URL: wss://f300a0994f29470fab717f654254645a.s1.eu.hivemq.cloud:8884/mqtt
- Username: prashant.humbre
- Password: Prash@6395

Important:
- Credentials are currently hardcoded for quick testing.
- For production, move credentials to environment variables.

## MQTT Topics Used

Web app per-device topics:

- Command publish topic: /SmartIOLabs/VC/<MAC Address>/cmd
- Status subscribe topic: /SmartIOLabs/VC/<MAC Address>/status

Monitor script topics:

- /SmartIOLabs/ValveController/getStatus
- /SmartIOLabs/ValveController/control

## Expected Payloads

### Command Payload (App to Device)

```json
{
  "mac_address": "AA:BB:CC:11:22:33",
  "message_type": "command",
  "command": "ON",
  "timestamp": "2026-06-25T12:00:00Z",
  "source": "web_app"
}
```

### Status Payload (Device to App)

```json
{
  "mac_address": "AA:BB:CC:11:22:33",
  "message_type": "status",
  "timestamp": "2026-06-25T12:01:00Z",
  "fw_version": "1.0.3",
  "hw_version": "1.2",
  "ssid": "TerraceGardenWiFi",
  "rssi": -58,
  "valve_status": "OFF",
  "temperature": 29.3,
  "humidity": 65.2,
  "battery_voltage": 3.7,
  "uptime_seconds": 4521,
  "ip_address": "192.168.1.45",
  "signal_strength": -58,
  "water_flow_lpm": 0.0,
  "last_command": "OFF"
}
```

For complete schema definitions, see:
- device_payload_schema.json
- MQTT_Payload_Spec.md

## Prerequisites

- Python 3.10+
- Internet access to HiveMQ Cloud broker

## Setup

1. Open PowerShell in the project directory.
2. Create and activate a virtual environment (recommended).
3. Install dependencies.

Example commands:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Note:
- requirements.txt includes Flask and paho-mqtt.

## Run

### Start the Web App

```powershell
python web_app.py
```

### Start the Web App Using Script (Recommended)

```powershell
.\start_server.ps1
```

Optional flags:

```powershell
.\start_server.ps1 -InstallDeps
.\start_server.ps1 -UseVenv -InstallDeps
```

What flags do:
- `-InstallDeps`: installs packages from `requirements.txt` before starting
- `-UseVenv`: creates/uses `.venv` and runs server from virtual environment

Open in browser:
- http://127.0.0.1:5000

### Start the MQTT Console Monitor

```powershell
python mqtt_monitor.py
```

## How to Use the Dashboard

1. Open the web app in browser.
2. Add a device using MAC format like AA:BB:CC:11:22:33.
3. Use Turn ON / Turn OFF buttons to publish command payloads.
4. Watch device status values and raw JSON payload updates.
5. Optionally enable:
   - Dark mode toggle
   - Auto-refresh toggle (15-second refresh)

## API Endpoint

- GET /api/devices

Returns current in-memory status map for known devices.

## Known Notes

- Device list and statuses are in-memory only; restarting the app clears them.
- Flask development server is not for production deployment.
- app.secret_key in web_app.py should be replaced with a secure secret for production.

## Recommended Next Improvements

- Move MQTT credentials and Flask secret to environment variables
- Persist known devices/statuses in a database
- Add authentication for dashboard access
- Add structured logs and health-check endpoint
- Add Docker support

## License

Add your preferred license for internal/commercial distribution.
