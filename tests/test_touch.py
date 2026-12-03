import time

from config import TOUCH_PIN
from sensors.touch_sensor import TouchSensor


def main():

    sensor = TouchSensor(TOUCH_PIN)

    print("TTP223B Touch Sensor Test")
    print(f"Using BCM GPIO {TOUCH_PIN}")
    print("Touch the sensor to toggle monitoring.")
    print("Press Ctrl+C to exit.")

    previous_state = False

    try:

        while True:

            active = sensor.update()

            if active != previous_state:

                if active:
                    print("Touch detected: Monitoring ON")
                else:
                    print("Touch detected: Monitoring OFF")

                previous_state = active

            time.sleep(0.05)

    except KeyboardInterrupt:
        print("Touch sensor test stopped")

    finally:
        sensor.release()


if __name__ == "__main__":
    main()
