import unittest
from weathercli.factories import (
    create_rainfall_filter,
    create_pipeline,
    create_pressure_normalizer,
    create_celsius_to_fahrenheit,
)
class TestFactories(unittest.TestCase):
    def test_celsius_to_fahrenheit(self):
        self.assertEqual(create_celsius_to_fahrenheit()([0, 100, -40]), [32, 212, -40])
    def test_rainfall_filter(self):
        self.assertEqual(create_rainfall_filter(5)([0, 3.2, 5, 7.5]), [5, 7.5])
    def test_empty_input(self):
        self.assertEqual(create_rainfall_filter(5)([]), [])
    def test_independent_closures(self):
        self.assertNotEqual(create_rainfall_filter(5)([3, 8]), create_rainfall_filter(10)([3,8]))
    def test_pipeline_order(self):
        p=create_pipeline([create_rainfall_filter(5), create_pressure_normalizer(5)])
        self.assertEqual(p([1, 5, 8, 10]), [0, 3, 5])