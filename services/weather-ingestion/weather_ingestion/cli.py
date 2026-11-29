from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from weather_ingestion.client import OpenMeteoClient, WeatherLocation


def main() -> int:
    parser = argparse.ArgumentParser(description="Nomoyra external satellite radiation and weather source adapter")
    parser.add_argument("--latitude", required=True, type=float)
    parser.add_argument("--longitude", required=True, type=float)
    parser.add_argument("--past-days", type=int, default=1)
    parser.add_argument("--forecast-days", type=int, default=3)
    parser.add_argument("--include-satellite", action="store_true", help="explicitly request Satellite Radiation; requires authorised Open-Meteo Professional/Enterprise access and customer endpoint")
    parser.add_argument("--output", type=Path, help="Optional JSON snapshot path")
    args = parser.parse_args()

    location = WeatherLocation(args.latitude, args.longitude)
    client = OpenMeteoClient()
    satellite = (
        {
            "status": "NOT_REQUESTED",
            "reason": "Satellite Radiation requires an authorised Professional/Enterprise subscription and customer endpoint.",
        }
        if not args.include_satellite
        else client.fetch_satellite_radiation(location, past_days=args.past_days, forecast_days=0)
    )
    result = {
        "schema_version": "0.1",
        "retrieved_at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
        "location": {
            "latitude": location.latitude,
            "longitude": location.longitude,
        },
        "satellite_radiation": satellite,
        "weather_forecast": client.fetch_weather_forecast(
            location, forecast_days=args.forecast_days
        ),
        "warning": (
            "External satellite/NWP data are model covariates and estimates, not ground-instrument "
            "measurements or PV electrical output. Missing values are retained as null."
        ),
    }

    rendered = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    else:
        sys.stdout.write(rendered + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
