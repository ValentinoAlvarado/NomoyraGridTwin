# Weather Data Source Strategy — NG-WEATHER-001

**Status:** digital-first data strategy; local ambient weather sensors deferred.

## 1. Decision

The initial NG-DEMO-165 demonstrator will use external satellite radiation and numerical weather sources for solar/weather covariates. No SHT31, ambient temperature/humidity station, pyranometer or anemometer is required for the first integration sprint.

The physical node remains focused on PV module rear-surface temperature (DS18B20, optional but useful for thermal model validation) and separately approved electrical measurements. This separates external weather context from physical panel/electrical ground truth.

## 2. Products kept distinct

| Product | Source | Variables | Semantics |
|---|---|---|---|
| Satellite Radiation | Open-Meteo Satellite Radiation API | GHI shortwave radiation; later DHI/DNI if validated | Satellite-derived irradiance estimate, not a local sensor reading |
| Numerical Weather Forecast | Open-Meteo Forecast API | T2m, RH2m, cloud cover, wind speed | Forecast-model covariates |
| Historical weather/reanalysis | ERA5-Land baseline in the user's paper | Existing meteorological covariates | Reanalysis; preserve existing paper/model feature semantics |
| Physical panel sensor | ESP32 + DS18B20 | PV backsheet temperature | Local measured telemetry |
| Electrical instrument | DC meter/shunt or verified OEM register interface | PV V/I/P/E | Local measured electrical telemetry |

## 3. Satellite source and resolution

Open-Meteo currently documents:
- NOAA GOES-19: North and South America, 2 km native grid, 10-minute data, update every 10 minutes, around 20-minute delay; archive starts 7 April 2025.
- EUMETSAT MSG: includes South American land, 5 km, 15-minute intervals, hourly update and around 2-hour delay.
- EUMETSAT CM SAF SARAH3: South America, 5 km, 30-minute intervals, archive since 1983 and around 1-day delay.

The `satellite_radiation_seamless` API automatically selects the available source. Record this requested model string and actual response grid coordinates; do not assert an exact satellite source if the response does not identify one.

GHI values are backward-averaged over the preceding time interval. With `temporal_resolution=native`, the returned interval follows the selected satellite native sampling. Preserve nulls and interval metadata. For energy/model evaluation, resample to the exact temporal grid of the measured PV/output series; do not confuse W/m² irradiance with W electrical output.

## 4. Forecast integration policy

Weather source data initially goes to a separate weather feature store/snapshot. It is not sent through the Edge telemetry MQTT topic and is not written as `MeasurementEvent`. Later integration may add weather-data contracts/tables and feature references.

The existing AutoGluon-TimeSeries forecast and ERA5-Land inputs are the reference baseline. Add satellite GHI/forecast variables only through a controlled feature-engineering experiment:
1. same historical time range and plant/site coverage;
2. identical train/validation/test or walk-forward splits;
3. leakage-safe timestamps and availability delays;
4. compare nMAE, SQL, coverage/calibration and missing-data robustness;
5. retain the incumbent model if the new covariates do not improve out-of-sample performance.

No new model may silently replace the user's paper benchmark.

## 5. Licensing and cost

The Forecast API is available on the free/open-access tier for non-commercial evaluation (up to 10,000 calls/day and 300,000/month). Satellite Radiation, historical, climate and ensemble products require Professional or higher; Standard excludes those products. Professional lists a 5 million calls/month budget. The public page does not disclose a monetary subscription price, so request a quote before satellite GHI integration or commercial use. Commercial hosted use requires a paid commercial licence. Keep API keys server-side and never expose them through VITE_* browser variables. Use forecast-only mode until satellite access is approved.

## 6. Deferred instruments

Defer local ambient temperature, humidity, wind and irradiance sensors until field validation demonstrates a measurable gap between local data and external satellite/NWP sources. The DS18B20 backsheet sensor is a separate PV thermal validation channel and is not a substitute for ambient temperature.


## 7. Cost gate

The command-line adapter supports --skip-satellite so development can proceed with NWP forecasts without requesting the separately licensed Satellite Radiation product. Satellite GHI remains optional until plan, endpoint and quote are confirmed.
