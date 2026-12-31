import unittest
from pathlib import Path
import numpy as np
import pandas as pd
from fastapi.testclient import TestClient
from fleetforecast.data import load,features,split,scenario,FEATURES
from fleetforecast.api import app,assets

ROOT=Path(__file__).resolve().parent.parent

class TestData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.frame,cls.audit=load(ROOT/"data/hour.csv")
    def test_real_source(self):
        self.assertEqual(self.audit["source_rows"],17379)
        self.assertEqual(self.audit["valid_rows"],17379)
        self.assertGreater(self.audit["missing_clock_hours"],0)
        self.assertEqual(len(self.frame.timestamp.unique()),len(self.frame))
    def test_no_leakage(self):
        x=features(self.frame)
        self.assertEqual(list(x),FEATURES)
        self.assertFalse(set(x)&{"cnt","casual","registered","instant"})
        self.assertTrue(np.isfinite(x.to_numpy()).all())
    def test_chrono_split(self):
        a,b,c=split(self.frame)
        self.assertLess(a.timestamp.max(),b.timestamp.min())
        self.assertLess(b.timestamp.max(),c.timestamp.min())
        self.assertEqual(len(a)+len(b)+len(c),len(self.frame))
    def test_normalization(self):
        s=scenario("2012-10-15",False,1,15.5,17,50,33.5)
        self.assertEqual(len(s),24)
        for key in ("temp","atemp","hum","windspeed"):self.assertAlmostEqual(s[key].iloc[0],.5)

class TestApi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.client=TestClient(app)
    def test_health_and_artifacts(self):
        self.assertEqual(self.client.get("/api/health").status_code,200)
        j=self.client.get("/api/metrics").json()
        self.assertEqual(j["audit"]["source_rows"],17379)
        self.assertGreater(j["test"]["mae"],0)
        self.assertEqual(len(j["partitions"]),3)
    def test_scenario(self):
        r=self.client.post("/api/scenario",json={"day":"2012-10-15","capacity_per_hour":200})
        self.assertEqual(r.status_code,200,r.text)
        j=r.json();self.assertEqual(len(j["hourly"]),24)
        self.assertEqual(j["hours_above_capacity"],sum(x["predicted"]>200 for x in j["hourly"]))
        for row in j["hourly"]:
            self.assertLessEqual(row["lower"],row["predicted"])
            self.assertGreaterEqual(row["upper"],row["predicted"])
            self.assertGreaterEqual(row["lower"],0)
    def test_invalid(self):
        for bad in [{"day":"2026-12-31"},{"humidity_percent":101},{"weather":5},{"capacity_per_hour":0}]:
            self.assertEqual(self.client.post("/api/scenario",json=bad).status_code,422)
    def test_backtest_and_download(self):
        j=self.client.get("/api/backtest").json()
        self.assertEqual(len(j["hourly"]),24);self.assertGreater(len(j["daily"]),80)
        r=self.client.get("/api/backtest.csv");self.assertEqual(r.status_code,200)
        self.assertIn("timestamp,cnt,predicted",r.text)
    def test_ui(self):
        self.assertEqual(self.client.get("/").status_code,200)
        self.assertIn("Plan for rental demand",self.client.get("/").text)
        self.assertEqual(self.client.get("/app.js").status_code,200)

if __name__=="__main__":unittest.main()
