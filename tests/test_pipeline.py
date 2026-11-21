import unittest
from weathercli.factories import create_celsius_to_fahrenheit, create_rainfall_filter
from weathercli.pipeline import WeatherPipeline
class TestWeatherPipeline(unittest.TestCase):
    def setUp(self):
        self.p = WeatherPipeline(
            [create_rainfall_filter(5), create_celsius_to_fahrenheit()], verbose=False
        )
    def test_process(self):
        self.assertEqual(self.p.process([0, 3, 5, 10]), [41.0, 50.0])
    def test_len_and_iter(self):
        self.assertEqual(len(self.p), 2)
        self.assertEqual(len(list(self.p)), 2)
    def test_on_step_called_for_each_transformer(self):
        steps=[]
        p = WeatherPipeline(
            [create_rainfall_filter(5), create_celsius_to_fahrenheit()],
            verbose=False,
            on_step=lambda step, name, result: steps.append((step, len(result))),
        )
        p.process([0, 3, 5, 10])
        self.assertEqual(steps, [(1, 2), (2,2)])