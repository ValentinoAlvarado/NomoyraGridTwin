# Nomoyra Grid Twin — Edge Acquisition Runtime

**Release:** 0.1.2 · **State:** simulation-first runtime plus first ESP32-S3/DS18B20 USB-serial acquisition path; electrical meter/Modbus/CAN drivers remain disabled.

The Edge runtime is separate from the Omniverse Kit runtime and from the Platform API. It reads a versioned signal profile, produces canonical MeasurementEvent records, stores them in a durable local SQLite outbox, and can publish them to MQTT 5 using QoS 1.

## What this version does

- Generates deterministic synthetic temperature samples for a demonstration signal.
- Marks every event with source_protocol=SIMULATION and provenance=SIMULATED.
- Validates every event against the canonical MeasurementEvent JSON Schema.
- Preserves tenant/site/asset/device/signal identifiers in the event and topic.
- Persists events in SQLite with unique event_id, retry schedule, attempt count and delivery history.
- Publishes with MQTT 5 / QoS 1; the outbox is marked published only after Paho reports publication completion.
- Uses TLS CA verification for non-loopback brokers. Plaintext is allowed only when an explicit development flag is enabled and the host is loopback.

## What it does not do

- It can ingest DS18B20 rear-surface temperature frames from the first ESP32-S3 node over USB serial. It still does not read PV voltage/current/power or the CSUN module's electrical output.
- It does not contain Modbus RTU/TCP or CAN drivers, register maps, calibration data, or electrical scaling for real hardware.
- It never connects directly to PostgreSQL. Its MQTT consumer forwards events through the protected Platform API using a gateway JWT.
- It does not implement Modbus RTU/TCP, CAN, BMS, PCS or MPPT drivers; those require verified OEM manuals, register maps and physical interface requirements.
- It does not dispatch commands or write to PCS/BESS/BMS devices.

The simulation profile IDs are synthetic and are not registered in nomoyra_grid_twin_dev. The separate physical PV temperature profile example contains all-zero placeholder UUIDs and is deliberately rejected by the physical profile loader until replaced with actual Site/Asset/Device/Signal IDs issued by Platform API.

## Install into the shared PyCharm environment

From the repository root with .venv activated:

    python -m pip install --dry-run -r services/edge-runtime/requirements-dev.txt

Review the proposed changes first. This service is independent of CUDA; do not reinstall or upgrade PyTorch as part of Edge installation. If resolution is clean, install with:

    python -m pip install -r services/edge-runtime/requirements-dev.txt

## Generate synthetic events

    $env:PYTHONPATH = Join-Path $PWD "services\\edge-runtime"
    python -m edge_runtime.cli simulate --count 10
    python -m edge_runtime.cli status

The default outbox is stored outside the repository at %USERPROFILE%\\.nomoyra\\edge-runtime\\outbox.sqlite3.

## Start a local development broker (optional)

The development-only Mosquitto configuration listens on the host loopback interface:

    docker compose -f infra/mqtt/compose.yaml up -d

It permits anonymous access only because Docker publishes it on 127.0.0.1:1883. Never expose this broker to a LAN, VPN or public interface. It is not a production configuration.

Allow plaintext only for that local broker, then publish:

    $env:EDGE_MQTT_ALLOW_INSECURE_LOCAL = "true"
    python -m edge_runtime.cli publish
    python -m edge_runtime.cli status

Production/non-loopback deployments require a trusted CA file; configure MQTT credentials and client certificate/key where the broker policy requires them. Certificate verification is never disabled by this runtime.

## Delivery semantics

SQLite outbox insertion is idempotent by event_id. MQTT QoS 1 provides at-least-once delivery, so a message can be delivered more than once across a failure boundary. The downstream ingestion service must deduplicate by event_id; this runtime does not claim exactly-once processing. Published rows remain in the local outbox for diagnostics and require an explicit retention policy before long-term deployment.

## Tests

    $env:PYTHONPATH = Join-Path $PWD "services\\edge-runtime"
    python -m pytest services/edge-runtime/tests -q


## Consume MQTT and forward into Platform API

The consumer does not connect to PostgreSQL. It subscribes to a tenant-specific MQTT topic filter and posts canonical events to the protected `POST /v1/measurements` endpoint. Platform API verifies the RS256 gateway token, role, site scope, registered asset/signal/device and PostgreSQL RLS context.

Set these process environment variables outside the repository:

- `EDGE_INGEST_API_URL`: `http://127.0.0.1:8000/v1/measurements` for local loopback only; remote APIs require HTTPS.
- `EDGE_INGEST_TENANT_ID`: the UUID scope assigned to this gateway.
- `EDGE_INGEST_BEARER_TOKEN`: real RS256 access token issued by the identity provider with role `telemetry_ingestor` and explicit `site_ids`. Never commit or paste this value.
- `EDGE_MQTT_INGEST_CLIENT_ID`: stable persistent-session client ID (default `nomoyra-edge-ingestor`).

Run the consumer:

```powershell
$env:PYTHONPATH = Join-Path $PWD "services\\edge-runtime"
python -m edge_runtime.cli consume
```

QoS 1 messages are acknowledged only after API acceptance (201/200) or durable local quarantine of a permanent validation/4xx error. 401/403, network errors, 429 and 5xx remain unacknowledged; the consumer disconnects so the broker can redeliver from its persistent MQTT session. API ingestion is idempotent by `event_id`: identical replays return HTTP 200; conflicting content returns HTTP 409 and is quarantined.

The development Mosquitto broker is anonymous/plaintext and loopback-only. It does not authenticate gateways and must not be exposed to a LAN, VPN or public interface. Shared deployments require TLS, per-gateway credentials or mTLS, and broker ACLs binding gateway identity to tenant/site topics.


## Physical sensor input: ESP32-S3 + DS18B20

The first real acquisition path is a USB CDC JSONL sensor frame from `services/esp32-node`. It measures only PV module rear-surface temperature. The host requires a versioned physical signal profile with non-placeholder registry UUIDs and converts the raw frame to a canonical MeasurementEvent:

```powershell
$env:PYTHONPATH = Join-Path $PWD "services\\edge-runtime"
python -m edge_runtime.cli --spool "$HOME\\.nomoyra\\edge-runtime\\esp32.sqlite3" serial-ingest --port COM5 --baud 115200 --sensor-profile services/edge-runtime/profiles/physical_pv_temperature.json
```

Copy `services/edge-runtime/profiles/physical_pv_temperature.example.json` to `physical_pv_temperature.json` and replace every UUID with the actual Site/Asset/Device/Signal IDs issued by the protected API. The physical loader rejects all-zero IDs.

The ESP32 emits a boot UUID, sequence, uptime, ROM address and status. The PC supplies acquisition/receipt timestamps because the initial firmware deliberately does not invent a device wall-clock timestamp. Event ID is deterministic from device UUID + boot UUID + sequence + signal UUID. A disconnected probe emits no value and the host stores no fabricated zero.

The first prototype does not need local Wi-Fi, MQTT credentials, a database password or API token on the ESP32. USB connects it to the Edge PC; Edge owns the outbox and authenticated gateway integration. Local ambient temperature/humidity/wind/irradiance sensors are deferred; GHI satellite and NWP weather covariates are handled by the separate Weather Ingestion service.

Firmware and sensor wiring: [ESP32-S3 node documentation](../esp32-node/README.md).

## Read-only Modbus map validation

The USB Modbus bridge validates the mapping structure before opening the serial port. The validator rejects invalid unit IDs, function codes outside FC02/FC04, overlapping blocks, address overflow, invalid field widths, non-finite scales, missing units and unsupported float word orders. This proves structural consistency only; it does not verify OEM register addresses, scaling, device model/firmware, terminal wiring or live measurements. Maps with `protocol_data_verified=false` continue to produce `UNCERTAIN` events.

Run the structural check and focused tests from the repository root:

```powershell
$env:PYTHONPATH = Join-Path $PWD "services\edge-runtime"
.venv\Scripts\python.exe -m edge_runtime_modbus.validate_mapping services/edge-runtime/edge_runtime_modbus/profiles/ng165_usb_modbus_mapping.example.json
.venv\Scripts\python.exe -m pytest services/edge-runtime/edge_runtime_modbus/tests -q
```
