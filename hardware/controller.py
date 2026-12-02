import time

from sensors.temperature_sensor import TemperatureSensor
from sensors.touch_sensor import TouchSensor
from sensors.light_sensor import LightSensor
from actuators.led_alert import LEDAlert

from config import (
    DHT_PIN,
    TOUCH_PIN,
    LED_PIN,
    ADC_SPI_BUS,
    ADC_SPI_DEVICE,
    LIGHT_BRIGHTER_IS_HIGHER,
    SENSOR_READ_INTERVAL
)


class HardwareController:

    def __init__(self):

        settings = {
            "DHT_PIN": DHT_PIN,
            "TOUCH_PIN": TOUCH_PIN,
            "LED_PIN": LED_PIN,
            "ADC_SPI_BUS": ADC_SPI_BUS,
            "ADC_SPI_DEVICE": ADC_SPI_DEVICE
        }

        missing = [
            name for name, value in settings.items()
            if value is None
        ]

        if missing:
            raise RuntimeError(
                "Missing hardware configuration: "
                + ", ".join(missing)
            )

        self.temperature_sensor = None
        self.touch_sensor = None
        self.light_sensor = None
        self.led = None

        self.last_read = float("-inf")
        self.environment = (None, None, None)

        try:
            self.temperature_sensor = TemperatureSensor(
                DHT_PIN
            )

            self.touch_sensor = TouchSensor(
                TOUCH_PIN
            )

            self.light_sensor = LightSensor(
                ADC_SPI_BUS,
                ADC_SPI_DEVICE,
                LIGHT_BRIGHTER_IS_HIGHER
            )

            self.led = LEDAlert(LED_PIN)

        except Exception:
            self.release()
            raise

    def read_environment(self):

        now = time.monotonic()

        if now - self.last_read < SENSOR_READ_INTERVAL:
            return self.environment

        self.last_read = now

        temperature = None
        humidity = None
        light = None

        try:
            temperature, humidity = (
                self.temperature_sensor.read()
            )

        except Exception as error:
            print("Temperature sensor error:", error)

        try:
            light = self.light_sensor.read_percentage()

        except Exception as error:
            print("Light sensor error:", error)

        self.environment = (
            temperature,
            humidity,
            light
        )

        return self.environment

    def monitoring_active(self):
        return self.touch_sensor.update()

    def update_alert(self, alert):
        self.led.update(alert)

    def handle_key(self, key):
        pass

    def release(self):

        devices = [
            self.led,
            self.touch_sensor,
            self.light_sensor,
            self.temperature_sensor
        ]

        for device in devices:
            if device is not None:
                try:
                    device.release()

                except Exception as error:
                    print("Cleanup error:", error)
