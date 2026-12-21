# Experiment 01 — Finite-Green Saturated Discharge Capacity

## Objective
Estimate how the expected number of stop-line crossings within a **finite green interval** changes with discharge-headway coefficient of variation (CV), while the theoretical mean headway remains fixed at 2 seconds.

This is a **saturated-queue diagnostic**, not an implementation or comparison of complete signal controllers.

## Model assumptions
- A continually nonempty FIFO queue, with no modeled vehicle-arrival process or queue depletion.
- The first vehicle receives a newly sampled headway at green onset, using the same law as later vehicles; no separate startup penalty.
- CV values: **0, 0.15, 0.30, 0.50**. CV = 0 uses constant 2-second headways; positive CV uses lognormal headways with theoretical mean 2 seconds.
- Green durations (seconds): **10, 10.56, 14, 19, 27.44, 46.5, 60**.
- Strict boundary rule: a crossing is accepted only when its cumulative headway **Sₙ < G**; departures exactly at the end of green are excluded.
- Positive CV trials: **120,000** independent replications per CV, with **75** sampled headways per trial and a check that all trials cover the maximum tested green.
- The random-number generator uses base seed **20261220**, incremented by the CV index.

The green durations are primarily provisional **Webster green splits** from four demand scenarios; 10 and 60 seconds are QR switching-policy thresholds, **not dynamically simulated QR green durations**.

## Reproduce

Install NumPy with Python, then run from this folder:

```bash
python -m pip install -r ../requirements.txt
python finite_green_capacity_test.py
```

Output: `finite_green_capacity_results.csv` in the **same folder as the script**, on Windows, macOS, or Linux.

## Method and output columns

With headways `H_j` and cumulative times `S_n = H_1 + ... + H_n`, the departure count is `N(G) = sum_n 1{S_n < G}`.

For **fixed cycle length C** and an always-backlogged queue, estimated signalized saturated capacity is:

```text
c_eff (veh/h) = 3600 * E[N(G)] / C
```

| CSV column | Meaning |
|---|---|
| `cv` | Target headway coefficient of variation |
| `green_seconds` | Duration of tested green |
| `mean_departures` | Mean completed departures per green (exact when CV=0) |
| `standard_error` | Monte Carlo standard error of mean departures; zero for exact values |
| `nominal_departures` | Continuous approximation G / 2, **not** a guaranteed integer departure count |
| `replications` | 120000 for random trials; `exact` for deterministic CV=0 |

### Illustrative finding

For green duration **14 s**, deterministic headways give **6** departures under the strict boundary rule, whereas the continuous approximation is **7**. Positive-CV cases have different expected departure counts even at unchanged mean headway.

## Limitations

This experiment does not simulate dynamic queues, arrivals, full signal cycles, Webster execution, Queue-Responsive controller decisions, or TTS. The `3600 E[N(G)]/C` conversion is appropriate for a fixed cycle with a continuously occupied queue, **not directly for endogenously chosen QR green durations**. All findings are preliminary methodological diagnostics.
