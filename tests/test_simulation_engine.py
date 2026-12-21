"""Test the fixed-time intersection with small examples we can check by hand."""
import unittest
from src.simulation_engine import Arrival, FixedTimeDES, FixedTimePlan


def two_seconds(_road):
    return 2.0


class TestFixedTimeDES(unittest.TestCase):
    def setUp(self):
        self.sim = FixedTimeDES(FixedTimePlan(14, 14), two_seconds)

    def test_first_arrival_to_empty_green_crosses_immediately(self):
        result = self.sim.run([Arrival(1, "A", "A1")], 10)
        self.assertEqual(result.departures["A1"], 1)
        self.assertEqual(result.tts, 0)

    def test_next_car_respects_two_second_departure_spacing(self):
        result = self.sim.run([Arrival(1, "A", "A1"), Arrival(2, "A", "A2")], 10)
        self.assertEqual(result.departures, {"A1": 1, "A2": 3})
        self.assertEqual(result.tts, 1)

    def test_seven_vehicle_manual_example_updated(self):
        vehicles = [
            Arrival(1, "A", "A1"), Arrival(2, "A", "A2"),
            Arrival(4, "A", "A3"), Arrival(13, "A", "A4"),
            Arrival(3, "B", "B1"), Arrival(7, "B", "B2"),
            Arrival(15, "B", "B3"),
        ]
        result = self.sim.run(vehicles, 42)
        self.assertEqual(result.departures, {
            "A1": 1, "A2": 3, "A3": 5, "A4": 13,
            "B1": 22, "B2": 24, "B3": 26,
        })
        self.assertEqual(result.tts, 49)
        self.assertEqual(result.arrived_count, 7)
        self.assertEqual(result.departed_count, 7)

    def test_crossing_at_exact_green_end_is_canceled(self):
        # A1 crosses immediately at 12. A2 needs 2 seconds -> exactly 14.
        # The phase ends at 14, so A2 waits for the next A green at 40.
        vehicles = [Arrival(12, "A", "A1"), Arrival(12, "A", "A2")]
        result = self.sim.run(vehicles, 42)
        self.assertEqual(result.departures, {"A1": 12, "A2": 42})
        self.assertEqual(result.tts, 30)

    def test_red_queue_gets_full_headway_at_green_start(self):
        result = self.sim.run([Arrival(3, "B", "B1")], 25)
        self.assertEqual(result.departures["B1"], 22)
        self.assertEqual(result.tts, 19)

    def test_arrival_during_yellow_waits_for_next_green(self):
        result = self.sim.run([Arrival(15, "A", "A1")], 42)
        self.assertEqual(result.departures["A1"], 42)
        self.assertEqual(result.tts, 27)

    def test_waiting_car_is_included_in_tts_at_horizon(self):
        result = self.sim.run([Arrival(15, "B", "B1")], 20)
        self.assertEqual(result.remaining["B"], ["B1"])
        self.assertEqual(result.tts, 5)

    def test_two_cars_arriving_at_same_time(self):
        result = self.sim.run([Arrival(1, "A", "A1"), Arrival(1, "A", "A2")], 5)
        self.assertEqual(result.departures, {"A1": 1, "A2": 3})
        self.assertEqual(result.tts, 2)

    def test_no_arrivals_means_no_delay(self):
        result = self.sim.run([], 120)
        self.assertEqual(result.tts, 0)
        self.assertEqual(result.departed_count, 0)


if __name__ == "__main__":
    unittest.main()
