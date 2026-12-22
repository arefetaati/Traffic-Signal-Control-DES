"""Check the traffic simulation when departure headways are random."""

import unittest

from src.arrival_generator import generate_poisson_arrivals
from src.headway_generator import HeadwayGenerator
from src.simulation_engine import FixedTimeDES, FixedTimePlan


class TestVariableHeadwayDES(unittest.TestCase):

    def setUp(self):
        # Keep the same cars and traffic lights in every test.
        self.horizon = 3600
        self.cars_a = generate_poisson_arrivals("A", 350, self.horizon, 1234)
        self.cars_b = generate_poisson_arrivals("B", 350, self.horizon, 5678)
        self.all_cars = self.cars_a + self.cars_b
        self.signal_plan = FixedTimePlan(14, 14)

    def run_with_cv(self, cv):
        # Only CV changes. The mean headway stays at 2 seconds.
        headways = HeadwayGenerator(2, cv, 901, 902)
        simulation = FixedTimeDES(self.signal_plan, headways.sample)
        return simulation.run(self.all_cars, self.horizon)

    def test_same_vehicles_are_used_for_every_cv(self):
        self.assertEqual(len(self.cars_a), 351)
        self.assertEqual(len(self.cars_b), 337)
        for cv in [0, 0.15, 0.30, 0.50]:
            result = self.run_with_cv(cv)
            self.assertEqual(result.arrived_count, 688)

    def test_cv_zero_matches_our_previous_result(self):
        result = self.run_with_cv(0)
        self.assertEqual(result.departed_count, 683)
        self.assertEqual(len(result.remaining["A"]), 4)
        self.assertEqual(len(result.remaining["B"]), 1)
        self.assertAlmostEqual(result.tts, 9765.80, places=2)

    def test_same_seeds_give_the_same_results(self):
        first = self.run_with_cv(0.30)
        second = self.run_with_cv(0.30)
        self.assertEqual(first.departures, second.departures)
        self.assertEqual(first.remaining, second.remaining)
        self.assertEqual(first.tts, second.tts)

    def test_no_cars_are_lost(self):
        for cv in [0, 0.15, 0.30, 0.50]:
            result = self.run_with_cv(cv)
            waiting = len(result.remaining["A"]) + len(result.remaining["B"])
            self.assertEqual(result.arrived_count,
                             result.departed_count + waiting)

    def test_tts_matches_each_cars_waiting_time(self):
        # A departed car contributes departure - arrival.
        # A car still waiting contributes horizon - arrival.
        for cv in [0, 0.15, 0.30, 0.50]:
            result = self.run_with_cv(cv)
            expected_tts = 0.0
            for car in self.all_cars:
                departure_time = result.departures.get(car.vehicle_id, self.horizon)
                expected_tts += departure_time - car.time
            self.assertAlmostEqual(result.tts, expected_tts, places=6)

    def test_all_cars_leave_during_their_green(self):
        result = self.run_with_cv(0.50)
        for event in result.log:
            if event.event == "DEPARTURE" or event.event == "FREE_FLOW":
                road = event.detail[0]  # IDs begin with A or B.
                self.assertEqual(event.phase, road + "_GREEN")

    def test_cars_leave_in_arrival_order(self):
        # Each approach must serve its waiting cars first-in, first-out.
        result = self.run_with_cv(0.50)
        for cars in [self.cars_a, self.cars_b]:
            departure_times = []
            for car in cars:
                if car.vehicle_id in result.departures:
                    departure_time = result.departures[car.vehicle_id]
                    self.assertGreaterEqual(departure_time, car.time)
                    departure_times.append(departure_time)
            self.assertEqual(departure_times, sorted(departure_times))


if __name__ == "__main__":
    unittest.main()
