"""Stage 15: compare Webster and QR under High and Asymmetric demand.

Run from the repository root:
    python -m examples.high_asymmetric_comparison_demo
"""

from src.paired_controller_experiment import (
    SCENARIOS, run_paired_controllers, summarize_paired_comparison
)
from src.replication_experiment import CV_VALUES
from src.webster_controller import design_webster_plan


# Moderate is already documented in Stage 14; don't run it again here.
for name in ("High", "Asymmetric"):
    rate_a, rate_b = SCENARIOS[name]
    design = design_webster_plan(rate_a, rate_b)

    print("\n" + "=" * 62)
    print("STAGE 15 -", name.upper(), "DEMAND")
    print("Expected arrivals per hour: A =", rate_a, "B =", rate_b)
    print("Webster cycle:", design["cycle"], "seconds")
    print("Webster green A:", round(design["green_a"], 2), "seconds")
    print("Webster green B:", round(design["green_b"], 2), "seconds")
    print("QR uses min green 10 s, max threshold 60 s, queue threshold 2")
    print("Both controllers use the shared inclusive/no-extension rule")
    print("Every CV: 30 matched one-hour replications")
    print("D = QR TTS - Webster TTS (negative means QR lower waiting)")
    print("All TTS values are vehicle-seconds")

    rows = run_paired_controllers(
        number_of_runs=30, demand_a=rate_a, demand_b=rate_b
    )

    for cv in CV_VALUES:
        result = summarize_paired_comparison(rows, cv)
        print("\nCV =", cv)
        print("  Webster mean TTS:", round(result["webster_mean_tts"], 2))
        print("  QR mean TTS:", round(result["qr_mean_tts"], 2))
        print("  Paired mean difference:", round(result["mean_difference"], 2))
        print("  Approx. 95% interval:",
              round(result["ci_low"], 2), "to",
              round(result["ci_high"], 2))
        print("  QR worse:", result["qr_worse_count"], "of", result["runs"])

print("\nPilot results only. No field validation or final causal claim.")
