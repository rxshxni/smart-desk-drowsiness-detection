import time
import re
from pathlib import Path

import cv2
import numpy as np

from config import (
    ARDUCAM_SPI_BUS,
    ARDUCAM_SPI_DEVICE,
    ARDUCAM_SPI_SPEED,
    ARDUCAM_I2C_BUS,
    ARDUCAM_I2C_ADDRESS
)


class ArducamCamera:

    FIFO_CONTROL = 0x04
    CAPTURE_STATUS = 0x41

    FIFO_SIZE1 = 0x42
    FIFO_SIZE2 = 0x43
    FIFO_SIZE3 = 0x44

    FIFO_CLEAR = 0x01
    FIFO_START = 0x02
    CAPTURE_DONE = 0x08

    SINGLE_FIFO_READ = 0x3D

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
            self.initialize_camera()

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

    def write_sensor(self, register, value):
        self.i2c.write_byte_data(
            ARDUCAM_I2C_ADDRESS,
            register,
            value
        )

    def reset(self):
        self.write_register(0x07, 0x80)
        time.sleep(0.1)

        self.write_register(0x07, 0x00)
        time.sleep(0.1)

    def check_spi(self):
        self.write_register(0x00, 0x55)

        if self.read_register(0x00) != 0x55:
            raise RuntimeError(
                "Arducam SPI communication failed"
            )

        print("Arducam SPI communication successful")

    def check_sensor(self):
        self.write_sensor(0xFF, 0x01)

        high = self.i2c.read_byte_data(
            ARDUCAM_I2C_ADDRESS, 0x0A
        )

        low = self.i2c.read_byte_data(
            ARDUCAM_I2C_ADDRESS, 0x0B
        )

        if high != 0x26 or low not in (0x41, 0x42):
            raise RuntimeError(
                f"Unexpected camera ID: {high:02X} {low:02X}"
            )

        print("OV2640 camera detected successfully")

    def load_register_table(self, name):

        path = Path(__file__).with_name(
            "ov2640_regs.h"
        )

        content = path.read_text(encoding="latin-1")

        pattern = (
            rf"\b{name}\s*\[\s*\]"
            rf"[^=]*=\s*\{{(.*?)\}}\s*;"
        )

        match = re.search(
            pattern,
            content,
            re.DOTALL
        )

        if match is None:
            raise RuntimeError(
                f"Register table not found: {name}"
            )

        pairs = re.findall(
            r"\{\s*(0x[0-9a-fA-F]+)\s*,"
            r"\s*(0x[0-9a-fA-F]+)\s*\}",
            match.group(1)
        )

        if not pairs:
            raise RuntimeError(
                f"Empty register table: {name}"
            )

        for register, value in pairs:

            register = int(register, 16)
            value = int(value, 16)

            if register == 0xFF and value == 0xFF:
                break

            self.write_sensor(register, value)

    def initialize_camera(self):

        self.write_sensor(0xFF, 0x01)
        self.write_sensor(0x12, 0x80)

        time.sleep(0.1)

        self.load_register_table("OV2640_JPEG_INIT")
        self.load_register_table("OV2640_YUV422")
        self.load_register_table("OV2640_JPEG")

        self.write_sensor(0xFF, 0x01)
        self.write_sensor(0x15, 0x00)

        self.load_register_table(
            "OV2640_320x240_JPEG"
        )

        self.write_register(0x03, 0x00)
        self.write_register(0x01, 0x00)

        time.sleep(1)

        self.clear_fifo()

        print("Arducam JPEG capture initialized")

    def clear_fifo(self):
        self.write_register(
            self.FIFO_CONTROL,
            self.FIFO_CLEAR
        )

    def fifo_length(self):

        low = self.read_register(self.FIFO_SIZE1)
        middle = self.read_register(self.FIFO_SIZE2)
        high = self.read_register(self.FIFO_SIZE3)

        return (
            ((high & 0x7F) << 16)
            | (middle << 8)
            | low
        )

    def read_frame(self):

        self.clear_fifo()

        self.write_register(
            self.FIFO_CONTROL,
            self.FIFO_START
        )

        try:
            deadline = time.monotonic() + 2.0

            while not (
                self.read_register(self.CAPTURE_STATUS)
                & self.CAPTURE_DONE
            ):

                if time.monotonic() > deadline:
                    print("Arducam capture timeout")
                    return None

                time.sleep(0.005)

            length = self.fifo_length()

            if length <= 0 or length > 524288:
                print("Invalid FIFO length:", length)
                return None

            image_data = bytearray()

            for _ in range(length):
                response = self.spi.xfer2([
                    self.SINGLE_FIFO_READ,
                    0x00
                ])

                image_data.append(response[1])

            start = image_data.find(b"\xff\xd8")
            end = image_data.find(
                b"\xff\xd9",
                start + 2
            )

            if start < 0 or end < 0:
                print("Invalid JPEG image")
                return None

            jpeg = image_data[start:end + 2]

            frame = cv2.imdecode(
                np.frombuffer(jpeg, dtype=np.uint8),
                cv2.IMREAD_COLOR
            )

            if frame is None:
                return None

            return cv2.flip(frame, 1)

        finally:
            self.clear_fifo()

    def release(self):

        if self.spi is not None:
            self.spi.close()
            self.spi = None

        if self.i2c is not None:
            self.i2c.close()
            self.i2c = None
