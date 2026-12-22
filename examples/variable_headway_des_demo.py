"""Run the same one-hour arrivals using four headway variability levels."""

from src.arrival_generator import generate_poisson_arrivals
from src.headway_generator import HeadwayGenerator
from src.simulation_engine import FixedTimeDES, FixedTimePlan


# Step 1: Use the same random vehicle arrivals in all four runs.
horizon = 3600
cars_a = generate_poisson_arrivals("A", 350, horizon, 1234)
cars_b = generate_poisson_arrivals("B", 350, horizon, 5678)
all_cars = cars_a + cars_b

# Step 2: Keep the signal timings and average headway unchanged.
signal_plan = FixedTimePlan(green_a=14, green_b=14)
mean_headway = 2.0
cv_values = [0.0, 0.15, 0.30, 0.50]

print("Total arrivals:", len(all_cars))
print("All runs use the same arrivals and fixed-time signal plan.")
print("Mean discharge headway:", mean_headway, "seconds\n")

# Step 3: Change only the headway variability (CV).
for cv in cv_values:
    # Create a fresh generator so each CV run starts from fixed seeds.
    headways = HeadwayGenerator(mean_headway, cv, 901, 902)

    # Pass the sample method to the DES. The engine calls it for each
    # required departure headway on approach A or B.
    simulation = FixedTimeDES(signal_plan, headways.sample)
    result = simulation.run(all_cars, horizon)

    waiting = len(result.remaining["A"]) + len(result.remaining["B"])

    print("CV:", cv,
          "| Departed:", result.departed_count,
          "| Waiting:", waiting,
          "| TTS:", round(result.tts, 2))

# Step 4: Print five sample headways to see how CV changes the gaps.
# This generator is separate from the simulation, so previewing samples
# does not change any of the runs above.
print("\nExample headways for CV = 0.30:")
preview = HeadwayGenerator(mean_headway, 0.30, 901, 902)
for number in range(1, 6):
    print("Sample", number, ":", round(preview.sample("A"), 3), "seconds")
