# Stage 4 — Variable Discharge Headways

## 1. Objective

Replace the earlier **constant 2-second headway** with an optional positive random headway. We want to change **variability** while keeping the **theoretical mean headway equal to 2 seconds**.

This first demonstration still uses the **fixed-time signal only**. It is not yet a comparison between fixed-time and queue-responsive control.

## 2. Inputs and sources

| Input | Values | Meaning |
| --- | --- | --- |
| Mean headway | 2.0 seconds | Theoretical mean departure-spacing time |
| Headway CV | 0, 0.15, 0.30, 0.50 | Required coefficient of variation |
| Headway seeds | 901 for A, 902 for B | Repeatable independent random streams |
| Arrival rates | 350 vehicles/hour on A and B | Hypothetical moderate-demand scenario |
| Arrival seeds | 1234 for A, 5678 for B | Exactly the same vehicle arrivals in each run |
| Signal green | 14 seconds for A and B | Same provisional fixed-time plan in each run |
| Yellow / all-red | 5 / 1 seconds per approach | Same clearance assumptions |
| Horizon | 3600 seconds | One-hour observation period |

These rates and settings are research assumptions, not measurements from an actual intersection.

## 3. How It Works

### Step 1 — Understand CV

CV (coefficient of variation) is standard deviation divided by mean:

```text
CV = standard_deviation / mean
```

With mean headway = 2 seconds:

| Target CV | Mean (seconds) | Target standard deviation (seconds) |
| ---: | ---: | ---: |
| 0.00 | 2.00 | 0.00 |
| 0.15 | 2.00 | 0.30 |
| 0.30 | 2.00 | 0.60 |
| 0.50 | 2.00 | 1.00 |

**CV = 0** means every headway is exactly 2 seconds.

**CV > 0** means individual headways differ, but their theoretical mean stays 2 seconds.

### Step 2 — Generate positive random headways

We use a **lognormal distribution** because departure headways must be positive.

Python's `random.Random.lognormvariate(mu, sigma)` needs two parameters that are NOT the mean and standard deviation of the headway itself. The code converts our target mean `m` and CV `c` into these parameters:

```text
sigma = sqrt(log(1 + c * c))
mu = log(m) - (sigma * sigma) / 2
```

For example, with mean 2 and CV 0.30, the theoretical standard deviation is `2 * 0.30 = 0.60 seconds`.

The relevant code in [headway_generator.py](../src/headway_generator.py) is:

```python
class HeadwayGenerator:
    def sample(self, road):
        if road not in ("A", "B"):
            raise ValueError("Road must be A or B")
        if self.cv == 0:
            return self.mean_headway
        if road == "A":
            return self.random_a.lognormvariate(self.mu, self.sigma)
        return self.random_b.lognormvariate(self.mu, self.sigma)
```

Separate random generators are used for A and B, so sampling on one approach does not advance the other approach's random stream.

### Step 3 — Keep arrivals fixed and vary only CV

[variable_headway_des_demo.py](../examples/variable_headway_des_demo.py) generates arrivals once. Then it runs the same arrivals and signal timings for CV = 0, 0.15, 0.30, and 0.50.

Each run creates a fresh `HeadwayGenerator` and passes its `sample` method to the existing engine:

```python
headways = HeadwayGenerator(mean_headway, cv, 901, 902)
simulation = FixedTimeDES(signal_plan, headways.sample)
result = simulation.run(all_cars, horizon)
```

The engine asks for a headway when it needs to schedule the next departure; it does not need to know how the random sample was created.

**Important:** The current engine samples a spacing after each completed departure and for a queue when a new green begins. It may also sample a spacing when a queue has just emptied. These are deliberate current model mechanics and should be reviewed in sensitivity analysis. An arrival at an empty green queue may cross immediately only if adequate spacing from the last departure has elapsed.

## 4. Outputs

Run from the project root:

```bash
python -m examples.variable_headway_des_demo
```

The program shows a row for each CV level containing the number of departed vehicles, the number waiting at the end, and the total time spent (TTS).

The **CV = 0** row should reproduce the previously verified result:

```text
CV: 0.0 | Departed: 683 | Waiting: 5 | TTS: 9765.8
```

The CV > 0 results are outputs from **one seeded replication each**, not statistical estimates. Increasing CV does not necessarily increase TTS monotonically in a single replication.

To see the source of variability, the program also prints the first five sample headways for CV = 0.30.

### Sampled mean versus theoretical mean

A distribution with theoretical mean 2 seconds will not always produce a *sample average* of exactly 2 seconds, especially with small samples. With many random samples, the sample mean and CV should approach their targets.

## 5. Verification

The seven tests in [test_headway_generator.py](../tests/test_headway_generator.py) check:

1. CV = 0 always gives 2 seconds.
2. The same seeds reproduce the same samples.
3. Random headways stay positive.
4. The sample mean and CV of 20,000 headways are close to the theoretical targets.
5. Sampling for A does not alter B's random-number stream.
6. Invalid settings and road names are rejected.
7. CV = 0 reproduces the existing verified one-hour result (688 arrivals, 683 departures, TTS about 9,765.80).

The first six generator tests were executed successfully in a local Python check. The seventh integration check must also be verified when running the complete suite.

From the repository root, run:

```bash
python -m unittest discover -s tests -v
```

There are now **26 tests** in total: 9 initial engine tests, 6 arrival-generator tests, 4 random-traffic integration tests, and 7 headway tests.

## 6. Limitations and next steps

- This is still the **fixed-time** controller, with one illustrative run per CV level.
- The signal plan remains identical for every CV.
- Although the arrival stream is identical across CV values, the headway streams need not produce identical realized numbers or have the same number of draws.
- **Theoretical mean remains 2 seconds**, while realized mean may differ in a finite run.
- This does not establish any performance or reliability conclusion. Later, repeat the experiments with multiple seeds, examine distributions/uncertainty, and implement the QR controller.

The goal of this stage is to understand and verify the headway input before comparing controllers.
