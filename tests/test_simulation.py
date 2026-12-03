import unittest

from hardware.simulation import SimulationController

from config import (
    SIMULATED_TEMP_F,
    SIMULATED_HUMIDITY,
    SIMULATED_LIGHT
)


class TestSimulationController(unittest.TestCase):

    def setUp(self):
        self.controller = SimulationController()

    def tearDown(self):
        self.controller.release()

    def test_initial_temperature(self):

        temperature_c, _, _ = (
            self.controller.read_environment()
        )

        temperature_f = temperature_c * 9 / 5 + 32

        self.assertAlmostEqual(
            temperature_f,
            SIMULATED_TEMP_F
        )

    def test_initial_humidity(self):

        _, humidity, _ = (
            self.controller.read_environment()
        )

        self.assertEqual(
            humidity,
            SIMULATED_HUMIDITY
        )

    def test_initial_light(self):

        _, _, light = (
            self.controller.read_environment()
        )

        self.assertEqual(
            light,
            SIMULATED_LIGHT
        )

    def test_increase_temperature(self):

        self.controller.handle_key(ord("w"))

        self.assertEqual(
            self.controller.temperature_f,
            SIMULATED_TEMP_F + 1
        )

    def test_decrease_temperature(self):

        self.controller.handle_key(ord("s"))

        self.assertEqual(
            self.controller.temperature_f,
            SIMULATED_TEMP_F - 1
        )

    def test_toggle_monitoring(self):

        initial_state = (
            self.controller.monitoring_active()
        )

        self.controller.handle_key(ord("t"))

        self.assertEqual(
            self.controller.monitoring_active(),
            not initial_state
        )

    def test_led_activation(self):

        self.controller.active = True
        self.controller.update_alert(True)

        self.assertTrue(
            self.controller.led_active
        )

    def test_led_deactivation(self):

        self.controller.active = True

        self.controller.update_alert(True)
        self.controller.update_alert(False)

        self.assertFalse(
            self.controller.led_active
        )

    def test_led_disabled_when_monitoring_off(self):

        self.controller.active = False
        self.controller.update_alert(True)

        self.assertFalse(
            self.controller.led_active
        )

    def test_toggle_off_clears_alert(self):

        self.controller.active = True
        self.controller.update_alert(True)

        self.controller.toggle_monitoring()

        self.assertFalse(
            self.controller.led_active
        )

    def test_humidity_upper_limit(self):

        for _ in range(30):
            self.controller.handle_key(ord("h"))

        self.assertEqual(
            self.controller.humidity,
            100
        )

    def test_humidity_lower_limit(self):

        for _ in range(30):
            self.controller.handle_key(ord("j"))

        self.assertEqual(
            self.controller.humidity,
            0
        )

    def test_light_upper_limit(self):

        for _ in range(30):
            self.controller.handle_key(ord("l"))

        self.assertEqual(
            self.controller.light,
            100
        )

    def test_light_lower_limit(self):

        for _ in range(30):
            self.controller.handle_key(ord("k"))

        self.assertEqual(
            self.controller.light,
            0
        )


if __name__ == "__main__":
    unittest.main()
