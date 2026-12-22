"""Stage 15: tests for new fixed-demand scenarios and backward compatibility."""

import unittest

from src.arrival_generator import generate_poisson_arrivals
from src.paired_controller_experiment import (
    SCENARIOS, run_paired_controllers, summarize_paired_comparison
)
from src.replication_experiment import CV_VALUES, HORIZON
from src.webster_controller import design_webster_plan


class TestDemandScenarios(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Only two replications for fast software integration checks.
        cls.high = run_paired_controllers(2, 700, 700)
        cls.asymmetric = run_paired_controllers(2, 650, 250)

    def test_scenario_rates_match_design(self):
        self.assertEqual(SCENARIOS["Moderate"], (350, 350))
        self.assertEqual(SCENARIOS["High"], (700, 700))
        self.assertEqual(SCENARIOS["Asymmetric"], (650, 250))

    def test_demand_scenarios_have_eight_paired_rows(self):
        # Two independent replications at each of four CV levels.
        for rows in (self.high, self.asymmetric):
            self.assertEqual(len(rows), 8)
            self.assertEqual([r["cv"] for r in rows[:4]], CV_VALUES)

    def test_high_demand_plan(self):
        plan = design_webster_plan(700, 700)
        self.assertEqual(plan["cycle"], 105)
        self.assertAlmostEqual(plan["green_a"], 46.5)
        self.assertAlmostEqual(plan["green_b"], 46.5)

    def test_asymmetric_demand_plan(self):
        plan = design_webster_plan(650, 250)
        self.assertEqual(plan["cycle"], 50)
        self.assertGreater(plan["green_a"], plan["green_b"])

    def test_both_controllers_receive_identical_arrival_counts(self):
        for row in self.high + self.asymmetric:
            self.assertEqual(row["webster_arrivals"], row["qr_arrivals"])

    def test_known_seed_matches_high_demand(self):
        a = generate_poisson_arrivals("A", 700, HORIZON, 1234)
        b = generate_poisson_arrivals("B", 700, HORIZON, 5678)
        expected = len(a) + len(b)
        for row in self.high[:4]:
            self.assertEqual(row["webster_arrivals"], expected)

    def test_known_seed_matches_asymmetric_demand(self):
        a = generate_poisson_arrivals("A", 650, HORIZON, 1234)
        b = generate_poisson_arrivals("B", 250, HORIZON, 5678)
        expected = len(a) + len(b)
        for row in self.asymmetric[:4]:
            self.assertEqual(row["qr_arrivals"], expected)

    def test_no_cars_disappear_for_either_controller(self):
        for row in self.high + self.asymmetric:
            self.assertEqual(
                row["webster_arrivals"],
                row["webster_departures"] + row["webster_waiting"]
            )
            self.assertEqual(
                row["qr_arrivals"],
                row["qr_departures"] + row["qr_waiting"]
            )

    def test_difference_is_qr_minus_webster(self):
        for row in self.high + self.asymmetric:
            self.assertAlmostEqual(
                row["difference"], row["qr_tts"] - row["webster_tts"]
            )

    def test_new_scenarios_are_reproducible(self):
        self.assertEqual(
            run_paired_controllers(2, 700, 700), self.high
        )
        self.assertEqual(
            run_paired_controllers(2, 650, 250), self.asymmetric
        )

    def test_moderate_default_is_backward_compatible(self):
        self.assertEqual(
            run_paired_controllers(2),
            run_paired_controllers(2, 350, 350)
        )

    def test_each_cv_summary_counts_two_runs(self):
        for rows in (self.high, self.asymmetric):
            for cv in CV_VALUES:
                summary = summarize_paired_comparison(rows, cv)
                self.assertEqual(summary["runs"], 2)
                self.assertGreaterEqual(summary["qr_worse_fraction"], 0)
                self.assertLessEqual(summary["qr_worse_fraction"], 1)

    def test_unfeasible_demand_is_rejected(self):
        # The Webster plan must be feasible for the requested demand.
        with self.assertRaises(ValueError):
            run_paired_controllers(2, 900, 900)
        with self.assertRaises(ValueError):
            run_paired_controllers(2, -5, 350)


if __name__ == "__main__":
    unittest.main()
