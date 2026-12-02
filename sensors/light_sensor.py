class LightSensor:

    def __init__(self, bus, device, channel):
        import spidev

        if not 0 <= channel <= 7:
            raise ValueError("Invalid MCP3008 channel")

        self.channel = channel

        self.spi = spidev.SpiDev()
        self.spi.open(bus, device)
        self.spi.max_speed_hz = 1000000
        self.spi.mode = 0

    def read(self):
        response = self.spi.xfer2([
            1,
            (8 + self.channel) << 4,
            0
        ])

        raw_value = (
            ((response[1] & 3) << 8)
            | response[2]
        )

        return raw_value

    def read_percentage(self):
        raw_value = self.read()

        return (raw_value / 1023.0) * 100

    def release(self):
        self.spi.close()
