# FleetForecast | Python demand forecasting and operations planning

**A machine-learning service and interactive operations dashboard for a bike-rental business.** It estimates system-wide hourly rental demand under weather and calendar scenarios, compares performance against a seasonal baseline, and flags hours where modeled demand exceeds an assumed rental-throughput threshold.
![Live dashboard preview](docs/dashboard-top.png)


## Quick start

Python 3.11+ recommended; the verified model was trained on Python 3.12 with scikit-learn 1.8.0. From this folder:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m fleetforecast.download_data
python -m fleetforecast.train
python -m uvicorn fleetforecast.api:app --host 127.0.0.1 --port 8000
```

On macOS/Linux activate with `source .venv/bin/activate`, then use `bash run.sh` or the same uvicorn command. Open **http://127.0.0.1:8000** and change demand conditions. Open **http://127.0.0.1:8000/docs** for interactive REST documentation. No keys or paid services needed. Ctrl+C stops the server.

The data, trained model and detailed backtest are generated locally by these commands; the verified metrics JSON is committed as evidence. To rerun the experiment and tests:

```sh
python -m fleetforecast.train
python -m unittest discover -s tests -v
```

Models are serialized with joblib; only load the artifact you trained yourself. The service binds only to localhost.

## Architecture

```
hour.csv
  -> data.py (validation, timestamps, feature construction)
  -> model.py (chronological partitions, baseline, candidate selection)
  -> train.py (serialized model, metrics.json, backtest.csv)
  -> api.py (Pydantic validation, FastAPI endpoints)
  -> interactive web dashboard (scenario planning, charts, downloads)
```

## Real-world data

Fanaee-T, H. (2013). *Bike Sharing* [Dataset]. UCI Machine Learning Repository. [DOI 10.24432/C5W894](https://doi.org/10.24432/C5W894). [Dataset documentation](https://archive.ics.uci.edu/dataset/275/bike-sharing-dataset). CC BY 4.0. The downloaded `data/hour.csv` is the actual hourly Capital Bikeshare dataset, not synthetic data. See `data/SOURCE.md`.

The file has **17,379 hourly observations** from Jan 2011 to Dec 2012. An audit finds 165 missing clock hours, zero duplicate timestamps and zero invalid rows. Missing observations are not silently converted to zero rentals. Daily totals aggregate only recorded hours.

### Modeling approach

- Calendar and weather features: hour, weekday, month, year offset, holiday, working-day status, weather category, normalized temperature/feels-like, humidity, wind, and cyclical encodings.
- **Leakage controls:** exclude `casual`, `registered` (their sum equals the target), `instant` and the target from input features.
- Baseline: historical mean rental count by weekday and hour, trained on the training partition.
- Compare three histogram gradient boosting regressors with Poisson loss; select lowest validation MAE.
- Evaluate only once on the later test partition. Validation also supplies empirical absolute residual radius at the 90th percentile; actual test coverage is reported. This is not a guaranteed calibrated probability interval.
- Permutation importance on validation data; correlated features can share importance.

| Partition | Date range | Observations |
|---|---|---:|
| Training | Jan 2011 – Jun 2012 | 13,003 |
| Validation | Jul – Sep 2012 | 2,208 |
| Test | Oct – Dec 2012 | 2,168 |

## Verified held-out results

| Metric | Hour-of-week baseline | Gradient boosting |
|---|---:|---:|
| MAE (rentals/hour) | 87.88 | 49.72 |
| RMSE (rentals/hour) | 129.50 | 74.62 |
| R² | 0.587 | 0.863 |
| WAPE | 40.09% | 22.68% |

**43.43% lower MAE** than the seasonal baseline for these held-out recorded hours. Empirical band contains **85.56%** of held-out observations (versus the 90% validation target); this demonstrates the calibration limitation instead of hiding it. No claims about current demand or future deployment performance.

### Decision-support dashboard

- Actual vs predicted daily demand and baseline for the held-out test window.
- Candidate results, chronological partition boundaries and permutation importance.
- What-if scenarios for test-period dates: temperature, apparent temperature, weather category, humidity, wind, holiday and hourly throughput target.
- 24 point forecasts with empirical residual bands, peak workload hour, daily total, hours above target and hours flagged by the upper band.
- Download all held-out observations and prediction errors.

## API

| Method / route | Purpose |
|---|---|
| GET /api/health | Verify artifacts are available |
| GET /api/metrics | Model and baseline results, audit, candidate model parameters |
| GET /api/backtest | Recorded-hour daily totals and average demand by hour |
| POST /api/scenario | Validate scenario conditions and return hourly demand / flags |
| GET /api/backtest.csv | Download actual, forecast, interval and errors |

Example:
```json
{
  "day": "2012-10-15",
  "holiday": false,
  "weather": 1,
  "temperature_c": 18,
  "feels_like_c": 18,
  "humidity_percent": 50,
  "wind_kmh": 12,
  "capacity_per_hour": 350
}
```
Submit this JSON using the automatically generated form in /docs.

## Automated tests

`python -m unittest discover -s tests -v`

Nine tests cover source audit, chronological splitting, feature leakage, scenario normalization, API health, metrics, scenario constraints, backtest/export, and UI routes. Training and tests use the locally downloaded dataset and locally generated artifacts. A mismatch in scikit-learn versions prompts retraining.

## Limitations / realistic next steps

The historical file is not a live feed and has no station-level inventory, bike trips, staffing, or rebalancing data. A rental throughput target is a user assumption, not the number of bikes needed. The model assumes constant scenario weather through the day and the caller identifies holidays. Normalization is from the dataset documentation. Historic weather is observed, whereas production prediction would require forecast weather and forecast-error monitoring. A real deployment would need recent data, station-level demand, model drift detection, operational capacity measurements, and a rolling-origin evaluation. The model is deliberately limited to the held-out historical period rather than pretending to make 2026 forecasts.

## Implementation highlights

- Developed an end-to-end Python/fastAPI demand-planning platform using 17,379 real hourly Capital Bikeshare observations, with systematic data validation and chronological model evaluation.
- Compared a gradient boosting model with a seasonal baseline; reduced held-out MAE from 87.88 to 49.72 rentals/hour (43.43%) and achieved R² = 0.863.
- Deployed a local scenario API and dashboard with uncertainty bands, throughput exception flags, exported backtests and nine automated tests.
