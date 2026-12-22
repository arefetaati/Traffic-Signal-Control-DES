"""Compare TTS results using 30, 100, and 200 simulation replications."""

from src.replication_experiment import CV_VALUES, run_replications, summarize


# We will compare these three sample sizes.
run_counts = [30, 100, 200]


def get_tts_values(rows, cv, number_of_runs):
    """Get TTS for one CV from the first requested number of runs."""
    values = []
    for row in rows:
        if row["cv"] == cv and row["run"] <= number_of_runs:
            values.append(row["tts"])
    return values


def main():
    # Run the experiment only once. The 30 and 100 results are the first
    # 30 and 100 runs from the same 200-run experiment.
    all_results = run_replications(200)

    print("FIXED-TIME SIGNAL: COMPARING REPLICATION COUNTS")
    print("Mean discharge headway: 2 seconds")
    print("Each CV uses the same arrivals within each run.")
    print("TTS and its SD are measured in vehicle-seconds.\n")

    for number_of_runs in run_counts:
        print("\nNumber of replications:", number_of_runs)
        print("CV | Mean TTS | TTS SD | Approx. 95% CI width")

        for cv in CV_VALUES:
            values = get_tts_values(all_results, cv, number_of_runs)
            stats = summarize(values)
            interval_width = stats["ci_high"] - stats["ci_low"]

            print(cv, "|", round(stats["mean"], 2),
                  "|", round(stats["sd"], 2),
                  "|", round(interval_width, 2))

        # This directly answers our question about CV = 0.15 and 0.50.
        values_15 = get_tts_values(all_results, 0.15, number_of_runs)
        values_50 = get_tts_values(all_results, 0.50, number_of_runs)
        sd_15 = summarize(values_15)["sd"]
        sd_50 = summarize(values_50)["sd"]

        print("SD difference (CV 0.50 minus 0.15):",
              round(sd_50 - sd_15, 2))

    print("\nThese results show simulation variability, not headway SD.")
    print("Confidence intervals use a simple normal approximation.")
    print("This is still a pilot with fixed-time control only.")


if __name__ == "__main__":
    main()
