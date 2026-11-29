from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pytest

from edge_runtime.cli import build_topic
from edge_runtime.events import MeasurementEventFactory
from edge_runtime.mqtt import MqttSettings
from edge_runtime.pipeline import flush_outbox
from edge_runtime.profile import SignalProfile
from edge_runtime.source import generate_samples
from edge_runtime.spool import SqliteOutbox


PROFILE = Path(__file__).resolve().parents[1] / "profiles" / "demo_temperature.json"


class FakePublisher:
    def __init__(self, fail: bool = False):
        self.messages: list[tuple[str, str]] = []
        self.fail = fail

    def publish(self, topic: str, payload: str) -> None:
        if self.fail:
            raise ConnectionError("broker offline")
        self.messages.append((topic, payload))


def make_event(sequence: int = 0, value: float = 35.0) -> dict:
    profile = SignalProfile.from_file(PROFILE)
    sample_time = datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc)
    return MeasurementEventFactory(profile).create(value, sequence, sample_time, received_at=sample_time)


def test_simulator_generates_deterministic_time_series():
    profile = SignalProfile.from_file(PROFILE)
    start = datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc)
    first = list(generate_samples(profile, 4, start_at=start))
    second = list(generate_samples(profile, 4, start_at=start))
    assert first == second
    assert [sample[0] for sample in first] == [0, 1, 2, 3]
    assert first[0][1] == 35.0
    assert first[1][1] > 35.0
    assert first[1][2].isoformat() == "2026-11-29T12:00:01+00:00"


def test_factory_creates_canonical_simulated_measurement_event():
    event = make_event()
    assert event["schema_version"] == "1.0"
    assert event["source_protocol"] == "SIMULATION"
    assert event["provenance"] == "SIMULATED"
    assert event["quality"] == "GOOD"
    assert event["unit"] == "Cel"
    assert event["timestamp_acquired"].endswith("Z")


def test_factory_marks_out_of_configured_range_as_bad_without_clipping():
    event = make_event(value=101.0)
    assert event["quality"] == "BAD"
    assert event["value"] == 101.0


def test_factory_rejects_non_finite_values():
    with pytest.raises(ValueError, match="finite number"):
        make_event(value=float("nan"))


def test_simulation_profile_must_be_explicitly_simulation_only(tmp_path):
    profile_data = json.loads(PROFILE.read_text(encoding="utf-8"))
    profile_data["simulation_only"] = False
    path = tmp_path / "invalid-profile.json"
    path.write_text(json.dumps(profile_data), encoding="utf-8")
    with pytest.raises(ValueError, match="simulation_only=true"):
        SignalProfile.from_file(path)


def test_topic_is_partitioned_by_tenant_site_asset_and_signal():
    event = make_event()
    topic = build_topic(event)
    assert topic == (
        "nomoyra/v1/tenants/10000000-0000-4000-8000-000000000001"
        "/sites/20000000-0000-4000-8000-000000000001"
        "/assets/30000000-0000-4000-8000-000000000001"
        "/signals/50000000-0000-4000-8000-000000000001/measurements"
    )


def test_outbox_is_idempotent_and_retains_published_history(tmp_path):
    spool = SqliteOutbox(tmp_path / "outbox.sqlite3")
    event = make_event()
    assert spool.enqueue(build_topic(event), event) is True
    assert spool.enqueue(build_topic(event), event) is False
    assert len(spool.pending()) == 1
    spool.mark_published(event["event_id"])
    assert spool.pending() == []
    assert spool.stats() == {"total": 1, "pending": 0, "published": 1}


def test_flush_marks_qos1_acknowledged_events_as_published(tmp_path):
    spool = SqliteOutbox(tmp_path / "outbox.sqlite3")
    event = make_event()
    topic = build_topic(event)
    spool.enqueue(topic, event)
    publisher = FakePublisher()
    report = flush_outbox(spool, publisher)
    assert report.published == 1
    assert report.failed == 0
    assert report.remaining == 0
    assert json.loads(publisher.messages[0][1])["event_id"] == event["event_id"]


def test_flush_keeps_event_pending_after_broker_failure(tmp_path):
    spool = SqliteOutbox(tmp_path / "outbox.sqlite3")
    event = make_event()
    spool.enqueue(build_topic(event), event)
    report = flush_outbox(spool, FakePublisher(fail=True))
    assert report.published == 0
    assert report.failed == 1
    assert report.remaining == 1
    with spool._connect() as connection:
        row = connection.execute(
            "SELECT attempts, last_error, next_attempt_at FROM edge_outbox WHERE event_id = ?",
            (event["event_id"],),
        ).fetchone()
    assert row["attempts"] == 1
    assert row["last_error"] == "broker offline"
    assert row["next_attempt_at"] is not None


def test_mqtt_plaintext_is_restricted_to_explicit_loopback_development():
    MqttSettings(host="127.0.0.1", allow_insecure_local=True).validate_transport()
    with pytest.raises(ValueError, match="TLS CA is required"):
        MqttSettings(host="broker.example.net", allow_insecure_local=True).validate_transport()



from edge_runtime.consumer import (
    GatewayAuthorizationError,
    IngestProcessor,
    IngestSettings,
    QuarantineStore,
    RetryableIngestError,
    to_api_measurement,
)


TENANT_ID = "10000000-0000-4000-8000-000000000001"


def make_ingest_processor(tmp_path, status, body=None):
    settings = IngestSettings(
        api_url="http://127.0.0.1:8000/v1/measurements",
        bearer_token="test-token",
        tenant_id=TENANT_ID,
    )
    quarantine = QuarantineStore(tmp_path / "quarantine.sqlite3")
    processor = IngestProcessor(settings, quarantine)
    processor._http_post = lambda event: (status, body)
    return processor, quarantine


def test_api_payload_omits_server_owned_envelope_fields():
    event = make_event()
    body = to_api_measurement(event)
    assert "schema_version" not in body
    assert "tenant_id" not in body
    assert "timestamp_received" not in body
    assert body["event_id"] == event["event_id"]


def test_consumer_forwards_valid_measurement_and_checks_api_confirmation(tmp_path):
    event = make_event()
    processor, quarantine = make_ingest_processor(tmp_path, 201, {"event_id": event["event_id"]})
    outcome = processor.process(build_topic(event), json.dumps(event).encode())
    assert outcome == "accepted"
    assert quarantine.count() == 0


def test_consumer_quarantines_topic_payload_mismatch(tmp_path):
    event = make_event()
    altered = dict(event, site_id="aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa")
    processor, quarantine = make_ingest_processor(tmp_path, 201, {"event_id": altered["event_id"]})
    assert processor.process(build_topic(event), json.dumps(altered).encode()) == "quarantined"
    assert quarantine.count() == 1


def test_consumer_quarantines_wrong_tenant_before_api_delivery(tmp_path):
    event = make_event()
    altered = dict(event, tenant_id="aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa")
    processor, quarantine = make_ingest_processor(tmp_path, 201, {"event_id": event["event_id"]})
    assert processor.process(build_topic(altered), json.dumps(altered).encode()) == "quarantined"
    assert quarantine.count() == 1


def test_consumer_quarantines_permanent_api_rejection(tmp_path):
    event = make_event()
    processor, quarantine = make_ingest_processor(tmp_path, 422, {"detail": "signal mismatch"})
    assert processor.process(build_topic(event), json.dumps(event).encode()) == "quarantined"
    assert quarantine.count() == 1


def test_consumer_does_not_ack_authentication_failure(tmp_path):
    event = make_event()
    processor, quarantine = make_ingest_processor(tmp_path, 401, {"detail": "Invalid token"})
    with pytest.raises(GatewayAuthorizationError):
        processor.process(build_topic(event), json.dumps(event).encode())
    assert quarantine.count() == 0


def test_consumer_keeps_transient_api_failure_pending(tmp_path):
    event = make_event()
    processor, quarantine = make_ingest_processor(tmp_path, 503, {"detail": "Database unavailable"})
    with pytest.raises(RetryableIngestError):
        processor.process(build_topic(event), json.dumps(event).encode())
    assert quarantine.count() == 0


def test_consumer_quarantines_retained_messages(tmp_path):
    event = make_event()
    processor, quarantine = make_ingest_processor(tmp_path, 201, {"event_id": event["event_id"]})
    assert processor.process(build_topic(event), json.dumps(event).encode(), retained=True) == "quarantined"
    assert quarantine.count() == 1



from edge_runtime.sensor_profile import PhysicalSignalProfile
from edge_runtime.serial_ingest import (
    RAW_FRAME_VERSION,
    build_ds18b20_event,
    enqueue_esp32_raw_line,
)


def physical_profile():
    return PhysicalSignalProfile.from_dict({
        "profile_name": "NG-DEMO-165-DS18B20",
        "tenant_id": "10000000-0000-4000-8000-000000000001",
        "site_id": "20000000-0000-4000-8000-000000000001",
        "asset_id": "30000000-0000-4000-8000-000000000001",
        "device_id": "40000000-0000-4000-8000-000000000001",
        "signal_id": "50000000-0000-4000-8000-000000000001",
        "semantic_name": "pv.module.back_temperature",
        "unit": "Cel",
        "source_protocol": "ONEWIRE",
        "expected_period_ms": 10000,
    })


def raw_ds18b20_frame(sequence=1, temperature=31.25, status="OK"):
    frame = {
        "frame_version": RAW_FRAME_VERSION,
        "boot_id": "60000000-0000-4000-8000-000000000001",
        "sequence_number": sequence,
        "uptime_ms": sequence * 10000,
        "sensor_model": "DS18B20",
        "sensor_address": "28-0123456789AB",
        "sensor_status": status,
    }
    if status == "OK":
        frame["temperature_c"] = temperature
    return frame


def test_esp32_ds18b20_frame_becomes_canonical_measured_event():
    profile = physical_profile()
    frame = raw_ds18b20_frame()
    event = build_ds18b20_event(frame, profile)

    assert event["schema_version"] == "1.0"
    assert event["source_protocol"] == "ONEWIRE"
    assert event["provenance"] == "MEASURED"
    assert event["quality"] == "GOOD"
    assert event["value"] == 31.25
    assert event["unit"] == "Cel"
    assert event["timestamp_device"] is None
    assert event["timestamp_acquired"].endswith("Z")
    assert event["correlation_id"].startswith(frame["boot_id"])


def test_esp32_retransmitted_frame_has_deterministic_event_id():
    profile = physical_profile()
    frame = raw_ds18b20_frame()
    first = build_ds18b20_event(frame, profile)
    second = build_ds18b20_event(frame, profile)

    assert first["event_id"] == second["event_id"]


def test_esp32_serial_frame_is_persisted_and_deduplicated(tmp_path):
    profile = physical_profile()
    spool = SqliteOutbox(tmp_path / "esp32.sqlite3")
    line = json.dumps(raw_ds18b20_frame())

    assert enqueue_esp32_raw_line(line, spool, profile) == "queued"
    assert enqueue_esp32_raw_line(line, spool, profile) == "duplicate"
    assert spool.stats() == {"total": 1, "pending": 1, "published": 0}


def test_esp32_sensor_disconnect_emits_no_fabricated_zero(tmp_path):
    profile = physical_profile()
    spool = SqliteOutbox(tmp_path / "esp32.sqlite3")
    line = json.dumps(raw_ds18b20_frame(status="DISCONNECTED"))

    assert enqueue_esp32_raw_line(line, spool, profile) == "sensor_unavailable"
    assert spool.stats()["total"] == 0


def test_esp32_frame_rejects_out_of_range_temperature_and_bad_protocol(tmp_path):
    profile = physical_profile()
    with pytest.raises(ValueError, match="physical range"):
        build_ds18b20_event(raw_ds18b20_frame(temperature=130.0), profile)

    frame = raw_ds18b20_frame()
    frame["frame_version"] = "unsupported"
    with pytest.raises(ValueError, match="frame_version"):
        build_ds18b20_event(frame, profile)


def test_physical_profile_rejects_placeholder_registry_ids():
    profile = {
        "profile_name": "placeholder",
        "tenant_id": "00000000-0000-0000-0000-000000000000",
        "site_id": "20000000-0000-4000-8000-000000000001",
        "asset_id": "30000000-0000-4000-8000-000000000001",
        "device_id": "40000000-0000-4000-8000-000000000001",
        "signal_id": "50000000-0000-4000-8000-000000000001",
        "semantic_name": "pv.module.back_temperature",
        "unit": "Cel",
        "source_protocol": "ONEWIRE",
        "expected_period_ms": 10000,
    }
    with pytest.raises(ValueError, match="placeholder"):
        PhysicalSignalProfile.from_dict(profile)
