from common import *
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error

BASE="https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_"
FEATURES=["origin","destination","hour","weekday","historical_km"]
COLS=["tpep_pickup_datetime","tpep_dropoff_datetime","PULocationID","DOLocationID","trip_distance"]

def load(path,month):
    x=pd.read_parquet(path,columns=COLS)
    t=x.tpep_pickup_datetime
    duration=(x.tpep_dropoff_datetime-t).dt.total_seconds()/60
    good=(t.dt.year==2025)&(t.dt.month==month)&duration.between(2,120)&x.PULocationID.between(1,263)&x.DOLocationID.between(1,263)&x.trip_distance.between(.1,100)
    x=x[good].rename(columns={"PULocationID":"origin","DOLocationID":"destination","tpep_pickup_datetime":"pickup","trip_distance":"observed_miles"})
    x["minutes"]=duration[good]
    return x[["pickup","origin","destination","observed_miles","minutes"]].sort_values("pickup")

def predicted_features(x, pairs, fallback):
    x=x.join(pairs.rename("historical_km"),on=["origin","destination"])
    x["historical_km"]=x.historical_km.fillna(fallback)
    x["hour"]=x.pickup.dt.hour
    x["weekday"]=x.pickup.dt.dayofweek
    return x

def metrics(y,p):
    e=np.abs(y-p)
    return {"MAE_min":round(mean_absolute_error(y,p),3),"p90_absolute_error_min":round(float(np.quantile(e,.9)),3),
            "underestimate_gt_5_min_share":round(float(np.mean(y-p>5)),4)}

def main(dir):
    files=[fetch(dir,BASE+f"2025-{m:02}.parquet") for m in (1,2)]
    jan,feb=[load(p,m) for p,m in zip(files,(1,2))]
    # Separate Jan 1–10 lookup set ensures no trip determines its own input feature.
    profiles=jan[jan.pickup.dt.day<=10]
    pair_dist=profiles.groupby(["origin","destination"]).observed_miles.median()*1.609344
    fallback=float(profiles.observed_miles.median()*1.609344)
    train=predicted_features(jan[jan.pickup.dt.day>10].sample(n=120_000,random_state=27),pair_dist,fallback)
    test=predicted_features(feb.sample(n=100_000,random_state=27),pair_dist,fallback)
    med=train.groupby(["origin","destination"]).minutes.median()
    baseline=test.join(med.rename("typical"),on=["origin","destination"]).typical.fillna(train.minutes.median())
    model=HistGradientBoostingRegressor(loss="absolute_error",max_iter=120,random_state=27).fit(train[FEATURES],train.minutes)
    prediction=model.predict(test[FEATURES])
    highest=(feb.groupby(["origin",feb.pickup.dt.hour.rename("hour")]).size().rename("completed_pickups").nlargest(12).reset_index())
    by_hours={}
    for i in range(24):
        idx=test.hour==i
        by_hours[str(i)]={"n":int(idx.sum()),**metrics(test.minutes[idx],prediction[idx])}
    import joblib
    Path("artifacts").mkdir(exist_ok=True)
    joblib.dump({"model":model,"historical_km":pair_dist,"fallback":fallback}, "artifacts/eta.joblib")
    report({"decision":"Show point ETA and historic pickup concentration; the report quantifies underestimation risk.",
            "data_sha256":{p.name:checksum(p) for p in files},
            "validation":{"training_rows":len(train),"evaluation_rows":len(test),"eligible_february_rows":len(feb),
            "origin_destination_median":metrics(test.minutes,baseline),"boosted_regressor":metrics(test.minutes,prediction),
            "evaluation_by_local_clock_hour":by_hours},
            "zones":highest.to_dict(orient="records")})

if __name__=="__main__": main(read_args().data_dir)
