# Traffic Signal Control Using Discrete-Event Simulation

**Research title:** Impact of Discharge-Headway Variability on the Performance and Reliability of Queue-Responsive Traffic Signal Control: A Discrete-Event Simulation Study

## Stage 17 review branch

[Stage 17 findings](docs/17_relative.md) compare the optional 50% rule with [Stage 16](docs/16_results.md). The original two-car rule remains the default. The relative rule lowered average waiting versus the original under High and Peak demand. Removing the difference trigger produced the lowest average waiting in all 16 simulated conditions.

Run `python -m stage17.run` from this directory to reproduce the [results](stage17/summary.csv). Run `python -m unittest discover -s tests` for all 124 tests.

## The problem we are studying

At a signalized intersection, vehicles wait in queues and leave one by one when the light turns green. In practice, the time between consecutive departures is **not always the same**, even when its average stays constant. That variability can change how many vehicles pass during a green phase, how queues grow, and how much delay drivers experience.

Our central question is: **Does a traffic signal that reacts to queue lengths perform more effectively and reliably than a conventional fixed-time signal when vehicle discharge becomes less predictable?**

We are building a **discrete-event simulation in Python** to compare Webster fixed-time control with a queue-responsive controller across different traffic demands and discharge-headway variability levels. An immediate challenge is that **equal average departure headways do not guarantee equal effective capacity during a finite green interval**. We are testing this modeling issue before drawing conclusions about which controller performs better.

**Status:** The fixed-time DES, Poisson arrivals, headway generator, QR controller, and provisional Webster-style signal designer are implemented. The Stage 13 exploratory paired pilot (30 replications per CV) and nine tests were run successfully by the user, and the old results are preserved. Stage 14 applies the user's agreed **inclusive, non-extending green-end rule** to both controllers in new paired comparisons, retaining the old strict option for historical diagnostics. Seven new verification tests were added (96 test methods defined). **Stage 14 was verified by the user in PyCharm: all 96 tests passed.** The 30-replication results at each CV level under the shared rule were recorded in the Stage 14 documentation and bilingual report. The corrected Stage 14 hand-check demo has now been rerun by the user with expected results (A yellow at 10 seconds, A2 exit at 34 seconds). Stage 15 extends the same paired experiment to High (700/700) and Asymmetric (650/250) demand, retaining default Moderate behavior; 13 new tests have been defined, yielding 109 total. The user has now confirmed **all 109 tests passed** and executed both Stage 15 scenarios: QR performed much worse than Webster under High balanced demand, but better under Asymmetric demand. The paired 30-run tables are recorded in Stage 15 documentation and the bilingual report. A separate High-demand diagnostic script is available to investigate green-time allocation, switches, throughput, and residual queues; its results are not yet verified.

## Overview

This research investigates how variability in vehicle discharge headways affects the performance and comparative reliability of traffic signal control strategies at an isolated intersection. The study uses a proposed Python-based **discrete-event simulation (DES)** framework to compare:

- **Webster fixed-time control:** A fixed signal plan determined from predeclared traffic-demand rates.
- **Queue-responsive (QR) control:** A phase-switching policy that responds to the waiting queues on two conflicting approaches.

The central experimental variable is the **coefficient of variation (CV)** of discharge headways. The theoretical mean headway is held constant at **2 seconds**, so the experiment can examine effects of variability while distinguishing nominal saturation flow from service opportunities actually completed within finite green intervals.

## Current beginner-friendly examples

- [Stage 1: DES engine and seven-vehicle verification](docs/01_des_engine_verification.md) — see [manual example](examples/manual_seven_vehicle_demo.py) and [9 tests](tests/test_simulation_engine.py).
- [Stage 2: Poisson vehicle arrivals](docs/02_poisson_arrivals.md) — see [generator](src/arrival_generator.py), [example](examples/poisson_arrival_demo.py), and [6 tests](tests/test_arrival_generator.py).
- [Stage 3: One-hour fixed-time DES with random arrivals](docs/03_random_traffic_des.md) — see [example](examples/random_traffic_des_demo.py) and [4 integration tests](tests/test_random_traffic_des.py).
- [Stage 4: Generate and verify discharge headways at four CV levels](docs/04_discharge_headway_variability.md) — see [generator](src/headway_generator.py), [example](examples/headway_variability_demo.py), and [7 tests](tests/test_headway_generator.py).
- [Stage 5: Connect variable headways to the fixed-time DES](docs/05_variable_headway_des.md) — see [four-CV demo](examples/variable_headway_des_demo.py) and [7 tests](tests/test_variable_headway_des.py).
- [Stage 6: Hand-check headway timing at empty queues and green boundaries](docs/06_headway_timing_checks.md) — see [demo](examples/headway_timing_demo.py) and [5 tests](tests/test_headway_timing.py).
- [Stage 7: Multiple replications and paired CV comparisons](docs/07_multiple_replications.md) — see [replication code](src/replication_experiment.py), [30-run demo](examples/multiple_replications_demo.py), and [7 tests](tests/test_multiple_replications.py).
- [Stage 8: Replication count sensitivity (30, 100, 200)](docs/08_replication_count_sensitivity.md) — see [comparison example](examples/replication_count_comparison.py) and [5 tests](tests/test_replication_count_comparison.py).
- [Stage 9: Strict versus inclusive green-end boundaries](docs/09_green_end_sensitivity.md) — see [two-vehicle demo](examples/green_end_sensitivity_demo.py) and [5 new tests](tests/test_green_end_sensitivity.py).
- [Stage 10: 100 paired replications under both boundary rules](docs/10_green_end_replications.md) — see [demo](examples/green_end_replications_demo.py), [6 tests](tests/test_green_end_replications.py), and optional settings in [replication code](src/replication_experiment.py).
- [Stage 11: First Queue-Responsive controller](docs/11_queue_responsive_controller.md) — see [QR simulator](src/queue_responsive_engine.py), [one-hour demo](examples/queue_responsive_demo.py), and [8 new tests](tests/test_queue_responsive_engine.py).
- [Stage 12: Demand-based Webster-style fixed-time plan](docs/12_webster_fixed_time.md) — see [Webster design function](src/webster_controller.py), [demo](examples/webster_demo.py), and [11 tests](tests/test_webster_controller.py).
- [Stage 13: Paired Webster vs QR pilot (Moderate demand)](docs/13_paired_controller_comparison.md) — see [paired experiment](src/paired_controller_experiment.py), [pilot demo](examples/paired_controller_comparison_demo.py), and [9 new tests](tests/test_paired_controller_experiment.py).
- [Stage 14: Shared inclusive green-end rule](docs/14_shared_green_end_rule.md) — see [hand-check and repeated-comparison demo](examples/shared_green_end_demo.py), [7 boundary tests](tests/test_shared_green_end_rule.py), and revised [QR engine](src/queue_responsive_engine.py).
- [Stage 15: High and Asymmetric demand comparisons](docs/15_high_asymmetric_comparison.md) — see [two-scenario demo](examples/high_asymmetric_comparison_demo.py), [13 new tests](tests/test_demand_scenarios.py), and the generalized [paired experiment](src/paired_controller_experiment.py).
- [High-demand diagnostic](examples/high_demand_diagnostics.py) — inspect green-phase durations, clearance losses, departures, and queues for matched runs before interpreting the observed reversal.
- [Research report draft: English and Persian](docs/report_methodology_draft.md) — evolving methodology text organized for the final academic report.

Stage 2 generates and displays arrivals separately. Stage 3 passes those same arrivals into the fixed-time DES: with seeds 1234 and 5678, the one-hour example generates 688 vehicles, records 683 departures, leaves 5 vehicles waiting, and gives TTS = 9,765.80 vehicle-seconds. This is **one demonstration run**, not a final controller comparison. All new Python code uses beginner-friendly comments and standard-library modules.

## Research questions

**RQ1 — Sensitivity to discharge-headway variability**

How does increasing discharge-headway variability, while maintaining a constant mean, affect total time spent, vehicle delay, queue lengths, and throughput under each signal-control strategy?

**RQ2 — Interaction with traffic demand**

How do the effects of discharge-headway variability on the relative performance of the two control strategies differ across moderate, high, asymmetric, and time-varying traffic demand conditions?

**RQ3 — Reliability of comparative performance**

How does discharge-headway variability affect the probability that queue-responsive signal control performs worse than Webster-optimized fixed-time control across independent simulation replications?

The reliability question will be evaluated for a **specified observation horizon**, rather than interpreted as a horizon-independent probability.

## Proposed simulation model

- **Intersection:** Two mutually conflicting approaches, A and B, each represented by an unbounded FIFO point queue.
- **Signal sequence:** A green → A yellow → all-red → B green → B yellow → all-red, repeating.
- **Arrivals:** Independent Poisson processes for stationary scenarios; piecewise-constant Poisson rates for the time-varying scenario.
- **Discharge:** A vehicle arriving at an empty green queue may cross immediately if enough departure spacing has elapsed. Otherwise, vehicles wait and depart according to sampled headways. A queue waiting through red begins discharge after a fresh headway when green starts; no extra startup penalty is added.
- **Interrupted discharge:** A crossing not completed before green ends is canceled. The vehicle remains queued and receives a newly sampled headway when its approach next becomes green (**restart rule**).
- **Clearance:** Provisional yellow = 5 seconds and all-red = 1 second per phase; no stop-line crossings are modeled in these intervals.
- **Implementation:** Event-scheduling DES with a future-event list, explicit event-tie handling, and queue/flow conservation checks.

These are **research assumptions for an idealized intersection**, not calibration to a specific real-world site.

## Input scenarios

Arrival rates are preliminary design inputs in vehicles per hour **for each approach**.

| Demand scenario | Approach A | Approach B | Interpretation |
| --- | ---: | ---: | --- |
| Moderate | 350 | 350 | Balanced, below-capacity demand |
| High | 700 | 700 | Balanced, near-capacity demand |
| Asymmetric | 650 | 250 | Unequal directional demand |
| Time-varying | 350 → 700 → 350 | 350 → 700 → 350 | Baseline, peak, and recovery periods |

The proposed time-varying profile uses three successive demand stages. Their timing and the overall simulation horizon must be documented before the final experiment.

### Discharge-headway inputs

| Target CV | Theoretical mean (s) | Standard deviation (s) | Model |
| ---: | ---: | ---: | --- |
| 0.00 | 2.00 | 0.00 | Deterministic |
| 0.15 | 2.00 | 0.30 | Lognormal |
| 0.30 | 2.00 | 0.60 | Lognormal |
| 0.50 | 2.00 | 1.00 | Lognormal |

The nominal long-run saturation flow implied by the mean headway is **1,800 vehicles/hour per approach**. This is **not necessarily the same** as the effective saturated service capacity of a finite-green signal plan.

## Controller specifications (provisional)

### Webster fixed-time benchmark

The provisional cycle calculation follows:

```text
C0 = (1.5 L + 5) / (1 - Y)
```

where `L` is the assumed cycle lost time and `Y` is the sum of critical flow ratios. Cycle lengths are rounded upward to a multiple of five seconds, and available green time is allocated in proportion to the design approach flows. Webster timings remain fixed across CV levels within a demand scenario.

### Queue-responsive controller

The QR controller evaluates waiting queues every **1 second** during active green, with the following initial parameters:

- Minimum green: **10 seconds**
- Conditional maximum-green threshold: **60 seconds**
- Opposing-queue difference threshold: **2 vehicles**

Switching is suppressed before the minimum green or when the opposing queue is empty. After these conditions, the policy requests a phase switch at the maximum-green threshold, when the active queue is empty, or when the opposing queue exceeds the active queue by the threshold. Yellow and all-red clearances occur before the next approach receives green. A green may exceed 60 seconds if the opposing queue remains empty.

**Stage 14 shared main-comparison convention:** departure at the exact green-end timestamp is allowed (inclusive), but any later scheduled departure is canceled and gets a new headway on a later green; the controller never extends green to finish a later scheduled departure. Earlier non-preemptive QR finishing-service results from Stage 13 remain archived as sensitivity evidence. The fixed-time comparison explicitly passes `allow_departure_at_green_end=True`; historical strict-option tests are retained.

These parameters are **not yet optimized or verified in a completed DES implementation**.

## Performance measures

The primary proposed metric is finite-horizon **total time spent (TTS)** in the modeled queues:

```text
TTS(T) = integral from 0 to T of N(t) dt
```

where `N(t)` is the number of vehicles that have arrived but not yet crossed the stop line. Vehicles still queued at the observation horizon contribute to TTS up to that horizon.

Secondary outputs include queue lengths, departure counts, throughput, residual queues, and completed-vehicle queue-sojourn times (with appropriate censoring interpretation).

For RQ3, comparisons will use **paired independent replications**:

```text
D_r(T) = TTS_QR,r(T) - TTS_Webster,r(T)
p_hat(T) = (1/R) * sum_r 1{D_r(T) > 0}
```

The observation horizon, initialization, sensitivity runs, and final replication count will be finalized during the pilot stage.

## Preliminary methodological experiments

Before implementing the full intersection DES, we designed diagnostic tests of the **finite-green discharge process under a continuously occupied queue**.

1. **Finite-green capacity:** Compare the expected number of stop-line crossings within selected green durations across headway CV levels.
2. **Green-ending boundary sensitivity:** Compare `S_n < G` (strict) with `S_n <= G` (inclusive). Exact boundary ties can change deterministic departure counts, while continuously distributed stochastic headways have zero probability of an exact tie.
3. **Demand-to-capacity feasibility:** Revisit nominal Webster capacity estimates using expected saturated departures per green, and distinguish those estimates from actual throughput when queues may empty.

These are **diagnostic calculations, not full simulation results**. The source scripts, reproducible output tables, and experiment-specific documentation will be added to the repository in subsequent commits.

## Verification and reproducibility plan

The intended verification suite includes:

- Checking raw sampled headway means and CVs.
- Testing the future-event-list ordering and same-time event priorities.
- Checking FIFO, nonnegative queues, and arrival/departure conservation.
- Rejecting stop-line crossings during yellow/all-red.
- Testing interrupted departures and the restart rule.
- Reproducing the updated seven-vehicle deterministic example with **49 vehicle-seconds of TTS** under the documented free-flow arrival rule (the earlier 84 vehicle-seconds belonged to a superseded assumption).
- Running sensitivity checks before interpreting controller performance.

The study does not currently claim field validation, calibrated forecasts, or completed controller-performance findings.

## Progress

- [x] Define the research objective and three research questions
- [x] Specify a conceptual two-approach DES model
- [x] Develop and unit-test preliminary Webster-style signal timings for three constant-demand scenarios
- [x] Specify a provisional queue-responsive switching policy
- [x] Work through the deterministic seven-vehicle verification example
- [x] Design preliminary finite-green capacity and boundary-sensitivity diagnostics
- [ ] Publish reproducible diagnostic code and result tables
- [x] Implement and unit-test the Python fixed-time event-scheduling engine (9 tests)
- [x] Generate and independently test stationary Poisson arrival streams (6 tests)
- [x] Connect generated arrivals to the fixed-time DES engine and verify TTS (4 integration tests)
- [x] Add fixed-mean headway generator and 7 verification tests (26 tests available across stages 1–4)
- [x] Run a single-seed, four-CV variable-headway pilot with 7 additional integration tests (33 tests in total)
- [x] Check idle-queue and green-boundary headway behavior with five targeted tests (38 tests in total)
- [x] Add optional strict/inclusive green-end sensitivity switch and five small tests
- [x] Compare strict/inclusive green-end rules with 100 paired replications per CV (61 tests defined)
- [ ] Review alternative idle-spacing and interrupted-service rules before final scientific interpretation
- [x] Implement initial separate Queue-Responsive controller with min/max green, queue thresholds, and service completion
- [x] Run the eight QR unit tests and one-hour demonstration in PyCharm (user-confirmed execution)
- [ ] Check the complete integrated test suite after adding Webster design
- [x] Run a preliminary 30-replication fixed-time CV pilot
- [x] Compare TTS mean, SD, and CI width for 30, 100, and 200 replications (50 tests total)
- [x] Start bilingual English/Persian methodology report draft alongside code development
- [ ] Finalize simulation horizon and replication count after sensitivity studies
- [x] Implement first paired Webster-versus-QR pilot for Moderate demand (nine tests added; execution pending)
- [x] Select shared inclusive/non-extending green-end rule and implement it in paired experiments (Stage 14; tests pending)
- [ ] Run the full factorial simulation comparison
- [ ] Analyze RQ1–RQ3 with uncertainty intervals and sensitivity checks

## Planned repository organization

```text
docs/                   Research questions, methodology, assumptions, progress
src/                    Core DES and signal controllers (planned)
tests/                  Verification tests (planned)
experiments/            Reproducible diagnostics and simulation experiments
results/                Generated tables and figures (planned)
references/             Bibliographic notes (planned)
README.md
.gitignore
```

This is the repository's developing structure. The fixed-time engine, manual example, Poisson generator, their tests, and their detailed guides are now available.

## Research context

MASc research in Electrical and Computer Engineering at the **University of Ottawa**.

**Supervisor:** Dr. Mohammad Pirani.

## Disclaimer

This repository documents an **ongoing academic research project**. Input rates and controller settings are provisional, the intersection is hypothetical, and conclusions must be limited to assumptions explicitly implemented and tested. Neither early diagnostics nor analytical approximations constitute validation against observed traffic data.
