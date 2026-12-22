# Stage 16 — Final comparison of Webster, QR-1 and QR-2

## 1. Objective

Measure how discharge-headway variability affects waiting, queue lengths, throughput and the reliability of queue-responsive control. The [research questions](../README.md#research-questions) remain unchanged. Each QR variant is compared with Webster on the same simulated hour of traffic.

**Start here.** Run the [final experiment](../examples/final_comparison_demo.py) for the 4,800 simulations. The [Stage 15 pilot](15_high_asymmetric_comparison.md) used 30 replications and a different switching rule. Its results are kept separately.

## 2. Inputs and sources

The rates and signal settings are assumptions for a hypothetical intersection. The [experiment code](../src/paired_controller_experiment.py) defines the demand profiles. The [Webster designer](../src/webster_controller.py) calculates timings before any vehicles arrive.

| Scenario | Road A (veh/h) | Road B (veh/h) | Cycle (s) | Green A (s) | Green B (s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Moderate | 350 | 350 | 40 | 14 | 14 |
| High | 700 | 700 | 105 | 46.5 | 46.5 |
| Asymmetric | 650 | 250 | 50 | 27.44 | 10.56 |
| Time-varying (`Peak`) | 350 → 700 → 350 | 350 → 700 → 350 | 50 | 19 | 19 |

- **Arrivals.** The [arrival generator](../src/arrival_generator.py) samples exponential gaps independently for each road. At rate $q$ vehicles per hour, the mean gap is $3600/q$ seconds.
- **Discharge.** The [headway generator](../src/headway_generator.py) keeps the theoretical mean at 2 seconds. The coefficient of variation (CV) is the standard deviation divided by the mean. A CV of 0 gives constant 2-second headways. CVs of 0.15, 0.30 and 0.50 give lognormal headways with standard deviations of 0.30, 0.60 and 1.00 seconds.
- **Clearance.** Each switch includes 5 seconds of yellow and 1 second of all-red. No vehicle crosses during these 6 seconds.

## 3. Controller logic

### Webster

The nominal saturation flow is $3600/2 = 1800$ vehicles per hour of continuous green. For design rates $q_A$ and $q_B$, the sum of flow ratios is $Y=(q_A+q_B)/1800$. Two clearances give $L=12$ seconds per cycle.

$$
C_0 = \frac{1.5L+5}{1-Y}
$$

The implementation rounds the cycle up to a multiple of 5 seconds and splits the remaining green time in proportion to the design rates. It checks the 10-second minimum green and the 120-second cycle limit. Each scenario uses one fixed plan across all CVs.

### QR-1 and QR-2

The [QR engine](../src/queue_responsive_engine.py) checks both queues once per second during green.

1. Keep green for at least 10 seconds.
2. If the opposing queue is empty, keep green even beyond 60 seconds.
3. Otherwise, both variants request yellow when the active queue is empty or the green has lasted at least 60 seconds.
4. **QR-2** also requests yellow when the opposing queue is at least 1.5 times the active queue. **QR-1** has no queue-size comparison.

For example, after 20 seconds of green, 10 vehicles on green and 15 on red trigger a switch under QR-2. QR-1 continues. With 14 on red, both continue.

The final experiment explicitly selects `QR-1` and `QR-2`. The default `original` option retains the fixed two-vehicle gap for earlier sensitivity experiments. It is excluded from the 4,800 runs.

## 4. Time-varying demand

The CSV label `Peak` identifies one continuous hour. Each road has a rate of 350 veh/h for minutes 0–20, 700 for minutes 20–40 and 350 for minutes 40–60. The code shifts each block's arrival times to the correct part of the hour and gives each vehicle a unique ID. Queues and signal state carry over at both boundaries.

Webster uses the planned average of $(350+700+350)/3 = 466.67$ veh/h per road, rounded here for display. This gives a 50-second cycle with 19 seconds of green per road. The QR variants respond only to current queues and elapsed green. No controller sees future arrivals.

## 5. How it works

1. Start each one-hour simulation with empty queues and road A green. There is no warm-up period.
2. Generate arrivals once for each scenario and replication. Reuse them for all controllers and CVs.
3. At each CV, run [Webster](../src/simulation_engine.py) once and each QR variant once. Restart the headway streams with the same seeds for each controller. Different switching times can change how many draws each controller uses.
4. Process events in time order. Each road serves vehicles in arrival order. An arrival at an empty green queue can cross immediately if the required spacing has elapsed.
5. Count a departure exactly at green end before switching. Cancel a departure scheduled later, keep the vehicle queued and draw a fresh headway on its next green. Green never extends to complete a pending departure.
6. Stop at 3,600 seconds. Include all waiting accumulated by vehicles still in the queues.

For reproducibility, replication index $i$ starts at zero and uses seed $s=1000000+100i$. For block $b$ starting at zero, arrival seeds are $s+2b$ and $s+2b+1$. Headway seeds are $s+10$ and $s+11$. The CSV run number is $i+1$.

## 6. Experimental design

| Factor | Levels |
| --- | --- |
| Demand | Moderate, High, Asymmetric, Peak |
| Headway CV | 0.00, 0.15, 0.30, 0.50 |
| Matched replications | 100 per demand and CV |
| Controllers | Webster, QR-1, QR-2 |

The experiment contains $4 × 4 × 100 = 1600$ matched groups and $1600 × 3 = 4800$ simulations. Each group provides two paired comparisons sharing one Webster run. Match rows by `scenario`, `cv` and `run`. The same replication seeds are reused across CVs, so comparisons across CVs should retain the pairing.

## 7. Performance measures

### RQ1 — Performance

Let $T=3600$ seconds and let $N(t)$ be the total number of vehicles waiting on both roads.

$$
\mathrm{TTS}=\int_0^T N(t)\,dt
$$

For example, five waiting vehicles over ten seconds contribute 50 vehicle-seconds. A vehicle arriving at second 3,590 and still queued at the end contributes 10 vehicle-seconds.

| Per-run field | Calculation or meaning |
| --- | --- |
| `tts_vehicle_s` | Total time spent in the two queues, in vehicle-seconds |
| `average_queue` | TTS divided by 3,600, in vehicles |
| `delay_s_per_arrival` | TTS divided by arrivals, in seconds. Blank if there are no arrivals |
| `departures` | Vehicles crossing during the hour, including immediate crossings |
| `remaining` | Vehicles still waiting on both roads at the end |

The summary averages the per-run measures. Delay includes waiting observed through the horizon only. It does not predict the remaining wait after the hour.

### RQ2 — Relative performance

For each QR variant and run $r$, calculate $D_r=\mathrm{TTS}_{QR,r}-\mathrm{TTS}_{Webster,r}$. A negative difference favors QR. The reduction figure uses the opposite sign convention so a positive percentage means an improvement.

$$
\text{Reduction (\%)} = 100\frac{\overline{\mathrm{TTS}}_{Webster}-\overline{\mathrm{TTS}}_{QR}}{\overline{\mathrm{TTS}}_{Webster}}
$$

This is a ratio of group means. For TTS and paired differences, the [summary function](../src/replication_experiment.py) uses the sample standard deviation $s$ and the approximate 95% interval $\bar{x}\pm1.96s/\sqrt{100}$. For the paired interval, use the standard deviation of the 100 differences.

### RQ3 — Reliability

Count the runs with $D_r>0$ and divide by 100. A tie is recorded separately. The summary stores probabilities as fractions. The plot displays percentages. The 95% Wilson interval accounts for uncertainty even if all or none of the 100 runs are worse.

## 8. Outputs

From the repository root, run the following commands with Python 3.12 or later. Matplotlib is needed only for the [plotting script](../examples/plot_final_results.py).

```bash
python -m examples.final_comparison_demo
python -m pip install "matplotlib>=3.6"
python -m examples.plot_final_results
```

| Local output | Contents |
| --- | --- |
| `results/final_results.csv` | 4,800 rows of per-run measures and paired differences |
| `results/final_summary.csv` | 48 rows of means, standard deviations, intervals and risk estimates |
| `results/figures/` | Five 300 dpi PNGs and the five-page `traffic_signal_figures.pdf` |

The figures show TTS, observed delay, combined queue length, percentage reduction in TTS and the probability of higher TTS than Webster. Each contains four demand panels. Check the vertical scales before comparing panels. Repeating the experiment replaces both CSVs. To redraw the figures alone, use the last command.

**Worked example from the summary.** Under High demand at CV 0.30, the results from 100 matched runs were as follows. The comparison cells for Webster are blank in the CSV because it is the reference.

| Controller | Mean TTS (vehicle-seconds) | Mean difference from Webster | Worse runs | 95% Wilson interval |
| --- | ---: | ---: | ---: | ---: |
| Webster | 55,272.75 | — | — | — |
| QR-1 | 33,100.08 | −22,172.67 | 0/100 | 0–3.7% |
| QR-2 | 98,109.81 | +42,837.06 | 100/100 | 96.3–100% |

## 9. Verification

```bash
python -m unittest discover -s tests -v
python -m src.paired_controller_experiment
```

The existing 109 tests passed. The second command is a quick Moderate check with two replications per CV. Its results differ from the 100-run averages.

The following checks were also performed on the final CSVs.

- Each of the 48 summary groups contains 100 distinct run numbers.
- Each matched group has the same arrival count across controllers. For each run, arrivals equal departures plus remaining vehicles.
- Recalculating TTS means, queue lengths, observed delays, paired differences, risk estimates and confidence intervals from the raw rows reproduces the summary.

## 10. Limitations

- The model uses two unbounded queues and synthetic demand. It does not model spillback or provide field-calibrated forecasts.
- The QR variants were explored after the pilot. The 50% threshold is a design choice. The results do not establish an optimal threshold.
- Each interval applies to one condition. Establishing a change between CV levels requires a direct comparison across those levels.
- The Peak results cover the whole hour. They do not measure the time needed for queues to recover after the peak.
