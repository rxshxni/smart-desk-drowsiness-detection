from config import ADC_SPI_SPEED


class LightSensor:
    """
    ADC0831 light sensor interface.
    Returns raw 8-bit readings and relative
    light percentages.
    """

    def __init__(self, bus, device, brighter_is_higher=True):
        import spidev

        self.brighter_is_higher = brighter_is_higher
        self.spi = spidev.SpiDev()

        try:
            self.spi.open(bus, device)
            self.spi.max_speed_hz = ADC_SPI_SPEED
            self.spi.mode = 0
            self.spi.bits_per_word = 8

        except Exception:
            self.spi.close()
            raise

    @staticmethod
    def decode_response(response):

        if len(response) != 2:
            raise ValueError("Invalid ADC0831 response")

        combined = (response[0] << 8) | response[1]

        return (combined >> 6) & 0xFF

    def read(self):

        response = self.spi.xfer2([0x00, 0x00])

        return self.decode_response(response)

    def read_percentage(self):

        raw_value = self.read()

        percentage = raw_value / 255.0 * 100

        if not self.brighter_is_higher:
            percentage = 100 - percentage

        return percentage

    def release(self):
        self.spi.close()


