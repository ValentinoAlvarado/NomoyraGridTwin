from __future__ import annotations


def build_measurement_topic(event: dict) -> str:
    required = ("tenant_id", "site_id", "asset_id", "signal_id")
    missing = [field for field in required if not event.get(field)]
    if missing:
        raise ValueError(f"MeasurementEvent is missing topic identifiers: {', '.join(missing)}")
    return (
        f"nomoyra/v1/tenants/{event['tenant_id']}/sites/{event['site_id']}"
        f"/assets/{event['asset_id']}/signals/{event['signal_id']}/measurements"
    )
