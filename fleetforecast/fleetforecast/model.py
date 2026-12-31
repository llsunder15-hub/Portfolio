"""Model selection, baseline, uncertainty calibration and historical backtest."""
from dataclasses import dataclass
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from .data import TARGET, features, split

def metrics(y, p):
    y,p=np.asarray(y),np.asarray(p)
    return {"mae":float(mean_absolute_error(y,p)),
            "rmse":float(np.sqrt(mean_squared_error(y,p))),
            "r2":float(r2_score(y,p)),
            "wape_pct":float(np.abs(y-p).sum()/max(1,np.abs(y).sum())*100)}

def baseline_fit(x, y):
    table=x[["weekday","hour"]].copy();table["target"]=np.asarray(y)
    return {"groups":table.groupby(["weekday","hour"]).target.mean().to_dict(),"overall":float(np.mean(y))}

def baseline_predict(x, baseline):
    return np.array([baseline["groups"].get((int(w),int(h)),baseline["overall"]) for w,h in zip(x.weekday,x.hour)])

def predict_nonnegative(model,x):
    return np.maximum(model.predict(x),0)

def fit(frame):
    train,val,test=split(frame)
    if min(len(train),len(val),len(test)) < 100:raise ValueError("Insufficient data for chronological splits.")
    xt,xv,xs=map(features,(train,val,test));yt,yv,ys=(g[TARGET] for g in (train,val,test))
    baseline=baseline_fit(xt,yt)
    candidates=[
        {"max_leaf_nodes":15,"learning_rate":0.08,"max_iter":200,"l2_regularization":2},
        {"max_leaf_nodes":31,"learning_rate":0.08,"max_iter":250,"l2_regularization":4},
        {"max_leaf_nodes":63,"learning_rate":0.05,"max_iter":300,"l2_regularization":8},
    ]
    records=[];best=None;best_mae=float("inf");best_config=None
    for config in candidates:
        # Disable random early stopping to maintain chrono evaluation discipline.
        model=HistGradientBoostingRegressor(loss="poisson",early_stopping=False,
                                           random_state=42,**config).fit(xt,yt)
        m=metrics(yv,predict_nonnegative(model,xv))
        records.append({"config":config,"validation":m})
        if m["mae"]<best_mae:best,best_mae,best_config=model,m["mae"],config
    val_pred=predict_nonnegative(best,xv)
    # Symmetric 90% empirical residual band, not a guaranteed probability interval.
    residual=float(np.quantile(np.abs(yv-val_pred),0.9,method="higher"))
    test_pred=predict_nonnegative(best,xs);base_pred=baseline_predict(xs,baseline)
    lo=np.maximum(0,test_pred-residual);hi=test_pred+residual
    test_metrics=metrics(ys,test_pred);base_metrics=metrics(ys,base_pred)
    coverage=float(((np.asarray(ys)>=lo)&(np.asarray(ys)<=hi)).mean()*100)
    importance=permutation_importance(best,xv,yv,scoring="neg_mean_absolute_error",n_repeats=3,random_state=42,n_jobs=1)
    ranking=sorted([{"feature":key,"mae_increase":float(v)} for key,v in zip(xv.columns,importance.importances_mean)],
                   key=lambda x:x["mae_increase"],reverse=True)
    dates=[{"name":n,"rows":len(d),"from":d.timestamp.min().isoformat(),"to":d.timestamp.max().isoformat()} for n,d in zip(["Training","Validation","Test"],[train,val,test])]
    detail=test[["timestamp",TARGET]].copy()
    detail=detail.assign(predicted=test_pred,baseline=base_pred,lower=lo,upper=hi)
    detail["absolute_error"]=abs(detail[TARGET]-detail.predicted)
    details={"partitions":dates,"candidate_models":records,"selected_config":best_config,
             "validation":metrics(yv,val_pred),"test":test_metrics,"baseline_test":base_metrics,
             "baseline_validation":metrics(yv,baseline_predict(xv,baseline)),
             "mae_improvement_pct":float(100*(base_metrics["mae"]-test_metrics["mae"])/base_metrics["mae"]),
             "interval_radius":residual,"test_interval_coverage_pct":coverage,"importance":ranking,
             "target":"rentals per recorded hour"}
    return best,baseline,details,detail
