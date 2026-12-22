"""Check two special cases in the fixed-time traffic simulation."""

from src.simulation_engine import Arrival, FixedTimeDES, FixedTimePlan


def two_seconds(road):
    # Every departure headway is 2 seconds in the first example.
    return 2.0


# EXAMPLE 1: A new car can leave immediately after the queue has cleared.
cars_1 = [
    Arrival(1, "A", "A1"),
    Arrival(1.5, "A", "A2"),
    Arrival(10, "A", "A3"),
    Arrival(10.5, "A", "A4"),
]

simulation_1 = FixedTimeDES(FixedTimePlan(14, 14), two_seconds)
result_1 = simulation_1.run(cars_1, horizon=14)

print("EXAMPLE 1: Cars arriving during A green")
for car in cars_1:
    print(car.vehicle_id,
          "arrives at", car.time,
          "leaves at", result_1.departures[car.vehicle_id],
          "waits", result_1.sojourns[car.vehicle_id], "seconds")
print("Total time spent:", result_1.tts, "vehicle-seconds")


# EXAMPLE 2: A car cannot finish crossing after the green ends.
# A1 uses the 3-second spacing; A2 would leave at 15, but green ends at 14.
# When A turns green again at 40, the next headway is 1 second.
headway_values = [3.0, 1.0, 2.0]
used_headways = []


def planned_headway(road):
    # Take the next known value instead of using random numbers.
    # Using known numbers lets us check the example by hand.
    value = headway_values.pop(0)
    used_headways.append(value)
    return value


cars_2 = [
    Arrival(12, "A", "A1"),
    Arrival(12, "A", "A2"),
]

simulation_2 = FixedTimeDES(FixedTimePlan(14, 14), planned_headway)
result_2 = simulation_2.run(cars_2, horizon=43)

print("\nEXAMPLE 2: Green ends before A2 can leave")
for car in cars_2:
    print(car.vehicle_id,
          "arrives at", car.time,
          "leaves at", result_2.departures[car.vehicle_id],
          "waits", result_2.sojourns[car.vehicle_id], "seconds")

print("Headways requested by the engine:", used_headways)
print("Total time spent:", result_2.tts, "vehicle-seconds")

print("\nEvents in example 2:")
for event in result_2.log:
    if event.time in (12, 14, 40, 41):
        print(event.time, event.event, event.detail,
              "Queue A:", event.queue_a)
