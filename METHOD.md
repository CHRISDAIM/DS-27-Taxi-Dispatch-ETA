# Evaluation

Use Jan 1–10 for a location-pair historical median distance proxy (fall back to the global median), Jan 11–31 for fitting, and February for chronological evaluation. One dispatch-time assumption is that the origin and destination taxi zone are known. Observed metered distance, payment, actual drop-off time and fare never enter the fitted ETA as predictors. Duration and trip distance are used for offline filtering, so reported errors apply to eligible completed trips only. Use the median historical route time as the baseline. No straight-line inference or driver staffing advice.

The top zone-hour cells are counts of February trips among eligible records. They must not be interpreted as future unmet demand. Monitor delayed MAE and severe lateness by hour and zone; monitor route novelty immediately. Recalibrate or revisit model scope if route composition drifts.
