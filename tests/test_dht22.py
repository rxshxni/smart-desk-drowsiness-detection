import time

from config import DHT_PIN
from sensors.temperature_sensor import TemperatureSensor


def main():

    if DHT_PIN is None:
        raise RuntimeError(
            "Configure DHT_PIN in config.py first."
        )

    sensor = TemperatureSensor(DHT_PIN)

    print("DHT22 Sensor Test")
    print("Press Ctrl+C to stop")

    try:

        while True:

            temperature, humidity = sensor.read()

            if temperature is not None and humidity is not None:

                fahrenheit = temperature * 9 / 5 + 32

                print(
                    f"Temperature: {temperature:.1f} C | "
                    f"{fahrenheit:.1f} F | "
                    f"Humidity: {humidity:.1f}%"
                )

            else:
                print("Waiting for valid sensor reading")

            time.sleep(2.5)

    except KeyboardInterrupt:
        print("Test stopped")

    finally:
        sensor.release()


if __name__ == "__main__":
    main()
