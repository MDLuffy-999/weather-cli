import unittest
from weathercli.analyzers import WeatherReport
from weathercli.factories import create_rainfall_filter
class TestWeatherReport(unittest.TestCase):
    def test_call_updates_data_and_history(self):
        r = WeatherReport([0, 3, 5, 10])
        r(create_rainfall_filter(5))
        self.assertEqual(r.data, [5, 10])
        self.assertEqual(r.history(), ["rainfall_filter(min_mm=5)"])
    def test_len_and_str(self):
        r=WeatherReport([1, 2, 3])
        self.assertEqual(len(r), 3)
        self.assertIn("всего 3", str(r))