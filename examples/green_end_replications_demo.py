"""Compare strict and inclusive green-end rules using the same 100 runs."""

from src.replication_experiment import CV_VALUES, run_replications, summarize


# Run both rules with the same arrival seeds and headway seeds.
number_of_runs = 100
strict_rows = run_replications(number_of_runs)
inclusive_rows = run_replications(
    number_of_runs, allow_departure_at_green_end=True
)

print("Green-end sensitivity: 100 independent traffic replications")
print("Strict is the original rule. Inclusive permits exact boundary exits.")
print("All TTS values are in vehicle-seconds.\n")

for cv in CV_VALUES:
    strict_tts = [row["tts"] for row in strict_rows if row["cv"] == cv]
    inclusive_tts = [row["tts"] for row in inclusive_rows if row["cv"] == cv]

    # Compare the two rules inside each matching replication.
    differences = []
    for i in range(number_of_runs):
        differences.append(strict_tts[i] - inclusive_tts[i])

    strict_mean = summarize(strict_tts)["mean"]
    inclusive_mean = summarize(inclusive_tts)["mean"]
    difference_stats = summarize(differences)

    # Count runs where the boundary rule actually changes the result.
    changed_runs = sum(abs(value) > 1e-8 for value in differences)

    print("CV:", cv)
    print("  Strict mean TTS:", round(strict_mean, 2))
    print("  Inclusive mean TTS:", round(inclusive_mean, 2))
    print("  Mean difference (Strict - Inclusive):",
          round(difference_stats["mean"], 2))
    print("  Changed runs:", changed_runs, "out of", number_of_runs)
    print("  Approx. 95% CI for the mean difference:",
          round(difference_stats["ci_low"], 2), "to",
          round(difference_stats["ci_high"], 2))
    print()

print("Only the exact green-end event rule differs between the two runs.")
print("The strict rule remains the default throughout the project.")
