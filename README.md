# Traffic Signal Control Using Discrete-Event Simulation

**Research title:** Impact of Discharge-Headway Variability on the Performance and Reliability of Queue-Responsive Traffic Signal Control: A Discrete-Event Simulation Study

This research investigates how variability in vehicle discharge headways affects the performance and comparative reliability of traffic signal control strategies at an isolated intersection.

Our central question is: **Does a traffic signal that reacts to queue lengths perform more effectively and reliably than a conventional fixed-time signal when vehicle discharge becomes less predictable?**

The Python simulation compares two control strategies at a two-approach intersection. **Webster** follows a fixed schedule. **QR-1** and **QR-2** implement two versions of queue-responsive control. Each comparison uses the same arrivals for all three controllers.

## Main findings

Across all 16 combinations of demand and headway variability, **QR-1 had the lowest mean total time spent in queues (TTS)**. QR-2 reduced mean TTS relative to Webster under moderate, asymmetric and time-varying demand. Under high balanced demand, QR-2 increased mean TTS at every CV.

**This example shows only one of the four discharge-headway CV levels tested (CV = 0.30).** The first three numeric columns show mean TTS in vehicle-seconds, rounded to the nearest whole number. The last two columns count how often each QR model had higher TTS than Webster in 100 paired one-hour runs.

| Demand | Webster | QR-1 | QR-2 | QR-1 worse than Webster | QR-2 worse than Webster |
| --- | ---: | ---: | ---: | ---: | ---: |
| Moderate | 9,902 | 7,654 | 8,479 | 0/100 | 0/100 |
| High | 55,273 | 33,100 | 98,110 | 0/100 | 100/100 |
| Asymmetric | 14,505 | 11,014 | 12,880 | 0/100 | 9/100 |
| Time-varying | 49,369 | 15,722 | 35,369 | 0/100 | 9/100 |

QR-1 had higher TTS than Webster in **0 of 100** paired runs in each condition. The 95% Wilson interval for each condition extends from 0% to 3.7%. The observed zero therefore leaves uncertainty about future runs.

## Reproduce the results

Run the following commands in a terminal from the repository root, where `src/`, `examples/` and `tests/` are located. Use Python 3.12 or later. Only the plotting step needs Matplotlib.

```bash
python -m unittest discover -s tests -v
python -m examples.final_comparison_demo
python -m pip install "matplotlib>=3.6"
python -m examples.plot_final_results
```

The suite contains **124 tests** (109 original and 15 sensitivity checks). The final comparison runs **4,800 simulations** across four demand scenarios, four CV levels, 100 matched replications and three controllers. For a quick two-replication check under moderate demand, run `python -m src.paired_controller_experiment`.

| Generated locally | Contents |
| --- | --- |
| `results/final_results.csv` | 4,800 rows. Match controllers by scenario, CV and run number. |
| `results/final_summary.csv` | 48 rows. Each summarizes one controller, demand scenario and CV. |
| `results/figures/` | Five 300 dpi PNGs and a five-page `traffic_signal_figures.pdf` covering TTS, delay, queue length, TTS reduction and risk. |

The [experiment script](examples/final_comparison_demo.py) replaces both CSVs on each run. The [plotting script](examples/plot_final_results.py) reads only the summary CSV, so figures can be regenerated separately.

## Sensitivity analysis

[Stages 16 and 17](docs/sensitivity_analysis.md) compare the original two-car switching rule with the final policies. The [Stage 17 summary](stage17/summary.csv) contains the green durations and switch counts used in Table 5. These supplementary runs reuse the same traffic samples and are separate from the 4,800 main simulations.

## Research questions

**RQ1 — Sensitivity to discharge-headway variability**

How does increasing discharge-headway variability, while maintaining a constant mean, affect total time spent, vehicle delay, queue lengths, and throughput under each signal-control strategy?

**RQ2 — Interaction with traffic demand**

How do the effects of discharge-headway variability on the relative performance of the two control strategies differ across moderate, high, asymmetric, and time-varying traffic demand conditions?

**RQ3 — Reliability of comparative performance**

How does discharge-headway variability affect the probability that queue-responsive signal control performs worse than Webster-optimized fixed-time control across independent simulation replications?

Each QR variant is compared separately with the same Webster baseline. Reliability refers to a one-hour observation window.

## Experimental design

Each run starts with empty queues and approach A green. The [paired experiment](src/paired_controller_experiment.py) generates synthetic Poisson arrivals separately for each road. Each replication uses fresh seeds. Within a replication, all controllers and CV levels share the same arrivals. The controllers start with identical headway seeds but can consume different numbers of draws as their signal timings diverge.

| Scenario | A (vehicles/h) | B (vehicles/h) | Webster cycle (s) | Green A / B (s) |
| --- | ---: | ---: | ---: | ---: |
| Moderate | 350 | 350 | 40 | 14 / 14 |
| High | 700 | 700 | 105 | 46.5 / 46.5 |
| Asymmetric | 650 | 250 | 50 | 27.44 / 10.56 |
| Time-varying (`Peak`) | 350 → 700 → 350 | 350 → 700 → 350 | 50 | 19 / 19 |

For **Peak**, the arrival rates change at minutes 20 and 40. Queues and signal state carry over between periods. Webster uses the planned hourly average of 466.67 vehicles per hour per approach. No controller sees future vehicle arrivals.

### Discharge-headway inputs

| Target CV | Theoretical mean (s) | Standard deviation (s) | Model |
| ---: | ---: | ---: | --- |
| 0.00 | 2.00 | 0.00 | Deterministic |
| 0.15 | 2.00 | 0.30 | Lognormal |
| 0.30 | 2.00 | 0.60 | Lognormal |
| 0.50 | 2.00 | 1.00 | Lognormal |

The mean remains two seconds. This implies a nominal saturation flow of 1,800 vehicles per hour of continuous green. The number of vehicles served during a finite green also depends on headway variability and the time remaining before yellow.

## How the controllers work

**[Webster fixed-time](src/webster_controller.py).** The design cycle is `C0 = (1.5 L + 5) / (1 - Y)`, where the clearance time per cycle is `L = 12` seconds and `Y` is the sum of the two demand-to-saturation-flow ratios. The plan rounds the cycle up to a multiple of five seconds and splits the available green in proportion to the design flows. The plan stays fixed across CV levels.

**[Queue-responsive control](src/queue_responsive_engine.py).** Both variants check the queues every second. A switch requires at least 10 seconds of green and a vehicle waiting on the opposing approach. If that approach stays empty, green can continue beyond 60 seconds.

| Variant | When to request yellow once both requirements are met |
| --- | --- |
| QR-1 | The active queue is empty or green has lasted at least 60 seconds. |
| QR-2 | Either QR-1 condition holds, or the opposing queue is at least 1.5 times the active queue. |

For example, after 20 seconds with 10 vehicles on green and 15 on red, QR-1 continues and QR-2 requests yellow. The final experiment explicitly selects each variant. Older examples use the original two-vehicle difference rule by default for sensitivity analysis.

**Shared rules.** Vehicles queue in arrival order. A vehicle arriving at an empty green approach may cross immediately if the required spacing has elapsed. A departure exactly at green end counts. A later scheduled departure is cancelled, and the vehicle draws a fresh headway at the next green. Each change includes five seconds of yellow and one second of all-red, with no departures during clearance.

## Reading the results

- **TTS** measures the area under the combined queue length over 3,600 seconds. Vehicles still waiting contribute through the end of the hour.
- **Mean queue length** equals TTS divided by 3,600. **Observed delay per arrival** equals TTS divided by arrivals in that run. It excludes any waiting after the hour ends.
- **Throughput** counts departures in the hour. **Remaining vehicles** counts both queues at the end. Arrivals equal departures plus remaining vehicles.
- **Paired difference** equals QR TTS minus Webster TTS for the same run. Negative values favor QR. The summary reports sample standard deviations and approximate 95% intervals for means using 1.96 standard errors.
- **TTS reduction (%)** equals `100 × (Webster mean TTS − QR mean TTS) / Webster mean TTS`. Positive values favor QR.
- **Risk** is the fraction of matched runs where QR TTS strictly exceeds Webster TTS. Ties do not count. The CSV stores probabilities as fractions and the figure displays percentages.

The intervals describe individual conditions. Comparing them alone does not establish whether changes between CV levels are statistically significant. The QR variants were explored after the initial pilot. Their thresholds have not been optimized. These findings apply to the simulated intersection and have not been validated against field traffic.

## Development and verification

The earlier examples document the development of the simulation. Some use different controller settings, boundary rules or replication counts. Use the commands above to reproduce the current comparison.

<details>
<summary>Stages 1–15, diagnostics and bilingual methodology draft</summary>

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

</details>
