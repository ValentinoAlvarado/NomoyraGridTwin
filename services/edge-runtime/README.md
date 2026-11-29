# Nomoyra Grid Twin — Edge Acquisition Runtime

**Release:** 0.1.0 · **State:** simulation-first scaffold; no physical driver is enabled.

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

- It does not read the CSUN165-36M or any physical instrument.
- It does not contain Modbus RTU/TCP or CAN drivers, register maps, calibration data, or electrical scaling for real hardware.
- It does not write telemetry into PostgreSQL or call the protected Platform API.
- It does not implement the MQTT-to-Platform-API ingestion consumer yet.
- It does not dispatch commands or write to PCS/BESS/BMS devices.

The example IDs are synthetic and are not registered in nomoyra_grid_twin_dev. Do not use this profile to represent measured equipment data or operating limits. Replace it with IDs from the Site/Asset/Device/Signal registry before any authenticated ingestion integration.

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
