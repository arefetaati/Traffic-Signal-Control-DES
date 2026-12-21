# Stage 1 — Event-Scheduling DES Verification

## Purpose

This is a beginner-friendly test of a two-approach intersection simulated with **discrete events**. Vehicle arrival times are written by hand, so this is a **verification example**, not a real traffic dataset.

The program has three main jobs:
1. Read the arrivals and update each FIFO queue.
2. Change the signal between green, yellow, and all-red.
3. Decide when vehicles may pass the stop line and calculate Total Time Spent (TTS).

## Files

- [Simulation engine](../src/simulation_engine.py): the two queues, events, signal changes, and TTS.
- [Seven-vehicle example](../examples/manual_seven_vehicle_demo.py): prints each event and result.
- [Automated tests](../tests/test_simulation_engine.py): nine small checks of expected behavior.

## Run (from the main repository folder)

```bash
python -m examples.manual_seven_vehicle_demo
python -m unittest discover -s tests -v
```

These files use only Python's standard library. In PyCharm, you can also run the example and tests using the selected Python interpreter.

## Simple traffic rules used in this version

- Both approaches start empty. Approach A starts green.
- A green: 14 seconds; yellow: 5 seconds; all-red: 1 second.
- B green: 14 seconds; yellow: 5 seconds; all-red: 1 second.
- Cars are served in their arrival order (FIFO).
- A vehicle arriving on green with **no queued cars** may cross immediately **only if the required spacing from the previous departure has elapsed**.
- Otherwise, the vehicle joins its approach's queue and waits.
- The distance between two successive crossings uses the headway sampler (2 seconds in this manual example).
- A queue that has waited through red needs a new full headway when its light becomes green.
- A crossing scheduled **exactly at the end of green** is not allowed. The light change occurs first.
- A crossing not completed before the end of green is canceled. The waiting car remains in its queue for a later green.
- The simulator's horizon is 42 seconds. Cars remaining at the horizon contribute their waiting time up to the horizon to TTS.

### Why the first car sometimes departs immediately

Suppose A is green, the queue is empty, and A1 arrives at second 1. There is no car in front and no recent crossing that would prevent A1 from passing. The code records a **FREE_FLOW** event and A1's queueing time is **zero**.

If A2 arrives at second 2, it cannot cross before second 3 because A1 crossed at second 1 and the spacing is 2 seconds. A2 waits in the queue until second 3.

This differs from the earlier provisional rule, which always imposed a full headway even on the first car arriving at an empty green queue. The older hand-example result (84 vehicle-seconds) belongs to that earlier assumption and must not be used as the reference for the updated code.

## Expected seven-vehicle results (updated model)

| Vehicle | Approach | Arrival (s) | Departure (s) | Time in system (s) |
| --- | --- | ---: | ---: | ---: |
| A1 | A | 1 | 1 | 0 |
| A2 | A | 2 | 3 | 1 |
| A3 | A | 4 | 5 | 1 |
| A4 | A | 13 | 13 | 0 |
| B1 | B | 3 | 22 | 19 |
| B2 | B | 7 | 24 | 17 |
| B3 | B | 15 | 26 | 11 |

`TTS = 0 + 1 + 1 + 0 + 19 + 17 + 11 = 49 vehicle-seconds.`

This TTS counts only time in the modeled point queues; road travel time is not included. In this seven-car example, all vehicles exit by the horizon.

## What each event means

| Event | Explanation |
| --- | --- |
| START | The simulation begins with two empty queues. |
| ARRIVAL | A car joins a queue because it cannot pass immediately. |
| FREE_FLOW | A car arrives at an empty green queue and crosses immediately, if spacing permits. |
| DEPARTURE | A queued car completes service and leaves the queue. |
| SIGNAL | The signal changes state. |

## Automatic verification checks

There are nine tests, covering immediate crossing on empty green, 2-second spacing, the seven-vehicle calculation, crossing at green termination, starting service after red, yellow-phase arrivals, unfinished vehicles included in TTS, simultaneous arrivals, and the no-arrival case.

## Scope and limitations

This is the **first fixed-time DES prototype**. It uses deterministic, manually specified arrivals and headways. The project still needs Poisson arrivals, CV-dependent headway distributions, Queue-Responsive control, and paired simulation experiments.

The instant-passage rule is a **modeling assumption**, not a field-calibrated assertion. We should test its effect on comparative results later. The code is intentionally written and commented for someone new to Python and DES.
