"""Show average TTS across 30 independent traffic simulation runs."""

from src.replication_experiment import CV_VALUES, run_replications, summarize


# Step 1: Run 30 one-hour experiments, each with fresh random seeds.
number_of_runs = 30
rows = run_replications(number_of_runs)

print("Number of independent runs:", number_of_runs)
print("Each run uses the same arrivals for all four CV values.")
print("Mean discharge headway: 2 seconds")
print("Results: TTS in vehicle-seconds\n")

# Step 2: Summarize the TTS values for each CV.
for cv in CV_VALUES:
    tts_values = [row["tts"] for row in rows if row["cv"] == cv]
    summary = summarize(tts_values)

    print("CV:", cv,
          "| Mean TTS:", round(summary["mean"], 2),
          "| SD:", round(summary["sd"], 2),
          "| Approx. 95% CI:",
          "[", round(summary["ci_low"], 2), ",",
          round(summary["ci_high"], 2), "]")

# Step 3: Compare each variable-CV case with CV = 0, run by run.
# Positive difference means more TTS than the fixed-headway case.
baseline = [row["tts"] for row in rows if row["cv"] == 0.0]

print("\nPaired TTS differences relative to CV = 0:")
for cv in CV_VALUES[1:]:
    current = [row["tts"] for row in rows if row["cv"] == cv]
    differences = []
    for i in range(number_of_runs):
        differences.append(current[i] - baseline[i])

    summary = summarize(differences)
    print("CV:", cv,
          "| Mean difference:", round(summary["mean"], 2),
          "| Approx. 95% CI:",
          "[", round(summary["ci_low"], 2), ",",
          round(summary["ci_high"], 2), "]")

print("\nThis is a 30-run pilot with fixed-time control only.")
print("The confidence intervals use a simple normal approximation.")
