import time

from config import TOUCH_PIN
from sensors.touch_sensor import TouchSensor


def main():

    sensor = TouchSensor(TOUCH_PIN)

    print("================================")
    print("TTP223B Touch Sensor Test")
    print(f"BCM GPIO: {TOUCH_PIN}")
    print("Touch once to activate monitoring.")
    print("Touch again to deactivate monitoring.")
    print("Press Ctrl+C to exit.")
    print("================================")

    previous_state = sensor.active

    try:

        while True:

            active = sensor.update()

            if active != previous_state:

                if active:
                    print("Touch detected: Monitoring ON")
                else:
                    print("Touch detected: Monitoring OFF")

                previous_state = active

            time.sleep(0.02)

    except KeyboardInterrupt:
        print("\nTouch sensor test stopped.")

    finally:
        sensor.release()


if __name__ == "__main__":
    main()
