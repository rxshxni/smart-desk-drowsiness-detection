import unittest
from unittest.mock import Mock

from sensors.light_sensor import LightSensor


class TestADC0831(unittest.TestCase):

    def test_minimum_reading(self):

        self.assertEqual(
            LightSensor.decode_response([0x00, 0x00]),
            0
        )

    def test_maximum_reading(self):

        self.assertEqual(
            LightSensor.decode_response([0x3F, 0xC0]),
            255
        )

    def test_middle_reading(self):

        self.assertEqual(
            LightSensor.decode_response([0x20, 0x00]),
            128
        )

    def test_invalid_response(self):

        with self.assertRaises(ValueError):
            LightSensor.decode_response([0x00])

    def create_mock_sensor(self, raw, brighter=True):

        sensor = LightSensor.__new__(LightSensor)

        sensor.brighter_is_higher = brighter
        sensor.read = Mock(return_value=raw)

        return sensor

    def test_dark_percentage(self):

        sensor = self.create_mock_sensor(0)

        self.assertEqual(sensor.read_percentage(), 0)

    def test_bright_percentage(self):

        sensor = self.create_mock_sensor(255)

        self.assertEqual(sensor.read_percentage(), 100)

    def test_middle_percentage(self):

        sensor = self.create_mock_sensor(128)

        self.assertAlmostEqual(
            sensor.read_percentage(),
            50.196,
            places=2
        )

    def test_reversed_light_direction(self):

        sensor = self.create_mock_sensor(
            255,
            brighter=False
        )

        self.assertEqual(sensor.read_percentage(), 0)


if __name__ == "__main__":
    unittest.main()
