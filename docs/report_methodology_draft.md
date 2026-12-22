# Simulation methodology

Impact of Discharge-Headway Variability on the Performance and Reliability of Queue-Responsive Traffic Signal Control: A Discrete-Event Simulation Study

## 1. Study design

We studied how discharge-headway variability affects performance and reliability at an isolated signalized intersection. We kept the mean headway at 2 seconds and compared two queue-responsive variants, QR-1 and QR-2, separately with the same Webster fixed-time plan. The [three research questions](../README.md#research-questions) remain unchanged.

Each simulation started with empty queues and a green light on road A. We observed the entire 3,600-second run without a warm-up period. The design included 4 demand profiles, 4 coefficients of variation (CVs), 100 replications per combination and 3 controllers. This produced 1,600 matched groups, 4,800 simulations and 48 controller-specific summaries.

## 2. Intersection and event sequence

The Python discrete-event model represents vehicles as individual entities on two conflicting approaches, A and B. Each road has an unbounded point queue served in arrival order. The event list tracks arrivals, departures, signal changes and QR decisions. The state includes the queues, current phase, elapsed green and pending departures.

After each green, the signal displays yellow for 5 seconds and all-red for 1 second. No vehicle crosses during clearance. A vehicle arriving at an empty green queue may cross immediately if the required spacing has elapsed. A queue waiting through red starts discharging after a fresh headway, with no additional start-up penalty.

All three controllers count departures exactly at green end before changing phase. A later scheduled departure is cancelled. The vehicle keeps its place and receives a new headway at the next green. The controller never extends green solely to complete a pending departure.

## 3. Demand and discharge headways

We generated independent Poisson arrivals on the two roads. For an hourly rate $q$, the mean exponential interarrival time is $3600/q$ seconds. The table gives assumed demand rates and the resulting fixed timings. Displayed green times are rounded to two decimal places where needed.

| Demand | A (veh/h) | B (veh/h) | Cycle (s) | Green A (s) | Green B (s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Moderate | 350 | 350 | 40 | 14 | 14 |
| High | 700 | 700 | 105 | 46.5 | 46.5 |
| Asymmetric | 650 | 250 | 50 | 27.44 | 10.56 |
| Time-varying (Peak) | 350 / 700 / 350 | 350 / 700 / 350 | 50 | 19 | 19 |

In Peak, rates change at minutes 20 and 40. Queues and signal state carry over between blocks. Webster uses the planned hourly average of 466.67 vehicles per road, rounded here for display. No controller sees future arrivals.

For headway $H$, $CV=SD(H)/E(H)$. At CV 0.00 every headway is 2 seconds. At CVs 0.15, 0.30 and 0.50, lognormal headways have standard deviations of 0.30, 0.60 and 1.00 seconds, respectively. The [generator](../src/headway_generator.py) uses the following log-scale parameters.

$$
\sigma_{\log}^2=\ln(1+CV^2),\qquad \mu_{\log}=\ln(2)-\frac{\sigma_{\log}^2}{2}
$$

## 4. Signal control

**Webster.** The [fixed plan](../src/webster_controller.py) assumes a nominal saturation flow of 1,800 vehicles per hour of continuous green on each road. Two clearances give 12 seconds of lost time per cycle. The cycle is rounded up to a multiple of 5 seconds, then the available green is split in proportion to the design flows. The same plan applies at all CVs within a scenario.

$$
Y=\frac{q_A+q_B}{1800},\qquad L=12,\qquad C_0=\frac{1.5L+5}{1-Y}
$$

**QR-1 and QR-2.** The [controller](../src/queue_responsive_engine.py) checks both queues every second. Both variants require at least 10 seconds of green and at least one vehicle waiting on the opposing road. Once these conditions hold, both switch if the active queue is empty or green has lasted 60 seconds or more. Green can exceed 60 seconds while the opposing queue is empty.

Only QR-2 adds the following trigger. For example, after 20 seconds with 10 vehicles on green and 15 on red, QR-2 requests yellow while QR-1 continues.

$$
Q_{\mathrm{opposing}}\geq 1.5\,Q_{\mathrm{active}}
$$

## 5. Matched replications

For each [replication](../src/paired_controller_experiment.py), we generated arrivals once per scenario and reused them across controllers and CVs. Each controller started fresh headway streams with the same seeds. Changes in green duration can change the number of samples consumed, so individual vehicles need not receive identical headways.

The replication index $i$ and block index $b$ start at zero. With $s=1000000+100i$, the arrival seeds are $s+2b$ and $s+2b+1$. The headway seeds are $s+10$ and $s+11$. Each matched group uses one Webster run for both comparisons. The CSV run number is $i+1$.

## 6. Outcomes and statistical analysis

**RQ1.** Total time spent (TTS) measures waiting in the modeled queues in vehicle-seconds. Let $N(t)$ be the combined queue length, $T=3600$ seconds and $A$ the total number of arrivals on both roads. For each run, we calculated TTS, time-average queue length and observed delay per arrival.

$$
\mathrm{TTS}=\int_0^T N(t)\,dt,\qquad \bar Q=\frac{\mathrm{TTS}}{T},\qquad \bar d=\frac{\mathrm{TTS}}{A}\quad(A>0)
$$

A vehicle arriving at second 3,590 and still waiting at the end contributes 10 vehicle-seconds. We averaged the per-run delays over runs with arrivals. Throughput counts departures during the hour. The residual queue counts vehicles still waiting on both roads.

**RQ2.** For each QR variant, we subtracted the matched Webster TTS in run $r$. Negative differences favor QR. A positive percentage reduction also favors QR. The percentage uses the two group means.

$$
D_r=\mathrm{TTS}_{QR,r}-\mathrm{TTS}_{W,r},\qquad R=100\frac{\overline{\mathrm{TTS}}_W-\overline{\mathrm{TTS}}_{QR}}{\overline{\mathrm{TTS}}_W}
$$

For mean TTS and mean paired differences, we used approximate 95% intervals with $n=100$. For a paired comparison, $s_x$ is the sample standard deviation of the differences. The intervals apply to individual conditions. Inference about changes across CV levels requires a direct comparison preserving the matched replication indices.

$$
\bar x\pm1.96\frac{s_x}{\sqrt n}
$$

**RQ3.** We estimated the probability that QR accumulates more waiting than Webster within one hour. Ties do not count as worse. We used 95% Wilson intervals with $z=1.96$. For 0 worse outcomes in 100 runs, the interval is approximately 0% to 3.7%.

$$
\hat p=\frac{1}{n}\sum_{r=1}^n\mathbf{1}(D_r>0)
$$

$$
\frac{\hat p+z^2/(2n)\ \pm\ z\sqrt{\hat p(1-\hat p)/n+z^2/(4n^2)}}{1+z^2/n}
$$

## 7. Verification and reproducibility

All 109 existing tests passed. Checks included event ordering, queue discipline, discharge spacing, boundary cases and vehicle conservation. In the final output, each run satisfied arrivals = departures + remaining vehicles. We recomputed the 48 summaries from the 4,800 individual rows, including the paired differences and risk estimates.

Run the following commands from the repository root. The [experiment](../examples/final_comparison_demo.py) writes the two CSVs below. The [plotting script](../examples/plot_final_results.py) reads the summary and creates five figures and a combined PDF. See the [experiment guide](16_final_comparison.md) for field definitions.

```bash
python -m unittest discover -s tests -v
python -m examples.final_comparison_demo
python -m pip install "matplotlib>=3.6"
python -m examples.plot_final_results
```

- `results/final_results.csv`
- `results/final_summary.csv`
- `results/figures/traffic_signal_figures.pdf`

## 8. Scope and limitations

Demand rates and controller settings are synthetic. The model has no finite road storage or spillback. The one-hour results include the empty start and do not measure recovery time separately. The two QR variants were explored after reviewing the pilot. The 50% threshold was a design choice. The experiments establish neither its optimality nor performance at a real intersection.

## Appendix — Pilot studies and sensitivity

Early fixed-time checks used two preset 14-second greens. These coincided with the later Moderate Webster plan. We also examined estimate stability with 30, 100 and 200 replications. The following historical results use the original two-vehicle gap, 30 one-hour runs per CV and mean TTS in vehicle-seconds. They are excluded from the final estimates.

**Stage 13.** Under Moderate demand, Webster excluded exact green-end ties and QR could finish a scheduled departure before yellow. This difference limits interpretation of the pilot.

| CV | Webster mean TTS | Original QR mean TTS | Mean D | 95% CI for mean D | QR worse out of 30 |
| --- | ---: | ---: | ---: | --- | ---: |
| 0.00 | 10294.51 | 7603.22 | -2691.30 | [-3014.47, -2368.13] | 0 |
| 0.15 | 9693.03 | 7646.76 | -2046.27 | [-2282.81, -1809.73] | 0 |
| 0.30 | 9763.29 | 7665.87 | -2097.42 | [-2308.67, -1886.16] | 0 |
| 0.50 | 10105.20 | 7738.36 | -2366.84 | [-2568.05, -2165.62] | 0 |

**Stage 14.** The shared inclusive rule replaced both earlier conventions. The 96 tests at this stage passed. The results below use Moderate demand.

| CV | Webster mean TTS | Original QR mean TTS | Mean D | 95% CI for mean D | QR worse out of 30 |
| --- | ---: | ---: | ---: | --- | ---: |
| 0.00 | 9275.56 | 7789.30 | -1486.27 | [-1706.63, -1265.90] | 0 |
| 0.15 | 9693.03 | 7991.08 | -1701.95 | [-1952.18, -1451.72] | 0 |
| 0.30 | 9763.29 | 7954.72 | -1808.57 | [-2032.52, -1584.62] | 0 |
| 0.50 | 10105.20 | 8061.36 | -2043.84 | [-2232.70, -1854.98] | 0 |

**Stage 15.** The shared rule was also applied to High and Asymmetric demand. Frequent switching and accumulated clearance time were investigated as possible explanations for the high-demand result. The Asymmetric count at CV 0.15 was verified by rerunning the original pilot.

**High demand**

| CV | Webster mean TTS | Original QR mean TTS | Mean D | 95% CI for mean D | QR worse out of 30 |
| --- | ---: | ---: | ---: | --- | ---: |
| 0.00 | 52513.47 | 363954.79 | +311441.32 | [292998.97, 329883.68] | 30 |
| 0.15 | 54828.34 | 471352.33 | +416523.99 | [396892.16, 436155.82] | 30 |
| 0.30 | 55379.83 | 464374.90 | +408995.07 | [386596.60, 431393.54] | 30 |
| 0.50 | 56862.88 | 425753.72 | +368890.84 | [346228.32, 391553.36] | 30 |

**Asymmetric demand**

| CV | Webster mean TTS | Original QR mean TTS | Mean D | 95% CI for mean D | QR worse out of 30 |
| --- | ---: | ---: | ---: | --- | ---: |
| 0.00 | 13509.57 | 11559.90 | -1949.67 | [-2273.24, -1626.11] | 0 |
| 0.15 | 13910.80 | 11908.88 | -2001.92 | [-2408.12, -1595.73] | 1 |
| 0.30 | 14237.38 | 12048.74 | -2188.64 | [-2631.46, -1745.82] | 0 |
| 0.50 | 14651.98 | 12347.10 | -2304.88 | [-2787.72, -1822.05] | 0 |
