# Nomoyra Grid Twin — Twin Core

**Release:** 0.1.0 · **Scope:** parameter-driven System Energy Twin balance kernel.

This service provides a profile-aware energy-balance kernel. It deliberately does not supply assumed PV, PCS, battery, load, or loss parameters. Callers must provide registered measurements/estimates with timestamps, quality, provenance, units and uncertainty where known.

## Sign convention

For off-grid:

`supply = PV_generation + BESS_discharge`

`demand = load_consumption + BESS_charge + system_losses`

For grid-connected, import is added to supply and export to demand. Grid terms are not accepted in the off-grid profile. The calculation uses non-negative magnitudes in fields whose names define the flow direction.

A missing loss term is not assumed to be zero. Missing, stale, badly qualified, unsupported-provenance, future-dated or time-skewed channels result in `INCOMPLETE`; the engine does not synthesize values to close the balance.

## Result states

- `BALANCED`: residual is inside the caller-supplied tolerance and all channels are valid/measured.
- `DEGRADED`: residual is inside tolerance but at least one channel is uncertain, estimated or simulated.
- `IMBALANCED`: absolute residual exceeds the caller-supplied tolerance.
- `INCOMPLETE`: one or more required channels fail completeness/freshness/quality/skew checks.

The result includes supply, demand, signed residual, residual percentage, channel IDs/names used, reasons and a conservative sum of per-channel uncertainty bounds only when all channels provide them.

## Validation

From repository root:

```powershell
$env:PYTHONPATH = Join-Path $PWD "services\\twin-core"
python -m pytest services/twin-core/tests -q
```

This kernel is not a calibrated physical model, a protection function, a dispatch optimizer or an approval to control equipment. Its acceptance tolerance, data freshness, timestamp skew and channel definitions must be established for each application and measurement design.
