"""Check the repeated traffic experiment and summary calculations."""

import unittest
from math import sqrt

from src.replication_experiment import CV_VALUES, run_replications, summarize


class TestMultipleReplications(unittest.TestCase):

    def test_each_run_contains_all_four_cv_values(self):
        rows = run_replications(3)
        self.assertEqual(len(rows), 12)
        for run_number in [1, 2, 3]:
            cvs = [row["cv"] for row in rows if row["run"] == run_number]
            self.assertEqual(cvs, CV_VALUES)

    def test_same_arrivals_are_used_for_each_cv(self):
        rows = run_replications(3)
        for run_number in [1, 2, 3]:
            counts = [row["arrivals"] for row in rows
                      if row["run"] == run_number]
            self.assertEqual(len(set(counts)), 1)

    def test_first_run_matches_our_previous_baseline(self):
        rows = run_replications(2)
        first_baseline = rows[0]
        self.assertEqual(first_baseline["cv"], 0.0)
        self.assertEqual(first_baseline["arrivals"], 688)
        self.assertEqual(first_baseline["departures"], 683)
        self.assertEqual(first_baseline["waiting"], 5)
        self.assertAlmostEqual(first_baseline["tts"], 9765.80, places=2)

    def test_repeating_with_same_seeds_gives_same_results(self):
        first = run_replications(2)
        second = run_replications(2)
        self.assertEqual(first, second)

    def test_no_vehicles_are_lost(self):
        rows = run_replications(3)
        for row in rows:
            self.assertEqual(row["arrivals"],
                             row["departures"] + row["waiting"])

    def test_summary_matches_a_small_manual_example(self):
        # For [10, 20, 30], the mean is 20 and sample SD is 10.
        summary = summarize([10, 20, 30])
        margin = 1.96 * 10 / sqrt(3)
        self.assertEqual(summary["mean"], 20)
        self.assertEqual(summary["sd"], 10)
        self.assertAlmostEqual(summary["ci_low"], 20 - margin)
        self.assertAlmostEqual(summary["ci_high"], 20 + margin)

    def test_invalid_replication_counts_are_rejected(self):
        for count in [0, 1, 2.5, "30"]:
            with self.assertRaises(ValueError):
                run_replications(count)
        with self.assertRaises(ValueError):
            summarize([10])


if __name__ == "__main__":
    unittest.main()
