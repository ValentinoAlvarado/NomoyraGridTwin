# Nomoyra Weather Ingestion — Open-Meteo source adapter

**Revision:** 0.1 · **Purpose:** external solar-radiation and weather covariates; no local weather station required for the first demonstrator.

## Source separation

This adapter keeps two products separate:

1. `SATELLITE_RADIATION`: Open-Meteo Satellite Radiation API, requested with `satellite_radiation_seamless`, native temporal resolution and GHI (`shortwave_radiation`) in W/m². These values are satellite-derived radiation estimates (`provenance=ESTIMATED`), not pyranometer readings.
2. `NUMERICAL_WEATHER_FORECAST`: forecast-model covariates for air temperature, relative humidity, cloud cover and wind speed (`provenance=FORECAST`). These are not satellite observations.

The source adapter never sends these rows to MQTT as electrical MeasurementEvents and never labels irradiance as PV electrical power. The existing ERA5-Land/AutoGluon model is not replaced or refitted by this package. This is an additional covariate/reference source; integration into the forecasting feature set needs a separate validation and versioned data contract.

## Lima / South America selection

Open-Meteo documents NOAA GOES-19 coverage over North and South America, native 2 km grid, 10-minute acquisition, 10-minute refresh and approximately 20-minute delay (archive from 7 April 2025). It also documents EUMETSAT MSG/SARAH3 coverage in South America at 5 km with 30-minute sampling and a 2-day delay/archive back to 1983. The `satellite_radiation_seamless` selection is automatic; the adapter records it as an automatic seamless source and does not claim a specific satellite for an individual row.

The default satellite output is native-resolution backward-averaged GHI. It is more suitable for energy/model evaluation than treating instantaneous samples as interval energy. Do not compare an instantaneous satellite value with an hourly mean meter value without resampling both to the same interval.

Global tilted irradiance is intentionally not requested: site panel tilt/azimuth have not been verified. Use GHI until physical orientation is captured and approved.

## Query

From repository root:

```powershell
$env:PYTHONPATH = Join-Path $PWD "services\\weather-ingestion"
python -m weather_ingestion.cli --latitude -12.03 --longitude -77.05 --past-days 1 --forecast-days 3 --output data\\weather\\lima_snapshot.json
```

Replace the approximate coordinates with the coordinates of the actual panel location. Do not use the example coordinates as a registered Site location.

Optional server-side configuration:
- `OPEN_METEO_SATELLITE_URL`
- `OPEN_METEO_FORECAST_URL`
- `OPEN_METEO_API_KEY` (never place this in Vite/browser config)
- `OPEN_METEO_TIMEOUT_SECONDS`

The default URLs are the public endpoints for evaluation/non-commercial use. Commercial use of the Open-Meteo hosted service requires a commercial licence; the current pricing guidance says satellite radiation and historical/ensemble products require the Professional plan or higher. The pricing page does not publish a fixed amount for this use. Confirm a quote and applicable terms with Open-Meteo before putting this provider into a paid Nomoyra product. Open-Meteo data requires attribution (CC BY 4.0). Display “Weather data by Open-Meteo.com” next to weather/radiation visualisations.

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
