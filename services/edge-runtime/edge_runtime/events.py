from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from uuid import uuid4

from jsonschema import Draft202012Validator, FormatChecker
from edge_runtime.profile import SignalProfile


def _iso_utc(value: datetime) -> str:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("Measurement timestamps must be timezone-aware")
    return value.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


@lru_cache(maxsize=1)
def _measurement_validator() -> Draft202012Validator:
    root = Path(__file__).resolve().parents[3]
    schema_path = root / "packages/contracts/schemas/nomoyra-contracts.schema.json"
    document = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(document)
    wrapper = {"$schema": document["$schema"], "$defs": document["$defs"], "$ref": "#/$defs/MeasurementEvent"}
    return Draft202012Validator(wrapper, format_checker=FormatChecker())


def validate_measurement_event(event: dict) -> None:
    """Validate one payload against the repository's canonical MeasurementEvent v1.0 schema."""
    if not isinstance(event, dict):
        raise ValueError("MeasurementEvent payload must be a JSON object")
    errors = sorted(_measurement_validator().iter_errors(event), key=lambda error: list(error.path))
    if errors:
        details = "; ".join(error.message for error in errors)
        raise ValueError(f"Canonical MeasurementEvent contract rejected event: {details}")


class MeasurementEventFactory:
    def __init__(self, profile: SignalProfile):
        self.profile = profile
        self.validator = _measurement_validator()

    def create(self, value: float, sequence_number: int, acquired_at: datetime, *, received_at: datetime | None = None) -> dict:
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            raise ValueError("Measurement value must be a finite number")
        if sequence_number < 0:
            raise ValueError("sequence_number cannot be negative")
        number = float(value)
        quality = "GOOD" if self.profile.minimum <= number <= self.profile.maximum else "BAD"
        received = received_at or datetime.now(timezone.utc)
        event = {
            "schema_version": "1.0", "event_id": str(uuid4()),
            "tenant_id": self.profile.tenant_id, "site_id": self.profile.site_id,
            "asset_id": self.profile.asset_id, "device_id": self.profile.device_id,
            "signal_id": self.profile.signal_id,
            "timestamp_device": _iso_utc(acquired_at),
            "timestamp_acquired": _iso_utc(acquired_at),
            "timestamp_received": _iso_utc(received),
            "sequence_number": sequence_number, "source_protocol": "SIMULATION",
            "register_map_version": "SIMULATED-SOURCE-1.0", "value": number,
            "unit": self.profile.unit, "quality": quality, "provenance": "SIMULATED",
        }
        validate_measurement_event(event)
        return event
