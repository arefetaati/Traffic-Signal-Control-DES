# Stage 1 — Event-Scheduling DES Verification

## Objective
Verify the core event-scheduling mechanics before introducing random traffic. This stage uses seven manually specified vehicles, **not a real traffic dataset**.

## Files
- `src/simulation_engine.py`: FIFO queues, event scheduler, phase sequence, canceled departures, TTS calculation.
- `examples/manual_seven_vehicle_demo.py`: manual test and detailed event log.
- `tests/test_simulation_engine.py`: six automated verification tests.

## Run from repository root (Python 3.10+)

```bash
python -m examples.manual_seven_vehicle_demo
python -m unittest discover -s tests -v
```

No third-party packages are needed for these files.

## Test setup
- Both queues start empty. Initial phase: A green.
- A green = 14 s, yellow = 5 s, all-red = 1 s; then B green = 14 s, yellow = 5 s, all-red = 1 s.
- Cycle length = 40 s.
- Each discharge headway is exactly 2 s.
- A crossing **exactly at the end of green** is not permitted; phase changes take priority.
- An unfinished departure is canceled at green termination; a new full headway starts at the next green.
- Observation horizon = 42 s. A valid departure at the observation horizon is included.

## Seven-vehicle manual check

| Vehicle | Approach | Arrival (s) | Departure (s) | Time in system (s) |
| --- | --- | ---: | ---: | ---: |
| A1 | A | 1 | 3 | 2 |
| A2 | A | 2 | 5 | 3 |
| A3 | A | 4 | 7 | 3 |
| A4 | A | 13 | 42 | 29 |
| B1 | B | 3 | 22 | 19 |
| B2 | B | 7 | 24 | 17 |
| B3 | B | 15 | 26 | 11 |

TTS = 2 + 3 + 3 + 29 + 19 + 17 + 11 = **84 vehicle-seconds**.

## How the DES processes events
1. Add each arrival to the correct FIFO queue.
2. If an approach is green and no crossing is pending, schedule a crossing after a newly sampled headway.
3. At a valid departure, remove the head vehicle; schedule the next crossing if possible.
4. At a phase change, invalidate any unfinished crossing for the outgoing green.
5. Integrate TTS between event times using `(elapsed seconds) × (Q_A + Q_B)`.
6. Check vehicle conservation: arrivals = departures + remaining.

## Verification
Six automated tests were run locally and passed, including the seven-vehicle hand calculation, strict green-end boundary, horizon TTS for unfinished vehicles, arrival during yellow, simultaneous arrival and departure, and no-arrival behavior.

## Not yet implemented
Poisson or piecewise-Poisson arrival generation, headway CV distributions, Queue-Responsive control, paired replications, full scenario experiments, and final comparative findings.
