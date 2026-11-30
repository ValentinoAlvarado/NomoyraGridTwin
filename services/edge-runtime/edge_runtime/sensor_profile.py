from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID


ZERO_UUID = UUID(int=0)


@dataclass(frozen=True)
class PhysicalSignalProfile:
    profile_name: str
    tenant_id: str
    site_id: str
    asset_id: str
    device_id: str
    signal_id: str
    semantic_name: str
    unit: str
    source_protocol: str
    expected_period_ms: int

    @classmethod
    def from_file(cls, path: str | Path) -> "PhysicalSignalProfile":
        source = Path(path)
        try:
            data = json.loads(source.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"Cannot read physical signal profile: {source}") from exc
        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: dict) -> "PhysicalSignalProfile":
        if not isinstance(data, dict):
            raise ValueError("Physical signal profile must be a JSON object")
        required = {
            "profile_name", "tenant_id", "site_id", "asset_id", "device_id",
            "signal_id", "semantic_name", "unit", "source_protocol",
            "expected_period_ms",
        }
        missing = required.difference(data)
        if missing:
            raise ValueError(f"Physical signal profile is missing fields: {', '.join(sorted(missing))}")

        identifiers: dict[str, str] = {}
        for field in ("tenant_id", "site_id", "asset_id", "device_id", "signal_id"):
            try:
                parsed = UUID(str(data[field]))
            except (ValueError, TypeError, AttributeError) as exc:
                raise ValueError(f"{field} must be a UUID") from exc
            if parsed == ZERO_UUID:
                raise ValueError(f"{field} is a placeholder; replace it with the UUID registered in Platform API")
            if str(parsed) != str(data[field]).lower():
                raise ValueError(f"{field} must use canonical UUID notation")
            identifiers[field] = str(parsed)

        if data["source_protocol"] != "ONEWIRE":
            raise ValueError("The DS18B20 physical profile requires source_protocol=ONEWIRE")
        if data["unit"] != "Cel":
            raise ValueError("The DS18B20 temperature profile requires unit=Cel")
        if not isinstance(data["expected_period_ms"], int) or data["expected_period_ms"] < 1000:
            raise ValueError("expected_period_ms must be an integer of at least 1000 ms")
        if not str(data["semantic_name"]).strip():
            raise ValueError("semantic_name cannot be empty")

        return cls(
            profile_name=str(data["profile_name"]),
            **identifiers,
            semantic_name=str(data["semantic_name"]),
            unit=str(data["unit"]),
            source_protocol=str(data["source_protocol"]),
            expected_period_ms=int(data["expected_period_ms"]),
        )
