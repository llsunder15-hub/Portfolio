"""CLI: reproduce trained artifact and business-facing backtest report."""
import argparse
import json
from pathlib import Path
import joblib
import sklearn
from .data import load
from .model import fit

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--data",type=Path,default=Path("data/hour.csv"))
    parser.add_argument("--out",type=Path,default=Path("artifacts"))
    args=parser.parse_args()
    frame,audit=load(args.data)
    model,baseline,report,details=fit(frame)
    args.out.mkdir(parents=True,exist_ok=True)
    model_path=args.out/"model.joblib"
    report.update({"audit":audit,"sklearn_version":sklearn.__version__})
    joblib.dump({"model":model,"baseline":baseline,"radius":report["interval_radius"],
                 "source_sha256":audit["sha256"],"sklearn_version":sklearn.__version__},model_path,compress=3)
    (args.out/"metrics.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    details.to_csv(args.out/"backtest.csv",index=False,float_format="%.4f")
    print(json.dumps({k:report[k] for k in ["audit","test","baseline_test","mae_improvement_pct","test_interval_coverage_pct","partitions"]},indent=2))

if __name__ == "__main__":main()
