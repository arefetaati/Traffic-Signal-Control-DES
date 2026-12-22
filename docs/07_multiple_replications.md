# Stage 7 — Multiple Independent Replications

## 1. Objective

Repeat the fixed-time intersection simulation with **30 different random traffic realizations** instead of relying on one seed. Estimate the mean, spread, and approximate 95% confidence interval of total time spent (TTS) for each of four discharge-headway CV values.

We use **paired comparisons**: within the same replication, all four CV conditions receive identical vehicle arrival times. The next replication uses new independent pseudo-random streams.

This is an **exploratory pilot**, not a definitive result or comparison with Queue-Responsive control.

## 2. Inputs and sources

| Input | Value | Reason |
| --- | --- | --- |
| Replications | 30 | Exploratory pilot, not a final sample-size calculation |
| Horizon per replication | 3600 seconds | Same as previous stages |
| Arrivals A and B | 350 vehicles/hour each | Hypothetical moderate demand |
| Mean discharge headway | 2 seconds | Same for each CV |
| CV | 0.00, 0.15, 0.30, 0.50 | Proposed research conditions |
| Signal | A green = 14 s, B green = 14 s, yellow = 5 s, all-red = 1 s | Same fixed-time plan as Stage 3 |
| Arrival seeds | A: 1234 + 100*r; B: 5678 + 100*r | r is zero-based replication index |
| Headway seeds | A: 901 + 100*r; B: 902 + 100*r | Different seeds across replications |

The model uses synthetic Poisson arrivals and theoretical lognormal departure headways, not field-measured vehicle data.

## 3. How It Works

We added [`src/replication_experiment.py`](../src/replication_experiment.py), which contains two small functions:

- `run_replications(number_of_runs=30)`: loops over replications and CV levels; returns a list of ordinary dictionaries.
- `summarize(values)`: computes the mean, **sample** standard deviation, and a normal-approximation confidence interval.

For replication `r = 0`, arrival seeds are A=1234 and B=5678, so this reproduces our original traffic realization. For `r = 1`, the arrival seeds change to A=1334 and B=5778. Within a replication, each CV has **the same arrivals**, even though headway samples differ.

A simple part of the main loop is:

```python
for cv in CV_VALUES:
    headways = HeadwayGenerator(2.0, cv, headway_seed_a, headway_seed_b)
    simulation = FixedTimeDES(signal_plan, headways.sample)
    result = simulation.run(all_cars, HORIZON)
```

Each result stores `run`, `cv`, `arrivals`, `departures`, `waiting`, and `tts`. We do not change the DES engine.

### Why calculate a confidence interval?

One seed gives one possible TTS. Thirty independent replications give 30 TTS values for each CV. The sample average estimates the expected TTS; the sample standard deviation describes how much one-hour TTS varies across replications.

For this beginner-friendly pilot, the approximate 95% confidence interval is calculated as:

```text
mean +/- 1.96 * sample_standard_deviation / sqrt(number_of_runs)
```

This uses a **normal approximation**. It is not an exact small-sample interval; a Student-t interval would be more appropriate for small samples. The 30-run pilot count is provisional.

### Paired comparison

For each replication r, we also calculate:

```text
difference_r = TTS_CV,r - TTS_CV0,r
```

This compares two CV settings under the **same traffic-arrival realization**. We then calculate the mean difference and its approximate 95% confidence interval across the 30 replications. A negative difference means the variable-CV run had lower TTS in that replication. Paired differences should be used rather than subtracting unrelated confidence interval endpoints.

**Caution:** The different CV settings reuse headway seed numbers, but they can request different numbers of samples as their queues evolve. This is not a strict vehicle-by-vehicle pairing of departure headways.

## 4. Outputs

From the project root run:

```bash
python -m examples.multiple_replications_demo
```

Results reproduced with the current engine:

| CV | Mean TTS | Sample SD | Approx. 95% CI |
| --- | ---: | ---: | --- |
| 0.00 | 10294.51 | 1080.24 | [9907.96, 10681.07] |
| 0.15 | 9693.03 | 862.45 | [9384.41, 10001.66] |
| 0.30 | 9763.29 | 839.24 | [9462.97, 10063.60] |
| 0.50 | 10105.20 | 862.62 | [9796.52, 10413.88] |

All values are in vehicle-seconds.

**Paired TTS differences relative to CV = 0:**

| CV | Mean difference | Approx. 95% CI |
| --- | ---: | --- |
| 0.15 | -601.48 | [-706.69, -496.27] |
| 0.30 | -531.23 | [-667.65, -394.81] |
| 0.50 | -189.31 | [-368.58, -10.05] |

These differences must **not** be interpreted as proof that increased headway variability improves real intersection performance. The deterministic 2-second headways can exactly coincide with the **strict green-ending boundary** (every 14-second green has seven nominal 2-second slots, but a departure at precisely 14 seconds is disallowed), whereas continuously distributed headways almost never tie the boundary. The resulting finite-green capacity difference may affect observed TTS. We should run boundary and service-rule sensitivity experiments before scientific interpretation.

## 5. Verification

There are **seven new tests** in [`tests/test_multiple_replications.py`](../tests/test_multiple_replications.py):

1. Each replication includes all four CVs.
2. Each CV uses the same number of arrivals within each replication.
3. The first replication for CV=0 reproduces the earlier 688 arrivals, 683 departures, 5 waiting, TTS=9765.80.
4. Running the same experiment again produces identical values.
5. Vehicles are conserved in every simulation.
6. A simple [10,20,30] example gives mean 20, sample SD 10, and the corresponding interval.
7. Invalid run counts and summaries with fewer than two values are rejected.

The seven tests passed in a local run with the current engine.

Run them from the project root:

```bash
python -m unittest tests.test_multiple_replications -v
```

Run the whole suite:

```bash
python -m unittest discover -s tests -v
```

The repository now contains **45 tests**: 38 from previous stages and seven new replication tests.

## 6. Limitations and next steps

- Only **fixed-time** traffic signal control is implemented, not the Queue-Responsive controller.
- Mean comparisons and confidence intervals assume independently generated replications; there is no warm-up and initial queues are empty.
- A 3600-second horizon is fixed, with remaining vehicles included in TTS only up to the horizon.
- The confidence intervals use the 1.96 normal approximation, rather than a Student-t critical value.
- For later decision-quality comparisons, investigate signal-boundary tie behavior, interrupted headways, and alternative service rules, as well as demand and horizon sensitivity.
- To assess reliability for RQ3, we eventually need paired **QR vs. fixed-time** outcomes over independent replications.
