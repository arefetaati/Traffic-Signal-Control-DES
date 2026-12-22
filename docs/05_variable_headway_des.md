# Stage 5 — Comparing Variable Headways in the Fixed-Time DES

## 1. Objective

Connect the verified **headway generator** to the **fixed-time DES**. Run four simulations with the same vehicle arrival times and traffic-light schedule, changing only the headway coefficient of variation (CV).

This is a **single-seed pilot**, not evidence that one CV always performs better or worse.

## 2. Inputs and Sources

| Input | Value | Source |
| --- | --- | --- |
| Arrival rate per approach | 350 vehicles/hour | Assumed moderate-demand scenario |
| Arrival seeds | A: 1234; B: 5678 | Reproducible demonstration |
| Simulation duration | 3600 seconds | One-hour horizon |
| Signal plan | A green 14 s; B green 14 s; yellow 5 s; all-red 1 s | Same fixed plan as Stage 3 |
| Mean discharge headway | 2 seconds | Hypothetical research input |
| Headway CVs | 0, 0.15, 0.30, 0.50 | Research experiment settings |
| Headway seeds | A: 901; B: 902 | Reproducible demonstration |

The traffic is synthetic. No intersection field measurements were used.

## 3. How It Works

The example is [`examples/variable_headway_des_demo.py`](../examples/variable_headway_des_demo.py).

1. Generate arrival times for both approaches **once**.
2. Define the same 40-second fixed-time signal plan for all four scenarios.
3. For each CV, create a **new** `HeadwayGenerator(2, cv, 901, 902)`.
4. Pass its `sample` method to the unchanged DES engine:

```python
headways = HeadwayGenerator(2, cv, 901, 902)
simulation = FixedTimeDES(signal_plan, headways.sample)
result = simulation.run(all_cars, horizon)
```

The engine calls `headways.sample("A")` or `headways.sample("B")` when a new departure spacing is required.

**Important details about the current model:**

- When a waiting queue first gets green, the engine samples a headway before the first departure.
- After a departure, it samples the spacing for a possible next departure, even if no vehicle is currently waiting.
- When a car arrives to an empty queue during green and enough spacing has passed, it can cross immediately.
- A pending departure unfinished at the end of green is canceled. The next green starts with a fresh sampled headway.
- Thus, *samples generated* and *departures completed* are not necessarily the same number.
- The same seeds for different CVs give reproducible simulations, but the engine may request different numbers of headway samples when queue dynamics change. Do not assume a one-to-one pairing of departures across CV conditions.

This exercise **does not change the DES engine**. We will review these headway sampling and restart rules before making final reliability claims.

## 4. Outputs

From the project root, run:

```bash
python -m examples.variable_headway_des_demo
```

A local check using the current engine with the stated fixed seeds produced:

| CV | Arrivals | Departures | Remaining at 3600 s | TTS (vehicle-seconds) |
| --- | ---: | ---: | ---: | ---: |
| 0.00 | 688 | 683 | 5 | 9765.80 |
| 0.15 | 688 | 683 | 5 | 9557.99 |
| 0.30 | 688 | 683 | 5 | 9637.32 |
| 0.50 | 688 | 683 | 5 | 10187.38 |

The mean of the **underlying headway distribution** is 2 seconds for all four CVs. Individual sampled headways differ.

Notice that the TTS values are **not monotonic**: CV = 0.15 happens to have lower TTS than CV = 0 in this run. This is not a general conclusion; we need multiple independent replications to estimate variability and uncertainty.

## 5. Verification

[`tests/test_variable_headway_des.py`](../tests/test_variable_headway_des.py) contains **seven integration tests**:

1. Each CV uses the same 351 A and 337 B arrivals.
2. CV = 0 reproduces the verified baseline (683 departures, 5 waiting, TTS about 9765.80).
3. Identical seeds reproduce identical outputs.
4. No arrivals disappear: arrivals = departed + waiting.
5. TTS agrees with the independent sum of each vehicle's time in the system.
6. Departures and free-flow exits occur only during the appropriate green.
7. Completed vehicles depart in FIFO order on each approach.

All seven passed in a local run of the current logic. Run them on your computer:

```bash
python -m unittest tests.test_variable_headway_des -v
```

Run the complete test suite from the project root:

```bash
python -m unittest discover -s tests -v
```

The project has **33 tests**: 9 engine, 6 arrivals, 4 random-traffic integration, 7 headway generation, and 7 variable-headway integration.

## 6. Limits and Next Steps

- These four runs share one arrival realization. A seed-specific difference is not a reliable estimate of the average effect of CV.
- This comparison uses **fixed-time control only**; the queue-responsive controller is not implemented yet.
- The fixed-time controller settings are provisional.
- We must review how an unused sampled headway, the empty-green rule, and interrupted green intervals affect effective service before interpreting results as real-world capacity estimates.
- The next research step is to conduct **multiple independent replications** and report mean TTS, spread, and confidence intervals, using shared arrival streams for paired comparisons.
