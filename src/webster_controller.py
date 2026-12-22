"""Choose fixed signal timings from design demand using Webster's formula.

This is a signal-plan DESIGN function. It does not change timings during a run.
"""

from math import ceil, isfinite

from src.simulation_engine import FixedTimePlan


def design_webster_plan(demand_a, demand_b, saturation_flow=1800,
                        yellow=5, all_red=1, round_to=5,
                        minimum_green=10, maximum_cycle=120):
    """Return a simple dictionary with Webster calculations and a DES plan.

    The initial model treats yellow plus all-red as lost time and assumes
    no additional start-up lost time. Inputs are vehicles/hour or seconds.
    """
    inputs = [demand_a, demand_b, saturation_flow, yellow, all_red,
              round_to, minimum_green, maximum_cycle]
    if any(type(value) not in (int, float) or not isfinite(value)
           or value <= 0 for value in inputs):
        raise ValueError("All Webster inputs must be positive finite numbers")

    # We require both approaches to have positive design demand in this model.
    ratio_a = demand_a / saturation_flow
    ratio_b = demand_b / saturation_flow
    total_ratio = ratio_a + ratio_b
    if total_ratio >= 1:
        raise ValueError("Webster formula needs total flow ratio below 1")

    # Two clearance intervals per cycle: one after A and one after B.
    clearance = 2 * (yellow + all_red)
    lost_time = clearance  # We assume no additional start-up lost time.

    # Webster's approximate optimal cycle length, before rounding.
    raw_cycle = (1.5 * lost_time + 5) / (1 - total_ratio)

    # Round UP to a whole multiple of round_to seconds.
    cycle = ceil(raw_cycle / round_to) * round_to

    # If the cycle would be too short for two minimum greens, lengthen it.
    minimum_cycle = clearance + 2 * minimum_green
    cycle = max(cycle, ceil(minimum_cycle / round_to) * round_to)

    if cycle > maximum_cycle:
        raise ValueError("Required Webster cycle exceeds maximum_cycle")

    # Divide available green in proportion to each approach's flow ratio.
    usable_green = cycle - clearance
    green_a = usable_green * ratio_a / total_ratio
    green_b = usable_green - green_a

    # Never silently violate minimum green for an uneven demand scenario.
    if min(green_a, green_b) < minimum_green - 1e-9:
        raise ValueError("A green split is below minimum_green")

    # The DES works with displayed green, yellow, and all-red durations.
    plan = FixedTimePlan(green_a=green_a, green_b=green_b,
                         yellow=yellow, all_red=all_red)

    return {
        "plan": plan,
        "demand_a": demand_a,
        "demand_b": demand_b,
        "flow_ratio_a": ratio_a,
        "flow_ratio_b": ratio_b,
        "total_flow_ratio": total_ratio,
        "lost_time": lost_time,
        "raw_cycle": raw_cycle,
        "cycle": cycle,
        "green_a": green_a,
        "green_b": green_b,
    }
