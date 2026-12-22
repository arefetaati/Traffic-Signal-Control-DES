# Stage 17 · Relative queue threshold

## Objective

Does requiring 50% more vehicles on the opposing road prevent frequent switches while still ending greens before 60 seconds? This is an exploratory threshold chosen after Stage 16. We did not optimize it.

## Inputs and sources

[Stage 16](16_results.md) defines the synthetic arrivals, four demand profiles, four headway CVs, fixed plans and 100 matched one-hour runs per cell. The same seeds reproduce the previous comparison. These are repeated analyses of the same traffic samples.

## How it works

1. Keep the default QR policy unchanged. Enable the new rule with `QueueResponsivePlan(use_relative_rule=True)`.
2. Check every second. Wait for at least 10 seconds of green and at least one vehicle on the red approach.
3. Request yellow if the active queue is empty, the opposing queue is at least 1.5 times the active queue, or green has lasted at least 60 seconds. With 10 active and 15 opposing, switch. With 100 active and 102 opposing, continue before 60 seconds. With 1 active and 2 opposing, even a one-car gap qualifies.
4. Allow five seconds of yellow and one second of all-red. A green can exceed 60 seconds when the opposing queue stays empty. A departure exactly at green end still counts.

## Outputs

[Summary](../stage17/summary.csv) reports mean total queue time (vehicle-seconds) including unfinished waits. QR uses the two-car gap. Check removes that trigger. Relative uses 50%. Each baseline row compares Relative minus that baseline within matched runs. Negative favors Relative. Intervals are pointwise approximate 95% intervals for paired means and Wilson intervals for the fraction of runs with higher Relative waiting. The Relative row leaves self-comparisons blank.

Switches count requests per hour. Duration statistics pool completed greens across runs, excluding any unfinished last green. The 60-second percentage includes longer greens and does not identify the cause of a switch. Webster has no QR requests, so its timing columns are blank.

## Verification

Run from the repository root.

```bash
python -m unittest discover -s tests
python -m stage17.run
```

The second command writes a separate stage17/rerun.csv. All 124 tests passed, including nine new tests for the threshold, signal decisions, configuration and paired arithmetic.

All 48 earlier mean TTS values matched Stage 16 to six decimal places. The 6,400 controller runs represent 16 conditions with 100 matched groups of four policies each.

## Findings

At every CV, Relative improved mean waiting over QR in High and Peak, but increased it in Moderate and Asymmetric. It beat Webster on average except in High. Check had the lowest mean TTS in all 16 conditions.

In High at CV 0.30, QR requested 191.45 switches per hour versus 128.62 for Relative. Relative reduced mean TTS from 457,437 to 98,110 vehicle-seconds. Webster reached 55,273 and Check reached 33,100. Only 0.14% of completed Relative greens and 2.90% of Check greens lasted at least 60 seconds.

Across CVs in High, Check reached 60 seconds or longer in 1.84–3.48% of completed greens. In Asymmetric this was 0.57–0.62%. Persistent queues on both approaches would force 60-second switches, but these simulated loads rarely produced such long greens. Keep the original policy as the research baseline and report both alternatives as sensitivity checks. The results do not establish an optimal threshold or field performance.
