"""Run a pilot comparison of Webster and QR under Moderate traffic."""

from src.paired_controller_experiment import (
    run_paired_controllers, summarize_paired_comparison
)
from src.replication_experiment import CV_VALUES


# First pilot: 30 independent one-hour realizations at each CV level.
number_of_runs = 30
rows = run_paired_controllers(number_of_runs)

print("MATCHED WEBSTER VS QUEUE-RESPONSIVE: MODERATE DEMAND")
print("Each road: 350 vehicles/hour; each run: 3600 seconds")
print("Webster plan: 14 s green per road, with 5 s yellow + 1 s all-red")
print("Shared boundary: inclusive departure at switch; no later exit extension")
print("QR: min green 10 s, max threshold 60 s, queue difference 2")
print("Both controllers use the SAME arrivals within each run.")
print("TTS units: vehicle-seconds")
print("Difference = QR TTS - Webster TTS")
print("")

for cv in CV_VALUES:
    info = summarize_paired_comparison(rows, cv)
    print("CV:", cv)
    print("  Mean Webster TTS:", round(info["webster_mean_tts"], 2))
    print("  Mean QR TTS:", round(info["qr_mean_tts"], 2))
    print("  Mean paired difference:", round(info["mean_difference"], 2))
    print("  Approx. 95% CI for mean difference:",
          round(info["ci_low"], 2), "to", round(info["ci_high"], 2))
    print("  QR worse:", info["qr_worse_count"], "of", info["runs"],
          "runs (", round(100 * info["qr_worse_fraction"], 1), "%)")
    print("")

print("CAUTION: This is a preliminary 30-run pilot, not a final conclusion.")
print("Historical Stage 13 results used strict Webster and extended QR;")
print("this updated run uses inclusive, non-extending green end for both.")
print("The two controllers may draw different headway sample sequences.")
print("Confidence intervals use the existing 1.96 normal approximation.")
