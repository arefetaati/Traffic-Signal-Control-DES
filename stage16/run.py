"""Run from the project root with python -m stage16.run."""

import csv
from math import sqrt
from pathlib import Path
from statistics import mean

from src.arrival_generator import generate_poisson_arrivals
from src.headway_generator import HeadwayGenerator
from src.paired_controller_experiment import SCENARIOS, MEAN_HEADWAY
from src.queue_responsive_engine import QueueResponsiveDES, QueueResponsivePlan
from src.replication_experiment import CV_VALUES, HORIZON, summarize
from src.simulation_engine import Arrival, FixedTimeDES
from src.webster_controller import design_webster_plan

RUNS = 100
# Each pair gives the hourly rates on roads A and B for an equal time block.
PROFILES = {name: [rates] for name, rates in SCENARIOS.items()}
PROFILES["Peak"] = [(350, 350), (700, 700), (350, 350)]


def make_arrivals(profile, seed):
    cars = []
    duration = HORIZON / len(profile)
    for block, rates in enumerate(profile):
        for index, road in enumerate(["A", "B"]):
            # Give each road and time block its own stream of arrivals.
            road_seed = seed + 2 * block + index
            batch = generate_poisson_arrivals(road, rates[index], duration, road_seed)
            for car in batch:
                # Shift local times and keep IDs unique across blocks.
                time = block * duration + car.time
                cars.append(Arrival(time, road, str(block) + "-" + car.vehicle_id))
    return cars


def simulate(policy, plan, cars, cv, seed):
    # Restart the same two headway streams for every controller.
    headways = HeadwayGenerator(MEAN_HEADWAY, cv, seed + 10, seed + 11)
    if policy == "Webster":
        engine = FixedTimeDES(plan, headways.sample, allow_departure_at_green_end=True)
    elif policy == "QR":
        engine = QueueResponsiveDES(QueueResponsivePlan(), headways.sample)
    elif policy == "Check":
        # A queue difference larger than all arrivals can never trigger a switch.
        check_plan = QueueResponsivePlan(queue_difference=len(cars) + 1)
        engine = QueueResponsiveDES(check_plan, headways.sample)
    else:
        raise ValueError("Unknown controller")

    result = engine.run(cars, HORIZON)
    waiting = len(result.remaining["A"]) + len(result.remaining["B"])
    if result.departed_count + waiting != len(cars):
        raise ValueError("Vehicle count mismatch")
    return result


def risk_interval(worse, n):
    """Wilson 95% interval, including when all or none of the runs are worse."""
    z = 1.96
    p = worse / n
    center = p + z**2 / (2 * n)
    margin = z * sqrt(p * (1 - p) / n + z**2 / (4 * n**2))
    scale = 1 + z**2 / n
    return max(0, (center - margin) / scale), min(1, (center + margin) / scale)


def compare(name, cv, runs):
    profile = PROFILES[name]
    # One fixed plan for the entire hour, designed before cars are generated.
    rate_a = mean(a for a, b in profile)
    rate_b = mean(b for a, b in profile)
    plan = design_webster_plan(rate_a, rate_b)["plan"]
    policies = ["Webster", "QR", "Check"]
    results = {policy: [] for policy in policies}
    for run in range(runs):
        seed = 1000000 + 100 * run
        cars = make_arrivals(profile, seed)
        for policy in policies:
            result = simulate(policy, plan, cars, cv, seed)
            # Save only the numbers we need, not the full event log.
            results[policy].append({
                "tts": result.tts,
                "avg_queue": result.tts / HORIZON,
                "exits": result.departed_count,
                "remaining": len(cars) - result.departed_count,
                "delay_exited_s": mean(result.sojourns.values()) if result.sojourns else None,
            })

    rows = []
    for policy in policies:
        row = dict(scenario=name, cv=cv, policy=policy, runs=runs)
        for metric in results[policy][0]:
            values = [r[metric] for r in results[policy] if r[metric] is not None]
            row[metric] = mean(values) if values else None
        if policy != "Webster":
            # Compare each run with its own Webster result.
            differences = [a["tts"] - b["tts"]
                           for a, b in zip(results[policy], results["Webster"])]
            stats = summarize(differences)
            worse = sum(d > 0 for d in differences)
            low, high = risk_interval(worse, runs)
            row.update(delta=stats["mean"], ci_low=stats["ci_low"], ci_high=stats["ci_high"],
                       risk=worse / runs, risk_low=low, risk_high=high)
        rows.append(row)
    return rows


def main():
    rows = []
    for name in PROFILES:
        for cv in CV_VALUES:
            print("Running", name, "CV", cv, flush=True)
            rows.extend(compare(name, cv, RUNS))

    # Keep the archived summary intact when the experiment is repeated.
    path = Path(__file__).with_name("rerun.csv")
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[1]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(v, 6) if isinstance(v, float) else v
                             for k, v in row.items()})
    print("Saved", path)


if __name__ == "__main__":
    main()
