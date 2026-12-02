import time


class TemperatureSensor:

    def __init__(self, pin):
        import board
        import adafruit_dht

        gpio_pin = getattr(board, f"D{pin}")

        self.sensor = adafruit_dht.DHT22(
            gpio_pin,
            use_pulseio=False
        )

        self.temperature = None
        self.humidity = None
        self.last_read = float("-inf")

    def read(self):
        now = time.monotonic()

        # DHT22 requires at least 2 seconds
        # between measurements.
        if now - self.last_read < 2.0:
            return self.temperature, self.humidity

        self.last_read = now

        try:
            self.temperature = self.sensor.temperature
            self.humidity = self.sensor.humidity

        except RuntimeError:
            # Temporary sensor reading failure
            self.temperature = None
            self.humidity = None

        return self.temperature, self.humidity

    def release(self):
        self.sensor.exit()
