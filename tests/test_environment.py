import unittest

from environment.environment_monitor import EnvironmentMonitor


class TestEnvironmentMonitor(unittest.TestCase):

    def setUp(self):
        self.monitor = EnvironmentMonitor()

    def evaluate_fahrenheit(self, temp_f):
        temp_c = (temp_f - 32) * 5 / 9

        return self.monitor.evaluate(
            temp_c, 40, 60
        )

    def test_comfortable_temperature(self):
        result = self.evaluate_fahrenheit(70)

        self.assertEqual(
            result["temp_status"],
            "COMFORTABLE TEMPERATURE"
        )

    def test_cold_temperature(self):
        result = self.evaluate_fahrenheit(60)

        self.assertEqual(
            result["temp_status"],
            "ROOM TOO COLD"
        )

    def test_warm_temperature(self):
        result = self.evaluate_fahrenheit(80)

        self.assertEqual(
            result["temp_status"],
            "ROOM TOO WARM"
        )

    def test_low_humidity(self):
        result = self.monitor.evaluate(21, 20, 60)

        self.assertEqual(
            result["humidity_status"],
            "Too dry"
        )

    def test_high_humidity(self):
        result = self.monitor.evaluate(21, 70, 60)

        self.assertEqual(
            result["humidity_status"],
            "Consider reducing humidity"
        )

    def test_low_light(self):
        result = self.monitor.evaluate(21, 40, 10)

        self.assertEqual(
            result["light_status"],
            "Too dark - increase lighting"
        )

    def test_missing_sensor_data(self):
        result = self.monitor.evaluate(None, None, None)

        self.assertEqual(
            result["temp_status"],
            "SENSOR UNAVAILABLE"
        )

        self.assertIsNone(result["temperature_f"])
        self.assertIsNone(result["humidity"])
        self.assertIsNone(result["light"])


if __name__ == "__main__":
    unittest.main()
