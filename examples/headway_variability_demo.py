"""Show how changing CV affects random departure headways.

This example only generates headways. It does not run the intersection yet.
"""

from statistics import mean, pstdev

from src.headway_generator import HeadwayGenerator


# Keep the average headway at 2 seconds for every experiment.
mean_headway = 2.0
cv_values = [0, 0.15, 0.30, 0.50]
number_of_samples = 20000

for cv in cv_values:
    # Create a fresh generator for each CV.
    # The same seeds make repeated runs reproducible.
    generator = HeadwayGenerator(mean_headway, cv, seed_a=901, seed_b=902)

    # Sample many headways from approach A to check the distribution.
    headways = []
    for i in range(number_of_samples):
        headways.append(generator.sample("A"))

    sample_mean = mean(headways)
    sample_sd = pstdev(headways)

    # CV is standard deviation divided by the mean.
    sample_cv = sample_sd / sample_mean

    print("\nTarget CV:", cv)
    print("First 5 headways (seconds):")
    for value in headways[:5]:
        print(round(value, 3))

    print("Sample mean:", round(sample_mean, 3), "seconds")
    print("Sample standard deviation:", round(sample_sd, 3), "seconds")
    print("Sample CV:", round(sample_cv, 3))
