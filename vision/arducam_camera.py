import time

from config import (
    ARDUCAM_SPI_BUS,
    ARDUCAM_SPI_DEVICE,
    ARDUCAM_SPI_SPEED,
    ARDUCAM_I2C_BUS,
    ARDUCAM_I2C_ADDRESS
)


class ArducamCamera:

    def __init__(self):
        import spidev
        from smbus2 import SMBus

        self.spi = None
        self.i2c = None

        try:
            self.spi = spidev.SpiDev()

            self.spi.open(
                ARDUCAM_SPI_BUS,
                ARDUCAM_SPI_DEVICE
            )

            self.spi.max_speed_hz = ARDUCAM_SPI_SPEED
            self.spi.mode = 0

            self.i2c = SMBus(ARDUCAM_I2C_BUS)

            self.reset()
            self.check_spi()
            self.check_sensor()

        except Exception:
            self.release()
            raise

    def write_register(self, register, value):
        self.spi.xfer2([
            register | 0x80,
            value
        ])

    def read_register(self, register):
        response = self.spi.xfer2([
            register & 0x7F,
            0x00
        ])

        return response[1]

    def reset(self):
        self.write_register(0x07, 0x80)
        time.sleep(0.1)

        self.write_register(0x07, 0x00)
        time.sleep(0.1)

    def check_spi(self):
        self.write_register(0x00, 0x55)

        result = self.read_register(0x00)

        if result != 0x55:
            raise RuntimeError(
                "Arducam SPI communication failed"
            )

        print("Arducam SPI communication successful")

    def check_sensor(self):
        self.i2c.write_byte_data(
            ARDUCAM_I2C_ADDRESS,
            0xFF,
            0x01
        )

        high = self.i2c.read_byte_data(
            ARDUCAM_I2C_ADDRESS,
            0x0A
        )

        low = self.i2c.read_byte_data(
            ARDUCAM_I2C_ADDRESS,
            0x0B
        )

        if high != 0x26 or low not in (0x41, 0x42):
            raise RuntimeError(
                f"Unexpected camera ID: {high:02X} {low:02X}"
            )

        print("OV2640 camera detected successfully")

    def read_frame(self):
        # JPEG initialization and frame capture
        # will be implemented using the OV2640
        # sensor register configuration.
        return None

    def release(self):
        if self.spi is not None:
            self.spi.close()
            self.spi = None

        if self.i2c is not None:
            self.i2c.close()
            self.i2c = None