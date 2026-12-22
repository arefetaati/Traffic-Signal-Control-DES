"""Stage 14: show the shared inclusive, no-extension green-end rule.

Run this from the project root:
    python -m examples.shared_green_end_demo
"""

from src.simulation_engine import Arrival, FixedTimeDES, FixedTimePlan
from src.queue_responsive_engine import QueueResponsiveDES, QueueResponsivePlan
from src.paired_controller_experiment import (
    run_paired_controllers, summarize_paired_comparison
)
from src.replication_experiment import CV_VALUES


def two_seconds(_road):
    return 2.0


print("STAGE 14 - ONE SHARED INCLUSIVE GREEN-END RULE")
print("A departure at the exact end is permitted; a later one is canceled.")
print("Neither controller extends green just to finish a later departure.")

# Webster: A green ends at 14; A2 is due exactly at the boundary.
webster_cars = [Arrival(12, "A", "A1"), Arrival(12, "A", "A2")]
webster_result = FixedTimeDES(
    FixedTimePlan(14, 14), two_seconds,
    allow_departure_at_green_end=True
).run(webster_cars, 43)

print("\nWebster hand check:")
print("  A2 exits at:", webster_result.departures["A2"], "(expected 14)")
print("  TTS:", webster_result.tts, "(expected 2)")

# QR: A1 leaves at 8; A2 is due at 10. The queue check at 10 ends green.
qr_exact_cars = [
    Arrival(8, "A", "A1"), Arrival(8, "A", "A2"),
    Arrival(1, "B", "B1")
]
qr_exact_result = QueueResponsiveDES(
    QueueResponsivePlan(), two_seconds
).run(qr_exact_cars, 22)

print("\nQR exact-boundary hand check:")
print("  A2 exits at:", qr_exact_result.departures["A2"], "(expected 10)")
print("  A yellow starts at:", next(
    e.time for e in qr_exact_result.log if e.phase == "A_YELLOW"
), "(expected 10)")

# QR: A2 is scheduled for second 11. With THREE cars waiting on B,
# B's queue exceeds A's by two at the check at second 10.
# Therefore A green ends at 10, and A2 must wait for the next green.
qr_later_cars = [
    Arrival(9, "A", "A1"), Arrival(9, "A", "A2"),
    Arrival(1, "B", "B1"), Arrival(1, "B", "B2"),
    Arrival(1, "B", "B3")
]
qr_later_result = QueueResponsiveDES(
    QueueResponsivePlan(), two_seconds
).run(qr_later_cars, 40)

print("\nQR later-departure hand check:")
print("  A yellow starts at:", next(
    e.time for e in qr_later_result.log if e.phase == "A_YELLOW"
), "(expected 10)")
print("  A2 exits at:", qr_later_result.departures["A2"], "(expected 30)")

print("\nUPDATED PAIRED WEBSTER VS QR PILOT")
print("Moderate 350/350 vehicles/hour; 30 replications per CV")
print("Both controllers now use the agreed common rule.")
print("These results REPLACE the pilot comparison, not the historical record.")
rows = run_paired_controllers(30)
for cv in CV_VALUES:
    item = summarize_paired_comparison(rows, cv)
    print("\nCV:", cv)
    print("  Mean Webster TTS:", round(item["webster_mean_tts"], 2))
    print("  Mean QR TTS:", round(item["qr_mean_tts"], 2))
    print("  Mean difference (QR - Webster):",
          round(item["mean_difference"], 2))
    print("  Approximate 95% CI:",
          round(item["ci_low"], 2), "to", round(item["ci_high"], 2))
    print("  QR worse:", item["qr_worse_count"], "of", item["runs"])
