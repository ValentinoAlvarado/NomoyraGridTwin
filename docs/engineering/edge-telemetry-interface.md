# Edge Telemetry Interface — NG-EDGE-IF-001

**Revision:** 0.1 · **Status:** simulation interface baseline; pending OT/security review.

## 1. MQTT topic

    nomoyra/v1/tenants/{tenant_id}/sites/{site_id}/assets/{asset_id}/signals/{signal_id}/measurements

All identifiers are UUID/ULID values matching the canonical contracts. The topic scopes routing; the payload repeats tenant/site/asset/signal identifiers so consumers can reject topic/payload mismatches.

## 2. Payload

Payload is the canonical MeasurementEvent v1.0 JSON Schema defined in packages/contracts/schemas/nomoyra-contracts.schema.json. No parallel Edge-only payload shape is allowed.

Required traceability fields include event_id, tenant_id, site_id, asset_id, signal_id, timestamp_acquired, timestamp_received, value, unit, quality, and provenance. Device identity, device timestamp, sequence and source protocol are included when available.

## 3. Quality and provenance

- quality describes validity/freshness of the sample: GOOD, UNCERTAIN, BAD, STALE, NOT_AVAILABLE.
- provenance distinguishes MEASURED, OEM_REPORTED, ESTIMATED, FORECAST, SIMULATED, and COMMANDED.
- A synthetic source must use source_protocol=SIMULATION and provenance=SIMULATED.
- Out-of-profile-range samples are retained with quality=BAD; values are not silently clipped.
- Missing/stale data must not be emitted as GOOD or replaced with invented values.

## 4. Outbox and delivery

The local SQLite outbox uses event_id as a unique key and retains published delivery history. Failed publishes remain pending with bounded exponential retry delay. MQTT QoS 1 is at-least-once; a consumer must deduplicate by event_id. This is not exactly-once processing.

## 5. Security

- Non-loopback brokers require trusted CA verification.
- Client certificate/key and username/password can be configured when required by broker policy.
- Plaintext is accepted only for explicit loopback development mode.
- Production broker ACLs must bind a gateway identity to its tenant/site topic namespace.
- A topic tenant identifier is routing metadata, not proof of tenant identity; the ingestion consumer must authenticate the gateway independently and verify topic/payload/database scope.
- MQTT is telemetry/event transport only. It is not the command plane or WebRTC transport.

## 6. Not in scope for revision 0.1

Physical Modbus/CAN drivers, register maps, calibration, hardware commissioning, MQTT-to-PostgreSQL ingestion, command dispatch and safety functions.
