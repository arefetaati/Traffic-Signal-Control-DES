# Stage 9 — Sensitivity to Exact Green-End Departures

## 1. Objective

Examine a possible **boundary artifact** in the fixed-time discrete-event simulation. We compare two event-ordering rules when a car is scheduled to leave at the **exact same time** as the green signal ends.

This stage is a focused modeling check, not a new traffic controller.

## 2. Inputs and sources

Manually designed example, with no field data:

| Input | Value |
| --- | --- |
| Approach A green | 0–14 seconds |
| Yellow and all-red | 5 seconds and 1 second |
| Next A green | Begins at second 40 |
| Headways | Fixed 2 seconds |
| Arrival times | A1 at second 12; A2 at second 12 |
| Horizon | 43 seconds |

Both cars use the same inputs. **Only the priority of departures versus signal changes at equal timestamps changes.**

## 3. How It Works

### Strict rule (our original default)

`FixedTimeDES(plan, two_seconds)`

At time 12, A1 leaves immediately. A2 needs 2 seconds and is scheduled for time 14. The A-green ends at time 14. Since the signal change is processed first, A2 does not depart at 14. It exits at time 42, after A gets green again at 40.

- A1 waiting time: 0 s
- A2 waiting time: 42 − 12 = 30 s
- **TTS = 30 vehicle-seconds**

### Inclusive boundary (sensitivity only)

`FixedTimeDES(plan, two_seconds, allow_departure_at_green_end=True)`

Now departures have priority **when a signal change and departure have exactly the same timestamp**. A2 leaves at time 14, just as green ends.

- A1 waiting time: 0 s
- A2 waiting time: 14 − 12 = 2 s
- **TTS = 2 vehicle-seconds**

This changes the ordering of all signal/departure ties, but departures can only be completed while the relevant approach is green. At the instant green begins, the previous phase is yellow or all-red and no valid departure is pending. In this particular model, the meaningful ties are departures scheduled at the **end** of an active green.

### Why this matters for the CV comparison

With green length = 14 s and deterministic headway = 2 s, a continuously occupied queue first begins departure service at the start of green. Its departures are scheduled at times 2, 4, 6, 8, 10, 12, and 14. The seventh departure is:

- Not counted under the **strict** rule, because the phase changes at 14.
- Counted under the **inclusive** rule, because the departure is processed first at 14.

Thus, a strict boundary can create a special disadvantage for **CV = 0**. Under continuous lognormal headways (CV > 0), an exact equality with the fixed green end has probability zero in theory.

**Important:** This does not imply the inclusive rule is automatically more realistic. The real traffic engineering interpretation of the green-end instant, discharge initiation, and the clearance interval must be justified.

### Why the original project still works

The new parameter defaults to `False`. Existing code using `FixedTimeDES(plan, sample_headway)` has **the exact same strict event ordering** as before. The previous tests and baseline results are therefore intended to remain unchanged.

## 4. Outputs

Run from the project root:

```bash
python -m examples.green_end_sensitivity_demo
```

Expected:

```text
A2 is scheduled to depart at exactly second 14.

Strict rule (departure time must be before green ends):
A2 departs at: 42.0
TTS: 30.0 vehicle-seconds

Inclusive rule (departure at exact green end is allowed):
A2 departs at: 14.0
TTS: 2.0 vehicle-seconds

The default rule is still the strict rule.
```

These are results of a **two-vehicle example**, not a complete replicated CV comparison.

## 5. Verification

Five new tests in [`tests/test_green_end_sensitivity.py`](../tests/test_green_end_sensitivity.py) check:

1. The default strict rule retains the previous result.
2. The optional inclusive rule lets A2 depart at the exact green end.
3. When there is **no exact time tie**, both rules agree.
4. A car scheduled **after** the green end remains blocked in either rule.
5. An invalid parameter is rejected.

Run:

```bash
python -m unittest tests.test_green_end_sensitivity -v
```

Run all the project's tests:

```bash
python -m unittest discover -s tests -v
```

There were 50 tests before this stage; with these five, the expected total is **55 tests**, provided all previous tests still pass.

## 6. Limitations and next steps

- We have verified the **two-vehicle exact-tie mechanism**, not yet measured its aggregate effect in 30–200 replicated one-hour runs.
- A comparison across CV settings should include both boundary rules using **the same arrivals and seeds**.
- The effect of interrupted service and unused samples when queues empty should be investigated separately.
- We should not revise earlier scientific conclusions using the sensitivity setting until the full replicated comparison is executed and verified.
