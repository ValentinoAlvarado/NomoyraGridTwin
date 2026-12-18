from __future__ import annotations

import json

from weather_ingestion import cli


def test_default_mode_runs_forecast_only_without_calling_paid_product(monkeypatch, capsys):
    class FakeClient:
        def fetch_satellite_radiation(self, *args, **kwargs):
            raise AssertionError("Satellite Radiation must not be requested in forecast-only mode")

        def fetch_weather_forecast(self, location, *, forecast_days):
            return {
                "dataset": "NUMERICAL_WEATHER_FORECAST",
                "rows": [{"provenance": "FORECAST", "temperature_2m_c": 22.0}],
            }

    monkeypatch.setattr(cli, "OpenMeteoClient", FakeClient)
    monkeypatch.setattr(
        "sys.argv",
        [
            "nomoyra-weather",
            "--latitude", "-12.03",
            "--longitude", "-77.05",
            "--forecast-days", "2",
        ],
    )

    assert cli.main() == 0
    result = json.loads(capsys.readouterr().out)
    assert result["satellite_radiation"]["status"] == "NOT_REQUESTED"
    assert result["weather_forecast"]["rows"][0]["provenance"] == "FORECAST"



def test_satellite_product_requires_explicit_opt_in(monkeypatch, capsys):
    class FakeClient:
        def fetch_satellite_radiation(self, location, *, past_days, forecast_days):
            return {"dataset": "SATELLITE_RADIATION", "rows": [{"provenance": "ESTIMATED"}]}

        def fetch_weather_forecast(self, location, *, forecast_days):
            return {"dataset": "NUMERICAL_WEATHER_FORECAST", "rows": []}

    monkeypatch.setattr(cli, "OpenMeteoClient", FakeClient)
    monkeypatch.setattr(
        "sys.argv",
        [
            "nomoyra-weather",
            "--latitude", "-12.03",
            "--longitude", "-77.05",
            "--include-satellite",
        ],
    )

    assert cli.main() == 0
    result = json.loads(capsys.readouterr().out)
    assert result["satellite_radiation"]["dataset"] == "SATELLITE_RADIATION"
