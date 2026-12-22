# Stage 15 — High and Asymmetric Demand: Paired Controller Pilot

## 1. Objective

Extend the Stage 14 *matched* Webster-style fixed-time versus queue-responsive (QR) experiments from Moderate demand to **High** and **Asymmetric** stationary demand. Preserve the common **inclusive, non-extending green-end rule** and the previous reports/results.

## 2. Inputs and sources

All traffic rates are **hypothetical research design values**, not observations from a real intersection.

| Scenario | A demand (veh/h) | B demand (veh/h) | Webster cycle (s) | A green (s) | B green (s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Moderate (prior Stage 14) | 350 | 350 | 40 | 14 | 14 |
| High | 700 | 700 | 105 | 46.5 | 46.5 |
| Asymmetric | 650 | 250 | 50 | 27.44 | 10.56 |

The preliminary Webster implementation assumes 1800 veh/h/approach nominal saturation, 12 s total lost time per cycle, and clearance durations of 5 s yellow and 1 s all-red after each phase. It rounds cycles upward to 5-second multiples. These are **assumptions**, not field-calibrated results.

Other constants are held fixed: each simulation lasts 3600 s; each scenario has 30 matched replications for each CV = 0, 0.15, 0.30 and 0.50; mean discharge headway is 2 s; QR uses min green 10 s, maximum threshold 60 s, opposite-queue difference threshold 2, one-second check interval. Both engines use the Stage 14 boundary convention.

## 3. How It Works

We added optional `demand_a` and `demand_b` arguments to `run_paired_controllers`, retaining its old default of (350, 350). The given scenario design rates enter both the Webster plan and the Poisson arrival generators. The design is fixed in advance of realized arrivals.

For each replication and CV, both controllers receive **the same vehicle arrivals** and the same headway mean, CV, and random seeds; separate generators may consume different random draw counts depending on their signal behavior. The replication indices, seeds and horizon are consistent with the previous pilots.

For each matched run:

```text
D_r = TTS_QR,r - TTS_Webster,r
```

Summaries include the mean of the paired differences, its pilot normal-approximation 95% interval (`mean ± 1.96 SD / sqrt(n)`), each controller's mean TTS, and the observed fraction of replications where QR has higher TTS.

A negative difference indicates lower simulated QR waiting time, **not evidence of a universally superior signal policy**.

## 4. Outputs

Run the new two-scenario demonstration:

```bash
python -m examples.high_asymmetric_comparison_demo
```

This prints, for High and Asymmetric separately, the predeclared Webster design and the 30-replication TTS statistics for every CV. Each of the two scenarios has `4 CV × 30 replications × 2 controllers = 240` separate DES runs.

**No Stage 15 numerical performance findings are claimed until the script is run and its results verified.**

## 5. Verification

The file [`tests/test_demand_scenarios.py`](../tests/test_demand_scenarios.py) adds 13 new test methods that check:

- Correct scenario inputs and independently calculated Webster cycles;
- Equal arrival realizations by seed;
- Conservation of arrivals, departures and waiting vehicles for both controllers;
- Correct paired-difference definition and summary;
- Determinism/reproducibility and backward compatibility with the old Moderate call;
- Explicit failure for infeasible Webster design inputs.

The project previously had 96 defined tests; Stage 15 adds 13, for a **total of 109 defined test methods**. This count does **not** mean these new tests have been executed successfully.

Run:

```bash
python -m unittest tests.test_demand_scenarios -v
python -m unittest discover -s tests -v
```

The previous Strict/Inclusive sensitivity tests and historical results remain unchanged.

## 6. Limitations and Next Steps

- High demand may be close to the effective capacity of the modeled signal; interpret residual queues and TTS jointly, not only mean performance.
- In the asymmetric case, very different green splits may produce nonlinear service and queue effects.
- For a full RQ2 study, the **time-varying scenario** still needs a documented, offline fixed-time design decision.
- Pilot 30-replication intervals are approximate; the final replication count and uncertainty treatment need to be justified.
- There is no empirical field calibration and no final comparative conclusion at this stage.
