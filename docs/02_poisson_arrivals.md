# Stage 2 — Poisson Vehicle Arrivals

## 1. Objective

Generate **random arrival times** for vehicles entering approaches A and B. This replaces the manually chosen arrival times in our first seven-vehicle verification example. We first inspect the arrivals themselves; connecting them to the signal simulation will be a separate step.

This stage uses hypothetical traffic rates, **not real traffic observations**.

## 2. Inputs and data sources

| Input | Example | Meaning |
| --- | --- | --- |
| `road` | `"A"` or `"B"` | Which approach receives the vehicles |
| `rate_per_hour` | `350` | Expected number of arriving cars per hour |
| `horizon` | `3600` | Observation time, in seconds |
| `seed` | `1234` or `5678` | Fixed starting point for reproducible random numbers |

The rates are **assumptions in our research design**, not measurements. Each approach uses its own random-number generator with a different seed.

## 3. How It Works

### Step 1 — Convert the rate to vehicles per second

For 350 vehicles/hour:

```text
rate_per_second = 350 / 3600 = 0.09722 vehicles/second
```

The expected time between two cars is:

```text
mean_interarrival_time = 3600 / 350 = 10.29 seconds
```

This is a **mean**. Realized gaps will vary; we do **not** put one car exactly every 10.29 seconds.

### Step 2 — Generate the next time gap

We use Python's built-in `random.Random(seed).expovariate(rate_per_second)`.

For a Poisson arrival process, the time between arrivals follows an **exponential distribution**. In Python, `expovariate()` takes the *rate* in arrivals per second, not the mean time.

### Step 3 — Add gaps to get arrival times

Start with `current_time = 0`. Every time we generate a gap, add it to `current_time`. This produces increasing arrival times such as 34.92, 40.90, and 40.97 seconds.

### Step 4 — Stop at the horizon

When the next arrival would be at or after 3600 seconds, stop. Earlier arrivals are saved as `Arrival(time, road, vehicle_id)`, which the existing DES engine can read later.

### Step 5 — Use separate seeds

We generate A with seed 1234 and B with seed 5678. This creates two separate, reproducible arrival streams.

The seeds are selected only to make the demonstration repeatable.

## 4. Outputs

Run from the repository's main folder:

```bash
python -m examples.poisson_arrival_demo
```

With Python's standard random-number generator and the fixed seeds in the example, the demonstration produces:

```text
Approach A - expected 350, generated: 351
Approach B - expected 350, generated: 337

First 5 vehicles on approach A:
A1 arrives at 34.92 seconds
A2 arrives at 40.9 seconds
A3 arrives at 40.97 seconds
A4 arrives at 65.85 seconds
A5 arrives at 94.67 seconds

First 5 vehicles on approach B:
B1 arrives at 10.85 seconds
B2 arrives at 10.97 seconds
B3 arrives at 36.18 seconds
B4 arrives at 42.57 seconds
B5 arrives at 59.09 seconds
```

**Why do the totals differ from 350?** A Poisson process gives an *expected* number of arrivals, not a fixed number. The count changes with the random stream.

## 5. Verification

The six tests in `tests/test_arrival_generator.py` check:

1. The same seed produces the same arrival times.
2. All arrivals occur within the simulation horizon.
3. The times are in increasing order.
4. IDs and road labels are correct.
5. A rate of zero generates no arrivals.
6. Invalid road names, negative rates, and invalid horizons are rejected.

Run all Stage 1 and Stage 2 tests from the repository root:

```bash
python -m unittest discover -s tests -v
```

The six new tests passed in a local Python check. The nine previous tests were separately confirmed in PyCharm; once you pull, rerun all 15 on your computer.

## 6. What this stage does NOT do

This stage only generates arrivals. It does not yet:

- Send the random arrivals through the fixed-time intersection.
- Calculate queue lengths, departures, or TTS for random traffic.
- Generate variable discharge headways or implement Queue-Responsive control.

Those steps will follow after we inspect and understand the arrivals.
