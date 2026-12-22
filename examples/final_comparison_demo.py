"""Run from the project root: python -m examples.final_comparison_demo"""

from math import sqrt
from statistics import mean

from src.paired_controller_experiment import (
    run_three_controllers, summarize_paired_comparison
)
from src.replication_experiment import CV_VALUES, HORIZON, summarize


RUNS = 100
SCENARIOS = ["Moderate", "High", "Asymmetric", "Peak"]


def show_performance(name, rows):
    """Print one controller's results for a single CV."""
    # Both QR models use the same Webster result for each run.
    key = "webster" if name == "Webster" else "qr"
    times = []
    delays = []
    departures = []
    remaining = []

    for row in rows:
        arrivals = row[key + "_arrivals"]
        exits = row[key + "_departures"]
        waiting = row[key + "_waiting"]
        tts = row[key + "_tts"]

        if arrivals != exits + waiting:
            raise ValueError("Vehicle counts do not match")

        times.append(tts)
        departures.append(exits)
        remaining.append(waiting)

        # Count waiting up to the end of the hour, even for cars still in line.
        if arrivals > 0:
            delays.append(tts / arrivals)

    stats = summarize(times)
    # TTS is the area under the combined queue length over time.
    average_queue = stats["mean"] / HORIZON
    average_delay = f"{mean(delays):.2f}" if delays else "N/A"
    print(f"{name:<8} {stats['mean']:10.2f} {stats['sd']:9.2f} "
          f"[{stats['ci_low']:10.2f}, {stats['ci_high']:10.2f}] "
          f"{average_delay:>8} {average_queue:8.2f} "
          f"{mean(departures):8.2f} {mean(remaining):8.2f}")


def risk_interval(worse, runs):
    """Wilson 95% interval for the chance that QR has higher TTS."""
    # This also works when QR loses zero times or every time.
    z = 1.96
    p = worse / runs
    center = p + z**2 / (2 * runs)
    margin = z * sqrt(p * (1 - p) / runs + z**2 / (4 * runs**2))
    scale = 1 + z**2 / runs
    # Keep the endpoints exact when the observed risk is 0% or 100%.
    low = 0.0 if worse == 0 else (center - margin) / scale
    high = 1.0 if worse == runs else (center + margin) / scale
    return low, high


def show_comparison(model, rows, cv):
    # Compare runs in pairs because the same cars arrive in each run.
    stats = summarize_paired_comparison(rows, cv)
    worse = stats["qr_worse_count"]
    runs = stats["runs"]
    low, high = risk_interval(worse, runs)
    print(f"{model} minus Webster: {stats['mean_difference']:.2f} "
          f"95% CI [{stats['ci_low']:.2f}, {stats['ci_high']:.2f}] | "
          f"Worse: {worse}/{runs} ({worse / runs:.1%}) "
          f"95% CI [{low:.1%}, {high:.1%}]")


def main():
    print(f"{RUNS} matched hours per CV. Peak = time-varying demand.")
    print("TTS in vehicle-seconds. SD and 95% CI refer to TTS and its mean.")
    print("Delay = seconds observed per arrival. Queue = both roads combined.")
    print("Exits = vehicles per hour. Left = vehicles still waiting at the end.")
    print("Negative differences favor QR. Ties do not count as worse.")

    for scenario in SCENARIOS:
        print(f"\nRunning {scenario}...", flush=True)
        results = run_three_controllers(RUNS, scenario)
        for cv in CV_VALUES:
            first = [r for r in results["QR-1"] if r["cv"] == cv]
            second = [r for r in results["QR-2"] if r["cv"] == cv]
            if len(first) != RUNS or len(second) != RUNS:
                raise ValueError("Missing simulation results")

            print(f"\n{scenario} | CV = {cv:.2f}")
            print("Model      Mean TTS        SD        95% CI for mean      Delay    Queue    Exits     Left")
            show_performance("Webster", first)
            show_performance("QR-1", first)
            show_performance("QR-2", second)
            show_comparison("QR-1", first, cv)
            show_comparison("QR-2", second, cv)

    total = len(SCENARIOS) * len(CV_VALUES) * RUNS * 3
    print(f"\nCompleted {total} simulations.")


if __name__ == "__main__":
    main()
