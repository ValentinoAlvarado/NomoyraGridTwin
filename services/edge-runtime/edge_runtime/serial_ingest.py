from __future__ import annotations

import logging
from typing import Protocol

from edge_runtime.events import validate_measurement_event
from edge_runtime.spool import SqliteOutbox
from edge_runtime.topics import build_measurement_topic


LOGGER = logging.getLogger("nomoyra.edge.serial")


class Publisher(Protocol):
    def publish(self, topic: str, payload: str) -> None: ...


def enqueue_serial_line(line: str | bytes, spool: SqliteOutbox) -> str:
    """Parse, validate and durably enqueue one canonical JSONL MeasurementEvent."""
    import json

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


def run_serial_ingest(port: str, baud_rate: int, spool: SqliteOutbox, quarantine, *, publisher: Publisher | None = None) -> None:
    """Read USB CDC/UART JSONL events and persist them before optional MQTT publish."""
    if not port.strip():
        raise ValueError("Serial port is required")
    if baud_rate < 1200 or baud_rate > 2_000_000:
        raise ValueError("Serial baud rate must be between 1200 and 2000000")

    try:
        import serial
    except ImportError as exc:
        raise RuntimeError("Install services/edge-runtime requirements to use serial-ingest") from exc

    from edge_runtime.pipeline import flush_outbox

    LOGGER.info("Opening serial acquisition port %s at %d baud", port, baud_rate)
    with serial.Serial(port=port, baudrate=baud_rate, timeout=1.0) as connection:
        while True:
            raw_bytes = connection.readline()
            if not raw_bytes:
                continue
            raw = raw_bytes.decode("utf-8", errors="replace").strip()
            if not raw:
                continue
            try:
                outcome = enqueue_serial_line(raw, spool)
            except ValueError as exc:
                quarantine.put(f"serial://{port}", raw, f"Invalid serial MeasurementEvent: {exc}")
                LOGGER.warning("Serial message quarantined: %s", exc)
                continue

            if outcome == "queued":
                LOGGER.info("Serial MeasurementEvent persisted to outbox")
                if publisher is not None:
                    report = flush_outbox(spool, publisher, limit=1)
                    if report.failed:
                        LOGGER.warning("MQTT publish failed; event remains pending in SQLite outbox")
            elif outcome == "duplicate":
                LOGGER.info("Duplicate serial event_id ignored by outbox")
