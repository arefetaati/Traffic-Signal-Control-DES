"""Run python -m examples.statistical_analysis from the project root."""

import csv
from itertools import combinations
from pathlib import Path

# Install the analysis packages with python -m pip install numpy scipy
import numpy as np
from scipy.stats import binomtest, t, ttest_rel


DATA = Path(__file__).resolve().parents[1] / "results" / "final_results.csv"
SCENARIOS = ["Moderate", "High", "Asymmetric", "Peak"]
QR_MODELS = ["QR-1", "QR-2"]
MODELS = ["Webster"] + QR_MODELS
CVS = [0.00, 0.15, 0.30, 0.50]
RUNS = 100
ALPHA = 0.05
TTS = "tts_vehicle_s"
METRICS = [TTS, "delay_s_per_arrival", "departures"]


def read_results(path):
    """Match by run number so that CSV row order does not matter."""
    data = {}
    arrivals = {}
    with path.open(encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            scenario = row["scenario"]
            run = int(row["run"])
            key = (scenario, row["controller"], float(row["cv"]), run)
            if key in data:
                raise ValueError(f"Duplicate row: {key}")
            pair = (scenario, run)
            if pair in arrivals and arrivals[pair] != row["arrivals"]:
                raise ValueError(f"Arrival counts differ for {pair}")
            arrivals[pair] = row["arrivals"]
            data[key] = row

    # Each array holds runs 1 to 100 for one condition and one metric.
    samples = {}
    for scenario in SCENARIOS:
        for model in MODELS:
            for cv in CVS:
                rows = []
                for run in range(1, RUNS + 1):
                    key = (scenario, model, cv, run)
                    if key not in data:
                        raise ValueError(f"Missing row: {key}")
                    rows.append(data[key])
                for metric in METRICS:
                    values = np.array([float(row[metric]) for row in rows])
                    if not np.isfinite(values).all():
                        raise ValueError(f"Invalid value in {metric}")
                    samples[scenario, model, cv, metric] = values
    if len(data) != len(SCENARIOS) * len(MODELS) * len(CVS) * RUNS:
        raise ValueError("Unexpected rows in final_results.csv")
    return samples


def adjusted_p(p, comparisons):
    # Bonferroni adjusts for all comparisons in one research question.
    return min(p * comparisons, 1.0)


def rq1(samples):
    """How much did each measure change from CV 0 to CV 0.50?"""
    tests = len(SCENARIOS) * len(MODELS) * len(METRICS)
    print(f"\nRQ1 | CV 0.50 minus CV 0.00 | {tests} paired t-tests")
    print("Scenario    Model    Measure                 Change    Adjusted interval       p         p_adj")
    for scenario in SCENARIOS:
        for model in MODELS:
            for metric in METRICS:
                start = samples[scenario, model, 0.0, metric]
                end = samples[scenario, model, 0.5, metric]
                # Subtract within each matched run before comparing means.
                test = ttest_rel(end, start)
                low, high = test.confidence_interval(confidence_level=1 - ALPHA / tests)
                change = np.mean(end - start)
                p = test.pvalue
                print(f"{scenario:11} {model:8} {metric:20} {change:9.3f} "
                      f"[{low:9.3f}, {high:9.3f}] {p:9.4g} {adjusted_p(p, tests):9.4g}")


def show_queue_change(samples):
    # Mean queue equals TTS divided by the 3,600-second horizon.
    # Its statistical test would duplicate the TTS test.
    print("\nRQ1 | Change in average combined queue (vehicles)")
    for scenario in SCENARIOS:
        for model in MODELS:
            start = samples[scenario, model, 0.0, TTS]
            end = samples[scenario, model, 0.5, TTS]
            print(f"{scenario:11} {model:8} {np.mean(end - start) / 3600:8.3f}")


def reduction(webster, qr):
    # Positive values mean QR reduced the average waiting time.
    return 100 * (1 - np.mean(qr) / np.mean(webster))


def change_in_reduction(samples, scenario, model):
    """Return the endpoint change and 100 estimates with one run left out."""
    w0 = samples[scenario, "Webster", 0.0, TTS]
    w5 = samples[scenario, "Webster", 0.5, TTS]
    q0 = samples[scenario, model, 0.0, TTS]
    q5 = samples[scenario, model, 0.5, TTS]
    change = reduction(w5, q5) - reduction(w0, q0)

    estimates = []
    for i in range(RUNS):
        # Remove the same run from both controllers and both CV levels.
        start = reduction(np.delete(w0, i), np.delete(q0, i))
        end = reduction(np.delete(w5, i), np.delete(q5, i))
        estimates.append(end - start)
    return change, np.array(estimates)


def show_jackknife(label, change, estimates, tests):
    # The spread of the leave-one-out estimates measures uncertainty.
    n = len(estimates)
    deviations = estimates - np.mean(estimates)
    se = np.sqrt((n - 1) / n * np.sum(deviations ** 2))
    critical = t.ppf(1 - ALPHA / (2 * tests), df=n - 1)
    low = change - critical * se
    high = change + critical * se
    result = "significant" if low > 0 or high < 0 else "inconclusive"
    print(f"{label:27} {change:8.3f}  [{low:8.3f}, {high:8.3f}]  {result}")


def rq2(samples):
    """Does the change in QR advantage depend on demand?"""
    pairs = list(combinations(SCENARIOS, 2))
    tests = len(QR_MODELS) * (len(SCENARIOS) + len(pairs))
    print(f"\nRQ2 | {tests} jackknife intervals | changes in percentage points")
    for model in QR_MODELS:
        print(f"\n{model} | TTS reduction vs Webster (%)")
        print("Scenario       CV 0.00   CV 0.15   CV 0.30   CV 0.50")
        changes = {}
        estimates = {}
        for scenario in SCENARIOS:
            print(f"{scenario:12}", end="")
            for cv in CVS:
                webster = samples[scenario, "Webster", cv, TTS]
                qr = samples[scenario, model, cv, TTS]
                print(f"{reduction(webster, qr):10.2f}", end="")
            print()
            changes[scenario], estimates[scenario] = change_in_reduction(samples, scenario, model)

        print("CV 0.50 minus CV 0.00         Change    Adjusted interval")
        for scenario in SCENARIOS:
            show_jackknife(scenario, changes[scenario], estimates[scenario], tests)

        print("Difference between changes (first scenario minus second)")
        for a, b in pairs:
            # The same index is left out in both scenarios.
            show_jackknife(f"{a} - {b}", changes[a] - changes[b],
                           estimates[a] - estimates[b], tests)


def rq3(samples):
    """Compare paired worse-than-Webster outcomes at every pair of CVs."""
    pairs = list(combinations(CVS, 2))
    tests = len(QR_MODELS) * len(SCENARIOS) * len(pairs)
    print(f"\nRQ3 | Exact McNemar test | {tests} planned comparisons")
    for scenario in SCENARIOS:
        for model in QR_MODELS:
            print(f"\n{scenario} | {model} | fraction worse than Webster")
            worse = {}
            for cv in CVS:
                qr = samples[scenario, model, cv, TTS]
                webster = samples[scenario, "Webster", cv, TTS]
                worse[cv] = qr > webster
                print(f"CV {cv:.2f}: {np.mean(worse[cv]):.0%}   ", end="")
            print("\nCV pair       Became worse    Stopped being worse    p          p_adj")
            for a, b in pairs:
                # Only runs that changed category inform this test.
                became = np.count_nonzero(~worse[a] & worse[b])
                stopped = np.count_nonzero(worse[a] & ~worse[b])
                total = became + stopped
                print(f"{a:.2f} to {b:.2f} {became:10} {stopped:21}    ", end="")
                if total == 0:
                    print("No discordant pairs")
                else:
                    p = binomtest(became, total, p=0.5).pvalue
                    print(f"{p:<10.5g} {adjusted_p(p, tests):.5g}")


if __name__ == "__main__":
    samples = read_results(DATA)
    print("Bonferroni correction within each RQ, family alpha = 0.05")
    rq1(samples)
    show_queue_change(samples)
    rq2(samples)
    rq3(samples)
