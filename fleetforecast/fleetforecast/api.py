"""Local read-only FastAPI with validated scenario requests and downloadable backtest."""
from datetime import date
import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import sklearn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from .data import features, scenario
from .model import predict_nonnegative
from functools import lru_cache

ROOT=Path(__file__).resolve().parent.parent
ARTIFACTS=ROOT/"artifacts"
WEB=ROOT/"web"
app=FastAPI(title="FleetForecast",version="1.0.0",description="Historical bike-share rental-demand forecasting and throughput planning.")

@lru_cache(maxsize=1)
def assets():
    try:
        # Load only the model packaged with this trusted local project.
        report=json.loads((ARTIFACTS/"metrics.json").read_text(encoding="utf-8"))
        if report["sklearn_version"] != sklearn.__version__:
            raise RuntimeError("Model version differs from installed scikit-learn; rerun training.")
        bundle=joblib.load(ARTIFACTS/"model.joblib")
        if bundle["source_sha256"]!=report["audit"]["sha256"]:
            raise RuntimeError("Model and metrics artifact source hashes do not match.")
        back=pd.read_csv(ARTIFACTS/"backtest.csv",parse_dates=["timestamp"])
        return bundle,report,back
    except (OSError,RuntimeError,KeyError) as e:
        raise HTTPException(status_code=503,detail=f"Model unavailable: {e}. Run python -m fleetforecast.train.") from e

class ScenarioRequest(BaseModel):
    day:date=Field(default=date(2012,10,15),ge=date(2012,10,1),le=date(2012,12,31))
    holiday:bool=False
    weather:int=Field(default=1,ge=1,le=4)
    temperature_c:float=Field(default=18,ge=-8,le=39)
    feels_like_c:float=Field(default=18,ge=-16,le=50)
    humidity_percent:float=Field(default=50,ge=0,le=100)
    wind_kmh:float=Field(default=12,ge=0,le=67)
    capacity_per_hour:int=Field(default=350,ge=1,le=2000)

@app.get("/api/health")
def health():
    assets();return {"status":"ok"}

@app.get("/api/metrics")
def get_metrics():
    return assets()[1]

@app.get("/api/backtest")
def backtest():
    _,report,df=assets()
    daily=df.assign(day=df.timestamp.dt.strftime("%Y-%m-%d")).groupby("day").agg(actual=("cnt","sum"),
                   predicted=("predicted","sum"),baseline=("baseline","sum"),recorded_hours=("cnt","size")).reset_index()
    hourly=df.assign(hour=df.timestamp.dt.hour).groupby("hour").agg(actual=("cnt","mean"),predicted=("predicted","mean"),
                   baseline=("baseline","mean"),mae=("absolute_error","mean")).reset_index()
    return {"daily":daily.round(2).to_dict("records"),"hourly":hourly.round(2).to_dict("records"),
            "note":"Sums include recorded hours only; missing hours are not imputed."}

@app.post("/api/scenario")
def forecast(req:ScenarioRequest):
    bundle,_,_=assets()
    f=scenario(req.day.isoformat(),req.holiday,req.weather,req.temperature_c,req.feels_like_c,
               req.humidity_percent,req.wind_kmh)
    pred=predict_nonnegative(bundle["model"],features(f))
    radius=bundle["radius"]
    rows=[]
    for h,p in enumerate(pred):
        lower=max(0,p-radius);upper=p+radius
        rows.append({"hour":h,"predicted":round(float(p),1),"lower":round(float(lower),1),"upper":round(float(upper),1),
                     "capacity":req.capacity_per_hour,"exceeds_capacity":bool(p>req.capacity_per_hour),
                     "upper_exceeds_capacity":bool(upper>req.capacity_per_hour)})
    return {"day":req.day.isoformat(),"expected_rentals":round(float(pred.sum())),
            "peak_hour":int(np.argmax(pred)),"peak_rentals":round(float(pred.max())),
            "hours_above_capacity":sum(r["exceeds_capacity"] for r in rows),
            "hours_at_risk":sum(r["upper_exceeds_capacity"] for r in rows),
            "hourly":rows,"assumptions":req.model_dump(mode="json"),
            "caution":"Throughput scenario, not fleet size. Weather is constant across hours; residual band is empirical, not a guaranteed interval."}

@app.get("/api/backtest.csv")
def export():
    assets()
    return FileResponse(ARTIFACTS/"backtest.csv",filename="fleetforecast-backtest.csv",media_type="text/csv")

@app.get("/")
def dashboard():return FileResponse(WEB/"index.html")

@app.get("/style.css")
def css():return FileResponse(WEB/"style.css",media_type="text/css")

@app.get("/app.js")
def js():return FileResponse(WEB/"app.js",media_type="text/javascript")
