"""Connect random arrivals to the fixed-time DES and show the results."""

from src.arrival_generator import generate_poisson_arrivals
from src.simulation_engine import FixedTimeDES, FixedTimePlan


def two_seconds(road):
    # For now, each departure headway is a constant 2 seconds.
    return 2.0


# Step 1: Set the traffic demand and the simulation duration.
horizon = 3600
rate_a = 350
rate_b = 350

# Step 2: Generate arrival times for each road using fixed random seeds.
cars_a = generate_poisson_arrivals("A", rate_a, horizon, seed=1234)
cars_b = generate_poisson_arrivals("B", rate_b, horizon, seed=5678)

# Combine both roads. The DES will process the arrivals in time order.
all_cars = cars_a + cars_b

# Step 3: Use a fixed 40-second cycle: A green 14 s, B green 14 s,
# with 5 s yellow and 1 s all-red after each green.
signal_plan = FixedTimePlan(green_a=14, green_b=14)
simulation = FixedTimeDES(signal_plan, two_seconds)

# Step 4: Simulate vehicles entering, waiting, and crossing the intersection.
result = simulation.run(all_cars, horizon)

# Step 5: Display the most important results.
print("Cars generated on A:", len(cars_a))
print("Cars generated on B:", len(cars_b))
print("Total cars arrived:", result.arrived_count)
print("Cars departed:", result.departed_count)
print("Cars waiting on A at the end:", len(result.remaining["A"]))
print("Cars waiting on B at the end:", len(result.remaining["B"]))
print("TTS:", round(result.tts, 2), "vehicle-seconds")

# Follow the first car on each road from arrival to departure.
print("\nFirst car on each road:")
for car in [cars_a[0], cars_b[0]]:
    print(car.vehicle_id,
          "arrived at", round(car.time, 2),
          "departed at", round(result.departures[car.vehicle_id], 2),
          "waited", round(result.sojourns[car.vehicle_id], 2), "seconds")

# Step 6: Inspect what happened during the first 50 seconds.
# A log entry describes an event that has already happened.
# Queue A and Queue B show how many vehicles remain AFTER that event.
print("\nEvents during the first 50 seconds:")
for event in result.log:
    if event.time > 50:
        break
    print(round(event.time, 2), event.event,
          event.detail,
          "Queue A:", event.queue_a,
          "Queue B:", event.queue_b)
