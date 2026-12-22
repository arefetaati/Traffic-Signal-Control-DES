"""Compare two ways of handling a car leaving exactly when green ends."""

from src.simulation_engine import Arrival, FixedTimeDES, FixedTimePlan


def two_seconds(road):
    # Each car needs 2 seconds of departure spacing.
    return 2.0


# A is green from second 0 until second 14.
# Both cars arrive at second 12.
# A1 leaves immediately, so A2 is scheduled to leave at second 14.
cars = [Arrival(12, "A", "A1"), Arrival(12, "A", "A2")]
plan = FixedTimePlan(green_a=14, green_b=14)

print("A2 is scheduled to depart at exactly second 14.\n")

# Current rule: green ends first, so A2 waits for the next A green.
strict_simulation = FixedTimeDES(plan, two_seconds)
strict_result = strict_simulation.run(cars, horizon=43)

# Sensitivity rule: a departure at exactly 14 happens before green ends.
inclusive_simulation = FixedTimeDES(
    plan, two_seconds, allow_departure_at_green_end=True
)
inclusive_result = inclusive_simulation.run(cars, horizon=43)

print("Strict rule (departure time must be before green ends):")
print("A2 departs at:", strict_result.departures["A2"])
print("TTS:", strict_result.tts, "vehicle-seconds")

print("\nInclusive rule (departure at exact green end is allowed):")
print("A2 departs at:", inclusive_result.departures["A2"])
print("TTS:", inclusive_result.tts, "vehicle-seconds")

# The engine remains unchanged for every existing example that does not
# pass allow_departure_at_green_end=True.
print("\nThe default rule is still the strict rule.")
