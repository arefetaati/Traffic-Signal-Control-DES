"""Reproducible saturated finite-green headway-capacity diagnostic.
No vehicle arrivals or traffic-signal controller are simulated here.
Only departures from an always-nonempty queue are counted.
Requires: numpy (and Python standard library).
"""
import csv
import math
from pathlib import Path
import numpy as np

GREEN_SECONDS = [10.0, 10.56, 14.0, 19.0, 27.44, 46.5, 60.0]
CV_LEVELS = [0.0, 0.15, 0.30, 0.50]
MEAN_HEADWAY_SECONDS = 2.0
REPLICATIONS = 120_000
MAX_HEADWAYS = 75
BASE_SEED = 20261220


def test_cv(cv, seed):
    if cv == 0.0:
        for green in GREEN_SECONDS:
            count = math.ceil(green / MEAN_HEADWAY_SECONDS) - 1
            yield green, float(count), 0.0
        return

    sigma_ln = math.sqrt(math.log1p(cv * cv))
    mu_ln = math.log(MEAN_HEADWAY_SECONDS) - sigma_ln**2 / 2
    rng = np.random.default_rng(seed)
    samples = rng.lognormal(mu_ln, sigma_ln, size=(REPLICATIONS, MAX_HEADWAYS))
    cumulative = np.cumsum(samples, axis=1)
    if np.any(cumulative[:, -1] < max(GREEN_SECONDS)):
        raise RuntimeError("Increase MAX_HEADWAYS; some trials did not reach green ending.")
    for green in GREEN_SECONDS:
        counts = np.count_nonzero(cumulative < green, axis=1)
        yield green, float(counts.mean()), float(counts.std(ddof=1) / math.sqrt(REPLICATIONS))


def main():
    rows = []
    for idx, cv in enumerate(CV_LEVELS):
        for green, expected, standard_error in test_cv(cv, BASE_SEED + idx):
            rows.append({
                "cv": cv,
                "green_seconds": green,
                "mean_departures": expected,
                "standard_error": standard_error,
                "nominal_departures": green / MEAN_HEADWAY_SECONDS,
                "replications": REPLICATIONS if cv else "exact",
            })
    output = Path(__file__).resolve().parent / "finite_green_capacity_results.csv"
    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved {len(rows)} cases to {output}")
    for green in [14.0, 46.5]:
        print("G =", green, [(r["cv"], round(r["mean_departures"], 3))
                             for r in rows if r["green_seconds"] == green])


if __name__ == "__main__":
    main()
