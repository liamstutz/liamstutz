# Oil Forecast Audit

Did my oil calls beat always predicting a rise? Recompute each outcome from prices and compare both approaches at a chosen cutoff.

Run from this folder with Python 3.10+ and SQLite.

```sh
python3 audit.py sample.json
python3 audit.py sample.json 2026-12-03
python3 check.py
```

The [public snapshot](https://github.com/liamstutz/portfolio-activity/blob/main/activity.json) supplied eight resolved calls. Five matched the observed direction versus three for always up. Both extra hits came from Brent. Eight observations cannot establish a persistent edge.

The query ignores stored hit flags and counts each metric and issue date once. Flat prices are excluded from both accuracy denominators. Edge is the difference in percentage points. Only rows resolved by the inclusive cutoff enter the score.

Prices can predate issuance. This measures direction from the recorded reference price, so it cannot establish achievable returns. A cutoff filters the current snapshot and cannot recover earlier data revisions.
