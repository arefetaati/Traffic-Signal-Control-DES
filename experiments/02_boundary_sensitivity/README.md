# Experiment 02 — Green Boundary Sensitivity

## What problem does this test investigate?

In our discrete-event traffic simulation, a vehicle can cross the stop line only during its approach's green phase. However, a scheduled departure may occur **exactly when the green phase ends**. We must define which event takes priority: the vehicle's departure or the green-to-yellow transition.

This choice matters because our project compares the effects of **discharge-headway variability (CV)** while keeping the mean headway constant at 2 seconds. A boundary convention can change the number of vehicles served per green—especially in the deterministic case, where departure times frequently coincide with round-number green durations.

**The question:** Are the observed differences in effective saturated capacity caused by headway variability, or partly by how the simulation handles departures exactly at green termination?

## Two rules compared

| Rule in CSV | Crossing condition | Interpretation |
| --- | --- | --- |
| `strict_<` | `S_n < G` | At the green-ending instant, the signal transition takes precedence and the departure is rejected. **This is our proposed primary convention.** |
| `inclusive_<=` | `S_n <= G` | A departure at the exact green-ending instant is allowed before the signal transition. **Sensitivity check only.** |

Here `G` is green duration and `S_n = H_1 + H_2 + ... + H_n` is the time of the nth potential crossing measured from the start of green.

## Experimental setup

- **Queue:** Always nonempty, so the test isolates discharge capacity.
- **Mean discharge headway:** 2 seconds.
- **Target CV levels:** 0, 0.15, 0.30, 0.50.
- **Distribution:** Deterministic headways at CV = 0; positive-valued lognormal headways at CV > 0, parameterized to keep the theoretical mean at 2 seconds.
- **Green durations:** 10, 10.56, 14, 19, 27.44, 46.5, 60 seconds.
- **Stochastic trials:** 120,000 per positive CV level.
- **Random seed:** Base seed 20261220, incremented by CV index. Both boundary rules use the **same headway samples** for a given CV.
- **First vehicle:** Draws from the same headway law; there is no separate startup penalty.

The durations are drawn primarily from provisional Webster green splits for our demand scenarios, with 10 and 60 seconds included as QR policy thresholds. **The QR switching controller itself is not simulated by this test.**

## Simple example: 14-second green

With CV = 0, every headway is exactly 2 seconds. Potential departures occur at:

```text
2, 4, 6, 8, 10, 12, 14, 16, ... seconds
```

- **Strict (`S_n < 14`):** 6 vehicles leave.
- **Inclusive (`S_n <= 14`):** 7 vehicles leave.

Both cases have the same headway mean. The difference is solely the handling of the crossing at 14 seconds.

With **CV > 0** and a continuous lognormal distribution, the probability of a departure occurring at **exactly** the end of green is zero. Thus the strict and inclusive rules have equal theoretical expected departure counts, though the expected count may still depend on CV.

## How to run

From this folder:

```bash
python -m pip install -r ../requirements.txt
python green_boundary_sensitivity.py
```

The script saves `green_boundary_sensitivity.csv` beside the Python file, using a path relative to `__file__` to avoid Windows path errors.

## CSV output columns

| Column | Meaning |
| --- | --- |
| `cv` | Target coefficient of variation of discharge headways |
| `green_seconds` | Length of the tested green interval, seconds |
| `rule` | Strict or inclusive boundary convention |
| `mean_departures` | Mean successful crossings per green (exact integer count when CV=0) |
| `standard_error` | Monte Carlo standard error of the estimated mean; 0 for deterministic exact calculations |
| `nominal_departures` | Continuous-flow approximation `G / 2`, not necessarily the actual completed count |
| `replications` | 120000 for positive CV; `exact` when CV=0 |

Running the script produces **56 rows**: 7 green durations × 4 CV levels × 2 boundary rules.

## What can we conclude?

1. For the deterministic case, exact boundary ties matter: with **G = 10, 14, or 60 seconds**, the inclusive rule allows one more departure than the strict rule.
2. For positive lognormal CV, changing only `<` to `<=` does not change the theoretical expected count, because exact ties have probability zero.
3. Even without exact ties, **finite-green expected departure counts may change with CV**. Holding average headway constant does *not* guarantee equal effective service capacity over a short green.
4. Therefore we should explicitly document the boundary convention and distinguish nominal saturation flow from simulated finite-green saturated capacity.

## What this test does *not* do

This is **not** the full Webster-versus-Queue-Responsive comparison. It does not simulate arrival streams, dynamic queue lengths, cycle-by-cycle control decisions, total time spent (TTS), or the observation horizon. It is also **not** a restart-versus-resume comparison: restarting a headway after the next red-to-green transition is a separate modeling assumption retained in our proposed primary DES model.

**Status:** Preliminary methodology diagnostic. Controller performance findings require the full DES simulation.
