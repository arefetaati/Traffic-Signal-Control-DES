"""Stage 14: test the same inclusive, non-extending green-end rule.

These tiny examples verify the precise moments at which vehicles may exit.
"""

import unittest

from src.simulation_engine import Arrival, FixedTimeDES, FixedTimePlan
from src.queue_responsive_engine import QueueResponsiveDES, QueueResponsivePlan


def headway_two(_road):
    return 2.0


class TestSharedGreenEndRule(unittest.TestCase):

    def test_webster_exact_green_end_is_inclusive(self):
        cars = [Arrival(12, "A", "A1"), Arrival(12, "A", "A2")]
        result = FixedTimeDES(
            FixedTimePlan(14, 14), headway_two,
            allow_departure_at_green_end=True
        ).run(cars, 43)
        self.assertEqual(result.departures, {"A1": 12, "A2": 14})
        self.assertEqual(result.tts, 2)

    def test_webster_later_departure_must_wait_for_next_green(self):
        def three_seconds(_road):
            return 3.0
        cars = [Arrival(12, "A", "A1"), Arrival(12, "A", "A2")]
        result = FixedTimeDES(
            FixedTimePlan(14, 14), three_seconds,
            allow_departure_at_green_end=True
        ).run(cars, 44)
        self.assertEqual(result.departures["A1"], 12)
        self.assertEqual(result.departures["A2"], 43)

    def test_qr_exact_switch_time_departure_is_inclusive(self):
        # A1 free-flows at 8. A2 then needs 2 s, departing at 10.
        # A green ends at 10 because the other approach has a waiting car.
        cars = [Arrival(8, "A", "A1"), Arrival(8, "A", "A2"),
                Arrival(1, "B", "B1")]
        result = QueueResponsiveDES(
            QueueResponsivePlan(), headway_two
        ).run(cars, 20)
        self.assertEqual(result.departures["A2"], 10)
        self.assertTrue(any(e.time == 10 and e.phase == "A_YELLOW"
                            for e in result.log))

    def test_qr_later_departure_is_canceled_and_restarted(self):
        # The QR threshold is 2 vehicles. Three cars on B versus one
        # waiting on A are needed to request a switch at time 10.
        cars = [Arrival(9, "A", "A1"), Arrival(9, "A", "A2"),
                Arrival(1, "B", "B1"), Arrival(1, "B", "B2"),
                Arrival(1, "B", "B3")]
        result = QueueResponsiveDES(
            QueueResponsivePlan(), headway_two
        ).run(cars, 40)
        self.assertEqual(result.departures["A1"], 9)
        self.assertEqual(result.departures["B1"], 18)
        self.assertTrue(any(e.event == "SIGNAL" and
                            e.phase == "A_YELLOW" and e.time == 10
                            for e in result.log))
        # The originally scheduled departure at 11 must be canceled.
        # A2 may only exit on its next A green with a NEW headway.
        self.assertGreater(result.departures["A2"], 11)
        self.assertFalse(any(e.event == "DEPARTURE" and e.time == 11
                             for e in result.log))

    def test_qr_no_extra_green_extension_after_decision(self):
        # A has a continuously occupied queue until the max threshold.
        cars = [Arrival(0, "A", "A" + str(i))
                for i in range(1, 51)]
        cars.append(Arrival(0, "B", "B1"))
        result = QueueResponsiveDES(
            QueueResponsivePlan(), headway_two
        ).run(cars, 71)
        yellows = [e.time for e in result.log
                   if e.event == "SIGNAL" and e.phase == "A_YELLOW"]
        self.assertEqual(yellows[0], 60)
        self.assertEqual(result.departures["B1"], 68)
        self.assertFalse(any(e.event == "DEPARTURE" and e.time == 62
                             for e in result.log))

    def test_qr_no_departure_in_yellow_or_all_red(self):
        # The QR threshold is 2 vehicles. Three cars on B versus one
        # waiting on A are needed to request a switch at time 10.
        cars = [Arrival(9, "A", "A1"), Arrival(9, "A", "A2"),
                Arrival(1, "B", "B1"), Arrival(1, "B", "B2"),
                Arrival(1, "B", "B3")]
        result = QueueResponsiveDES(
            QueueResponsivePlan(), headway_two
        ).run(cars, 40)
        for entry in result.log:
            if entry.event in ("DEPARTURE", "FREE_FLOW"):
                self.assertTrue(entry.phase.endswith("_GREEN"))

    def test_qr_remaining_count_and_tts_with_canceled_exit(self):
        # Three B cars ensure the opposite queue exceeds A by two,
        # so the controller ends A green at time 10.
        cars = [Arrival(9, "A", "A1"), Arrival(9, "A", "A2"),
                Arrival(1, "B", "B1"), Arrival(1, "B", "B2"),
                Arrival(1, "B", "B3")]
        result = QueueResponsiveDES(
            QueueResponsivePlan(), headway_two
        ).run(cars, 20)
        self.assertEqual(result.remaining["A"], ["A2"])
        self.assertEqual(result.remaining["B"], ["B3"])
        self.assertEqual(result.departures["A1"], 9)
        self.assertEqual(result.departures["B1"], 18)
        self.assertEqual(result.departures["B2"], 20)
        # A2 waits 11 s; B1 17 s; B2 19 s; B3 19 s at the horizon.
        self.assertAlmostEqual(result.tts, 11 + 17 + 19 + 19)
        remaining = len(result.remaining["A"]) + len(result.remaining["B"])
        self.assertEqual(result.arrived_count, result.departed_count + remaining)


if __name__ == "__main__":
    unittest.main()
