"""Small tests of the Poisson vehicle arrival generator."""

import unittest
from src.arrival_generator import generate_poisson_arrivals


class TestPoissonArrivalGenerator(unittest.TestCase):

    def test_same_seed_produces_same_arrivals(self):
        first = generate_poisson_arrivals("A", 350, 3600, 1234)
        second = generate_poisson_arrivals("A", 350, 3600, 1234)
        self.assertEqual(first, second)

    def test_arrival_times_are_inside_the_hour(self):
        cars = generate_poisson_arrivals("A", 350, 3600, 1234)
        for car in cars:
            self.assertGreaterEqual(car.time, 0)
            self.assertLess(car.time, 3600)

    def test_arrival_times_are_in_increasing_order(self):
        cars = generate_poisson_arrivals("A", 350, 3600, 1234)
        for i in range(len(cars) - 1):
            self.assertLess(cars[i].time, cars[i + 1].time)

    def test_car_ids_and_road_are_correct(self):
        cars = generate_poisson_arrivals("B", 350, 3600, 5678)
        for i, car in enumerate(cars):
            self.assertEqual(car.approach, "B")
            self.assertEqual(car.vehicle_id, "B" + str(i + 1))

    def test_zero_rate_produces_no_cars(self):
        cars = generate_poisson_arrivals("A", 0, 3600, 1234)
        self.assertEqual(cars, [])

    def test_invalid_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            generate_poisson_arrivals("C", 350, 3600, 1234)
        with self.assertRaises(ValueError):
            generate_poisson_arrivals("A", -5, 3600, 1234)
        with self.assertRaises(ValueError):
            generate_poisson_arrivals("A", 350, 0, 1234)


if __name__ == "__main__":
    unittest.main()
