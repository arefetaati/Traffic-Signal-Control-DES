"""Generate fixed or random departure headways for the two approaches."""

import math
import random


class HeadwayGenerator:
    """Give the DES one departure headway at a time for approach A or B."""

    def __init__(self, mean_headway, cv, seed_a, seed_b):
        # Headways must be positive, and variability cannot be negative.
        if not math.isfinite(mean_headway) or mean_headway <= 0:
            raise ValueError("Mean headway must be positive")
        if not math.isfinite(cv) or cv < 0:
            raise ValueError("CV must be zero or greater")

        self.mean_headway = mean_headway
        self.cv = cv

        # Keep a separate random-number generator for each approach.
        self.random_a = random.Random(seed_a)
        self.random_b = random.Random(seed_b)

        # Convert the required mean and CV into lognormal parameters.
        # These values are needed only when CV is greater than zero.
        self.sigma = math.sqrt(math.log(1 + cv * cv))
        self.mu = math.log(mean_headway) - (self.sigma * self.sigma) / 2

    def sample(self, road):
        """Return the next headway, measured in seconds."""
        if road not in ("A", "B"):
            raise ValueError("Road must be A or B")

        # CV = 0 means that every headway is exactly the mean.
        if self.cv == 0:
            return self.mean_headway

        # CV > 0 means that each headway is a positive random value.
        if road == "A":
            return self.random_a.lognormvariate(self.mu, self.sigma)
        return self.random_b.lognormvariate(self.mu, self.sigma)
