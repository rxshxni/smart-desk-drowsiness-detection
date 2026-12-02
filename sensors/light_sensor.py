class LightSensor:
    """
    ADC0831 light sensor interface.
    Returns an 8-bit reading between 0 and 255.
    """

    def __init__(self, bus, device, brighter_is_higher=True):
        import spidev

        self.brighter_is_higher = brighter_is_higher

        self.spi = spidev.SpiDev()
        self.spi.open(bus, device)

        # ADC0831 supports 10-400 kHz clock rates.
        self.spi.max_speed_hz = 100000
        self.spi.mode = 0
        self.spi.bits_per_word = 8

    def read(self):
        # Keep chip select active throughout conversion.
        response = self.spi.xfer2([0x00, 0x00])

        # Extract eight conversion bits following
        # the initial clock and null bit.
        raw_value = (
            ((response[0] << 8) | response[1]) >> 6
        ) & 0xFF

        return raw_value

    def read_percentage(self):
        raw_value = self.read()

        percentage = (raw_value / 255.0) * 100

        if not self.brighter_is_higher:
            percentage = 100 - percentage

        return percentage

    def release(self):
        self.spi.close()

