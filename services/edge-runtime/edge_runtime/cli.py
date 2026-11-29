from __future__ import annotations

import argparse
import json
import os
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

from edge_runtime.consumer import IngestProcessor, IngestSettings, MqttMeasurementConsumer, QuarantineStore
from edge_runtime.events import MeasurementEventFactory
from edge_runtime.mqtt import MqttPublisher, MqttSettings
from edge_runtime.pipeline import flush_outbox
from edge_runtime.profile import SignalProfile
from edge_runtime.sensor_profile import PhysicalSignalProfile
from edge_runtime.serial_ingest import run_serial_ingest
from edge_runtime.source import generate_samples
from edge_runtime.spool import SqliteOutbox


DEFAULT_PROFILE = Path(__file__).resolve().parents[1] / "profiles" / "demo_temperature.json"
DEFAULT_SPOOL = Path.home() / ".nomoyra" / "edge-runtime" / "outbox.sqlite3"


def build_topic(event: dict) -> str:
    return (
        f"nomoyra/v1/tenants/{event['tenant_id']}/sites/{event['site_id']}"
        f"/assets/{event['asset_id']}/signals/{event['signal_id']}/measurements"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Nomoyra Grid Twin simulation-first Edge Acquisition Runtime")
    parser.add_argument("--profile", type=Path, default=DEFAULT_PROFILE)
    parser.add_argument("--spool", type=Path, default=DEFAULT_SPOOL)
    commands = parser.add_subparsers(dest="command", required=True)
    simulate = commands.add_parser("simulate", help="generate canonical SIMULATED MeasurementEvents into the durable outbox")
    simulate.add_argument("--count", type=int, default=10)
    simulate.add_argument("--start-sequence", type=int, default=0)
    publish = commands.add_parser("publish", help="publish pending outbox events to MQTT with QoS 1")
    publish.add_argument("--limit", type=int, default=100)
    commands.add_parser("status", help="show local outbox counts")
    consume = commands.add_parser("consume", help="forward tenant-scoped MQTT messages to the authenticated Platform API")
    consume.add_argument("--quarantine", type=Path, default=DEFAULT_SPOOL.with_name("quarantine.sqlite3"))
    serial = commands.add_parser("serial-ingest", help="read DS18B20 JSON frames from the ESP32-S3 USB serial port")
    serial.add_argument("--port", required=True, help="Windows COM port, e.g. COM5")
    serial.add_argument("--baud", type=int, default=115200)
    serial.add_argument("--sensor-profile", type=Path, required=True)
    serial.add_argument("--quarantine", type=Path, default=DEFAULT_SPOOL.with_name("serial-quarantine.sqlite3"))
    serial.add_argument("--publish", action="store_true", help="publish each accepted event after durable SQLite enqueue")

    args = parser.parse_args()
    if args.command == "consume":
        ingest_settings = IngestSettings.from_env()
        processor = IngestProcessor(ingest_settings, QuarantineStore(args.quarantine))
        mqtt_settings = replace(MqttSettings.from_env(), client_id=os.getenv("EDGE_MQTT_INGEST_CLIENT_ID", "nomoyra-edge-ingestor"))
        MqttMeasurementConsumer(mqtt_settings, ingest_settings, processor).run()
        return 0

    spool = SqliteOutbox(args.spool)
    if args.command == "serial-ingest":
        profile = PhysicalSignalProfile.from_file(args.sensor_profile)
        quarantine = QuarantineStore(args.quarantine)
        if args.publish:
            with MqttPublisher(MqttSettings.from_env()) as publisher:
                run_serial_ingest(args.port, args.baud, spool, quarantine, profile, publisher=publisher)
        else:
            run_serial_ingest(args.port, args.baud, spool, quarantine, profile)
        return 0
    if args.command == "simulate":
        profile = SignalProfile.from_file(args.profile)
        factory = MeasurementEventFactory(profile)
        inserted = 0
        duplicates = 0
        for sequence, value, acquired_at in generate_samples(profile, args.count, start_at=datetime.now(timezone.utc)):
            event = factory.create(value, args.start_sequence + sequence, acquired_at)
            if spool.enqueue(build_topic(event), event):
                inserted += 1
            else:
                duplicates += 1
        print(json.dumps({
            "mode": "SIMULATION_ONLY", "profile": profile.profile_name,
            "inserted": inserted, "duplicates": duplicates, "outbox": spool.stats(),
            "note": "No physical device was read and no MeasurementEvent was written to PostgreSQL.",
        }, indent=2))
        return 0
    if args.command == "publish":
        with MqttPublisher(MqttSettings.from_env()) as publisher:
            report = flush_outbox(spool, publisher, limit=args.limit)
        print(json.dumps({"published_qos1": report.published, "failed": report.failed,
                          "remaining": report.remaining}, indent=2))
        return 1 if report.failed else 0
    print(json.dumps(spool.stats(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
