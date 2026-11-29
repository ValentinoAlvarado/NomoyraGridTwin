# Nomoyra Weather Ingestion — Open-Meteo source adapter

**Revision:** 0.1 · **Purpose:** external solar-radiation and weather covariates; no local weather station required for the first demonstrator.

## Source separation

This adapter keeps two products separate:

1. `SATELLITE_RADIATION`: Open-Meteo Satellite Radiation API, requested with `satellite_radiation_seamless`, native temporal resolution and GHI (`shortwave_radiation`) in W/m². These values are satellite-derived radiation estimates (`provenance=ESTIMATED`), not pyranometer readings.
2. `NUMERICAL_WEATHER_FORECAST`: forecast-model covariates for air temperature, relative humidity, cloud cover and wind speed (`provenance=FORECAST`). These are not satellite observations.

The source adapter never sends these rows to MQTT as electrical MeasurementEvents and never labels irradiance as PV electrical power. The existing ERA5-Land/AutoGluon model is not replaced or refitted by this package. This is an additional covariate/reference source; integration into the forecasting feature set needs a separate validation and versioned data contract.

## Lima / South America selection

Open-Meteo documents NOAA GOES-19 coverage over North and South America, 2 km native grid, 10-minute data and refresh, and approximately 20-minute delay (archive from 7 April 2025). EUMETSAT MSG covers South American land at 5 km / 15-minute sampling with about 2-hour delay; SARAH3 provides South America at 5 km / 30-minute sampling with about 1-day delay and an archive since 1983. The `satellite_radiation_seamless` selection is automatic; the adapter records it as an automatic seamless source and does not claim a specific satellite for an individual row.

The default satellite output is native-resolution backward-averaged GHI. It is more suitable for energy/model evaluation than treating instantaneous samples as interval energy. Do not compare an instantaneous satellite value with an hourly mean meter value without resampling both to the same interval.

Global tilted irradiance is intentionally not requested: site panel tilt/azimuth have not been verified. Use GHI until physical orientation is captured and approved.

## Query

From repository root. The default mode retrieves forecasts only and never calls the paid Satellite Radiation product:

```powershell
$env:PYTHONPATH = Join-Path $PWD "services\\weather-ingestion"
python -m weather_ingestion.cli --latitude -12.03 --longitude -77.05 --forecast-days 3 --output data\\weather\\forecast_snapshot.json
```

Replace the approximate coordinates with the coordinates of the actual panel location. Do not use the example coordinates as a registered Site location.

Optional server-side configuration:
- `OPEN_METEO_SATELLITE_URL`
- `OPEN_METEO_FORECAST_URL`
- `OPEN_METEO_API_KEY` (never place this in Vite/browser config)
- `OPEN_METEO_TIMEOUT_SECONDS`

The Forecast API is available on the free/open-access tier for non-commercial evaluation, subject to 10,000 calls/day and 300,000/month. Satellite Radiation is explicitly Professional or Enterprise only; Standard does not include it. Professional lists a 5 million calls/month budget. The public pricing page does not disclose a monetary subscription price. Do not assume satellite GHI is free: the CLI defaults to forecast-only; pass --include-satellite only after a Professional/Enterprise subscription and customer-specific satellite endpoint/API key are approved. Obtain the endpoint and key from Open-Meteo support; configure OPEN_METEO_SATELLITE_URL and OPEN_METEO_API_KEY only on the server. Commercial hosted use requires a paid commercial licence. Data require CC BY 4.0 attribution; display “Weather data by Open-Meteo.com” next to weather/radiation visualisations.

To request satellite GHI later, pass `--include-satellite` only after an authorised Professional/Enterprise subscription and customer-specific endpoint/API key are configured. The default is forecast-only and does not call the satellite product. The adapter does not silently substitute NWP shortwave radiation for satellite GHI.

## Boundaries

- Satellite GHI does not replace PV voltage/current/power/energy measurements.
- Satellite pixels/grid cells can differ from rooftop microclimate, local shading, soiling and orientation.
- NWP weather forecasts and satellite radiation estimates must remain distinct in feature metadata.
- No missing value is replaced with zero.
- No battery/PCS/MPPT or command path is implemented here.
- Do not alter the existing PV physical model or AutoGluon forecast without a separate benchmark against the current ERA5-Land baseline.

## Tests

```powershell
$env:PYTHONPATH = Join-Path $PWD "services\\weather-ingestion"
python -m pytest services/weather-ingestion/tests -q
```
