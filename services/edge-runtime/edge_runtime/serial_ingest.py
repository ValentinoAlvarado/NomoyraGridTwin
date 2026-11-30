from __future__ import annotations

import json
import logging
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Protocol
from uuid import UUID, uuid5

from edge_runtime.events import validate_measurement_event
from edge_runtime.profile import SignalProfile
from edge_runtime.sensor_profile import PhysicalSignalProfile
from edge_runtime.spool import SqliteOutbox
from edge_runtime.topics import build_measurement_topic


LOGGER = logging.getLogger("nomoyra.edge.serial")
RAW_FRAME_VERSION = "nomoyra.esp32.raw.v1"
DS18B20_MIN_C = -55.0
DS18B20_MAX_C = 125.0


class Publisher(Protocol):
    def publish(self, topic: str, payload: str) -> None: ...


def enqueue_serial_line(line: str | bytes, spool: SqliteOutbox) -> str:
    """Compatibility parser for already-canonical MeasurementEvent JSONL."""
    if isinstance(line, bytes):
        try:
            raw = line.decode("utf-8", errors="strict").strip()
        except UnicodeDecodeError as exc:
            raise ValueError("Serial event line must be UTF-8") from exc
    else:
        raw = line.strip()

    if not raw:
        return "empty"
    if not raw.startswith("{"):
        raise ValueError("Serial line is not a JSON MeasurementEvent")
    try:
        event = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("Serial line contains invalid JSON") from exc
    validate_measurement_event(event)
    topic = build_measurement_topic(event)
    return "queued" if spool.enqueue(topic, event) else "duplicate"


def build_ds18b20_event(
    frame: dict,
    profile: PhysicalSignalProfile,
    *,
    acquired_at: datetime | None = None,
) -> dict | None:
    """Convert an ESP32 raw sensor frame to the canonical MeasurementEvent.

    The host timestamps receipt/acquisition because the USB node has no wall-clock
    authority in this first revision. Device uptime and boot UUID remain traceable.
    """
    if not isinstance(frame, dict):
        raise ValueError("ESP32 raw frame must be a JSON object")
    if frame.get("frame_version") != RAW_FRAME_VERSION:
        raise ValueError(f"Unsupported ESP32 frame_version: {frame.get('frame_version')!r}")
    if frame.get("sensor_model") != "DS18B20":
        raise ValueError("The physical profile accepts DS18B20 frames only")

    try:
        boot_id = UUID(str(frame["boot_id"]))
    except (KeyError, ValueError, TypeError) as exc:
        raise ValueError("ESP32 boot_id must be a UUID") from exc
    sequence = frame.get("sequence_number")
    uptime_ms = frame.get("uptime_ms")
    if isinstance(sequence, bool) or not isinstance(sequence, int) or sequence < 0:
        raise ValueError("ESP32 sequence_number must be a non-negative integer")
    if isinstance(uptime_ms, bool) or not isinstance(uptime_ms, int) or uptime_ms < 0:
        raise ValueError("ESP32 uptime_ms must be a non-negative integer")

    sensor_status = frame.get("sensor_status")
    if sensor_status == "DISCONNECTED":
        return None
    if sensor_status != "OK":
        raise ValueError(f"Unsupported DS18B20 sensor_status: {sensor_status!r}")

    value = frame.get("temperature_c")
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
        raise ValueError("DS18B20 temperature_c must be a finite number")
    value = float(value)
    if not DS18B20_MIN_C <= value <= DS18B20_MAX_C:
        raise ValueError("DS18B20 reading is outside its supported physical range")

    timestamp = acquired_at or datetime.now(timezone.utc)
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        raise ValueError("Host acquisition timestamp must be timezone-aware")
    timestamp = timestamp.astimezone(timezone.utc)
    stamp = timestamp.isoformat(timespec="milliseconds").replace("+00:00", "Z")

    # Deterministic ID: retransmission of the same frame after USB/broker failure
    # produces the same event_id, while each boot/sequence/signal tuple is unique.
    event_id = uuid5(UUID(profile.device_id), f"{boot_id}:{sequence}:{profile.signal_id}")
    sensor_address = frame.get("sensor_address")
    correlation_id = str(boot_id)
    if isinstance(sensor_address, str) and sensor_address:
        correlation_id = f"{boot_id}:{sensor_address}"[:128]

    event = {
        "schema_version": "1.0",
        "event_id": str(event_id),
        "tenant_id": profile.tenant_id,
        "site_id": profile.site_id,
        "asset_id": profile.asset_id,
        "device_id": profile.device_id,
        "signal_id": profile.signal_id,
        "timestamp_acquired": stamp,
        "timestamp_received": stamp,
        "sequence_number": sequence,
        "source_protocol": profile.source_protocol,
        "register_map_version": "NMY-ESP32-DS18B20-0.1",
        "value": value,
        "unit": profile.unit,
        "quality": "GOOD",
        "provenance": "MEASURED",
        "correlation_id": correlation_id,
    }
    validate_measurement_event(event)
    return event


def enqueue_esp32_raw_line(
    line: str | bytes,
    spool: SqliteOutbox,
    profile: PhysicalSignalProfile,
    *,
    acquired_at: datetime | None = None,
) -> str:
    if isinstance(line, bytes):
        try:
            raw = line.decode("utf-8", errors="strict").strip()
        except UnicodeDecodeError as exc:
            raise ValueError("ESP32 serial frame must be UTF-8") from exc
    else:
        raw = line.strip()
    if not raw:
        return "empty"
    if not raw.startswith("{"):
        raise ValueError("Serial line is not an ESP32 JSON frame")
    try:
        frame = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("ESP32 serial frame contains invalid JSON") from exc

    event = build_ds18b20_event(frame, profile, acquired_at=acquired_at)
    if event is None:
        return "sensor_unavailable"
    topic = build_measurement_topic(event)
    return "queued" if spool.enqueue(topic, event) else "duplicate"


def run_serial_ingest(
    port: str,
    baud_rate: int,
    spool: SqliteOutbox,
    quarantine,
    profile: PhysicalSignalProfile,
    *,
    publisher: Publisher | None = None,
) -> None:
    """Read ESP32 USB CDC JSONL frames and persist them before optional MQTT publish."""
    if not port.strip():
        raise ValueError("Serial port is required")
    if baud_rate < 1200 or baud_rate > 2_000_000:
        raise ValueError("Serial baud rate must be between 1200 and 2000000")

    try:
        import serial
    except ImportError as exc:
        raise RuntimeError("Install services/edge-runtime requirements to use serial-ingest") from exc

    from edge_runtime.pipeline import flush_outbox

    LOGGER.info("Opening ESP32 USB serial port %s at %d baud", port, baud_rate)
    with serial.Serial(port=port, baudrate=baud_rate, timeout=1.0) as connection:
        while True:
            raw_bytes = connection.readline()
            if not raw_bytes:
                continue
            raw = raw_bytes.decode("utf-8", errors="replace").strip()
            if not raw:
                continue
            try:
                outcome = enqueue_esp32_raw_line(raw, spool, profile)
            except ValueError as exc:
                quarantine.put(f"serial://{port}", raw, f"Invalid ESP32 raw frame: {exc}")
                LOGGER.warning("ESP32 frame quarantined: %s", exc)
                continue

            if outcome == "queued":
                LOGGER.info("ESP32 DS18B20 MeasurementEvent persisted to SQLite outbox")
                if publisher is not None:
                    report = flush_outbox(spool, publisher, limit=1)
                    if report.failed:
                        LOGGER.warning("MQTT publish failed; event remains pending in SQLite outbox")
            elif outcome == "duplicate":
                LOGGER.info("Duplicate ESP32 frame ignored by outbox")
            elif outcome == "sensor_unavailable":
                LOGGER.warning("DS18B20 unavailable; no zero or fabricated reading was emitted")
