"""Check when cars can cross and when a new headway is needed."""

import unittest

from src.simulation_engine import Arrival, FixedTimeDES, FixedTimePlan


class TestHeadwayTiming(unittest.TestCase):

    def test_empty_queue_later_car_may_exit_immediately(self):
        # A3 arrives long after A2 leaves, so it has no waiting time.
        def two_seconds(road):
            return 2.0

        cars = [
            Arrival(1, "A", "A1"),
            Arrival(1.5, "A", "A2"),
            Arrival(10, "A", "A3"),
            Arrival(10.5, "A", "A4"),
        ]
        simulation = FixedTimeDES(FixedTimePlan(14, 14), two_seconds)
        result = simulation.run(cars, 14)

        self.assertEqual(result.departures, {
            "A1": 1, "A2": 3, "A3": 10, "A4": 12
        })
        self.assertEqual(result.tts, 3)

    def test_headway_is_sampled_after_every_exit(self):
        # The engine sets the next allowed departure time after each exit.
        # It does this even if nobody is currently waiting.
        samples = []

        def record_headway(road):
            samples.append(road)
            return 2.0

        cars = [
            Arrival(1, "A", "A1"),
            Arrival(1.5, "A", "A2"),
            Arrival(10, "A", "A3"),
            Arrival(10.5, "A", "A4"),
        ]
        simulation = FixedTimeDES(FixedTimePlan(14, 14), record_headway)
        simulation.run(cars, 14)

        self.assertEqual(samples, ["A", "A", "A", "A"])

    def test_green_interrupts_a_scheduled_departure(self):
        # A2 would leave at 12 + 3 = 15, after A green ends at 14.
        # It must wait for the next A green at 40, then use 1 second.
        headways = [3.0, 1.0, 2.0]

        def next_headway(road):
            return headways.pop(0)

        cars = [Arrival(12, "A", "A1"), Arrival(12, "A", "A2")]
        simulation = FixedTimeDES(FixedTimePlan(14, 14), next_headway)
        result = simulation.run(cars, 43)

        self.assertEqual(result.departures, {"A1": 12, "A2": 41})
        self.assertEqual(result.tts, 29)
        self.assertEqual(headways, [])

    def test_exact_green_end_does_not_allow_departure(self):
        # A2 is scheduled at exactly 14, but the green ends first.
        # A2 leaves after the next green begins at 40.
        headways = [2.0, 1.0, 2.0]

        def next_headway(road):
            return headways.pop(0)

        cars = [Arrival(12, "A", "A1"), Arrival(12, "A", "A2")]
        simulation = FixedTimeDES(FixedTimePlan(14, 14), next_headway)
        result = simulation.run(cars, 43)

        self.assertEqual(result.departures["A2"], 41)
        for event in result.log:
            if event.time == 14:
                self.assertNotEqual(event.event, "DEPARTURE")

    def test_red_queue_waits_a_full_headway_after_green_starts(self):
        # B turns green at 20. With a 3-second headway,
        # B1 exits at 23 and B2 at 26.
        def three_seconds(road):
            return 3.0

        cars = [Arrival(3, "B", "B1"), Arrival(4, "B", "B2")]
        simulation = FixedTimeDES(FixedTimePlan(14, 14), three_seconds)
        result = simulation.run(cars, 29)

        self.assertEqual(result.departures, {"B1": 23, "B2": 26})
        self.assertEqual(result.tts, 42)


if __name__ == "__main__":
    unittest.main()
