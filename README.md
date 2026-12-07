# Taxi Dispatch and ETA Estimator

Predict trip duration at dispatch and identify zones with historically concentrated completed pickups.

**Evidence:** [NYC TLC Yellow Taxi](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page). The raw data and fitted artifacts are not in version control. The pipeline downloads the named snapshots, prints a report and creates `docs/index.html` and `docs/results.json`. An existing archive with the same filename can be passed via `--data-dir`.

```bash
python -m venv .venv
# Activate the environment first (.venv/bin/activate or Windows Scripts/activate).
pip install -r requirements.txt
python main.py
python -m unittest -v
```

## Decision and limits

Completed pickups do not measure open requests, idle vehicles, supply deficits or surge.

See [method notes](METHOD.md) and the [analysis report](docs/results.json). To view the interface offline, open `docs/index.html` in a browser.

For the terminal scoring interface after training: `python eta.py 161 236 17 4` (zones, NYC hour, Friday). Only load locally produced model artifacts.
