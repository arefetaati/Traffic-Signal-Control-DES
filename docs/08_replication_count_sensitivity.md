# Stage 8 — Checking Sensitivity to the Number of Replications

## 1. Objective

Understand why the total-time-spent (TTS) standard deviations for **CV = 0.15** and **CV = 0.50** looked almost identical after 30 replications. Compare the results using **30, 100, and 200** replications while keeping the traffic model and assumptions unchanged.

We are checking the **stability of sample statistics**, not yet measuring which signal controller is better.

## 2. Inputs and Sources

All inputs come from the previously verified hypothetical model, not from measured traffic data.

| Input | Value |
| --- | --- |
| Replications compared | 30, 100, and 200 |
| CV levels | 0, 0.15, 0.30, 0.50 |
| Mean headway | 2 seconds for every CV |
| Interarrival model | Independent Poisson arrival streams per approach |
| Arrival rate | 350 vehicles/hour on A and B |
| Observation horizon | 3600 seconds per replication |
| Fixed-time signal | A green 14 s, B green 14 s, yellow 5 s, all-red 1 s |
| Seeds | Same reproducible seed rules as Stage 7 |
| Outputs | Mean TTS, sample SD of TTS, approximate 95% confidence interval width |

The headway **standard deviation** in seconds is controlled through CV and the fixed mean of 2 seconds. The TTS **standard deviation** in vehicle-seconds measures variability between separate one-hour simulations; these are not the same quantity.

## 3. How It Works

The simple example [`examples/replication_count_comparison.py`](../examples/replication_count_comparison.py) calls our existing `run_replications(200)` **once**, then examines the first 30, the first 100, and all 200 results.

This is important: the 30-run sample is a subset of the 100-run sample, and the 100-run sample is a subset of the 200-run sample. They are **not three independent batches**. The nested comparison shows how sample estimates evolve as more replications are added.

For each CV and sample size, we calculate:

- **Mean TTS:** average of the one-hour TTS values.
- **TTS SD:** sample standard deviation of the one-hour TTS values.
- **Approximate 95% CI width:** `2 * 1.96 * SD / sqrt(n)`.

As `n` increases, the uncertainty interval around the **mean** generally becomes narrower. However, a larger sample does **not** guarantee that the sample standard deviation will increase, decrease, or move monotonically.

The program also prints:

```text
TTS SD at CV=0.50 minus TTS SD at CV=0.15
```

This is a descriptive difference in sample standard deviations, **not a hypothesis test** and not a confidence interval for that difference.

### Important design detail

Within replication `r`, every CV receives the same vehicle arrivals. Different replications use different pseudorandom seeds. We keep both the DES engine and headway generator unchanged, including the strict green-end rule and headway restart behavior.

## 4. Outputs

Run:

```bash
python -m examples.replication_count_comparison
```

Verified outputs from the current implementation, rounded to two decimals:

| Replications | CV | Mean TTS | TTS SD | Approx. 95% CI width |
| ---: | ---: | ---: | ---: | ---: |
| 30 | 0.00 | 10294.51 | 1080.24 | 773.11 |
| 30 | 0.15 | 9693.03 | 862.45 | 617.25 |
| 30 | 0.30 | 9763.29 | 839.24 | 600.63 |
| 30 | 0.50 | 10105.20 | 862.62 | 617.37 |
| 100 | 0.00 | 10365.43 | 994.94 | 390.02 |
| 100 | 0.15 | 9757.91 | 800.35 | 313.74 |
| 100 | 0.30 | 9888.82 | 825.14 | 323.46 |
| 100 | 0.50 | 10223.77 | 914.74 | 358.58 |
| 200 | 0.00 | 10317.36 | 1056.30 | 292.79 |
| 200 | 0.15 | 9690.57 | 838.65 | 232.46 |
| 200 | 0.30 | 9826.04 | 889.06 | 246.43 |
| 200 | 0.50 | 10143.41 | 982.15 | 272.24 |

All results are in **vehicle-seconds** except replication counts and CV. The confidence-interval width is the full width, not the margin on one side.

### Directly answering the question about CV 0.15 and CV 0.50

| Replications | TTS SD at CV 0.15 | TTS SD at CV 0.50 | Difference |
| ---: | ---: | ---: | ---: |
| 30 | 862.45 | 862.62 | ~0.16 |
| 100 | 800.35 | 914.74 | 114.39 |
| 200 | 838.65 | 982.15 | 143.50 |

The 30-run closeness did **not** persist as additional replications were included. With 200 runs, the CV=0.50 sample TTS SD is approximately **17% higher** than at CV=0.15.

This does not establish a statistically significant difference in TTS variance. It also does not establish that higher CV is generally better or worse: boundary-event assumptions and the demand scenario may materially affect the result.

### Why more runs help

For CV=0.15, the approximate 95% CI width for the **mean TTS** decreases from **617.25** at 30 replications to **232.46** at 200. This reflects improved precision in the estimated mean, not necessarily reduced variability among individual one-hour outcomes.

## 5. Verification

Five new tests are provided in [`tests/test_replication_count_comparison.py`](../tests/test_replication_count_comparison.py):

1. Selecting one CV and the first `n` runs returns the expected values.
2. The first three results remain the same when the sample grows to five replications.
3. Running five replications does not change the first three results compared with running only three.
4. The 30-run SD values for CV=0.15 and CV=0.50 match the earlier verified experiment.
5. All four CV conditions use the same number of arrivals within each replication.

The five new tests passed in a local run. The repository now contains **50 tests**: 45 from Stages 1–7 and five from this stage.

Run the new tests:

```bash
python -m unittest tests.test_replication_count_comparison -v
```

Run the complete suite:

```bash
python -m unittest discover -s tests -v
```

## 6. Limitations and Next Steps

- These comparisons concern **fixed-time control only**. Queue-Responsive control has not yet been implemented.
- The confidence intervals use a simple **normal approximation with 1.96**, and concern the **mean TTS**, not the standard deviation itself.
- To quantify uncertainty in differences between TTS standard deviations, a suitable variance-comparison method or bootstrap interval would be needed.
- The results remain sensitive to the strict green-ending boundary, assumed 2-second theoretical mean, discharge restart rule, simulation horizon, and traffic scenario.
- The seed rule provides reproducible pseudorandom streams; we have not calibrated this model to real traffic observations.

A useful next research experiment is to examine whether the current strict green-end rule creates a special disadvantage for deterministic 2-second headways under the 14-second green phase, before interpreting differences among CV settings.
