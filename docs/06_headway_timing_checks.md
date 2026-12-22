# Stage 6 — Checking When Headways Are Used

## 1. Objective

Use two small, hand-checkable cases to verify what our **existing** fixed-time DES engine does when:

1. A queue becomes empty while its approach remains green.
2. A scheduled departure would finish after the approach's green time ends.

We use known arrival times and known headway values so that every departure and TTS contribution can be calculated without random variation.

**No changes were made to the simulation engine in this stage.**

## 2. Inputs and Sources

Both cases use the same hypothetical fixed-time plan:

| Parameter | Value |
| --- | --- |
| A green | 14 seconds, beginning at t = 0 |
| A yellow | 5 seconds |
| All-red after A | 1 second |
| B green | 14 seconds, beginning at t = 20 |
| B yellow | 5 seconds |
| All-red after B | 1 second |
| Next A green | Begins at t = 40 |

The scenarios are **manually designed verification cases**, not traffic measurements.

### Case 1 — Empty queue during green

A arrivals: A1 at 1 s, A2 at 1.5 s, A3 at 10 s, A4 at 10.5 s. Constant headway = 2 s; horizon = 14 s.

### Case 2 — Interrupted departure

A arrivals: A1 at 12 s and A2 at 12 s. Headway samples for A are deliberately set to **3, then 1, then 2 seconds**. Horizon = 43 s.

The third value is sampled after the final departure to set the next allowed departure time; it is **not** used by another arriving car in this case.

## 3. How It Works

### Case 1 — Queue clears, then a new car arrives

| Car | Arrival (s) | Departure (s) | Time in queue (s) |
| --- | ---: | ---: | ---: |
| A1 | 1 | 1 | 0 |
| A2 | 1.5 | 3 | 1.5 |
| A3 | 10 | 10 | 0 |
| A4 | 10.5 | 12 | 1.5 |

A1 exits immediately on an empty green. The engine samples a 2-second separation, so A2 cannot exit until t = 3.

Once A2 exits, the queue is empty. The next departure-eligibility time is t = 5. A3 does not arrive until t = 10; because this is later than t = 5, A3 exits immediately. A4 must then wait until t = 12.

TTS = 0 + 1.5 + 0 + 1.5 = **3 vehicle-seconds**.

**Current modeling choice:** the engine samples the next headway after **every** departure, even if nobody is currently waiting. That sampled spacing can later go unused if the next arrival happens after the next eligible crossing time.

### Case 2 — Departure cannot finish before green ends

- t = 12: A1 crosses immediately because A is green and the queue is empty.
- t = 12: A2 joins the queue and receives the spacing set by A1's departure.
- The first headway sample is 3 s, so A2 is scheduled to leave at t = 15.
- t = 14: A green ends before the planned departure. That pending departure is canceled.
- t = 40: A green starts again with A2 waiting; the engine draws **a fresh 1-second headway**.
- t = 41: A2 finally exits. The engine samples the next spacing of 2 s, but no more cars arrive.

TTS = 0 + (41 - 12) = **29 vehicle-seconds**.

A canceled departure does **not** appear as a completed `DEPARTURE` in `result.log`.

### Additional edge cases

The tests also check that a departure scheduled **exactly at the end of green** is not allowed (signal change has higher priority), and that a B queue formed during red requires a full headway after B becomes green.

## 4. Outputs

Run from the repository root:

```bash
python -m examples.headway_timing_demo
```

Expected main output:

```text
EXAMPLE 1: Cars arriving during A green
A1 arrives at 1 leaves at 1 waits 0.0 seconds
A2 arrives at 1.5 leaves at 3.0 waits 1.5 seconds
A3 arrives at 10 leaves at 10 waits 0.0 seconds
A4 arrives at 10.5 leaves at 12.0 waits 1.5 seconds
Total time spent: 3.0 vehicle-seconds

EXAMPLE 2: Green ends before A2 can leave
A1 arrives at 12 leaves at 12 waits 0.0 seconds
A2 arrives at 12 leaves at 41.0 waits 29.0 seconds
Headways requested by the engine: [3.0, 1.0, 2.0]
Total time spent: 29.0 vehicle-seconds
```

The example also displays signal changes and vehicle events at 12, 14, 40, and 41 seconds.

## 5. Verification

Five tests in [`tests/test_headway_timing.py`](../tests/test_headway_timing.py) check:

1. Empty-green spacing and the expected 3 vehicle-seconds of TTS.
2. A fresh spacing sample is drawn after each completed exit, even if the queue becomes empty.
3. A departure interrupted by the end of green is canceled and resumes under a new headway at the next green.
4. A departure scheduled exactly at the green boundary is disallowed.
5. Vehicles waiting through red require a fresh headway from the next green start.

All five tests passed in a local test with the current engine logic. After pulling, run:

```bash
python -m unittest tests.test_headway_timing -v
```

The earlier stages had 33 tests, so the whole project now has **38 tests**. To run all:

```bash
python -m unittest discover -s tests -v
```

## 6. Scientific Interpretation and Next Steps

These tests **verify that the current implementation follows the stated assumptions**. They do not prove that the assumptions describe real traffic.

Two choices matter when evaluating headway variability:

- **Spacing while idle:** a new headway is sampled as soon as a vehicle departs, even if the next vehicle has not arrived.
- **Restart at green end:** an incomplete service is canceled, and a new headway is sampled at the next green.

Different assumptions could change the effect of CV on finite-green capacity and TTS. We will keep these rules explicit, and should later test sensitivity to alternative rules before making scientific claims.

Next we can run **multiple independent random replications** instead of relying on the four single-seed TTS values.
