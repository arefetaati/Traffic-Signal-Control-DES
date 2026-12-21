"""Reproducible comparison of strict (< G) and inclusive (<= G) crossing rules.
Saturated FIFO queue, no arrivals, independent lognormal headways, fresh headway
for the first vehicle. Discharge occurs at cumulative sums of headways.
"""
import csv
import math
from pathlib import Path
import numpy as np

GREENS = (10.0, 10.56, 14.0, 19.0, 27.44, 46.5, 60.0)
CVS = (0.0, 0.15, 0.30, 0.50)
MEAN_HEADWAY = 2.0
REPS = 120_000
MAX_SAMPLES = 75
SEED = 20261220
OUTPUT = Path(__file__).resolve().parent / "green_boundary_sensitivity.csv"


def main():
    rows = []
    for idx, cv in enumerate(CVS):
        if cv:
            sigma = math.sqrt(math.log1p(cv * cv))
            mu = math.log(MEAN_HEADWAY) - sigma * sigma / 2
            rng = np.random.default_rng(SEED + idx)
            headways = rng.lognormal(mu, sigma, size=(REPS, MAX_SAMPLES))
            cumulative = np.cumsum(headways, axis=1)
            if not np.all(cumulative[:, -1] >= max(GREENS)):
                raise RuntimeError("MAX_SAMPLES insufficient")
        for green in GREENS:
            if not cv:
                times = [2.0 * j for j in range(1, int(math.floor(green / 2)) + 2)]
                strict = np.array([sum(t < green for t in times)])
                inclusive = np.array([sum(t <= green for t in times)])
            else:
                strict = (cumulative < green).sum(axis=1)
                inclusive = (cumulative <= green).sum(axis=1)
            for rule, arr in (("strict_<", strict), ("inclusive_<=", inclusive)):
                rows.append(dict(
                    cv=cv, green_seconds=green, rule=rule,
                    mean_departures=float(arr.mean()),
                    standard_error=float(arr.std(ddof=1) / math.sqrt(REPS)) if cv else 0.0,
                    nominal_departures=green / MEAN_HEADWAY,
                    replications=REPS if cv else "exact",
                ))
    with OUTPUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("Saved:", OUTPUT, "rows:", len(rows))
    for g in (10.0, 14.0, 19.0, 46.5, 60.0):
        print("\nG=", g)
        for cv in CVS:
            a = [r for r in rows if r["green_seconds"] == g and r["cv"] == cv]
            print("CV", cv, "strict", round(a[0]["mean_departures"], 4),
                  "inclusive", round(a[1]["mean_departures"], 4),
                  "diff", round(a[1]["mean_departures"] - a[0]["mean_departures"], 4))


if __name__ == "__main__":
    main()
