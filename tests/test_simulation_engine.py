"""Run from repository root: python -m unittest discover -s tests -v"""
import unittest
from src.simulation_engine import Arrival, FixedTimeDES, FixedTimePlan

def h2(_):
    return 2.0

class TestFixedTimeDES(unittest.TestCase):
    def setUp(self):
        self.sim = FixedTimeDES(FixedTimePlan(14, 14), h2)

    def test_seven_vehicle_manual_trace(self):
        vehicles = [
            Arrival(1, "A", "A1"), Arrival(2, "A", "A2"),
            Arrival(4, "A", "A3"), Arrival(13, "A", "A4"),
            Arrival(3, "B", "B1"), Arrival(7, "B", "B2"),
            Arrival(15, "B", "B3"),
        ]
        r = self.sim.run(vehicles, 42)
        self.assertEqual(r.departures, {
            "A1": 3, "A2": 5, "A3": 7, "A4": 42,
            "B1": 22, "B2": 24, "B3": 26,
        })
        self.assertEqual(r.sojourns, {
            "A1": 2, "A2": 3, "A3": 3, "A4": 29,
            "B1": 19, "B2": 17, "B3": 11,
        })
        self.assertEqual(r.tts, 84)
        self.assertEqual((r.arrived_count, r.departed_count), (7, 7))
        self.assertEqual(r.remaining, {"A": [], "B": []})

    def test_exact_green_end_is_not_departure(self):
        r = self.sim.run([Arrival(12, "A", "A1")], 42)
        self.assertEqual(r.departures["A1"], 42)
        self.assertEqual(r.tts, 30)

    def test_unfinished_vehicle_contributes_tts(self):
        r = self.sim.run([Arrival(13, "A", "A1")], 20)
        self.assertEqual(r.departed_count, 0)
        self.assertEqual(r.remaining["A"], ["A1"])
        self.assertEqual(r.tts, 7)

    def test_arrival_during_yellow_waits(self):
        r = self.sim.run([Arrival(15, "A", "A1")], 42)
        self.assertEqual(r.departures["A1"], 42)
        self.assertEqual(r.tts, 27)

    def test_simultaneous_arrival_and_departure(self):
        r = self.sim.run([Arrival(0, "A", "A1"), Arrival(2, "A", "A2")], 4)
        self.assertEqual(r.departures, {"A1": 2, "A2": 4})
        self.assertEqual(r.tts, 4)

    def test_empty(self):
        r = self.sim.run([], 120)
        self.assertEqual((r.tts, r.arrived_count, r.departed_count), (0, 0, 0))

if __name__ == "__main__":
    unittest.main()
