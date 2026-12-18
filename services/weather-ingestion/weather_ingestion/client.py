from __future__ import annotations

import json
import math
import os
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from statistics import median
from typing import Any, Callable


DEFAULT_SATELLITE_URL = "https://satellite-api.open-meteo.com/v1/archive"
DEFAULT_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
ATTRIBUTION = "Weather data by Open-Meteo.com"


class OpenMeteoError(RuntimeError):
    """Remote API, schema or data-quality failure."""


@dataclass(frozen=True)
class WeatherLocation:
    latitude: float
    longitude: float

    def __post_init__(self):
        if isinstance(self.latitude, bool) or not math.isfinite(float(self.latitude)) or not -90 <= self.latitude <= 90:
            raise ValueError("latitude must be a finite value in [-90, 90]")
        if isinstance(self.longitude, bool) or not math.isfinite(float(self.longitude)) or not -180 <= self.longitude <= 180:
            raise ValueError("longitude must be a finite value in [-180, 180]")


@dataclass(frozen=True)
class OpenMeteoConfig:
    satellite_url: str = DEFAULT_SATELLITE_URL
    forecast_url: str = DEFAULT_FORECAST_URL
    api_key: str | None = None
    timeout_seconds: float = 20.0
    user_agent: str = "NomoyraGridTwin-WeatherIngestion/0.1"

    @classmethod
    def from_env(cls) -> "OpenMeteoConfig":
        return cls(
            satellite_url=os.getenv("OPEN_METEO_SATELLITE_URL", DEFAULT_SATELLITE_URL),
            forecast_url=os.getenv("OPEN_METEO_FORECAST_URL", DEFAULT_FORECAST_URL),
            api_key=os.getenv("OPEN_METEO_API_KEY") or None,
            timeout_seconds=float(os.getenv("OPEN_METEO_TIMEOUT_SECONDS", "20")),
        )


def _parse_utc(value: str) -> datetime:
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError as exc:
        raise OpenMeteoError(f"Invalid Open-Meteo ISO timestamp: {value!r}") from exc
    # Every API request in this adapter explicitly sends timezone=UTC.
    # ISO strings may therefore omit an offset; interpret those as UTC, never
    # as the workstation's local timezone.
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _numbers_or_none(values: Any, field: str, expected_length: int) -> list[float | None]:
    if not isinstance(values, list) or len(values) != expected_length:
        raise OpenMeteoError(f"Open-Meteo field {field!r} is not aligned with hourly.time")
    result: list[float | None] = []
    for index, value in enumerate(values):
        if value is None:
            result.append(None)
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            raise OpenMeteoError(f"Open-Meteo field {field!r} contains a non-finite value at index {index}")
        result.append(float(value))
    return result


def _interval_seconds(times: list[datetime]) -> int | None:
    deltas = [
        int((right - left).total_seconds())
        for left, right in zip(times, times[1:])
        if right > left
    ]
    return int(median(deltas)) if deltas else None


class OpenMeteoClient:
    """Fetch external GHI satellite retrievals and separate NWP weather forecasts.

    Satellite radiation is kept as ESTIMATED external irradiance, not as an
    instrument MeasurementEvent. NWP values are FORECAST covariates.
    """

    def __init__(
        self,
        config: OpenMeteoConfig | None = None,
        *,
        transport: Callable[[str, dict[str, str]], dict] | None = None,
    ):
        self.config = config or OpenMeteoConfig.from_env()
        self.transport = transport or self._http_get_json

    def _http_get_json(self, base_url: str, params: dict[str, str]) -> dict:
        query = dict(params)
        if self.config.api_key:
            query["apikey"] = self.config.api_key
        url = f"{base_url}?{urllib.parse.urlencode(query)}"
        request = urllib.request.Request(
            url,
            headers={
                "Accept": "application/json",
                "User-Agent": self.config.user_agent,
            },
            method="GET",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.config.timeout_seconds) as response:
                payload = response.read(16 * 1024 * 1024)
        except urllib.error.HTTPError as exc:
            raise OpenMeteoError(f"Open-Meteo returned HTTP {exc.code}") from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise OpenMeteoError("Open-Meteo request failed") from exc
        try:
            result = json.loads(payload.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise OpenMeteoError("Open-Meteo returned invalid JSON") from exc
        if not isinstance(result, dict):
            raise OpenMeteoError("Open-Meteo response root must be a JSON object")
        if result.get("error"):
            raise OpenMeteoError(str(result.get("reason") or "Open-Meteo API error"))
        return result

    @staticmethod
    def _validate_response_location(payload: dict) -> tuple[float | None, float | None]:
        latitude = payload.get("latitude")
        longitude = payload.get("longitude")
        try:
            lat = float(latitude) if latitude is not None else None
            lon = float(longitude) if longitude is not None else None
        except (TypeError, ValueError) as exc:
            raise OpenMeteoError("Open-Meteo response contains invalid grid coordinates") from exc
        return lat, lon

    def fetch_satellite_radiation(
        self,
        location: WeatherLocation,
        *,
        past_days: int = 1,
        forecast_days: int = 1,
        model: str = "satellite_radiation_seamless",
    ) -> dict:
        if not 0 <= past_days <= 92:
            raise ValueError("past_days must be between 0 and 92")
        if not 0 <= forecast_days <= 16:
            raise ValueError("forecast_days must be between 0 and 16")
        if past_days == 0 and forecast_days == 0:
            raise ValueError("At least one satellite data day must be requested")

        params = {
            "latitude": str(location.latitude),
            "longitude": str(location.longitude),
            "hourly": "shortwave_radiation",
            "models": model,
            "temporal_resolution": "native",
            "timezone": "UTC",
            "timeformat": "iso8601",
            "past_days": str(past_days),
            "forecast_days": str(forecast_days),
        }
        payload = self.transport(self.config.satellite_url, params)
        hourly = payload.get("hourly")
        if not isinstance(hourly, dict) or not isinstance(hourly.get("time"), list):
            raise OpenMeteoError("Satellite Radiation API response is missing hourly.time")

        times = [_parse_utc(item) for item in hourly["time"]]
        ghi = _numbers_or_none(hourly.get("shortwave_radiation"), "shortwave_radiation", len(times))
        step = _interval_seconds(times)
        grid_lat, grid_lon = self._validate_response_location(payload)

        rows = []
        for timestamp, value in zip(times, ghi):
            if value is not None and value < 0:
                raise OpenMeteoError("Satellite GHI cannot be negative")
            rows.append({
                "valid_time": timestamp.isoformat().replace("+00:00", "Z"),
                "ghi_w_m2": value,
                "quality": "GOOD" if value is not None else "NOT_AVAILABLE",
                "provenance": "ESTIMATED",
                "aggregation": "BACKWARD_MEAN",
                "aggregation_interval_seconds": step,
            })

        return {
            "provider": "Open-Meteo",
            "dataset": "SATELLITE_RADIATION",
            "requested_model": model,
            "source_selection": "AUTOMATIC_SEAMLESS",
            "requested_latitude": location.latitude,
            "requested_longitude": location.longitude,
            "grid_latitude": grid_lat,
            "grid_longitude": grid_lon,
            "units": payload.get("hourly_units", {}),
            "attribution": ATTRIBUTION,
            "rows": rows,
        }

    def fetch_weather_forecast(
        self,
        location: WeatherLocation,
        *,
        forecast_days: int = 3,
        model: str = "best_match",
    ) -> dict:
        if not 1 <= forecast_days <= 16:
            raise ValueError("forecast_days must be between 1 and 16")
        hourly_fields = (
            "temperature_2m",
            "relative_humidity_2m",
            "cloud_cover",
            "wind_speed_10m",
        )
        params = {
            "latitude": str(location.latitude),
            "longitude": str(location.longitude),
            "hourly": ",".join(hourly_fields),
            "models": model,
            "forecast_days": str(forecast_days),
            "timezone": "UTC",
            "timeformat": "iso8601",
        }
        payload = self.transport(self.config.forecast_url, params)
        hourly = payload.get("hourly")
        if not isinstance(hourly, dict) or not isinstance(hourly.get("time"), list):
            raise OpenMeteoError("Weather Forecast API response is missing hourly.time")

        times = [_parse_utc(item) for item in hourly["time"]]
        series = {
            field: _numbers_or_none(hourly.get(field), field, len(times))
            for field in hourly_fields
        }
        grid_lat, grid_lon = self._validate_response_location(payload)
        rows = []

        for index, timestamp in enumerate(times):
            rows.append({
                "valid_time": timestamp.isoformat().replace("+00:00", "Z"),
                "temperature_2m_c": series["temperature_2m"][index],
                "relative_humidity_2m_percent": series["relative_humidity_2m"][index],
                "cloud_cover_percent": series["cloud_cover"][index],
                "wind_speed_10m_kmh": series["wind_speed_10m"][index],
                "quality": "GOOD" if all(series[field][index] is not None for field in hourly_fields) else "NOT_AVAILABLE",
                "provenance": "FORECAST",
            })

        return {
            "provider": "Open-Meteo",
            "dataset": "NUMERICAL_WEATHER_FORECAST",
            "requested_model": model,
            "requested_latitude": location.latitude,
            "requested_longitude": location.longitude,
            "grid_latitude": grid_lat,
            "grid_longitude": grid_lon,
            "units": payload.get("hourly_units", {}),
            "attribution": ATTRIBUTION,
            "rows": rows,
        }
