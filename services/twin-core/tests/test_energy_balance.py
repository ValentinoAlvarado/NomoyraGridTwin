from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from nomoyra_twin.energy_balance import (
    BalanceInputError,
    EnergyBalanceInput,
    PowerPoint,
    SystemEnergyBalance,
)


NOW = datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc)


def point(value, *, quality="GOOD", provenance="MEASURED", unit="W", seconds_ago=0, uncertainty=1.0):
    return PowerPoint(
        value=value,
        unit=unit,
        timestamp=NOW - timedelta(seconds=seconds_ago),
        quality=quality,
        provenance=provenance,
        uncertainty_w=uncertainty,
    )


def evaluator():
    return SystemEnergyBalance(
        max_age_ms=10_000,
        max_skew_ms=2_000,
        max_future_clock_skew_ms=500,
        tolerance_w=5.0,
    )


def offgrid(**overrides):
    values = {
        "profile": "NG-OFFGRID-REF",
        "reference_time": NOW,
        "pv_generation": point(800),
        "bess_discharge": point(200),
        "bess_charge": point(100),
        "load_consumption": point(800),
        "system_losses": point(100),
        "grid_import": None,
        "grid_export": None,
    }
    values.update(overrides)
    return EnergyBalanceInput(**values)


def test_offgrid_balance_uses_explicit_generation_and_consumption_terms():
    result = evaluator().evaluate(offgrid())

    assert result.status == "BALANCED"
    assert result.supply_w == 1000
    assert result.demand_w == 1000
    assert result.residual_w == 0
    assert result.residual_percent == 0
    assert result.uncertainty_bound_w == 5


def test_grid_connected_balance_adds_import_and_export_terms():
    data = EnergyBalanceInput(
        profile="NG-GRID-CONNECTED-REF",
        reference_time=NOW,
        pv_generation=point(0.5, unit="kW"),
        bess_discharge=point(0),
        bess_charge=point(50),
        load_consumption=point(700),
        system_losses=point(50),
        grid_import=point(300),
        grid_export=point(0),
    )

    result = evaluator().evaluate(data)

    assert result.status == "BALANCED"
    assert result.supply_w == 800
    assert result.demand_w == 800


def test_offgrid_profile_rejects_grid_channels_even_when_zero():
    with pytest.raises(BalanceInputError, match="not allowed in the off-grid"):
        evaluator().evaluate(offgrid(grid_import=point(0)))


def test_missing_required_loss_channel_is_incomplete_not_assumed_zero():
    result = evaluator().evaluate(offgrid(system_losses=None))

    assert result.status == "INCOMPLETE"
    assert result.residual_w is None
    assert "missing:system_losses" in result.reasons


def test_stale_or_bad_measurement_makes_balance_incomplete():
    stale = evaluator().evaluate(offgrid(pv_generation=point(800, seconds_ago=60)))
    bad = evaluator().evaluate(offgrid(load_consumption=point(800, quality="BAD")))

    assert stale.status == "INCOMPLETE"
    assert "stale:pv_generation" in stale.reasons
    assert bad.status == "INCOMPLETE"
    assert "quality:load_consumption:BAD" in bad.reasons


def test_timestamp_skew_makes_balance_incomplete():
    result = evaluator().evaluate(offgrid(system_losses=point(100, seconds_ago=5)))

    assert result.status == "INCOMPLETE"
    assert "measurement_timestamp_skew_exceeded" in result.reasons


def test_estimated_or_simulated_channels_mark_result_degraded():
    result = evaluator().evaluate(
        offgrid(pv_generation=point(800, provenance="SIMULATED"))
    )

    assert result.status == "DEGRADED"
    assert result.residual_w == 0


def test_imbalance_is_reported_instead_of_corrected_or_hidden():
    result = evaluator().evaluate(offgrid(load_consumption=point(850)))

    assert result.status == "IMBALANCED"
    assert result.residual_w == -50


def test_negative_or_non_finite_power_is_rejected():
    with pytest.raises(BalanceInputError, match="non-negative"):
        evaluator().evaluate(offgrid(pv_generation=point(-1)))

    with pytest.raises(BalanceInputError, match="finite"):
        evaluator().evaluate(offgrid(pv_generation=point(float("nan"))))
