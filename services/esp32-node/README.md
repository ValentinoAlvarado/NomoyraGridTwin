# Nomoyra Embedded Acquisition Node — ESP32-S3

**Revision:** 0.1 · **Function:** PV module rear-surface temperature acquisition only.

## Hardware

- ESP32-S3-DevKitC-1 N16R8.
- One DS18B20 waterproof probe, three-wire powered mode.
- One 4.7 kΩ pull-up resistor from DATA to 3.3 V.
- USB-C data cable to the Windows Edge Runtime host.
- Small low-voltage prototype board and strain relief for the sensor cable.

Local ambient temperature, humidity, irradiance and wind sensors are **deferred**. Forecast weather covariates can be obtained digitally through Open-Meteo Forecast. Satellite GHI is an optional Professional/Enterprise product, not assumed free. The DS18B20 is not an ambient sensor: it measures the module backsheet. The DS18B20 is not an ambient weather sensor: it measures the PV module backsheet temperature, which can help calibrate the panel thermal model.

## Wiring

| ESP32-S3 | Connection |
|---|---|
| 3V3 | DS18B20 VDD |
| GND | DS18B20 GND |
| GPIO4 | DS18B20 DATA |
| 4.7 kΩ | Between DATA and 3V3 |

Use external 3.3V supply mode, not parasite power. Keep leads short during the first bench test. The probe is attached to the module rear surface using suitable thermal contact and a small insulating patch over the probe; do not puncture or damage the module backsheet. The reading is a backsheet temperature proxy, not cell-junction temperature.

## Firmware behavior

- 12-bit DS18B20 conversion, sampled every 10 seconds.
- USB serial JSON Lines at 115200 baud.
- Each frame includes protocol version, boot UUID, sequence number, uptime, sensor ROM address and status.
- No Wi-Fi, NTP, MQTT credentials, database credentials, relay outputs or control commands.
- No timestamps are fabricated on the ESP32. The PC Edge runtime timestamps acquisition when the frame is received and preserves boot/sequence for traceability.
- A disconnected or invalid sensor emits a status frame without a temperature value. The host does not substitute zero.

## Build

Install PlatformIO Core 6.1.18 or use the VS Code extension. The firmware toolchain is independent of the shared Python `.venv`.

```powershell
cd services/esp32-node
pio run
pio device list
pio run --target upload --upload-port COM5
pio device monitor --port COM5 --baud 115200
```

## Registry prerequisites

Before telemetry can be posted, create the following protected records in Platform API using a legitimate authenticated operator:

1. Site under the real tenant.
2. Asset `PV_MODULE` for the CSUN165-36M panel.
3. Device `DAQ`, protocol `SERIAL`, manufacturer `Espressif`, model `ESP32-S3-DevKitC-1 N16R8`.
4. Signal `pv.module.back_temperature`, quantity `TEMPERATURE`, unit `Cel`, value type `NUMBER`, direction `NOT_APPLICABLE`, source protocol `ONEWIRE`, provenance policy `MEASURED`.

Copy the issued tenant/site/asset/device/signal UUIDs into `services/edge-runtime/profiles/physical_pv_temperature.json` (create this local file by copying the example and editing it). The all-zero UUID example is intentionally rejected by the loader.

## USB serial → SQLite → MQTT → Platform API

With the firmware connected to COM5 and the Edge runtime installed in the existing project `.venv`, run from repository root:

```powershell
$env:PYTHONPATH = Join-Path $PWD "services\\edge-runtime"
python -m edge_runtime.cli --spool "$HOME\\.nomoyra\\edge-runtime\\esp32.sqlite3" serial-ingest --port COM5 --baud 115200 --sensor-profile services/edge-runtime/profiles/physical_pv_temperature.json
```

The PC timestamps each received frame, builds a canonical `MeasurementEvent` with `source_protocol=ONEWIRE` and `provenance=MEASURED`, and commits it to SQLite before any MQTT publish. The deterministic event ID is derived from device UUID, boot UUID, sequence and signal UUID, so a repeated frame is idempotent.

To publish live to the local loopback Mosquitto broker, add `--publish` and enable the explicit local-only transport flag:

```powershell
$env:EDGE_MQTT_ALLOW_INSECURE_LOCAL = "true"
python -m edge_runtime.cli --spool "$HOME\\.nomoyra\\edge-runtime\\esp32.sqlite3" serial-ingest --port COM5 --baud 115200 --sensor-profile services/edge-runtime/profiles/physical_pv_temperature.json --publish
```

Run the separate `consume` process with a real gateway JWT to forward into Platform API. The ESP32 never holds a bearer token and never connects to PostgreSQL.

## Purchase scope\n\nStage 1 purchases are limited to the ESP32-S3 DevKitC-1 N16R8, one DS18B20 waterproof probe, one 4.7 kΩ pull-up, a small breadboard and a short jumper set (only if these materials are not already available). See the staged price list in docs/engineering/embedded-node-and-instrumentation-plan.md. A USB-C data cable is needed only if one is not already owned.\n\nDo not buy a local weather station or electrical meter in this first stage. PV voltage/current/energy metering is Stage 2 and requires an approved Measurement Point Schedule, verified panel/controller topology, shunt sizing, protective devices and isolated interface.\n\n## Excluded from this revision

No voltage/current/energy measurement, PV switching, PWM, relay or contactor control, BESS, PCS, inverter, MPPT or BMS access. Electrical measurement is a separate stage using a specified DC meter/shunt or documented OEM interface. Never connect the panel, battery or AC conductors directly to ESP32 GPIO/ADC.
