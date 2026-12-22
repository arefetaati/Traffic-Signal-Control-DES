"""Small checks for comparing different numbers of replications."""

import unittest

from examples.replication_count_comparison import get_tts_values
from src.replication_experiment import CV_VALUES, run_replications, summarize


class TestReplicationCountComparison(unittest.TestCase):

    def test_selects_only_one_cv_and_requested_runs(self):
        # Small made-up results make this easy to check by hand.
        rows = [
            {"run": 1, "cv": 0.15, "tts": 10},
            {"run": 1, "cv": 0.50, "tts": 20},
            {"run": 2, "cv": 0.15, "tts": 30},
            {"run": 3, "cv": 0.15, "tts": 50},
        ]
        self.assertEqual(get_tts_values(rows, 0.15, 2), [10, 30])
        self.assertEqual(get_tts_values(rows, 0.50, 2), [20])

    def test_larger_count_includes_all_earlier_values(self):
        rows = run_replications(5)
        for cv in CV_VALUES:
            first_three = get_tts_values(rows, cv, 3)
            first_five = get_tts_values(rows, cv, 5)
            self.assertEqual(len(first_three), 3)
            self.assertEqual(len(first_five), 5)
            self.assertEqual(first_five[:3], first_three)

    def test_running_five_does_not_change_first_three(self):
        three_runs = run_replications(3)
        five_runs = run_replications(5)
        self.assertEqual(three_runs, five_runs[:len(three_runs)])

    def test_first_30_reproduce_previous_standard_deviations(self):
        rows = run_replications(30)
        sd_15 = summarize(get_tts_values(rows, 0.15, 30))["sd"]
        sd_50 = summarize(get_tts_values(rows, 0.50, 30))["sd"]
        self.assertAlmostEqual(sd_15, 862.45, places=2)
        self.assertAlmostEqual(sd_50, 862.62, places=2)

    def test_each_replication_keeps_same_arrivals_for_all_cv_values(self):
        rows = run_replications(4)
        for number in range(1, 5):
            arrival_counts = [row["arrivals"] for row in rows
                              if row["run"] == number]
            self.assertEqual(len(arrival_counts), 4)
            self.assertEqual(len(set(arrival_counts)), 1)


if __name__ == "__main__":
    unittest.main()
