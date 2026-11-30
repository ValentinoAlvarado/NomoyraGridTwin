from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal


Profile = Literal["NG-OFFGRID-REF", "NG-GRID-CONNECTED-REF"]
Quality = Literal["GOOD", "UNCERTAIN", "BAD", "STALE", "NOT_AVAILABLE"]
Provenance = Literal["MEASURED", "OEM_REPORTED", "ESTIMATED", "SIMULATED", "FORECAST", "COMMANDED"]


class BalanceInputError(ValueError):
    """The input violates the explicit system/profile measurement contract."""


@dataclass(frozen=True)
class PowerPoint:
    """Non-negative power magnitude with explicit channel semantics in its field name."""

    value: float
    unit: Literal["W", "kW"]
    timestamp: datetime
    quality: Quality
    provenance: Provenance
    signal_id: str | None = None
    uncertainty_w: float | None = None

    def watts(self) -> float:
        if isinstance(self.value, bool) or not isinstance(self.value, (int, float)):
            raise BalanceInputError("Power values must be numeric")
        value = float(self.value)
        if not math.isfinite(value) or value < 0:
            raise BalanceInputError("Power magnitude must be finite and non-negative")
        if self.unit not in {"W", "kW"}:
            raise BalanceInputError("Power unit must be W or kW")
        if self.uncertainty_w is not None:
            if not math.isfinite(float(self.uncertainty_w)) or self.uncertainty_w < 0:
                raise BalanceInputError("Power uncertainty must be finite and non-negative")
        if self.timestamp.tzinfo is None or self.timestamp.utcoffset() is None:
            raise BalanceInputError("Power timestamp must be timezone-aware")
        return value * (1000.0 if self.unit == "kW" else 1.0)


@dataclass(frozen=True)
class EnergyBalanceInput:
    profile: Profile
    reference_time: datetime
    pv_generation: PowerPoint | None
    bess_discharge: PowerPoint | None
    bess_charge: PowerPoint | None
    load_consumption: PowerPoint | None
    system_losses: PowerPoint | None
    grid_import: PowerPoint | None
    grid_export: PowerPoint | None


@dataclass(frozen=True)
class EnergyBalanceResult:
    profile: Profile
    status: Literal["BALANCED", "DEGRADED", "IMBALANCED", "INCOMPLETE"]
    supply_w: float | None
    demand_w: float | None
    residual_w: float | None
    residual_percent: float | None
    uncertainty_bound_w: float | None
    channels_used: tuple[str, ...]
    reasons: tuple[str, ...]
    reference_time: datetime


class SystemEnergyBalance:
    """Computes a signed system residual without assuming missing channels are zero.

    Sign convention (magnitudes are non-negative):
      supply = PV generation + BESS discharge + grid import
      demand = load consumption + BESS charge + grid export + system losses

    Off-grid and grid-connected profiles are strictly separated.
    """

    def __init__(
        self,
        *,
        max_age_ms: int,
        max_skew_ms: int,
        max_future_clock_skew_ms: int,
        tolerance_w: float,
    ):
        if min(max_age_ms, max_skew_ms, max_future_clock_skew_ms) < 0:
            raise BalanceInputError("Freshness/skew limits must be non-negative")
        if not math.isfinite(float(tolerance_w)) or tolerance_w < 0:
            raise BalanceInputError("Balance tolerance must be finite and non-negative")
        self.max_age_ms = max_age_ms
        self.max_skew_ms = max_skew_ms
        self.max_future_clock_skew_ms = max_future_clock_skew_ms
        self.tolerance_w = float(tolerance_w)

    def evaluate(self, data: EnergyBalanceInput) -> EnergyBalanceResult:
        if data.profile not in {"NG-OFFGRID-REF", "NG-GRID-CONNECTED-REF"}:
            raise BalanceInputError(f"Unsupported system profile: {data.profile}")
        if data.reference_time.tzinfo is None or data.reference_time.utcoffset() is None:
            raise BalanceInputError("reference_time must be timezone-aware")

        grid_connected = data.profile == "NG-GRID-CONNECTED-REF"
        if not grid_connected and (data.grid_import is not None or data.grid_export is not None):
            raise BalanceInputError("Grid import/export channels are not allowed in the off-grid profile")

        fields: list[tuple[str, PowerPoint | None]] = [
            ("pv_generation", data.pv_generation),
            ("bess_discharge", data.bess_discharge),
            ("bess_charge", data.bess_charge),
            ("load_consumption", data.load_consumption),
            ("system_losses", data.system_losses),
        ]
        if grid_connected:
            fields.extend([
                ("grid_import", data.grid_import),
                ("grid_export", data.grid_export),
            ])

        reasons: list[str] = []
        usable: list[tuple[str, PowerPoint, float]] = []
        timestamps: list[datetime] = []
        degraded = False

        reference = data.reference_time.astimezone(timezone.utc)
        for name, point in fields:
            if point is None:
                reasons.append(f"missing:{name}")
                continue
            watts = point.watts()
            stamp = point.timestamp.astimezone(timezone.utc)
            age_ms = (reference - stamp).total_seconds() * 1000.0
            if age_ms > self.max_age_ms:
                reasons.append(f"stale:{name}")
                continue
            if age_ms < -self.max_future_clock_skew_ms:
                reasons.append(f"future_timestamp:{name}")
                continue
            if point.quality not in {"GOOD", "UNCERTAIN"}:
                reasons.append(f"quality:{name}:{point.quality}")
                continue
            if point.provenance not in {"MEASURED", "OEM_REPORTED", "ESTIMATED", "SIMULATED"}:
                reasons.append(f"provenance:{name}:{point.provenance}")
                continue
            if point.quality == "UNCERTAIN" or point.provenance in {"ESTIMATED", "SIMULATED"}:
                degraded = True
            usable.append((name, point, watts))
            timestamps.append(stamp)

        if timestamps and (max(timestamps) - min(timestamps)).total_seconds() * 1000.0 > self.max_skew_ms:
            reasons.append("measurement_timestamp_skew_exceeded")

        if reasons:
            return EnergyBalanceResult(
                profile=data.profile,
                status="INCOMPLETE",
                supply_w=None,
                demand_w=None,
                residual_w=None,
                residual_percent=None,
                uncertainty_bound_w=None,
                channels_used=tuple(name for name, _, _ in usable),
                reasons=tuple(reasons),
                reference_time=reference,
            )

        values = {name: value for name, _, value in usable}
        supply = values["pv_generation"] + values["bess_discharge"]
        demand = values["load_consumption"] + values["bess_charge"] + values["system_losses"]
        if grid_connected:
            supply += values["grid_import"]
            demand += values["grid_export"]

        residual = supply - demand
        residual_percent = abs(residual) / max(supply, demand, 1.0) * 100.0
        uncertainties = [point.uncertainty_w for _, point, _ in usable]
        uncertainty_bound = (
            sum(float(value) for value in uncertainties)
            if all(value is not None for value in uncertainties)
            else None
        )

        if abs(residual) > self.tolerance_w:
            state = "IMBALANCED"
        elif degraded:
            state = "DEGRADED"
        else:
            state = "BALANCED"

        return EnergyBalanceResult(
            profile=data.profile,
            status=state,
            supply_w=supply,
            demand_w=demand,
            residual_w=residual,
            residual_percent=residual_percent,
            uncertainty_bound_w=uncertainty_bound,
            channels_used=tuple(name for name, _, _ in usable),
            reasons=(),
            reference_time=reference,
        )
