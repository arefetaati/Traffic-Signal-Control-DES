# Stage 4 — Discharge Headway Variability

## 1. Objective

Create **departure headways** with the same theoretical mean of 2 seconds and different levels of variability. This helps us study how unpredictable departure spacing affects queues and traffic-signal performance in later stages.

For now, **generate and check headways separately**. Do not change the existing seven-car verification example or the fixed-headway one-hour example.

## 2. Inputs and data sources

The example uses hypothetical research settings, not data measured at an intersection.

| Target CV | Mean headway | Target standard deviation | Distribution |
| --- | --- | --- | --- |
| 0.00 | 2.00 seconds | 0.00 seconds | Constant |
| 0.15 | 2.00 seconds | 0.30 seconds | Lognormal |
| 0.30 | 2.00 seconds | 0.60 seconds | Lognormal |
| 0.50 | 2.00 seconds | 1.00 seconds | Lognormal |

`CV = standard deviation / mean`.

A constant 2-second headway means CV = 0. A positive CV means headways are allowed to vary around the same **theoretical mean**, not that every sample will average to exactly 2 seconds.

## 3. How It Works

### Step 1 — Create the generator

```python
generator = HeadwayGenerator(2, 0.30, seed_a=901, seed_b=902)
```

This sets a 2-second theoretical mean headway, CV = 0.30, and a separate random stream for each approach.

### Step 2 — Request one headway

```python
next_headway = generator.sample("A")
```

The result is a positive number of seconds.

For CV = 0, `sample()` simply returns 2.0 each time.

For CV > 0, Python's built-in `random.Random.lognormvariate()` generates a **lognormal random variate**.

### Step 3 — Convert mean and CV to lognormal parameters

The logarithm of a lognormal random variable follows a normal distribution. The code calculates its parameters as:

```text
sigma = sqrt(log(1 + CV * CV))
mu = log(mean_headway) - sigma * sigma / 2
```

These parameters make the *theoretical* headway mean equal to `mean_headway` and the *theoretical* coefficient of variation equal to `CV`.

A lognormal distribution produces strictly positive headways, which is useful because a negative time between departures would not make sense.

### Step 4 — Use separate random streams

Approach A uses seed 901 and B uses seed 902. Sampling A does not move the random-number generator for B. Reusing the same seeds and parameters reproduces the same sequences.

### Step 5 — Check a large sample

The demonstration samples **20,000 headways** for each CV and prints:
- The first five headways;
- The sample mean;
- The sample standard deviation;
- The sample CV.

The sample statistics should be close to the targets but not exactly equal.

## 4. Outputs

Run the example from the repository root:

```bash
python -m examples.headway_variability_demo
```

For each of the four CV levels, the program displays the sampled values and their summary statistics.

This example **does not compute traffic TTS**, since the headways are not passed to the intersection model yet.

## 5. Verification

Run the seven tests in:

```text
tests/test_headway_generator.py
```

They check:
1. CV = 0 always gives exactly 2 seconds.
2. Reusing seeds reproduces the same sequence.
3. Generated headways are positive.
4. Sample mean and CV are close to their theoretical targets.
5. A and B have separate random streams.
6. Invalid inputs are rejected.
7. CV = 0 reproduces the previously verified one-hour fixed-headway result.

From the repository root, run:

```bash
python -m unittest discover -s tests -v
```

If the seven new tests and the previous 19 tests pass, the project now has **26 passing tests**.

## 6. What this stage does not do

This stage verifies the **input distribution**. It does not yet prove that effective green-time capacity, TTS, or reliability change in any particular way.

Before interpreting TTS under varying headways, we should review when the current DES requests each headway sample, especially when a queue becomes empty or a green ends. Otherwise, a model-implementation detail might influence the results.

The Queue-Responsive controller is also not implemented yet.
