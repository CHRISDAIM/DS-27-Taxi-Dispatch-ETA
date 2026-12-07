"""Run after training: python eta.py ORIGIN DESTINATION HOUR WEEKDAY."""
import argparse
import json
import pandas as pd
import joblib
from main import FEATURES

def eta(bundle,origin,destination,hour,weekday):
    if not (1 <= origin <= 263 and 1 <= destination <= 263 and 0 <= hour < 24 and 0 <= weekday < 7):
        raise ValueError("Expected TLC zones 1–263, hour 0–23 and Mon=0 weekday 0–6.")
    known=(origin,destination) in bundle["historical_km"]
    distance=bundle["historical_km"].get((origin,destination),bundle["fallback"])
    minutes=float(bundle["model"].predict(pd.DataFrame([[origin,destination,hour,weekday,distance]],columns=FEATURES))[0])
    return {"expected_minutes":round(minutes,2),"seen_historical_route":bool(known)}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ["origin","destination","hour","weekday"]:p.add_argument(name,type=int)
    args=p.parse_args()
    print(json.dumps(eta(joblib.load("artifacts/eta.joblib"),**vars(args))))
