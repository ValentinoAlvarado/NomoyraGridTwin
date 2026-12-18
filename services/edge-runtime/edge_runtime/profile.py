from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID


@dataclass(frozen=True)
class SignalProfile:
    profile_name: str
    tenant_id: str
    site_id: str
    asset_id: str
    device_id: str
    signal_id: str
    semantic_name: str
    quantity_kind: str
    unit: str
    value_type: str
    direction: str
    expected_period_ms: int
    minimum: float
    maximum: float
    center: float
    amplitude: float
    period_samples: int

    @classmethod
    def from_file(cls, path: str | Path) -> "SignalProfile":
        source = Path(path)
        try:
            data = json.loads(source.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"Cannot read Edge profile: {source}") from exc
        if data.get("simulation_only") is not True:
            raise ValueError("This runtime release only accepts profiles marked simulation_only=true.")
        required = {
            "profile_name", "tenant_id", "site_id", "asset_id", "device_id", "signal_id",
            "semantic_name", "quantity_kind", "unit", "value_type", "direction",
            "expected_period_ms", "valid_range", "simulation",
        }
        missing = required.difference(data)
        if missing:
            raise ValueError(f"Edge profile is missing fields: {', '.join(sorted(missing))}")
        for key in ("tenant_id", "site_id", "asset_id", "device_id", "signal_id"):
            try:
                parsed = str(UUID(str(data[key])))
            except (ValueError, TypeError, AttributeError) as exc:
                raise ValueError(f"{key} must be a UUID") from exc
            if parsed != str(data[key]).lower():
                raise ValueError(f"{key} must use canonical UUID notation")
        try:
            minimum = float(data["valid_range"]["minimum"])
            maximum = float(data["valid_range"]["maximum"])
            center = float(data["simulation"]["center"])
            amplitude = float(data["simulation"]["amplitude"])
            period_samples = int(data["simulation"]["period_samples"])
            expected_period_ms = int(data["expected_period_ms"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError("valid_range and simulation settings are invalid") from exc
        if minimum >= maximum:
            raise ValueError("valid_range.minimum must be less than maximum")
        if amplitude < 0 or period_samples < 1 or expected_period_ms < 1:
            raise ValueError("amplitude must be non-negative and periods must be positive")
        if data["value_type"] != "NUMBER":
            raise ValueError("The initial simulator supports NUMBER signals only")
        if not data["unit"] or not data["semantic_name"]:
            raise ValueError("unit and semantic_name cannot be empty")
        return cls(
            profile_name=str(data["profile_name"]), tenant_id=str(data["tenant_id"]),
            site_id=str(data["site_id"]), asset_id=str(data["asset_id"]),
            device_id=str(data["device_id"]), signal_id=str(data["signal_id"]),
            semantic_name=str(data["semantic_name"]), quantity_kind=str(data["quantity_kind"]),
            unit=str(data["unit"]), value_type=str(data["value_type"]), direction=str(data["direction"]),
            expected_period_ms=expected_period_ms, minimum=minimum, maximum=maximum,
            center=center, amplitude=amplitude, period_samples=period_samples,
        )
