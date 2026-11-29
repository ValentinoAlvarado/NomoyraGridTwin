from __future__ import annotations

from datetime import datetime, timezone

import pytest

from weather_ingestion.client import (
    OpenMeteoClient,
    OpenMeteoError,
    WeatherLocation,
)


def test_satellite_ghi_is_normalised_as_estimated_not_measured():
    def fake_transport(url, params):
        assert "satellite" in url
        assert params["models"] == "satellite_radiation_seamless"
        assert params["temporal_resolution"] == "native"
        return {
            "latitude": -12.03,
            "longitude": -77.05,
            "hourly_units": {"time": "iso8601", "shortwave_radiation": "W/m²"},
            "hourly": {
                "time": ["2026-11-29T16:00", "2026-11-29T16:10", "2026-11-29T16:20"],
                "shortwave_radiation": [450.0, 510.0, 480.0],
            },
        }

    client = OpenMeteoClient(transport=fake_transport)
    result = client.fetch_satellite_radiation(WeatherLocation(-12.03, -77.05))

    assert result["dataset"] == "SATELLITE_RADIATION"
    assert result["source_selection"] == "AUTOMATIC_SEAMLESS"
    assert result["grid_latitude"] == -12.03
    assert result["rows"][0]["ghi_w_m2"] == 450.0
    assert result["rows"][0]["provenance"] == "ESTIMATED"
    assert result["rows"][0]["aggregation"] == "BACKWARD_MEAN"
    assert result["rows"][0]["aggregation_interval_seconds"] == 600
    assert result["attribution"] == "Weather data by Open-Meteo.com"


def test_satellite_nulls_are_preserved_as_not_available_not_zero():
    client = OpenMeteoClient(transport=lambda url, params: {
        "latitude": -12.0,
        "longitude": -77.0,
        "hourly": {
            "time": ["2026-11-29T16:00", "2026-11-29T16:10"],
            "shortwave_radiation": [None, 0.0],
        },
    })
    result = client.fetch_satellite_radiation(WeatherLocation(-12, -77))

    assert result["rows"][0]["ghi_w_m2"] is None
    assert result["rows"][0]["quality"] == "NOT_AVAILABLE"
    assert result["rows"][1]["ghi_w_m2"] == 0.0
    assert result["rows"][1]["quality"] == "GOOD"


def test_weather_forecast_is_separate_from_satellite_irradiance():
    def fake_transport(url, params):
        assert "forecast" in url
        assert "temperature_2m" in params["hourly"]
        return {
            "latitude": -12.0,
            "longitude": -77.0,
            "hourly_units": {
                "temperature_2m": "°C",
                "relative_humidity_2m": "%",
                "cloud_cover": "%",
                "wind_speed_10m": "km/h",
            },
            "hourly": {
                "time": ["2026-11-29T16:00"],
                "temperature_2m": [23.0],
                "relative_humidity_2m": [78.0],
                "cloud_cover": [62.0],
                "wind_speed_10m": [12.0],
            },
        }

    result = OpenMeteoClient(transport=fake_transport).fetch_weather_forecast(
        WeatherLocation(-12, -77), forecast_days=2
    )
    row = result["rows"][0]
    assert result["dataset"] == "NUMERICAL_WEATHER_FORECAST"
    assert row["provenance"] == "FORECAST"
    assert row["temperature_2m_c"] == 23.0
    assert row["cloud_cover_percent"] == 62.0


def test_api_misaligned_arrays_fail_closed():
    client = OpenMeteoClient(transport=lambda url, params: {
        "hourly": {
            "time": ["2026-11-29T16:00", "2026-11-29T16:10"],
            "shortwave_radiation": [100.0],
        }
    })
    with pytest.raises(OpenMeteoError, match="not aligned"):
        client.fetch_satellite_radiation(WeatherLocation(-12, -77))


def test_location_and_day_limits_are_validated():
    with pytest.raises(ValueError, match="latitude"):
        WeatherLocation(-91, -77)
    client = OpenMeteoClient(transport=lambda url, params: {})
    with pytest.raises(ValueError, match="past_days"):
        client.fetch_satellite_radiation(WeatherLocation(-12, -77), past_days=93)
