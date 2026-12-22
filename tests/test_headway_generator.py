"""Check that discharge headways are generated correctly."""

import unittest
from statistics import mean, pstdev

from src.headway_generator import HeadwayGenerator
from src.arrival_generator import generate_poisson_arrivals
from src.simulation_engine import FixedTimeDES, FixedTimePlan


class TestHeadwayGenerator(unittest.TestCase):

    def test_zero_cv_gives_constant_two_seconds(self):
        generator = HeadwayGenerator(2, 0, 901, 902)
        values_a = [generator.sample("A") for _ in range(20)]
        values_b = [generator.sample("B") for _ in range(20)]
        self.assertEqual(values_a, [2] * 20)
        self.assertEqual(values_b, [2] * 20)

    def test_same_seeds_repeat_the_same_headways(self):
        first = HeadwayGenerator(2, 0.30, 901, 902)
        second = HeadwayGenerator(2, 0.30, 901, 902)
        values_1 = [first.sample("A") for _ in range(20)]
        values_2 = [second.sample("A") for _ in range(20)]
        self.assertEqual(values_1, values_2)

    def test_every_random_headway_is_positive(self):
        generator = HeadwayGenerator(2, 0.50, 901, 902)
        values = [generator.sample("A") for _ in range(1000)]
        self.assertTrue(all(value > 0 for value in values))

    def test_sample_mean_and_cv_are_near_the_targets(self):
        # A large sample should be close to the theoretical mean and CV.
        for cv in [0.15, 0.30, 0.50]:
            generator = HeadwayGenerator(2, cv, 901, 902)
            values = [generator.sample("A") for _ in range(20000)]
            sample_mean = mean(values)
            sample_cv = pstdev(values) / sample_mean

            self.assertAlmostEqual(sample_mean, 2, delta=0.04)
            self.assertAlmostEqual(sample_cv, cv, delta=0.04)

    def test_the_two_roads_use_separate_random_streams(self):
        generator = HeadwayGenerator(2, 0.30, 901, 902)
        first_b = generator.sample("B")

        # Taking samples for A must not change the next sample for B.
        for _ in range(30):
            generator.sample("A")
        second_b = generator.sample("B")

        fresh_generator = HeadwayGenerator(2, 0.30, 901, 902)
        self.assertEqual(first_b, fresh_generator.sample("B"))
        self.assertEqual(second_b, fresh_generator.sample("B"))

    def test_invalid_parameters_are_rejected(self):
        with self.assertRaises(ValueError):
            HeadwayGenerator(0, 0.30, 901, 902)
        with self.assertRaises(ValueError):
            HeadwayGenerator(2, -0.1, 901, 902)

        generator = HeadwayGenerator(2, 0, 901, 902)
        with self.assertRaises(ValueError):
            generator.sample("C")

    def test_cv_zero_matches_the_old_fixed_headway_result(self):
        # Keeping CV = 0 must reproduce the verified one-hour example.
        horizon = 3600
        cars_a = generate_poisson_arrivals("A", 350, horizon, 1234)
        cars_b = generate_poisson_arrivals("B", 350, horizon, 5678)

        generator = HeadwayGenerator(2, 0, 901, 902)
        simulation = FixedTimeDES(FixedTimePlan(14, 14), generator.sample)
        result = simulation.run(cars_a + cars_b, horizon)

        self.assertEqual(result.arrived_count, 688)
        self.assertEqual(result.departed_count, 683)
        self.assertAlmostEqual(result.tts, 9765.80, places=1)


if __name__ == "__main__":
    unittest.main()
