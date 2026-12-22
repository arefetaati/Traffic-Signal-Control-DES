"""Show random vehicle arrivals from two roads for a one-hour example."""

from src.arrival_generator import generate_poisson_arrivals


# These are assumed rates for our study, not real traffic observations.
horizon = 3600  # One hour, in seconds.
rate_a = 350    # Expected vehicles per hour on road A.
rate_b = 350    # Expected vehicles per hour on road B.

# Use different fixed random seeds for the two roads.
arrivals_a = generate_poisson_arrivals("A", rate_a, horizon, 1234)
arrivals_b = generate_poisson_arrivals("B", rate_b, horizon, 5678)

# The random total will usually not be exactly 350 vehicles.
print("Approach A - expected 350, generated:", len(arrivals_a))
print("Approach B - expected 350, generated:", len(arrivals_b))

print("\nFirst 5 vehicles on approach A:")
for car in arrivals_a[:5]:
    print(car.vehicle_id, "arrives at", round(car.time, 2), "seconds")

print("\nFirst 5 vehicles on approach B:")
for car in arrivals_b[:5]:
    print(car.vehicle_id, "arrives at", round(car.time, 2), "seconds")
