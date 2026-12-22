# Sensitivity analysis of the switching rule

## Objective

How much does waiting change if a difference of two vehicles can end a green? The main study compares Webster, QR-1 and QR-2. The original two-car rule appears only in these supplementary experiments.

## Inputs and sources

Both scripts use the [same traffic profiles and headway settings](../README.md#experimental-design) as the main experiment. Each demand profile and CV has 100 matched one-hour replications. The scripts reuse the same seeds, so these runs do not add independent observations to the 4,800 primary simulations.

| CSV label | Rule after 10 seconds with traffic waiting on the other road |
| --- | --- |
| Webster | Fixed schedule independent of queues |
| QR | Original rule. Switch when the opposing queue has at least two more vehicles. |
| Check | QR-1. No queue difference triggers a switch. |
| Relative | QR-2. Switch when the opposing queue is at least 1.5 times the active queue. |

All three responsive policies also switch when the active queue clears or green reaches 60 seconds, provided someone is waiting on the opposite road. With 100 active and 102 opposing vehicles at 20 seconds, only the original rule requests a switch.

## How it works

1. [Stage 16](../stage16/run.py) runs Webster, QR and Check on matched arrivals. It compares each responsive policy with Webster.
2. [Stage 17](../stage17/run.py) repeats the comparison with Relative added. It records switch requests and completed green durations.
3. For each baseline row in Stage 17, subtract that policy's TTS from Relative TTS within each run. A negative difference favors Relative. The Relative row leaves self-comparisons blank.

## Outputs

- [Stage 16 summary](../stage16/summary.csv) has 48 rows. Its delay column covers vehicles that exited. The main study uses observed waiting per arrival, including unfinished waits.
- [Stage 17 summary](../stage17/summary.csv) has 64 rows. Mean TTS includes unfinished waits up to the hour. Green durations pool completed greens. The last unfinished phase is excluded. A green lasting at least 60 seconds does not identify why it ended.

For Table 5 of the paper, select High demand and CV 0.30 in Stage 17.

| Policy | Requests per hour | Mean green (s) | Greens ≥ 60 s | Mean TTS (vehicle-seconds) |
| --- | ---: | ---: | ---: | ---: |
| QR (original) | 191.45 | 12.79 | 0.00% | 457,437 |
| Check (QR-1) | 118.11 | 24.36 | 2.90% | 33,100 |
| Relative (QR-2) | 128.62 | 21.91 | 0.14% | 98,110 |

Frequent switching leaves less green time because each change includes six seconds of clearance. This is a possible explanation for the high waiting time of the original rule. The experiment does not establish an optimal threshold.

## Verification

Run these commands from the project root with Python 3.12 or later.

```bash
python -m unittest discover -s tests
python -m stage16.run
python -m stage17.run
```

Each script writes its own rerun.csv beside its archived summary.csv. Compare the two files in each directory. For a cross-check, the mean TTS values for Webster, Check and Relative in Stage 17 should agree with Webster, QR-1 and QR-2 in the [main summary](../results/final_summary.csv) to six decimal places. The historical summaries retain the original policy names and values from [revision 31f00b6](https://github.com/arefetaati/Traffic-Signal-Control-DES/tree/31f00b6c9401625860e4fe7a1772151cb5200b39).
