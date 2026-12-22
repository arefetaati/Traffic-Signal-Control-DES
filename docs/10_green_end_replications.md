# Stage 10 — Repeated Green-End Boundary Sensitivity

## 1. Objective

Compare **Strict** and **Inclusive** departure rules over 100 independent one-hour traffic replications, for each of four discharge-headway CV values. In each pair, the **arrivals, headway seeds, and signal timings are identical**; only the order of departures and signal changes at exactly equal times is different.

This checks whether a previous apparent benefit of variable headways could actually come from how our DES treats an exact green-end boundary.

## 2. Inputs and sources

This is a simulation experiment on a hypothetical intersection, not a field-data analysis.

| Input | Value |
| --- | --- |
| Replications | 100 |
| Traffic demand | 350 vehicles/hour on each approach |
| Observation horizon | 3600 seconds |
| Fixed-time signal | A green 14 s; B green 14 s; yellow 5 s; all-red 1 s |
| Mean discharge headway | 2 seconds |
| CV values | 0, 0.15, 0.30, 0.50 |
| Seeds | Same formula as Stage 7 for each paired run |
| Strict | Signal change processed before departure on an exact tie |
| Inclusive | Departure processed before signal change on an exact tie |

The existing simulation engine keeps **Strict as its default**. The Inclusive rule is a sensitivity option, not a final methodological decision.

## 3. How It Works

First, we extended `run_replications()` in [`src/replication_experiment.py`](../src/replication_experiment.py) with a simple optional parameter:

```python
run_replications(number_of_runs=100, allow_departure_at_green_end=False)
```

The default value `False` preserves all previous experiments.

We then run the same 100 pseudo-random replications under both rules:

```python
strict_rows = run_replications(100)
inclusive_rows = run_replications(
    100, allow_departure_at_green_end=True
)
```

For each CV and replication, calculate:

```text
difference = strict_TTS - inclusive_TTS
```

A positive difference means the Strict rule gave *more* waiting time for the same arrivals. The mean paired difference and its approximate 95% confidence interval use the original `summarize()` function, which uses a normal approximation with multiplier 1.96.

### Why the CV = 0 case is special

At a completely occupied 14-second green, cars with constant 2-second headways are scheduled at 2, 4, 6, 8, 10, 12, and **14 seconds** after green begins.

At the final time, **Strict** cancels the departure because the green-ending signal event is first. **Inclusive** allows the departure just before processing the signal change.

For lognormal, continuously distributed headways (CV > 0), exact equality with the green-end timestamp has probability zero in theory. This explains why the two rules give identical results for the variable-CV conditions in these simulations.

## 4. Outputs

Run from the repository root:

```bash
python -m examples.green_end_replications_demo
```

Expected output summary from the verified current simulation logic, rounded to two decimal places:

| CV | Mean Strict TTS | Mean Inclusive TTS | Mean Strict − Inclusive | Runs changed |
| --- | ---: | ---: | ---: | ---: |
| 0.00 | 10365.43 | 9268.30 | +1097.14 | 100/100 |
| 0.15 | 9757.91 | 9757.91 | 0.00 | 0/100 |
| 0.30 | 9888.82 | 9888.82 | 0.00 | 0/100 |
| 0.50 | 10223.77 | 10223.77 | 0.00 | 0/100 |

All TTS values are in vehicle-seconds.

For CV = 0, the paired-difference sample standard deviation is about **407.12 vehicle-seconds**, giving an approximate 95% confidence interval for the mean difference of **[1017.34, 1176.93] vehicle-seconds**.

For CV > 0, all 100 paired differences are zero in this particular simulation. The resulting zero-width interval only describes the difference **between these two tie rules** under the exact continuous-headway model and shared random inputs. It does **not** imply that TTS itself has zero uncertainty or that traffic performance is perfectly reliable.

An important interpretation: With the Strict rule, the mean TTS at CV=0 is 10,365.43, higher than at CV=0.15. With the Inclusive rule, CV=0 instead has mean TTS 9,268.30, which is **lower** than CV=0.15. The apparent direction of the difference changes when the boundary convention changes.

## 5. Verification

There are **six new software tests** in [`tests/test_green_end_replications.py`](../tests/test_green_end_replications.py):

1. Every repetition has all four CV settings under both boundary rules.
2. Arrivals are identical within each matched rule pair.
3. The Strict rule is still the default.
4. The deterministic CV=0 case is affected by the boundary rule.
5. Positive-CV headways do not produce an exact tie in the small seeded test sample, so both rules agree.
6. Vehicle counts are conserved.

Run the new tests:

```bash
python -m unittest tests.test_green_end_replications -v
```

Run all tests:

```bash
python -m unittest discover -s tests -v
```

There were 55 previously defined tests; this stage adds 6, for **61 tests** total.

## 6. Limits and next steps

- These results compare **two modeling conventions**, not Fixed-Time versus Queue-Responsive controllers.
- The tie policy does not resolve other service-model choices: pre-sampled idle spacing and what happens to unfinished headways at a phase transition.
- A strict or inclusive boundary should be justified based on what a modeled departure timestamp physically means; numerical convenience alone is not enough.
- The initial queues are empty, demand is synthetic, and final warm-up, horizon, and replication counts remain open choices.
- Before using CV effects for substantive traffic-engineering conclusions, test alternative green durations and service-start assumptions. We should also replace the approximate normal confidence intervals with Student-t intervals where appropriate.
