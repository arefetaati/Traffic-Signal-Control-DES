"""Test that generated arrivals work correctly with the fixed-time DES."""

import unittest
from src.arrival_generator import generate_poisson_arrivals
from src.simulation_engine import FixedTimeDES, FixedTimePlan


def two_seconds(road):
    return 2.0


class TestRandomTrafficDES(unittest.TestCase):

    def setUp(self):
        # Use the same simple one-hour experiment in every test.
        self.horizon = 3600
        self.cars_a = generate_poisson_arrivals("A", 350, self.horizon, 1234)
        self.cars_b = generate_poisson_arrivals("B", 350, self.horizon, 5678)
        self.all_cars = self.cars_a + self.cars_b
        self.result = FixedTimeDES(FixedTimePlan(14, 14), two_seconds).run(
            self.all_cars, self.horizon
        )

    def test_all_arrivals_are_accounted_for(self):
        # Every arriving car must either depart or remain in a queue.
        waiting = len(self.result.remaining["A"]) + len(self.result.remaining["B"])
        self.assertEqual(self.result.arrived_count, len(self.all_cars))
        self.assertEqual(self.result.arrived_count,
                         self.result.departed_count + waiting)

    def test_first_vehicles_depart_only_when_green(self):
        # A1 arrives during red and leaves when A has green at second 42.
        # B1 arrives during red and leaves when B has green at second 22.
        self.assertEqual(self.result.departures["A1"], 42)
        self.assertEqual(self.result.departures["B1"], 22)

    def test_no_car_departs_before_it_arrives(self):
        for car in self.all_cars:
            if car.vehicle_id in self.result.departures:
                self.assertGreaterEqual(
                    self.result.departures[car.vehicle_id], car.time
                )

    def test_tts_includes_vehicles_still_waiting(self):
        # For departed cars, count time from arrival to departure.
        # For remaining cars, count time from arrival to the horizon.
        expected_tts = 0.0
        for car in self.all_cars:
            departure = self.result.departures.get(car.vehicle_id, self.horizon)
            expected_tts += departure - car.time
        self.assertAlmostEqual(self.result.tts, expected_tts, places=6)


if __name__ == "__main__":
    unittest.main()
