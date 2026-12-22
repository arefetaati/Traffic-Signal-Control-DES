"""Run the queue-responsive controller with random vehicle arrivals."""

from src.arrival_generator import generate_poisson_arrivals
from src.headway_generator import HeadwayGenerator
from src.queue_responsive_engine import QueueResponsiveDES, QueueResponsivePlan


# Step 1: Generate the same one-hour arrivals used in earlier examples.
horizon = 3600
cars_a = generate_poisson_arrivals("A", 350, horizon, 1234)
cars_b = generate_poisson_arrivals("B", 350, horizon, 5678)
all_cars = cars_a + cars_b

# Step 2: Keep the headway fixed at 2 seconds for this first controller demo.
headways = HeadwayGenerator(2, 0, 901, 902)

# Step 3: The controller decides when to change green, based on queues.
plan = QueueResponsivePlan(
    min_green=10,
    max_green=60,
    queue_difference=2,
    check_interval=1,
    yellow=5,
    all_red=1,
)
simulation = QueueResponsiveDES(plan, headways.sample)
result = simulation.run(all_cars, horizon)

print("Queue-responsive controller, first one-hour demonstration")
print("Arrivals:", result.arrived_count)
print("Departures:", result.departed_count)
print("Waiting A:", len(result.remaining["A"]))
print("Waiting B:", len(result.remaining["B"]))
print("TTS:", round(result.tts, 2), "vehicle-seconds")

# Step 4: Print the first 12 light changes so we can inspect the decisions.
print("\nFirst 12 signal changes:")
signal_changes = [event for event in result.log if event.event == "SIGNAL"]
for event in signal_changes[:12]:
    print(round(event.time, 2), event.phase,
          "Queue A:", event.queue_a, "Queue B:", event.queue_b)

# Step 5: Show the first five requests to switch to the other approach.
print("\nFirst five requests to change the green:")
requests = [event for event in result.log if event.event == "REQUEST"]
for event in requests[:5]:
    print(round(event.time, 2), event.detail)
