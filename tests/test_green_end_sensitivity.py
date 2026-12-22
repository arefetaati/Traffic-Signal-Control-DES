"""Check strict and inclusive rules for departures at green boundaries."""

import unittest

from src.simulation_engine import Arrival, FixedTimeDES, FixedTimePlan


def two_seconds(road):
    return 2.0


class TestGreenEndSensitivity(unittest.TestCase):

    def test_strict_rule_keeps_old_result(self):
        # Default rule: signal ends at 14 before A2 can leave.
        cars = [Arrival(12, "A", "A1"), Arrival(12, "A", "A2")]
        result = FixedTimeDES(FixedTimePlan(14, 14), two_seconds).run(
            cars, 43
        )
        self.assertEqual(result.departures["A2"], 42)
        self.assertEqual(result.tts, 30)

    def test_inclusive_rule_allows_exact_boundary_exit(self):
        # Optional rule: A2 leaves exactly at the 14-second boundary.
        cars = [Arrival(12, "A", "A1"), Arrival(12, "A", "A2")]
        simulation = FixedTimeDES(
            FixedTimePlan(14, 14), two_seconds,
            allow_departure_at_green_end=True
        )
        result = simulation.run(cars, 43)
        self.assertEqual(result.departures, {"A1": 12, "A2": 14})
        self.assertEqual(result.tts, 2)

    def test_both_rules_agree_when_there_is_no_exact_tie(self):
        # A2 leaves at 13 rather than at the green boundary.
        cars = [Arrival(11, "A", "A1"), Arrival(11, "A", "A2")]
        strict = FixedTimeDES(FixedTimePlan(14, 14), two_seconds).run(
            cars, 18
        )
        inclusive = FixedTimeDES(
            FixedTimePlan(14, 14), two_seconds,
            allow_departure_at_green_end=True
        ).run(cars, 18)
        self.assertEqual(strict.departures, inclusive.departures)
        self.assertEqual(strict.tts, inclusive.tts)

    def test_both_rules_forbid_departure_after_green(self):
        # Departure at 15 is too late under either rule.
        def three_seconds(road):
            return 3.0

        cars = [Arrival(12, "A", "A1"), Arrival(12, "A", "A2")]
        strict = FixedTimeDES(FixedTimePlan(14, 14), three_seconds).run(
            cars, 44
        )
        inclusive = FixedTimeDES(
            FixedTimePlan(14, 14), three_seconds,
            allow_departure_at_green_end=True
        ).run(cars, 44)
        self.assertEqual(strict.departures["A2"], 43)
        self.assertEqual(inclusive.departures["A2"], 43)

    def test_invalid_boundary_option_is_rejected(self):
        with self.assertRaises(ValueError):
            FixedTimeDES(
                FixedTimePlan(14, 14), two_seconds,
                allow_departure_at_green_end="yes"
            )


if __name__ == "__main__":
    unittest.main()
