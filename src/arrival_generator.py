"""Create random vehicle arrival times for one road of the intersection."""

import random
from math import isfinite
from src.simulation_engine import Arrival


def generate_poisson_arrivals(road, rate_per_hour, horizon, seed):
    """Generate arrivals until the simulation ends, using a Poisson process."""

    # Make sure the road and the numbers are valid before starting.
    if road not in ("A", "B"):
        raise ValueError("Road must be A or B")
    if not isfinite(rate_per_hour) or rate_per_hour < 0:
        raise ValueError("Arrival rate must be zero or greater")
    if not isfinite(horizon) or horizon <= 0:
        raise ValueError("Simulation horizon must be greater than zero")

    # If the arrival rate is zero, no vehicles will arrive.
    if rate_per_hour == 0:
        return []

    # Change vehicles per hour into vehicles per second.
    rate_per_second = rate_per_hour / 3600

    # A fixed seed makes our random results reproducible.
    rng = random.Random(seed)
    arrivals = []
    current_time = 0.0

    while True:
        # Randomly choose how many seconds pass before the next car arrives.
        time_until_next_car = rng.expovariate(rate_per_second)
        current_time += time_until_next_car

        # Do not include arrivals after the end of the simulation.
        if current_time >= horizon:
            break

        # Number each new car A1, A2, ... or B1, B2, ...
        car_number = len(arrivals) + 1
        car_id = road + str(car_number)
        arrivals.append(Arrival(current_time, road, car_id))

    return arrivals
