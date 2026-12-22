"""Check that our paired Webster/QR experiment is fair and repeatable."""

import unittest

from src.arrival_generator import generate_poisson_arrivals
from src.paired_controller_experiment import (
    MODERATE_RATE, run_paired_controllers, summarize_paired_comparison
)
from src.replication_experiment import CV_VALUES, HORIZON


class TestPairedControllerExperiment(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Only three runs are needed for basic software checks.
        cls.rows = run_paired_controllers(3)

    def test_each_run_contains_every_cv(self):
        self.assertEqual(len(self.rows), 12)
        for run_number in (1, 2, 3):
            cvs = [row["cv"] for row in self.rows
                   if row["run"] == run_number]
            self.assertEqual(cvs, CV_VALUES)

    def test_same_arrival_count_for_both_controllers(self):
        for row in self.rows:
            self.assertEqual(row["webster_arrivals"], row["qr_arrivals"])

    def test_actual_arrivals_match_seeded_generator(self):
        first_a = generate_poisson_arrivals("A", MODERATE_RATE, HORIZON, 1234)
        first_b = generate_poisson_arrivals("B", MODERATE_RATE, HORIZON, 5678)
        expected = len(first_a) + len(first_b)
        for row in self.rows[:4]:
            self.assertEqual(row["webster_arrivals"], expected)
            self.assertEqual(row["qr_arrivals"], expected)

    def test_cars_are_conserved_in_each_controller(self):
        for row in self.rows:
            self.assertEqual(
                row["webster_arrivals"],
                row["webster_departures"] + row["webster_waiting"]
            )
            self.assertEqual(
                row["qr_arrivals"],
                row["qr_departures"] + row["qr_waiting"]
            )

    def test_first_webster_run_uses_inclusive_boundary(self):
        # Build the first Webster run independently with the SAME
        # explicitly inclusive rule as the new paired comparison.
        from src.headway_generator import HeadwayGenerator
        from src.simulation_engine import FixedTimeDES
        from src.webster_controller import design_webster_plan

        row = self.rows[0]
        cars = (
            generate_poisson_arrivals("A", MODERATE_RATE, HORIZON, 1234) +
            generate_poisson_arrivals("B", MODERATE_RATE, HORIZON, 5678)
        )
        plan = design_webster_plan(MODERATE_RATE, MODERATE_RATE)["plan"]
        headways = HeadwayGenerator(2, 0, 901, 902)
        expected = FixedTimeDES(
            plan, headways.sample, allow_departure_at_green_end=True
        ).run(cars, HORIZON)

        self.assertEqual(row["cv"], 0)
        self.assertEqual(row["webster_arrivals"], 688)
        self.assertEqual(row["webster_departures"], expected.departed_count)
        self.assertAlmostEqual(row["webster_tts"], expected.tts)
        # The historical strict baseline is separately preserved in Stages 1-13.

    def test_difference_is_qr_minus_webster(self):
        for row in self.rows:
            self.assertAlmostEqual(
                row["difference"], row["qr_tts"] - row["webster_tts"]
            )

    def test_replicates_are_reproducible(self):
        self.assertEqual(run_paired_controllers(2), self.rows[:8])

    def test_summary_uses_paired_differences(self):
        # Simple made-up data: differences are -4 and +2.
        sample_rows = [
            {"cv": 0, "webster_tts": 10, "qr_tts": 6, "difference": -4},
            {"cv": 0, "webster_tts": 20, "qr_tts": 22, "difference": 2},
        ]
        info = summarize_paired_comparison(sample_rows, 0)
        self.assertEqual(info["runs"], 2)
        self.assertAlmostEqual(info["mean_difference"], -1)
        self.assertAlmostEqual(info["webster_mean_tts"], 15)
        self.assertAlmostEqual(info["qr_mean_tts"], 14)
        self.assertEqual(info["qr_worse_count"], 1)
        self.assertAlmostEqual(info["qr_worse_fraction"], 0.5)
        with self.assertRaises(ValueError):
            summarize_paired_comparison(sample_rows, 0.15)

    def test_invalid_replication_counts_are_rejected(self):
        for value in (0, 1, 2.5, "30", True):
            with self.assertRaises(ValueError):
                run_paired_controllers(value)


if __name__ == "__main__":
    unittest.main()
