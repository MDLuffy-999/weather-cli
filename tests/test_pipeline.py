import unittest
from weathercli.factories import create_celsius_to_fahrenheit, create_rainfall_filter
from weathercli.pipeline import WeatherPipeline
class TestWeatherPipeline(unittest.TestCase):
    def setUp(self):
        self.p = WeatherPipeline(
            [create_rainfall_filter(5), create_celsius_to_fahrenheit()]
        )
    def test_process(self):
        self.assertEqual(self.p.process([0, 3, 5, 10]), [41.0, 50.0])
    def test_len_and_iter(self):
        self.assertEqual(len(self.p), 2)
        self.assertEqual(len(list(self.p)), 2)
    def test_process_logs_each_step_at_debug(self):
        with self.assertLogs("weathercli.pipeline.processor", level="DEBUG") as captured:
            self.p.process([0, 3, 5, 10])
        self.assertEqual(len(captured.records), 2)