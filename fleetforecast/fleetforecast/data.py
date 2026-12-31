"""Validated ingestion and feature construction; only pre-rental predictors are exposed."""
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd

REQUIRED = {"dteday","hr","holiday","workingday","weathersit","temp","atemp","hum","windspeed","cnt"}
FEATURES = ["hour","weekday","month","year_offset","holiday","workingday","weather",
            "temp","atemp","humidity","wind","hour_sin","hour_cos","month_sin","month_cos"]
TARGET = "cnt"

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def load(path: Path) -> tuple[pd.DataFrame, dict]:
    frame = pd.read_csv(path)
    if missing := REQUIRED - set(frame):
        raise ValueError(f"Required columns missing: {sorted(missing)}")
    raw = len(frame)
    frame["timestamp"] = pd.to_datetime(frame["dteday"], errors="coerce") + pd.to_timedelta(frame["hr"], unit="h")
    for col in REQUIRED - {"dteday"}:
        frame[col] = pd.to_numeric(frame[col], errors="coerce")
    valid = frame[list(REQUIRED - {"dteday"}) + ["timestamp"]].notna().all(axis=1)
    valid &= frame["hr"].between(0,23) & frame["cnt"].ge(0) & frame["weathersit"].between(1,4)
    valid &= frame["holiday"].isin([0,1]) & frame["workingday"].isin([0,1])
    valid &= frame[["temp","atemp","hum","windspeed"]].apply(lambda s:s.between(0,1)).all(axis=1)
    valid &= (frame["hr"] % 1 == 0) & (frame["cnt"] % 1 == 0) & (frame["weathersit"] % 1 == 0)
    frame = frame.loc[valid].sort_values("timestamp")
    dupes = int(frame.duplicated("timestamp").sum())
    frame = frame.drop_duplicates("timestamp",keep="first").reset_index(drop=True)
    if frame.empty:
        raise ValueError("No valid hourly observations.")
    expected = int((frame.timestamp.iloc[-1] - frame.timestamp.iloc[0]) / pd.Timedelta(hours=1)) + 1
    audit = {"source_rows":raw,"valid_rows":len(frame),"invalid_rows":raw-int(valid.sum()),
             "duplicate_hours":dupes,"missing_clock_hours":expected-len(frame),
             "first":frame.timestamp.iloc[0].isoformat(),"last":frame.timestamp.iloc[-1].isoformat(),
             "sha256":digest(path)}
    return frame, audit

def features(frame: pd.DataFrame) -> pd.DataFrame:
    """No casual/registered totals (which sum to the target), instant ID or target lags."""
    t = pd.to_datetime(frame["timestamp"])
    x = pd.DataFrame(index=frame.index)
    x["hour"] = t.dt.hour
    x["weekday"] = t.dt.dayofweek
    x["month"] = t.dt.month
    x["year_offset"] = t.dt.year - 2011
    x["holiday"] = frame["holiday"]
    x["workingday"] = frame["workingday"]
    x["weather"] = frame["weathersit"]
    x["temp"] = frame["temp"]
    x["atemp"] = frame["atemp"]
    x["humidity"] = frame["hum"]
    x["wind"] = frame["windspeed"]
    x["hour_sin"] = np.sin(2*np.pi*x.hour/24)
    x["hour_cos"] = np.cos(2*np.pi*x.hour/24)
    x["month_sin"] = np.sin(2*np.pi*(x.month-1)/12)
    x["month_cos"] = np.cos(2*np.pi*(x.month-1)/12)
    return x[FEATURES]

def split(frame: pd.DataFrame):
    """Chronological boundaries: learn, select/calibrate, then untouched evaluation."""
    t = frame["timestamp"]
    return (frame[t < "2012-07-01"].copy(),
            frame[(t >= "2012-07-01") & (t < "2012-10-01")].copy(),
            frame[t >= "2012-10-01"].copy())

def scenario(day: str, holiday: bool, weather: int, temp_c: float, feels_c: float,
             humidity_pct: float, wind_kmh: float) -> pd.DataFrame:
    t = pd.date_range(day, periods=24,freq="h")
    return pd.DataFrame({"timestamp":t,"holiday":int(holiday),
        "workingday":int(t[0].dayofweek < 5 and not holiday),"weathersit":weather,
        # UCI documented normalization factors for hourly records
        "temp":(temp_c+8)/47,"atemp":(feels_c+16)/66,"hum":humidity_pct/100,"windspeed":wind_kmh/67})
