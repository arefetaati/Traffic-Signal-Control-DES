"""Check Webster calculations against simple hand-checkable examples."""

import unittest

from src.webster_controller import design_webster_plan


class TestWebsterController(unittest.TestCase):

    def test_moderate_scenario_matches_fourteen_seconds(self):
        result = design_webster_plan(350, 350)
        self.assertAlmostEqual(result["raw_cycle"], 37.6363636364)
        self.assertEqual(result["cycle"], 40)
        self.assertAlmostEqual(result["green_a"], 14)
        self.assertAlmostEqual(result["green_b"], 14)

    def test_high_demand_requires_longer_greens(self):
        result = design_webster_plan(700, 700)
        self.assertAlmostEqual(result["raw_cycle"], 103.5)
        self.assertEqual(result["cycle"], 105)
        self.assertAlmostEqual(result["green_a"], 46.5)
        self.assertAlmostEqual(result["green_b"], 46.5)

    def test_asymmetric_demand_gives_more_green_to_a(self):
        result = design_webster_plan(650, 250)
        self.assertEqual(result["cycle"], 50)
        self.assertAlmostEqual(result["green_a"], 38 * 650 / 900)
        self.assertAlmostEqual(result["green_b"], 38 * 250 / 900)
        self.assertGreater(result["green_a"], result["green_b"])

    def test_cycle_equals_greens_plus_clearance(self):
        for a, b in [(350, 350), (700, 700), (650, 250)]:
            values = design_webster_plan(a, b)
            plan = values["plan"]
            actual_cycle = (plan.green_a + plan.green_b +
                            2 * (plan.yellow + plan.all_red))
            self.assertAlmostEqual(actual_cycle, values["cycle"])

    def test_plan_can_be_passed_to_fixed_time_engine(self):
        plan = design_webster_plan(350, 350)["plan"]
        self.assertEqual(plan.green_a, 14)
        self.assertEqual(plan.green_b, 14)
        self.assertEqual(plan.yellow, 5)
        self.assertEqual(plan.all_red, 1)

    def test_small_demand_still_respects_minimum_green(self):
        result = design_webster_plan(10, 10)
        self.assertEqual(result["cycle"], 35)
        self.assertGreaterEqual(result["green_a"], 10)
        self.assertGreaterEqual(result["green_b"], 10)

    def test_all_parameters_must_be_positive_finite_numbers(self):
        for arguments in [(0, 350), (-3, 350), (350, 0),
                          (350, 350, 0), (float("nan"), 350)]:
            with self.subTest(arguments=arguments):
                with self.assertRaises(ValueError):
                    design_webster_plan(*arguments)

    def test_oversaturated_demand_is_rejected(self):
        for a, b in [(900, 900), (1000, 900)]:
            with self.assertRaises(ValueError):
                design_webster_plan(a, b)

    def test_cycle_longer_than_maximum_is_rejected(self):
        with self.assertRaises(ValueError):
            design_webster_plan(750, 750)

    def test_tiny_minor_road_demand_needs_revised_green_split(self):
        # Do not quietly assign a green shorter than minimum_green.
        with self.assertRaises(ValueError):
            design_webster_plan(650, 50)

    def test_plan_stays_same_across_repeated_calls(self):
        first = design_webster_plan(650, 250)
        second = design_webster_plan(650, 250)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
