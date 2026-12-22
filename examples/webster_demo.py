"""Calculate Webster timings before running the existing fixed-time DES."""

from src.arrival_generator import generate_poisson_arrivals
from src.headway_generator import HeadwayGenerator
from src.simulation_engine import FixedTimeDES
from src.webster_controller import design_webster_plan


# Step 1: Compare plans designed for three traffic-demand scenarios.
scenarios = [
    ("Moderate", 350, 350),
    ("High", 700, 700),
    ("Asymmetric", 650, 250),
]

print("WEBSTER FIXED-TIME SIGNAL DESIGN")
for name, demand_a, demand_b in scenarios:
    values = design_webster_plan(demand_a, demand_b)
    print(name, "| cycle:", values["cycle"],
          "| A green:", round(values["green_a"], 2),
          "| B green:", round(values["green_b"], 2))

# Step 2: Use the Moderate Webster plan with the original arrival seeds.
horizon = 3600
cars_a = generate_poisson_arrivals("A", 350, horizon, 1234)
cars_b = generate_poisson_arrivals("B", 350, horizon, 5678)
all_cars = cars_a + cars_b

# Step 3: CV = 0 means that every departure headway is exactly 2 seconds.
headways = HeadwayGenerator(2, 0, 901, 902)
webster = design_webster_plan(350, 350)
simulation = FixedTimeDES(webster["plan"], headways.sample)
result = simulation.run(all_cars, horizon)

print("\nOne-hour Moderate Webster demonstration")
print("Arrivals:", result.arrived_count)
print("Departures:", result.departed_count)
print("Waiting A:", len(result.remaining["A"]))
print("Waiting B:", len(result.remaining["B"]))
print("TTS:", round(result.tts, 2), "vehicle-seconds")

print("\nThis is the same 14/14 timing as our earlier Moderate pilot.")
print("Other demand scenarios use their own calculated Webster timings.")
