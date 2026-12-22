# Stage 3 — Running Random Traffic Through the Fixed-Time DES

## 1. Objective

Connect the independently tested Poisson arrival generator (Stage 2) to the fixed-time discrete-event simulation engine (Stage 1). Observe **vehicle departures, remaining queues, total time spent (TTS), and processed events** for one hour.

This is a **single, reproducible demonstration**, not a final statistical comparison of controllers.

## 2. Inputs and data sources

| Input | Value | Source |
| --- | --- | --- |
| Arrival rate A | 350 vehicles/hour | Hypothetical moderate-demand scenario |
| Arrival rate B | 350 vehicles/hour | Hypothetical moderate-demand scenario |
| Seed A | 1234 | Chosen for reproducibility |
| Seed B | 5678 | Chosen for reproducibility |
| Simulation horizon | 3600 seconds | One-hour observation period |
| A green | 14 seconds | Provisional fixed-time moderate-demand plan |
| B green | 14 seconds | Provisional fixed-time moderate-demand plan |
| Yellow per approach | 5 seconds | Provisional model assumption |
| All-red per approach | 1 second | Provisional model assumption |
| Discharge headway | 2 seconds, constant | Verification assumption, CV = 0 |

The signal cycle is 14 + 5 + 1 + 14 + 5 + 1 = **40 seconds**. The vehicle arrivals are generated using **exponential interarrival times**, producing a Poisson arrival process. No field-observed traffic dataset is used.

## 3. How It Works

The simple Python file [random_traffic_des_demo.py](../examples/random_traffic_des_demo.py) implements five steps:

1. **Set inputs:** One hour, 350 vehicles/hour on each road.
2. **Generate vehicles:** Call `generate_poisson_arrivals()` separately for A and B using seeds 1234 and 5678. The sample contains 351 A vehicles and 337 B vehicles.
3. **Prepare the signal:** Define `FixedTimePlan(green_a=14, green_b=14)`; use a constant 2-second headway function.
4. **Run the engine:** Pass `cars_a + cars_b` to `FixedTimeDES.run(all_cars, horizon)`. The engine itself orders events by time, so the two input lists do not have to be merged manually in chronological order.
5. **Print results:** Show arrivals, departures, remaining cars, TTS, a vehicle-level example, and the first 12 **processed** events (the event log).

### What happens to the first A vehicle?

- **t = 34.92 s:** A1 arrives. A is not green, so A1 joins its queue.
- **t = 40 s:** A turns green, so the queued first car must complete a 2-second headway.
- **t = 42 s:** A1 crosses.
- **Queueing time:** 42 - 34.918... = **7.08 seconds**.

B1 arrives at t = 10.85 s, and leaves at t = 22 s; its queueing time is **11.15 seconds**.

Note: these are times at the modeled **stop line**. Vehicle travel time before reaching the intersection is not simulated.

## 4. Outputs

Run from the repository's main folder:

```bash
python -m examples.random_traffic_des_demo
```

The beginning of the output with the fixed seeds is:

```text
Cars generated on A: 351
Cars generated on B: 337
Total cars arrived: 688
Cars departed: 683
Cars waiting on A at the end: 4
Cars waiting on B at the end: 1
TTS: 9765.8 vehicle-seconds

First car on each road:
A1 arrived at 34.92 departed at 42.0 waited 7.08 seconds
B1 arrived at 10.85 departed at 22.0 waited 11.15 seconds
```

The event log then shows the first 12 events that have already occurred. It is **not** the Future Event List of events waiting to occur.

### How to interpret TTS

TTS is the **sum of the time spent in the point-queue system**, including the partial waiting time of cars remaining at the end of the hour.

For each vehicle that departs, contribute `departure_time - arrival_time`. For each vehicle still in a queue, contribute `3600 - arrival_time`.

It is **not** total road journey time, and it is **not** the completed waiting time of the five vehicles still in the queues.

## 5. Verification

[Four integration tests](../tests/test_random_traffic_des.py) check:

1. Every arrival is accounted for as either departed or still queued.
2. The first A and B cars depart at the expected green-time departures (42 and 22 seconds).
3. No vehicle departs before it arrives.
4. TTS computed by the engine agrees with an independent sum of vehicle time in the system (including vehicles still waiting at the horizon).

These four tests passed in a local run. Stage 1 contained nine tests and Stage 2 contained six, so **all 19 tests** can be run together:

```bash
python -m unittest discover -s tests -v
```

In PyCharm, run the example file and then the new test file using the project interpreter. If needed, use **Git → Pull** first to receive the newly committed files.

## 6. Limitations and Next Steps

- **Fixed-time only:** The queue-responsive controller has not been implemented.
- **Headway CV = 0 only:** The 2-second headway is fixed; no lognormal headway variability yet.
- **One random replication:** The displayed TTS is one seeded result, not a mean or confidence interval.
- **Synthetic demand:** The Poisson arrival process is an assumption and not a validated description of a measured intersection.
- **Finite-horizon queues:** Five cars still wait at the end. Later experiments should examine longer observation periods, clearance periods, and demand sensitivity.

Next, verify the results in PyCharm and understand how `all_cars`, `simulation.run()`, `result.departures`, `result.remaining`, and `result.tts` connect.
