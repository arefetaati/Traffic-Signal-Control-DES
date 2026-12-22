"""Test repeated strict-versus-inclusive green-end comparisons."""

import unittest

from src.replication_experiment import CV_VALUES, run_replications


class TestGreenEndReplications(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Five repetitions are enough for quick software verification.
        cls.strict = run_replications(5)
        cls.inclusive = run_replications(5, allow_departure_at_green_end=True)

    def test_all_four_cv_values_use_both_rules(self):
        self.assertEqual(len(self.strict), 20)
        self.assertEqual(len(self.inclusive), 20)
        for run_number in range(1, 6):
            values = [row["cv"] for row in self.strict
                      if row["run"] == run_number]
            self.assertEqual(values, CV_VALUES)

    def test_same_vehicle_arrivals_for_both_rules(self):
        for strict, inclusive in zip(self.strict, self.inclusive):
            self.assertEqual(strict["run"], inclusive["run"])
            self.assertEqual(strict["cv"], inclusive["cv"])
            self.assertEqual(strict["arrivals"], inclusive["arrivals"])

    def test_strict_is_still_the_default(self):
        self.assertEqual(self.strict, run_replications(5, False))

    def test_deterministic_headway_is_sensitive_to_boundary_rule(self):
        # The 14-second green has a special exact boundary tie at CV = 0.
        differences = []
        for strict, inclusive in zip(self.strict, self.inclusive):
            if strict["cv"] == 0:
                differences.append(strict["tts"] - inclusive["tts"])
        self.assertTrue(all(value > 0 for value in differences))

    def test_random_headways_do_not_hit_exact_boundary_in_pilot(self):
        # With continuous headways, exact green-end ties are extremely rare.
        for strict, inclusive in zip(self.strict, self.inclusive):
            if strict["cv"] > 0:
                self.assertAlmostEqual(strict["tts"], inclusive["tts"])
                self.assertEqual(strict["departures"], inclusive["departures"])

    def test_vehicle_counts_are_conserved(self):
        for row in self.strict + self.inclusive:
            self.assertEqual(row["arrivals"],
                             row["departures"] + row["waiting"])


if __name__ == "__main__":
    unittest.main()
