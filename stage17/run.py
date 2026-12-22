"""Run with python -m stage17.run from the project root."""

import csv
from pathlib import Path
from statistics import mean

from src.headway_generator import HeadwayGenerator
from src.paired_controller_experiment import MEAN_HEADWAY
from src.queue_responsive_engine import QueueResponsiveDES, QueueResponsivePlan
from src.replication_experiment import CV_VALUES, HORIZON, summarize
from src.webster_controller import design_webster_plan
from stage16.run import PROFILES, RUNS, make_arrivals, simulate, risk_interval


def relative_run(cars, cv, seed):
    # Use the same headway seeds as the Stage 16 controllers.
    headways = HeadwayGenerator(MEAN_HEADWAY, cv, seed + 10, seed + 11)
    plan = QueueResponsivePlan(use_relative_rule=True)
    result = QueueResponsiveDES(plan, headways.sample).run(cars, HORIZON)
    waiting = sum(len(queue) for queue in result.remaining.values())
    if result.departed_count + waiting != len(cars):
        raise ValueError("Vehicle count mismatch")
    return result


def green_lengths(log):
    # Road A starts green. Ignore any unfinished green at the end.
    start = 0
    lengths = []
    for event in log:
        if event.event == "SIGNAL" and event.phase.endswith("_GREEN"):
            start = event.time
        if event.event == "REQUEST":
            lengths.append(event.time - start)
    return lengths


def compare(name, cv, runs=RUNS):
    profile = PROFILES[name]
    plan = design_webster_plan(mean(a for a, b in profile),
                               mean(b for a, b in profile))["plan"]
    policies = ["Webster", "QR", "Check", "Relative"]
    times = {policy: [] for policy in policies}
    greens = {policy: [] for policy in policies}
    for run in range(runs):
        seed = 1000000 + 100 * run
        cars = make_arrivals(profile, seed)
        for policy in policies:
            if policy == "Relative":
                result = relative_run(cars, cv, seed)
            else:
                result = simulate(policy, plan, cars, cv, seed)
            times[policy].append(result.tts)
            if policy != "Webster":
                greens[policy].extend(green_lengths(result.log))

    rows = []
    for policy in policies:
        row = dict(scenario=name, cv=cv, policy=policy, runs=runs,
                   mean_tts=mean(times[policy]))
        if greens[policy]:
            lengths = greens[policy]
            row["switches_per_hour"] = len(lengths) / runs
            row["mean_green_s"] = mean(lengths)
            row["pct_at_least_60s"] = 100 * sum(t >= 60 for t in lengths) / len(lengths)

        # Each difference compares the same hour of traffic.
        if policy != "Relative":
            differences = [r - b for r, b in zip(times["Relative"], times[policy])]
            stats = summarize(differences)
            worse = sum(d > 0 for d in differences)
            low, high = risk_interval(worse, runs)
            row.update(relative_minus_policy=stats["mean"], ci_low=stats["ci_low"],
                       ci_high=stats["ci_high"], relative_worse=worse / runs,
                       risk_low=low, risk_high=high)
        rows.append(row)
    return rows


def save(rows, path):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[1]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(v, 6) if isinstance(v, float) else v
                             for k, v in row.items()})


if __name__ == "__main__":
    rows = []
    for name in PROFILES:
        for cv in CV_VALUES:
            print("Running", name, "CV", cv, flush=True)
            rows.extend(compare(name, cv))
    save(rows, Path(__file__).with_name("rerun.csv"))
    print("Saved stage17/rerun.csv")
