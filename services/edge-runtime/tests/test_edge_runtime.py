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
