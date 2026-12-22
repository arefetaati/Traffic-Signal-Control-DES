"""Repeat the same traffic experiment with new random seeds each time."""

from math import sqrt
from statistics import mean, stdev

from src.arrival_generator import generate_poisson_arrivals
from src.headway_generator import HeadwayGenerator
from src.simulation_engine import FixedTimeDES, FixedTimePlan


# Keep these inputs unchanged during the first replication experiment.
CV_VALUES = [0.0, 0.15, 0.30, 0.50]
HORIZON = 3600
ARRIVAL_RATE = 350


def run_replications(number_of_runs=30, allow_departure_at_green_end=False):
    """Run the four CV cases with new arrivals on each repetition."""
    if type(number_of_runs) is not int or number_of_runs < 2:
        raise ValueError("Use at least two whole-number replications")
    if type(allow_departure_at_green_end) is not bool:
        raise ValueError("Green-end option must be True or False")

    rows = []
    signal_plan = FixedTimePlan(green_a=14, green_b=14)

    for run_index in range(number_of_runs):
        # New seeds give a different traffic sample for each repetition.
        # The two approaches use different seeds.
        arrival_seed_a = 1234 + 100 * run_index
        arrival_seed_b = 5678 + 100 * run_index
        headway_seed_a = 901 + 100 * run_index
        headway_seed_b = 902 + 100 * run_index

        cars_a = generate_poisson_arrivals("A", ARRIVAL_RATE, HORIZON,
                                           arrival_seed_a)
        cars_b = generate_poisson_arrivals("B", ARRIVAL_RATE, HORIZON,
                                           arrival_seed_b)
        all_cars = cars_a + cars_b

        # Each CV uses exactly the same arriving vehicles in this run.
        for cv in CV_VALUES:
            headways = HeadwayGenerator(2.0, cv,
                                        headway_seed_a, headway_seed_b)
            # Keep the original strict rule unless the optional test is on.
            simulation = FixedTimeDES(
                signal_plan, headways.sample,
                allow_departure_at_green_end=allow_departure_at_green_end
            )
            result = simulation.run(all_cars, HORIZON)

            waiting = len(result.remaining["A"]) + len(result.remaining["B"])
            rows.append({
                "run": run_index + 1,
                "cv": cv,
                "arrivals": result.arrived_count,
                "departures": result.departed_count,
                "waiting": waiting,
                "tts": result.tts,
            })

    return rows


def summarize(values):
    """Calculate mean, sample SD, and an approximate 95% interval."""
    if len(values) < 2:
        raise ValueError("At least two results are needed")

    average = mean(values)
    standard_deviation = stdev(values)

    # For a pilot with 30 runs, 1.96 is a simple normal approximation.
    margin = 1.96 * standard_deviation / sqrt(len(values))

    return {
        "mean": average,
        "sd": standard_deviation,
        "ci_low": average - margin,
        "ci_high": average + margin,
    }
