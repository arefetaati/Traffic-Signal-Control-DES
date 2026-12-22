"""Stage 16 checks use only a few runs to stay fast."""

import unittest

from stage16.run import PROFILES, compare, make_arrivals, risk_interval, simulate
from src.webster_controller import design_webster_plan


class Stage16Tests(unittest.TestCase):
    def test_no_change_to_original_scenarios(self):
        from src.paired_controller_experiment import SCENARIOS
        self.assertEqual(set(SCENARIOS), {"Moderate", "High", "Asymmetric"})

    def test_peak_blocks(self):
        cars = make_arrivals(PROFILES["Peak"], 123)
        self.assertEqual(len(cars), len({car.vehicle_id for car in cars}))
        self.assertEqual({int(car.time // 1200) for car in cars}, {0, 1, 2})
        for car in cars:
            self.assertTrue(car.vehicle_id.startswith(str(int(car.time // 1200)) + "-"))

    def test_repeatable_arrivals(self):
        profile = PROFILES["Peak"]
        self.assertEqual(make_arrivals(profile, 123), make_arrivals(profile, 123))
        self.assertNotEqual(make_arrivals(profile, 123), make_arrivals(profile, 223))

    def test_tts_includes_unfinished_cars(self):
        cars = make_arrivals(PROFILES["High"], 1000000)
        plan = design_webster_plan(700, 700)["plan"]
        for policy in ["Webster", "QR", "Check"]:
            result = simulate(policy, plan, cars, 0.3, 1000000)
            total = sum(result.departures.get(car.vehicle_id, 3600) - car.time
                        for car in cars)
            self.assertAlmostEqual(total, result.tts, places=5)

    def test_original_and_check_are_separate(self):
        fixed, qr, check = compare("High", 0, 2)
        self.assertNotEqual(qr["tts"], check["tts"])
        for row in [qr, check]:
            self.assertAlmostEqual(row["delta"], row["tts"] - fixed["tts"])
            self.assertAlmostEqual(row["remaining"] + row["exits"],
                                   fixed["remaining"] + fixed["exits"])

    def test_risk_limits(self):
        self.assertAlmostEqual(risk_interval(0, 100)[1], 0.037, places=3)
        self.assertAlmostEqual(risk_interval(100, 100)[0], 0.963, places=3)
