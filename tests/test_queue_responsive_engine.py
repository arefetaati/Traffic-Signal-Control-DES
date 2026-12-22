"""Tests for the queue-responsive signal controller using small examples."""

import unittest

from src.simulation_engine import Arrival
from src.queue_responsive_engine import QueueResponsiveDES, QueueResponsivePlan


def two_seconds(road):
    # Same constant headway as the earlier verification examples.
    return 2.0


class TestQueueResponsiveDES(unittest.TestCase):

    def setUp(self):
        self.plan = QueueResponsivePlan()
        self.simulation = QueueResponsiveDES(self.plan, two_seconds)

    def test_empty_green_car_crosses_immediately(self):
        result = self.simulation.run([Arrival(1, "A", "A1")], 20)
        self.assertEqual(result.departures["A1"], 1)
        self.assertEqual(result.tts, 0)

    def test_no_opposing_demand_keeps_green_past_sixty_seconds(self):
        result = self.simulation.run([Arrival(75, "A", "A1")], 90)
        self.assertEqual(result.departures["A1"], 75)
        self.assertFalse(any(event.phase == "B_GREEN" for event in result.log))

    def test_minimum_green_is_ten_seconds(self):
        # B1 arrives during A green. A must hold green to second 10.
        cars = [Arrival(1, "B", "B1")]
        result = self.simulation.run(cars, 20)

        changes = [(event.time, event.phase) for event in result.log
                   if event.event == "SIGNAL"]
        self.assertEqual(changes[:3], [
            (10, "A_YELLOW"),
            (15, "ALL_RED_AFTER_A"),
            (16, "B_GREEN"),
        ])
        self.assertEqual(result.departures["B1"], 18)
        self.assertEqual(result.tts, 17)

    def test_queued_car_finishes_before_green_switch(self):
        # A2 cannot leave before second 11, even though the controller
        # requests a switch at second 10.
        cars = [
            Arrival(9, "A", "A1"),
            Arrival(9, "A", "A2"),
            Arrival(1, "B", "B1"),
            Arrival(1, "B", "B2"),
            Arrival(1, "B", "B3"),
        ]
        # A1 leaves at 9; A2 is scheduled for 11.
        result = self.simulation.run(cars, 24)
        self.assertEqual(result.departures["A2"], 11)
        yellow_times = [event.time for event in result.log
                        if event.event == "SIGNAL" and
                        event.phase == "A_YELLOW"]
        self.assertEqual(yellow_times[0], 11)
        self.assertEqual(result.departures["B1"], 19)

    def test_maximum_green_switches_with_backlog(self):
        # There is always a long queue on A. One B car waits at red.
        cars = [Arrival(0, "A", "A" + str(i)) for i in range(1, 51)]
        cars.append(Arrival(0, "B", "B1"))
        result = self.simulation.run(cars, 72)

        requests = [event for event in result.log if event.event == "REQUEST"]
        self.assertTrue(any(event.time == 60 for event in requests))
        yellow_times = [event.time for event in result.log
                        if event.event == "SIGNAL" and
                        event.phase == "A_YELLOW"]
        # A car was already scheduled to leave at 62.
        self.assertEqual(yellow_times[0], 62)
        self.assertEqual(result.departures["B1"], 70)

    def test_no_vehicle_disappears_and_tts_is_correct(self):
        cars = [
            Arrival(1, "A", "A1"),
            Arrival(3, "B", "B1"),
            Arrival(4, "B", "B2"),
        ]
        result = self.simulation.run(cars, 21)
        waiting = len(result.remaining["A"]) + len(result.remaining["B"])
        self.assertEqual(result.arrived_count,
                         result.departed_count + waiting)

        expected = 0
        for car in cars:
            departure = result.departures.get(car.vehicle_id, 21)
            expected += departure - car.time
        self.assertAlmostEqual(result.tts, expected)

    def test_invalid_parameters_are_rejected(self):
        with self.assertRaises(ValueError):
            QueueResponsivePlan(min_green=0)
        with self.assertRaises(ValueError):
            QueueResponsivePlan(min_green=15, max_green=10)
        with self.assertRaises(ValueError):
            QueueResponsivePlan(queue_difference=0)
        with self.assertRaises(ValueError):
            QueueResponsivePlan(check_interval=-1)

    def test_repeated_input_gives_same_results(self):
        cars = [Arrival(1, "A", "A1"), Arrival(1, "B", "B1")]
        first = self.simulation.run(cars, 30)
        second = self.simulation.run(cars, 30)
        self.assertEqual(first.departures, second.departures)
        self.assertEqual(first.tts, second.tts)


if __name__ == "__main__":
    unittest.main()
