"""Example with seven known vehicle arrivals (no random data yet)."""

from src.simulation_engine import Arrival, FixedTimeDES, FixedTimePlan


def two_seconds(_road):
    # All queued vehicles use a constant 2-second discharge headway.
    return 2.0


# These arrival times were chosen by hand for our first verification test.
arrivals = [
    Arrival(1, "A", "A1"), Arrival(2, "A", "A2"),
    Arrival(4, "A", "A3"), Arrival(13, "A", "A4"),
    Arrival(3, "B", "B1"), Arrival(7, "B", "B2"),
    Arrival(15, "B", "B3"),
]

# The light stays green for 14 seconds for A and 14 seconds for B.
plan = FixedTimePlan(green_a=14, green_b=14)
simulation = FixedTimeDES(plan, two_seconds)
result = simulation.run(arrivals, horizon=42)

print("Time | Event      | Details                  | Phase               | Queue A | Queue B")
for e in result.log:
    print(f"{e.time:4.0f} | {e.event:<10} | {e.detail:<24} | {e.phase:<19} | {e.queue_a:^7} | {e.queue_b:^7}")

print("\nVehicle | Arrival | Departure | Time in system")
for car in sorted(arrivals, key=lambda c: c.vehicle_id):
    print(f"{car.vehicle_id:7} | {car.time:7.0f} | {result.departures[car.vehicle_id]:9.0f} | {result.sojourns[car.vehicle_id]:14.0f}")

print("\nTTS =", result.tts, "vehicle-seconds")
print("Arrived:", result.arrived_count, "Departed:", result.departed_count)
print("Remaining:", result.remaining)
