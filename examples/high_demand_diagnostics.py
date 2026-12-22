"""Diagnose why Queue-Responsive control struggles in High demand.

This DOES NOT change controller code or research parameters.
It inspects a single matched one-hour simulation (replication 1).

Run from the repository root:
    python -m examples.high_demand_diagnostics
"""

from statistics import mean, median

from src.arrival_generator import generate_poisson_arrivals
from src.headway_generator import HeadwayGenerator
from src.queue_responsive_engine import QueueResponsiveDES, QueueResponsivePlan
from src.simulation_engine import FixedTimeDES
from src.webster_controller import design_webster_plan


HORIZON = 3600


def summarize_signal(log, horizon):
    """Reconstruct time in green and count complete green phases."""
    # Initial phase is always A_GREEN in both simulation engines.
    changes = [(0, "A_GREEN")]
    changes += [(event.time, event.phase) for event in log
                if event.event == "SIGNAL"]

    green_seconds = 0.0
    green_lengths = []
    for i, (start, phase) in enumerate(changes):
        end = changes[i + 1][0] if i + 1 < len(changes) else horizon
        length = end - start
        if length < 0:
            raise ValueError("Signal event times are not sorted")
        if phase.endswith("_GREEN"):
            green_seconds += length
            # Do not count a truncated last green in average phase length.
            if i + 1 < len(changes):
                green_lengths.append(length)

    green_fraction = green_seconds / horizon
    return {
        "completed_greens": len(green_lengths),
        "mean_green": mean(green_lengths) if green_lengths else 0.0,
        "median_green": median(green_lengths) if green_lengths else 0.0,
        "short_greens": sum(x < 20 for x in green_lengths),
        "green_fraction": green_fraction,
        # Simple optimistic capacity benchmark; NOT measured capacity.
        "nominal_service_upper_bound_per_hour": 1800 * green_fraction,
    }


def show_controller(label, result):
    """Print direct evidence from the simulation log and queue counts."""
    signals = summarize_signal(result.log, HORIZON)
    waiting_a = len(result.remaining["A"])
    waiting_b = len(result.remaining["B"])
    print("\n", label)
    print("  Arrivals:", result.arrived_count)
    print("  Departures:", result.departed_count)
    print("  Final waiting on A/B:", waiting_a, "/", waiting_b)
    print("  TTS (vehicle-seconds):", round(result.tts, 2))
    print("  Average queue occupancy (TTS / 3600):",
          round(result.tts / HORIZON, 2), "vehicles")
    print("  Complete green phases:", signals["completed_greens"])
    print("  Mean green:", round(signals["mean_green"], 2), "seconds")
    print("  Median green:", round(signals["median_green"], 2), "seconds")
    print("  Green phases under 20 s:", signals["short_greens"])
    print("  Fraction of full hour spent in green:",
          round(100 * signals["green_fraction"], 2), "%")
    print("  Nominal service upper bound from green fraction:",
          round(signals["nominal_service_upper_bound_per_hour"], 1),
          "vehicles/hour")
    if label == "Queue-Responsive":
        requests = [e for e in result.log if e.event == "REQUEST"]
        print("  Number of QR switch requests:", len(requests))
        print("  First 8 QR requests:",
              [(round(e.time, 1), e.queue_a, e.queue_b)
               for e in requests[:8]])


def run_diagnostic(name, rate_a, rate_b, cv):
    print("\n" + "=" * 65)
    print(name, "| CV =", cv, "| A =", rate_a, "| B =", rate_b)
    print("One matched replication only; synthetic Poisson arrivals")
    cars_a = generate_poisson_arrivals("A", rate_a, HORIZON, 1234)
    cars_b = generate_poisson_arrivals("B", rate_b, HORIZON, 5678)
    arrivals = cars_a + cars_b

    webster_headways = HeadwayGenerator(2, cv, 901, 902)
    qr_headways = HeadwayGenerator(2, cv, 901, 902)

    fixed_plan = design_webster_plan(rate_a, rate_b)["plan"]
    fixed = FixedTimeDES(
        fixed_plan, webster_headways.sample,
        allow_departure_at_green_end=True
    ).run(arrivals, HORIZON)

    qr = QueueResponsiveDES(
        QueueResponsivePlan(), qr_headways.sample
    ).run(arrivals, HORIZON)

    show_controller("Webster", fixed)
    show_controller("Queue-Responsive", qr)


# Compare equal-headway CV=0 first, then more variable discharge CV=0.30.
# Asymmetric demand serves as a contrast to the High-demand failure.
for name, rate_a, rate_b, cv in [
    ("High", 700, 700, 0.0),
    ("High", 700, 700, 0.30),
    ("Asymmetric", 650, 250, 0.0),
]:
    run_diagnostic(name, rate_a, rate_b, cv)

print("\nInterpretation: If QR green fractions are much lower and final")
print("queues are much larger, frequent switching / clearance lost time")
print("is a plausible contributing mechanism, NOT proof of causation.")
