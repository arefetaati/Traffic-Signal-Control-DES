# Stage 11 — First Queue-Responsive Traffic Signal Controller

## 1. Objective

Build a beginner-friendly **Queue-Responsive (QR)** discrete-event simulation for two conflicting approaches, A and B. Unlike the fixed-time controller, the QR controller chooses when to end its active green using the observed waiting queues.

This is **the first QR implementation**, not a finished statistical comparison or a calibrated traffic-control policy.

The existing `src/simulation_engine.py` fixed-time engine remains unchanged.

## 2. Inputs and sources

All controller values are **proposed research settings**, not field-calibrated values.

| Input | Value | Meaning |
| --- | --- | --- |
| Minimum green | 10 seconds | Do not switch earlier |
| Maximum-green threshold | 60 seconds | Request a switch when opposing demand exists |
| Queue difference | 2 vehicles | Opposing queue must exceed active queue by at least two vehicles |
| Check interval | 1 second | Controller evaluates queues once per second |
| Yellow | 5 seconds | Clearance after each green |
| All-red | 1 second | Clearance before the other green |
| Mean headway | 2 seconds | Preliminary discharge spacing |
| Initial active signal | A green | Both queues begin empty |

The demo uses synthetic independent Poisson arrivals with 350 expected vehicles/hour on each approach, seeds 1234 and 5678, and a one-hour horizon.

## 3. How It Works

### Step 1 — Receive arrivals

Vehicle arrivals join the relevant first-in/first-out waiting queue. A car reaching an empty green queue with sufficient spacing since the prior departure may exit immediately, without queue delay. This keeps the same basic service convention as the fixed-time engine.

### Step 2 — Evaluate queues every second

Once the active green has lasted at least 10 seconds, the controller **may request a switch** if there is at least one waiting vehicle on the opposite approach and any of these conditions holds:

1. The active approach has no waiting cars.
2. The opposing queue has at least two more cars than the active queue.
3. The current green has lasted at least 60 seconds.

A green can last more than 60 seconds **if nobody waits on the opposite approach**.

### Step 3 — Finish the currently scheduled departure

A change request does **not** interrupt a car already scheduled to depart. The engine waits for that car's scheduled departure and then starts the yellow phase.

For example, if the controller requests a switch at time 10 but a car's crossing is scheduled at time 11, yellow begins at 11.

**Important convention:** once a switch has been requested, the controller does not schedule *another* car's departure on the outgoing green. Vehicles arriving after that request must wait. If no departure was pending at the moment of the request, yellow begins immediately.

### Step 4 — Use clearance times

The signal sequence is:

```text
A_GREEN -> A_YELLOW -> ALL_RED_AFTER_A
        -> B_GREEN -> B_YELLOW -> ALL_RED_AFTER_B
        -> A_GREEN -> ...
```

No vehicle leaves during yellow or all-red.

### Step 5 — Calculate TTS

As with the fixed-time engine, total time spent is the area under the total queue-size curve. Every vehicle still waiting at the simulation horizon contributes its partial waiting time up to the horizon.

The QR controller returns the same `Result` fields as the fixed-time engine, enabling later paired comparisons: `tts`, `departures`, `sojourns`, `remaining`, `arrived_count`, `departed_count`, and `log`.

## 4. Outputs

Run the basic demonstration from the repository root:

```bash
python -m examples.queue_responsive_demo
```

It reports:

- Number of arriving and departing vehicles;
- How many cars remain on A and B at the end;
- Total time spent (TTS);
- The first 12 traffic-signal changes;
- The first five decisions requesting a phase switch.

We do **not** yet claim any particular QR TTS number until it has been run and checked in PyCharm.

## 5. Verification

Eight initial tests are defined in [`tests/test_queue_responsive_engine.py`](../tests/test_queue_responsive_engine.py):

1. A car arriving on empty green can leave immediately.
2. Without opposing demand, green can continue beyond 60 seconds.
3. Minimum green is enforced for a car waiting on the opposite approach.
4. A previously scheduled departure is completed before yellow begins.
5. A maximum-green request is made at 60 seconds when the opposite queue is waiting.
6. Arrival/departure conservation and TTS accounting hold.
7. Invalid signal parameters are rejected.
8. Running the same deterministic input twice gives the same result.

After pulling the files, run:

```bash
python -m unittest tests.test_queue_responsive_engine -v
python -m unittest discover -s tests -v
```

The previous repository had 61 tests; this adds 8 tests, bringing the **defined test count to 69**. Passing these tests in PyCharm and inspecting the signal log is the next verification step.

## 6. Limitations and Next Steps

- This QR controller is a **preliminary model**. The proposed thresholds still require sensitivity analysis.
- The QR policy checks queues at integer-second intervals measured from the beginning of each green.
- A switch request is executed after the currently pending departure, even if this makes green longer than the 60-second threshold.
- The controller uses the same free-flow and restarted-headway assumptions as the fixed-time engine; the rejected preemptive-resume option is **not** part of this design.
- The final fairness and reliability analysis must compare the two controllers with the same arrivals, headway input assumptions, simulation horizon and repeated random replications.
- Before running final experiments, verify that the chosen event order and completed-service rule do not bias the comparison between controllers.
