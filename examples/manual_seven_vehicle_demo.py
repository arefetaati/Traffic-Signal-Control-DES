"""Run at repository root: python -m examples.manual_seven_vehicle_demo"""
from src.simulation_engine import Arrival, FixedTimeDES, FixedTimePlan

def two_seconds(_):
    return 2.0

arrivals = [
    Arrival(1, "A", "A1"), Arrival(2, "A", "A2"),
    Arrival(4, "A", "A3"), Arrival(13, "A", "A4"),
    Arrival(3, "B", "B1"), Arrival(7, "B", "B2"),
    Arrival(15, "B", "B3"),
]
result = FixedTimeDES(FixedTimePlan(14, 14), two_seconds).run(arrivals, 42)

print("Time  Event       Details                         Phase              Q(A) Q(B)")
for e in result.log:
    print(f"{e.time:4.0f}  {e.event:<11} {e.detail:<31} {e.phase:<18} {e.queue_a:>3} {e.queue_b:>3}")
print("\nVehicle  Arrival  Departure  Time in system")
for a in sorted(arrivals, key=lambda x: (x.approach, x.vehicle_id)):
    print(f"{a.vehicle_id:<8} {a.time:<8} {result.departures[a.vehicle_id]:<10} {result.sojourns[a.vehicle_id]}")
print(f"\nTTS = {result.tts:.0f} vehicle-seconds")
print(f"Arrived: {result.arrived_count}; departed: {result.departed_count}")
print(f"Remaining: {result.remaining}")
