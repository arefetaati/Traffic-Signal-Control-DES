# Stage 13 — Paired Webster vs Queue-Responsive Pilot (Moderate Demand)

## 1. Objective

Begin a **direct, reproducible comparison** of the Webster-style fixed-time benchmark and Queue-Responsive (QR) control under the same hypothetical moderate-demand inputs. Reuse each replication's traffic arrivals across the two controllers and calculate *paired* differences in total time spent (TTS).

This is an **exploratory pilot**. We have not yet chosen final controller settings, replication count, or the preferred green-end boundary rule.

## 2. Inputs and sources

| Input | Value |
| --- | --- |
| Demand A and B | 350 vehicles/hour each |
| Replication duration | 3600 seconds |
| Replications | 30 initial pilot runs |
| CV values | 0, 0.15, 0.30, 0.50 |
| Theoretical mean headway | 2 seconds for both controllers |
| Webster plan | Computed from 350/350 design demand: green A = 14 s, green B = 14 s |
| Webster clearance | Yellow 5 s; all-red 1 s |
| QR settings | Minimum green 10 s, conditional maximum 60 s, queue difference 2, check every 1 s |
| Arrival seeds | A = 1234 + 100*r, B = 5678 + 100*r |
| Headway seeds | A = 901 + 100*r, B = 902 + 100*r |
| TTS units | Vehicle-seconds, including vehicles still waiting at the horizon |

Here `r` starts at zero. Inputs are synthetic and not based on field traffic counts.

## 3. How It Works

### Step 1 — Prepare the fixed-time signal

We call `design_webster_plan(350, 350)` **before** generating the random arrivals. The same Webster timing is used for every replication and every CV in this scenario. The fixed-time controller does not observe or react to the realized arrivals.

### Step 2 — Generate one shared vehicle-arrival realization

For each replication, generate Poisson arrivals on A and B using the established seed rules.

**The exact same list of vehicle arrivals is passed to Webster and QR** for a given replication and CV. This controls a major source of simulation variability.

### Step 3 — Give each controller its own headway generator

Both controllers use the same theoretical mean headway, CV, and seed values. They receive **separate generator instances**, because each consumes samples as its own traffic and signal events occur. Reusing seed numbers does *not* ensure identical headways for each individual vehicle.

### Step 4 — Run both simulations

Webster uses the existing `FixedTimeDES` engine with the calculated plan. QR uses the separately implemented `QueueResponsiveDES` engine. Both retain their previous free-flow empty-queue convention and restart-only headway behavior.

For now, Webster uses its original **strict green-end** policy. The special CV=0 capacity artifact found in Stages 9–10 remains a serious interpretation limitation; it may affect any observed QR advantage. The two controllers also differ in how already-scheduled departures are handled at phase termination, so their comparison is **not yet fully service-rule matched**.

### Step 5 — Calculate paired differences

For each replication `r` and CV:

```text
D_r = TTS_QR,r - TTS_Webster,r
```

- `D_r < 0`: QR had lower TTS in that replication.
- `D_r > 0`: QR had higher TTS in that replication.
- `D_r = 0`: The controllers tied in that replication.

We calculate the **sample mean** and **sample standard deviation** of the paired `D_r` values. The approximate pilot 95% interval is:

```text
mean(D) +/- 1.96 * SD(D) / sqrt(n)
```

The mean difference must be summarized from **within-replication differences**, not by combining unrelated confidence interval endpoints.

We also report the fraction of replications with `D_r > 0` as an **empirical QR-worse frequency**, not a calibrated failure probability or a confidence interval for that probability.

## 4. Outputs

From the repository root, run:

```bash
python -m examples.paired_controller_comparison_demo
```

For each CV it prints:

- Mean Webster TTS;
- Mean QR TTS;
- Mean paired difference (QR − Webster);
- Approximate 95% interval for the **mean paired difference**;
- Number and percentage of replications in which QR TTS exceeded Webster TTS.

The first Webster result for CV=0 should reproduce the previous Moderate benchmark: **688 arrivals, 683 departures, TTS 9765.80** for the first replication.

### User-executed pilot results (30 matched replications per CV)

The user ran the Stage 13 script in PyCharm and supplied the console output. TTS and confidence intervals below are transcribed from that output (rounding as printed); each CV contains 30 matched one-hour replications.

| CV | Webster mean TTS | QR mean TTS | Mean paired difference (QR - Webster) | Approx. 95% CI | QR worse |
| --- | ---: | ---: | ---: | --- | --- |
| 0.00 | 10294.51 | 7603.22 | -2691.30 | [-3014.47, -2368.13] | 0 / 30 |
| 0.15 | 9693.03 | 7646.76 | -2046.27 | [-2282.81, -1809.73] | 0 / 30 |
| 0.30 | 9763.29 | 7665.87 | -2097.42 | [-2308.67, -1886.16] | 0 / 30 |
| 0.50 | 10105.20 | 7738.36 | -2366.84 | [-2568.05, -2165.62] | 0 / 30 |

The displayed mean reductions relative to Webster are approximately 26.14%, 21.11%, 21.48%, and 23.42%, respectively. **These are descriptive differences in a provisional pilot, not causal estimates of the advantage of QR.**

All four approximate intervals for the *mean paired difference* are negative under the current simulation assumptions. However, **zero QR-worse outcomes in 30 replications is not proof that the true QR-worse probability is zero**; the approximate rule-of-three upper 95% bound is around 10% for a binomial model with independent replications. More importantly, the two engines still implement different green-end service rules and deterministic-headway ties, so these results are **not a fair, fully harmonized comparison**.

The earlier single-run QR versus fixed-time comparison was only a demonstration, not a final scientific conclusion.

## 5. Verification

Nine tests are defined in [`tests/test_paired_controller_experiment.py`](../tests/test_paired_controller_experiment.py):

1. Four CV conditions appear in every replication.
2. Both controllers have the same total arrivals in each matched pair.
3. The actual seeded arrival counts match the generator.
4. Both controllers satisfy arrival = departures + remaining.
5. The original first Webster run is reproduced.
6. The difference uses **QR − Webster**, including its sign.
7. Repeated experiments using the same seeds reproduce results.
8. Summary statistics use **paired** differences, checked with a small hand-made example.
9. Invalid replication counts are rejected.

Run:

```bash
python -m unittest tests.test_paired_controller_experiment -v
python -m unittest discover -s tests -v
```

The project had 80 previously defined tests. Stage 13 adds nine test methods, yielding **89 defined tests**. The user supplied a PyCharm screenshot reporting **9 tests passed, Ran 9 tests, OK, exit code 0** for this module. The full 89-test suite has not been confirmed in this screenshot.

## 6. Limitations and next steps

- This initial experiment covers **Moderate demand only**. High, asymmetric, and time-varying cases are still needed.
- Webster remains a provisional demand-designed signal, with assumptions about cycle lost time and effective green.
- The two engines do not have a perfectly matched service-completion/green-boundary rule. This can materially change comparative performance, particularly at CV=0. **Do not attribute all performance differences to adaptive control.**
- The pilot uses 30 replications and a normal-approximation interval with critical value 1.96. The final statistical analysis should consider Student-t intervals, adequate replication counts, and uncertainty in the QR-worse fraction.
- All runs start with empty queues; horizon and initialization sensitivity remain to be investigated.
- Do not treat these preliminary synthetic-traffic findings as field-validated traffic-engineering results.
