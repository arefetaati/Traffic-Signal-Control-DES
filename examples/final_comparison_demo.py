"""Run from the project root: python -m examples.final_comparison_demo"""

import csv
from math import sqrt
from pathlib import Path
from statistics import mean

from src.paired_controller_experiment import (
    run_three_controllers, summarize_paired_comparison
)
from src.replication_experiment import CV_VALUES, HORIZON, summarize


RUNS = 100
SCENARIOS = ["Moderate", "High", "Asymmetric", "Peak"]


def show_performance(name, rows, all_runs):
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
        delay = tts / arrivals if arrivals else None
        if delay is not None:
            delays.append(delay)

        # The same scenario, CV and run number identify a matched group.
        all_runs.append({
            "scenario": row["scenario"],
            "cv": row["cv"],
            "run": row["run"],
            "controller": name,
            "arrivals": arrivals,
            "departures": exits,
            "remaining": waiting,
            "tts_vehicle_s": tts,
            "delay_s_per_arrival": delay,
            "average_queue": tts / HORIZON,
            "tts_minus_webster": row["difference"] if key == "qr" else None,
        })

    stats = summarize(times)
    # TTS is the area under the combined queue length over time.
    average_queue = stats["mean"] / HORIZON
    average_delay = f"{mean(delays):.2f}" if delays else "N/A"
    print(f"{name:<8} {stats['mean']:10.2f} {stats['sd']:9.2f} "
          f"[{stats['ci_low']:10.2f}, {stats['ci_high']:10.2f}] "
          f"{average_delay:>8} {average_queue:8.2f} "
          f"{mean(departures):8.2f} {mean(remaining):8.2f}")

    # Keep full precision in the CSV. Only the screen output is rounded.
    return {
        "scenario": rows[0]["scenario"],
        "cv": rows[0]["cv"],
        "controller": name,
        "runs": len(rows),
        "mean_tts": stats["mean"],
        "sd_tts": stats["sd"],
        "tts_ci_low": stats["ci_low"],
        "tts_ci_high": stats["ci_high"],
        "mean_delay_s_per_arrival": mean(delays) if delays else None,
        "mean_queue": average_queue,
        "mean_departures": mean(departures),
        "mean_remaining": mean(remaining),
    }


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

    return {
        "mean_tts_minus_webster": stats["mean_difference"],
        "sd_difference": stats["difference_sd"],
        "difference_ci_low": stats["ci_low"],
        "difference_ci_high": stats["ci_high"],
        "worse_count": worse,
        "tie_count": stats["equal_count"],
        "worse_probability": worse / runs,
        "risk_ci_low": low,
        "risk_ci_high": high,
    }


def save_csv(path, rows):
    # Webster has no comparison with itself. Leave those cells blank.
    columns = []
    for row in rows:
        for column in row:
            if column not in columns:
                columns.append(column)

    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Saved {len(rows)} rows to {path}")


def main():
    print(f"{RUNS} matched hours per CV. Peak = time-varying demand.")
    print("TTS in vehicle-seconds. SD and 95% CI refer to TTS and its mean.")
    print("Delay = seconds observed per arrival. Queue = both roads combined.")
    print("Exits = vehicles per hour. Left = vehicles still waiting at the end.")
    print("Negative differences favor QR. Ties do not count as worse.")

    all_runs = []
    summaries = []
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
            # Store Webster only once, even though both QR models use it.
            webster = show_performance("Webster", first, all_runs)
            qr1 = show_performance("QR-1", first, all_runs)
            qr2 = show_performance("QR-2", second, all_runs)
            qr1.update(show_comparison("QR-1", first, cv))
            qr2.update(show_comparison("QR-2", second, cv))
            summaries.extend([webster, qr1, qr2])

    # Always save in the project's results folder, even when using PyCharm.
    folder = Path(__file__).resolve().parents[1] / "results"
    folder.mkdir(exist_ok=True)
    save_csv(folder / "final_results.csv", all_runs)
    save_csv(folder / "final_summary.csv", summaries)

    total = len(SCENARIOS) * len(CV_VALUES) * RUNS * 3
    print(f"\nCompleted {total} simulations.")


if __name__ == "__main__":
    main()
