# Stage 14 — Shared Inclusive Green-End Rule for Webster and QR

## Objective

Make the **main comparison** use the same rule for both controllers at the end of green. The user selected the following common convention:

1. Departures completed **before** the end of green are allowed.
2. Departures completed **at exactly** the end of green are also allowed (**inclusive**).
3. Departures scheduled **after** the end of green are canceled.
4. Cars still queued must use a **fresh headway** on the next green (**restart**, never resume).
5. Green is **not extended** just to finish a departure scheduled for a later time.

This changes the QR model from its exploratory Stage 11–13 "finish a pending departure" rule. The change is deliberate and must be disclosed alongside the earlier results.

## Inputs and sources

- Existing `FixedTimeDES` with `allow_departure_at_green_end=True` for Webster.
- Revised `QueueResponsiveDES` with immediate green termination at its chosen check time.
- Moderate Poisson demand of 350 vehicles/hour per approach, 3600-second runs, 30 replications per CV, four CV levels (0, 0.15, 0.30, 0.50).
- Headways maintain theoretical mean 2 seconds and use separate seeded generators for both controllers.
- The Webster plan remains demand-designed and fixed; the QR controller still checks queues each second after its minimum-green threshold.

**A practical distinction:** the physical yellow/all-red clearance remains in the model after green ends; a vehicle whose departure from the modeled stop line would occur later must wait for a future green. The model does not represent movement of a vehicle that has already entered the intersection.

## How It Works

### Webster
The original fixed-time simulator's strict option and original diagnostic tests are preserved. **Only the paired comparison explicitly selects inclusive** by passing `allow_departure_at_green_end=True`. At the same timestamp, the scheduled departure occurs before the signal transition.

### Queue-Responsive
At a green-phase decision tick, already-due departures are processed first; then the controller evaluates its switching conditions. If switching is requested, the phase changes to yellow **at that decision timestamp**. It does not wait for a later departure.

A `version` value invalidates departure events previously scheduled for later times; these stale events are safely ignored without accidentally removing a car from its queue. When the approach next receives green, any waiting vehicle starts with a new sampled headway.

Event ordering for QR is `departure -> signal -> check -> arrival` on exact timestamp ties. The controller only makes a new switching decision at its regular check times. A car arriving exactly at a check timestamp is incorporated at the following check; document this discrete observation convention for eventual sensitivity analysis.

## Outputs — hand-checkable cases

| Case | Expected behavior |
| --- | --- |
| Webster: cars A1,A2 at 12 s, headway 2 s, A green ends 14 s | A2 exits at **14 s** (inclusive); TTS = **2** |
| Webster: same cars, headway 3 s | A2 would exit at 15 s; canceled and exits at **43 s** on a later green |
| QR: A1,A2 at 8 s and B1 at 1 s, headway 2 s | A2 exits at **10 s**, immediately before A yellow starts at **10 s** |
| QR: A1,A2 at 9 s and B1,B2,B3 at 1 s, headway 2 s | A2's scheduled exit at 11 s is canceled; A yellow at **10 s**; A2 departs at **34 s** |
| QR: continuous A backlog; B demand waiting, max threshold 60 s | A yellow begins at **60 s**, not 62 s |

Run the worked examples and updated matched pilot from the repository root:

```bash
python -m examples.shared_green_end_demo
```

The old Stage 13 paired numerical results are retained as a **historical pilot with different green-end assumptions**; they are **not applicable to this new shared-rule run**.

### User-executed Stage 14 paired pilot results

The user provided the PyCharm console output for **30 replications per CV** with the agreed shared rule. TTS is measured in vehicle-seconds. Confidence intervals are the existing approximate 95% intervals of the **mean paired difference** (QR - Webster).

| CV | Mean Webster TTS | Mean QR TTS | Mean difference | Approx. 95% CI | QR worse |
| --- | ---: | ---: | ---: | --- | --- |
| 0.00 | 9275.56 | 7789.30 | -1486.27 | [-1706.63, -1265.90] | 0 / 30 |
| 0.15 | 9693.03 | 7991.08 | -1701.95 | [-1952.18, -1451.72] | 0 / 30 |
| 0.30 | 9763.29 | 7954.72 | -1808.57 | [-2032.52, -1584.62] | 0 / 30 |
| 0.50 | 10105.20 | 8061.36 | -2043.84 | [-2232.70, -1854.98] | 0 / 30 |

QR mean TTS is lower by approximately **16.0%, 17.6%, 18.5%, and 20.2%** across these four pilot settings. The reported intervals for the mean paired difference are fully negative in the synthetic moderate scenario. **Do not interpret the observed 0/30 QR-worse counts as a true probability of zero.** The complete methodological comparison still needs additional demand scenarios and sensitivity/validation work.

## Verification

Seven new focused tests are included in [`tests/test_shared_green_end_rule.py`](../tests/test_shared_green_end_rule.py), covering exact boundary exits, canceled later departures, restarting headways, no green extension, no stop-line exit during yellow or red, and TTS/vehicle conservation.

The earlier eight QR tests were updated where they depended on the superseded non-preemptive convention; existing strict-mode fixed-time tests and the Stage 9–10 sensitivity experiments remain intact. The Stage 13 paired test was updated to check its **new inclusive** baseline instead of comparing against the old strict Webster number.

Run:

```bash
python -m unittest tests.test_shared_green_end_rule -v
python -m unittest tests.test_queue_responsive_engine -v
python -m unittest tests.test_paired_controller_experiment -v
python -m unittest discover -s tests -v
```

Stage 14 adds seven tests to the previous 89, for **96 defined test methods**. The user confirmed in PyCharm that **all 96 tests passed (Ran 96 tests; OK)**. The demonstration's later-departure example initially included only one opposing car, which did not satisfy the two-vehicle queue-difference trigger. Its fixture was corrected to include three B vehicles, matching the hand-checked 10-second switch and 34-second A2 exit.

## Limitations and next steps

- The common inclusive rule improves internal consistency but does not prove field realism or perfectly identical effective discharge behavior between separately implemented engines.
- The two controllers may consume different sequences of randomized headways even with matching seeds.
- Webster has fixed, predeclared green durations; QR chooses its end dynamically, yet neither policy allows a future exit to extend a chosen green.
- The previously collected Stage 13 results remain evidence about the *old* model, not final evidence about performance under shared rules.
- After verifying all tests, inspect the **new** 30-run paired output and update the English/Persian report with the new values before moving to high/asymmetric scenarios.
