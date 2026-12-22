# Stage 12 — Demand-Based Webster Fixed-Time Signal Design

## 1. Objective

Replace **hand-chosen fixed green times** with reproducible, demand-based **Webster-style fixed-time signal timing design**. Keep the existing discrete-event simulation engine unchanged.

The earlier 14/14-second timing is preserved as a historical pilot baseline. We now calculate the signal plan from the scenario's **predeclared** approach demand; actual randomized arrivals are never used to retune the fixed-time plan.

## 2. Inputs and sources

The following inputs are **hypothetical modeling assumptions**, not measured intersection data.

| Input | Default | Meaning |
| --- | --- | --- |
| Demand A and B | Scenario-specific | Vehicles/hour per approach |
| Saturation flow | 1800 vehicles/hour per approach | Nominal rate corresponding to mean headway 2 s |
| Yellow | 5 seconds per phase | No crossing modeled |
| All-red | 1 second per phase | No crossing modeled |
| Total assumed lost time L | 12 seconds per cycle | In this pilot, equal to two 6-second clearance intervals |
| Additional startup lost time | 0 seconds | A simplifying assumption requiring later sensitivity study |
| Rounding | Up to next 5-second multiple | Defined research convention |
| Minimum displayed green | 10 seconds | Planning constraint |
| Maximum cycle allowed | 120 seconds | Planning constraint; exceeding it raises an error |

This is a **Webster-inspired provisional fixed-time design**, not a calibrated field signal-timing plan. Classical Webster calculations use effective green and total lost time; equating our entire clearance time with L is a model-specific assumption to check before the final report.

## 3. How It Works

The source module is [`src/webster_controller.py`](../src/webster_controller.py).

### Step 1 — Calculate critical flow ratios

For our idealized two-phase model with one approach served at a time:

```text
y_A = demand_A / saturation_flow
y_B = demand_B / saturation_flow
Y = y_A + y_B
```

The initial implementation only supports **positive design demand** on both approaches and **Y < 1**. The script rejects Y >= 1; the Webster equation would otherwise have an invalid or unbounded design denominator.

### Step 2 — Calculate Webster's approximate optimum cycle

```text
C0 = (1.5 * L + 5) / (1 - Y)
```

We assume `L = 2 * (yellow + all_red) = 12 seconds`.

### Step 3 — Round the cycle and check feasibility

```text
C = round C0 UP to a multiple of 5 seconds
C >= L + 2 * minimum_green
C <= maximum_cycle
```

If the allowed cycle is too short to accommodate the minimum greens, the code lengthens it. If the cycle exceeds the maximum, it raises a clear error.

### Step 4 — Allocate displayed green to A and B

```text
available_green = C - 2 * (yellow + all_red)
green_A = available_green * y_A / Y
green_B = available_green - green_A
```

A proposed split with less than 10 seconds for either approach is rejected rather than silently adjusted. This matters for strongly unequal traffic demand.

**Important:** These formulas allocate our displayed green under the simplifying assumption that all clearance acts as lost time. They are not an independent proof that the resulting signal plan minimizes simulated queue waiting time. In particular, variable headways, startup effects, strict green boundaries and actual saturated throughput may alter performance.

### Manual calculation: Moderate demand

```text
Demand A = 350 veh/h; demand B = 350 veh/h
Saturation flow = 1800 veh/h on each approach
Y = 350/1800 + 350/1800 = 0.388888...
L = 12 s
C0 = (1.5*12 + 5)/(1 - 0.388888...) = 37.6364 s
C = 40 s
Available displayed green = 40 - 12 = 28 s
Green A = 14 s
Green B = 14 s
```

So the existing Moderate pilot 14/14-second timing **matches this provisional Webster calculation**, even though earlier examples specified 14 seconds manually.

## 4. Outputs

Run from the repository root:

```bash
python -m examples.webster_demo
```

The independent local calculation produced:

| Scenario | Demand A | Demand B | Webster C0 (s) | Rounded C (s) | Green A (s) | Green B (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Moderate | 350 | 350 | 37.6364 | 40 | 14.0000 | 14.0000 |
| High | 700 | 700 | 103.5000 | 105 | 46.5000 | 46.5000 |
| Asymmetric | 650 | 250 | 46.0000 | 50 | 27.4444 | 10.5556 |

For each row:

```text
cycle = green_A + green_B + 2 * (yellow + all_red)
```

The example also sends the Moderate plan into `FixedTimeDES` with the same arrival/headway seeds as our old single-run example. Because the plan is identical, the expected baseline remains 688 arrivals, 683 departures, 5 queued, and **TTS = 9765.80 vehicle-seconds**. That figure is an inherited previous verified benchmark, not a fresh run of the full DES in this stage.

**No new QR-versus-Webster performance conclusion is claimed here.**

## 5. Verification

Eleven new tests in [`tests/test_webster_controller.py`](../tests/test_webster_controller.py) verify:

1. Moderate plan produces a 40-second cycle and two 14-second greens.
2. High demand gives a longer 105-second cycle and two 46.5-second greens.
3. Asymmetric demand assigns a longer green to A.
4. Cycle accounting exactly equals green plus clearances.
5. Returned `FixedTimePlan` can be passed to the current engine.
6. Very low balanced demand still respects minimum green.
7. Invalid parameters are rejected.
8. `Y >= 1` is rejected.
9. Excessively long cycles are rejected.
10. An unequal split below minimum green is explicitly rejected.
11. Repeated calculations are deterministic.

The 11 Webster unit tests passed in a local Python environment using the **same `FixedTimePlan` validation logic** as the repository. This is a unit-level check; the entire GitHub test suite must be run in PyCharm after pulling the new files.

Run:

```bash
python -m unittest tests.test_webster_controller -v
python -m unittest discover -s tests -v
```

The repository previously defined 69 tests. With 11 new tests, the **defined total is 80**.

## 6. Limitations and Next Steps

- Webster's conventional cycle formula is an approximation; it does not optimize our simulator directly.
- The precise meaning of `L`, displayed green versus effective green, and extra startup losses must be justified or sensitivity-tested.
- High and strongly asymmetric traffic may need a more nuanced minimum green and maximum cycle policy; the present code explicitly rejects unsupported cases rather than hiding them.
- For the time-varying demand scenario, use one **predeclared fixed design rate** or an explicitly specified offline time-of-day schedule; do not use realized future arrivals.
- The next stage is a paired, repeatable QR-versus-Webster simulation comparison with the same arrival streams and matched assumptions.
