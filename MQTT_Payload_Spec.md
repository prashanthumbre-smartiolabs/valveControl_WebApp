# SmartIOLabs MQTT Payload Specification

## MQTT Connection Details

- **Broker host**: `f300a0994f29470fab717f654254645a.s1.eu.hivemq.cloud`
- **TLS MQTT port**: `8883`
- **TLS WebSocket URL**: `wss://f300a0994f29470fab717f654254645a.s1.eu.hivemq.cloud:8884/mqtt`
- **Username**: `prashant.humbre`
- **Password**: `Prash@6395`
- **Transport**: TLS / secure MQTT

> Note: Keep your MQTT credentials private. Do not commit them to version control.

## Base Topic Prefix

- `/SmartIOLabs/VC/<MAC Address>`

The MAC address must be normalized in the form `AA:BB:CC:11:22:33`.

## Topics

### Publish control commands

- Topic: `/SmartIOLabs/VC/<MAC Address>/cmd`
- Payload: JSON command object

### Subscribe for device status

- Topic: `/SmartIOLabs/VC/<MAC Address>/status`
- Payload: JSON status object

## Expected Command Payload

This is the payload the web app publishes to instruct the valve controller.

```json
{
  "mac_address": "AA:BB:CC:11:22:33",
  "message_type": "command",
  "command": "ON",
  "timestamp": "2026-06-25T12:00:00Z",
  "source": "web_app"
}
```

### Command payload fields

- `mac_address`: String. Normalized MAC address for the target device.
- `message_type`: String. Must be `command`.
- `command`: String. One of `ON` or `OFF`.
- `timestamp`: String. UTC timestamp in ISO 8601 format.
- `source`: String. Origin of the command (e.g. `web_app`). Optional but recommended.

## Expected Status Payload

This is the payload the device sends back on its status topic.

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

### Status payload fields

- `mac_address`: String. Device MAC address.
- `message_type`: String. Must be `status`.
- `timestamp`: String. Device UTC timestamp in ISO 8601 format.
- `fw_version`: String. Firmware version.
- `hw_version`: String. Hardware version.
- `ssid`: String. Connected WiFi SSID.
- `rssi`: Integer. WiFi signal strength in dBm.
- `valve_status`: String. `ON` or `OFF`.
- `temperature`: Number. Temperature in degrees Celsius.
- `humidity`: Number. Relative humidity percentage.
- `battery_voltage`: Number. Optional battery voltage reading.
- `uptime_seconds`: Integer. Device uptime in seconds.
- `ip_address`: String. Device IP address.
- `signal_strength`: Integer. Same as RSSI or additional signal metric.
- `water_flow_lpm`: Number. Optional water flow rate in liters per minute.
- `last_command`: String. Last command received by the device.

## Notes

- The MAC address in the topic path and `mac_address` field should match exactly.
- Use JSON UTF-8 encoding for all payloads.
- Device status payloads should be sent to `/status` so the web app can update its dashboard.
- Control commands should be sent to `/cmd` so the device can act immediately.

## Usage Example

If your device MAC address is `AA:BB:CC:11:22:33`:

- Publish command to: `/SmartIOLabs/VC/AA:BB:CC:11:22:33/cmd`
- Subscribe to status on: `/SmartIOLabs/VC/AA:BB:CC:11:22:33/status`

## Security Recommendation

- Do not store MQTT username/password in a public repository.
- Use environment variables or a secure settings file for production.
- Rotate credentials if they are shared or exposed.
