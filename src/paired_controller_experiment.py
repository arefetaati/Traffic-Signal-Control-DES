"""Compare Webster, QR-1 and QR-2 on the same traffic.
The older paired experiment is kept for the two-car sensitivity check.
"""

from statistics import mean

from src.arrival_generator import generate_poisson_arrivals
from src.headway_generator import HeadwayGenerator
from src.queue_responsive_engine import QueueResponsiveDES, QueueResponsivePlan
from src.replication_experiment import CV_VALUES, HORIZON, summarize
from src.simulation_engine import Arrival, FixedTimeDES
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

            rows.append(paired_row(run_index + 1, cv, demand_a, demand_b,
                                   webster_result, qr_result))

    return rows


def paired_row(run_number, cv, demand_a, demand_b, webster_result, qr_result):
    """Keep one QR result together with its matching Webster result."""
    webster_waiting = (
        len(webster_result.remaining["A"]) +
        len(webster_result.remaining["B"])
    )
    qr_waiting = (
        len(qr_result.remaining["A"]) +
        len(qr_result.remaining["B"])
    )

    # Positive difference: QR produced MORE queue waiting than Webster.
    return {
        "run": run_number,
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
    }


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


def make_traffic(profile, seed):
    """Build one hour of traffic from equal time blocks."""
    cars = []
    duration = HORIZON / len(profile)
    for block, rates in enumerate(profile):
        for index, road in enumerate(["A", "B"]):
            # Use a separate random stream for each road and time block.
            road_seed = seed + 2 * block + index
            batch = generate_poisson_arrivals(road, rates[index], duration, road_seed)
            for car in batch:
                # Shift the time and make each ID unique across blocks.
                time = block * duration + car.time
                car_id = str(block) + "-" + car.vehicle_id
                cars.append(Arrival(time, road, car_id))
    return cars


def run_three_controllers(number_of_runs=100, scenario="Moderate"):
    """Return two sets of paired rows, one for each QR model vs Webster."""
    if type(number_of_runs) is not int or number_of_runs < 2:
        raise ValueError("Use at least two whole-number replications")

    if scenario == "Peak":
        # Three 20-minute blocks. Queues continue across block boundaries.
        profile = [(350, 350), (700, 700), (350, 350)]
    elif scenario in SCENARIOS:
        profile = [SCENARIOS[scenario]]
    else:
        raise ValueError("Choose Moderate, High, Asymmetric or Peak")

    # Use the planned average rates for one fixed Webster plan.
    demand_a = mean(a for a, b in profile)
    demand_b = mean(b for a, b in profile)
    plan = design_webster_plan(demand_a, demand_b)["plan"]
    results = {"QR-1": [], "QR-2": []}

    for run in range(number_of_runs):
        # Reuse the same arrivals across all controllers and CV levels.
        seed = 1000000 + 100 * run
        cars = make_traffic(profile, seed)

        for cv in CV_VALUES:
            # Run Webster once. Both QR models share this reference.
            headways = HeadwayGenerator(MEAN_HEADWAY, cv, seed + 10, seed + 11)
            fixed = FixedTimeDES(plan, headways.sample, allow_departure_at_green_end=True)
            webster = fixed.run(cars, HORIZON)

            for model in results:
                # Restart the streams so each model gets the same starting draws.
                headways = HeadwayGenerator(MEAN_HEADWAY, cv, seed + 10, seed + 11)
                qr_plan = QueueResponsivePlan(qr_model=model)
                qr = QueueResponsiveDES(qr_plan, headways.sample).run(cars, HORIZON)
                row = paired_row(run + 1, cv, demand_a, demand_b, webster, qr)
                row["scenario"] = scenario
                row["qr_model"] = model
                results[model].append(row)

    return results


if __name__ == "__main__":
    # Quick check only. Use 100 runs per scenario for the study.
    sample = run_three_controllers(2, "Moderate")
    print("Moderate demand | 2 runs per CV | mean TTS in vehicle-seconds")
    print("CV     Webster      QR-1      QR-2")
    for cv in CV_VALUES:
        first = summarize_paired_comparison(sample["QR-1"], cv)
        second = summarize_paired_comparison(sample["QR-2"], cv)
        print(f"{cv:.2f} {first['webster_mean_tts']:9.2f} "
              f"{first['qr_mean_tts']:9.2f} {second['qr_mean_tts']:9.2f}")
