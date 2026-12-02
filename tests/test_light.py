import time

from sensors.light_sensor import LightSensor

from config import (
    ADC_SPI_BUS,
    ADC_SPI_DEVICE,
    LIGHT_BRIGHTER_IS_HIGHER
)


def main():

    if ADC_SPI_BUS is None or ADC_SPI_DEVICE is None:
        raise RuntimeError(
            "Confirm ADC0831 wiring and update config.py first."
        )

    sensor = LightSensor(
        ADC_SPI_BUS,
        ADC_SPI_DEVICE,
        LIGHT_BRIGHTER_IS_HIGHER
    )

    try:

        while True:

            raw = sensor.read()

            percentage = raw / 255.0 * 100

            if not LIGHT_BRIGHTER_IS_HIGHER:
                percentage = 100 - percentage

            print(
                f"ADC0831: {raw}/255 | "
                f"Light level: {percentage:.1f}%"
            )

            time.sleep(1)

    except KeyboardInterrupt:
        print("Light sensor test stopped")

    finally:
        sensor.release()


if __name__ == "__main__":
    main()
