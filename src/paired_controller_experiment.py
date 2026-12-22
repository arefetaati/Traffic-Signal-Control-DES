"""Compare Webster and Queue-Responsive control with matched traffic arrivals.

Stage 13 used the historical strict baseline. Stage 14 aligned both
controllers on the inclusive green-end rule with no green extension.
Stage 15 adds High and Asymmetric constant-demand scenarios.
"""

from src.arrival_generator import generate_poisson_arrivals
from src.headway_generator import HeadwayGenerator
from src.queue_responsive_engine import QueueResponsiveDES, QueueResponsivePlan
from src.replication_experiment import CV_VALUES, HORIZON, summarize
from src.simulation_engine import FixedTimeDES
from src.webster_controller import design_webster_plan


# Our proposed, PREDECLARED traffic scenarios (vehicles per hour).
SCENARIOS = {
    "Moderate": (350, 350),
    "High": (700, 700),
    "Asymmetric": (650, 250),
}
MODERATE_RATE = 350
MEAN_HEADWAY = 2.0


def run_paired_controllers(number_of_runs=30,
                           demand_a=MODERATE_RATE, demand_b=MODERATE_RATE):
    """Compare controllers with the SAME arrivals in each replication.

    Demand parameters specify the design rates, NOT the actual future
    arrivals. Without parameters this still runs the old Moderate pilot.
    """
    if type(number_of_runs) is not int or number_of_runs < 2:
        raise ValueError("Use at least two whole-number replications")

    # Design the Webster plan once, BEFORE generating random arrivals.
    # Moderate uses 14/14, High uses 46.5/46.5, and Asymmetric 27.44/10.56.
    # The Webster design function also validates positive feasible demand.
    webster_plan = design_webster_plan(demand_a, demand_b)["plan"]

    qr_plan = QueueResponsivePlan(
        min_green=10, max_green=60, queue_difference=2,
        check_interval=1, yellow=5, all_red=1
    )

    rows = []
    for run_index in range(number_of_runs):
        # New seeds produce new independent traffic arrivals each run.
        arrival_seed_a = 1234 + 100 * run_index
        arrival_seed_b = 5678 + 100 * run_index
        headway_seed_a = 901 + 100 * run_index
        headway_seed_b = 902 + 100 * run_index

        cars_a = generate_poisson_arrivals(
            "A", demand_a, HORIZON, arrival_seed_a
        )
        cars_b = generate_poisson_arrivals(
            "B", demand_b, HORIZON, arrival_seed_b
        )
        all_cars = cars_a + cars_b

        for cv in CV_VALUES:
            # Start separate headway generators with the same seeds.
            # The controllers can consume different numbers of headways,
            # because their green times and departure events differ.
            webster_headways = HeadwayGenerator(
                MEAN_HEADWAY, cv, headway_seed_a, headway_seed_b
            )
            qr_headways = HeadwayGenerator(
                MEAN_HEADWAY, cv, headway_seed_a, headway_seed_b
            )

            # COMMON GREEN-END RULE: a departure exactly at green end
            # is allowed. Later departures are canceled and restarted
            # at that road's next green, under either controller.
            webster_result = FixedTimeDES(
                webster_plan, webster_headways.sample,
                allow_departure_at_green_end=True
            ).run(all_cars, HORIZON)

            qr_result = QueueResponsiveDES(
                qr_plan, qr_headways.sample
            ).run(all_cars, HORIZON)

            webster_waiting = (
                len(webster_result.remaining["A"]) +
                len(webster_result.remaining["B"])
            )
            qr_waiting = (
                len(qr_result.remaining["A"]) +
                len(qr_result.remaining["B"])
            )

            # Positive difference: QR produced MORE queue waiting than Webster.
            rows.append({
                "run": run_index + 1,
                "cv": cv,
                "demand_a": demand_a,
                "demand_b": demand_b,
                "webster_arrivals": webster_result.arrived_count,
                "qr_arrivals": qr_result.arrived_count,
                "webster_departures": webster_result.departed_count,
                "qr_departures": qr_result.departed_count,
                "webster_waiting": webster_waiting,
                "qr_waiting": qr_waiting,
                "webster_tts": webster_result.tts,
                "qr_tts": qr_result.tts,
                "difference": qr_result.tts - webster_result.tts,
            })

    return rows


def summarize_paired_comparison(rows, cv):
    """Summarize matched results for one CV level."""
    selected = [row for row in rows if row["cv"] == cv]
    if len(selected) < 2:
        raise ValueError("At least two paired runs are required for a CV")

    webster_tts = [row["webster_tts"] for row in selected]
    qr_tts = [row["qr_tts"] for row in selected]
    paired_differences = [row["difference"] for row in selected]

    # The interval is for the MEAN of the paired differences, not each car.
    difference_stats = summarize(paired_differences)

    # Empirical frequency only: not yet a confidence interval for risk.
    qr_worse_count = sum(value > 0 for value in paired_differences)
    equal_count = sum(value == 0 for value in paired_differences)

    return {
        "runs": len(selected),
        "webster_mean_tts": summarize(webster_tts)["mean"],
        "qr_mean_tts": summarize(qr_tts)["mean"],
        "mean_difference": difference_stats["mean"],
        "difference_sd": difference_stats["sd"],
        "ci_low": difference_stats["ci_low"],
        "ci_high": difference_stats["ci_high"],
        "qr_worse_count": qr_worse_count,
        "equal_count": equal_count,
        "qr_worse_fraction": qr_worse_count / len(selected),
    }
