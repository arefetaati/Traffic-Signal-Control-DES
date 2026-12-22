import unittest

from src.queue_responsive_engine import QueueResponsiveDES, QueueResponsivePlan
from src.simulation_engine import Arrival
from stage17.run import compare, green_lengths


class RelativeRuleTests(unittest.TestCase):
    def test_default_still_uses_two_cars(self):
        self.assertTrue(QueueResponsivePlan().other_queue_is_larger(100, 102))

    def test_exact_boundary(self):
        plan = QueueResponsivePlan(use_relative_rule=True)
        self.assertFalse(plan.other_queue_is_larger(100, 149))
        self.assertTrue(plan.other_queue_is_larger(100, 150))
        self.assertTrue(plan.other_queue_is_larger(100, 151))

    def test_odd_queue(self):
        plan = QueueResponsivePlan(use_relative_rule=True)
        self.assertFalse(plan.other_queue_is_larger(5, 7))
        self.assertTrue(plan.other_queue_is_larger(5, 8))

    def test_reject_string(self):
        with self.assertRaises(ValueError):
            QueueResponsivePlan(use_relative_rule="False")

    def lengths(self, a, b, horizon):
        # A long headway holds the queues steady throughout the first green.
        cars = [Arrival(1, "A", "A" + str(i)) for i in range(a)]
        cars += [Arrival(1, "B", "B" + str(i)) for i in range(b)]
        plan = QueueResponsivePlan(use_relative_rule=True)
        result = QueueResponsiveDES(plan, lambda road: 100).run(cars, horizon)
        return green_lengths(result.log)

    def test_minimum_and_empty_active_queue(self):
        self.assertEqual(self.lengths(0, 3, 15), [10])

    def test_nonempty_queues_switch_early(self):
        self.assertEqual(self.lengths(11, 15, 15), [10])

    def test_balanced_queues_reach_maximum(self):
        self.assertEqual(self.lengths(101, 102, 65), [60])

    def test_no_opposing_traffic(self):
        self.assertEqual(self.lengths(10, 0, 65), [])

    def test_paired_difference(self):
        fixed, original, check, relative = compare("High", 0, 2)
        for row in [fixed, original, check]:
            self.assertAlmostEqual(row["relative_minus_policy"],
                                   relative["mean_tts"] - row["mean_tts"])
