import time

from config import LED_PIN
from actuators.led_alert import LEDAlert


def main():

    led = LEDAlert(LED_PIN)

    print("Red LED Alert Test")
    print(f"Using BCM GPIO {LED_PIN}")
    print("Press Ctrl+C to exit.")

    try:

        for cycle in range(5):

            print(f"Cycle {cycle + 1}: LED ON")
            led.on()
            time.sleep(1)

            print(f"Cycle {cycle + 1}: LED OFF")
            led.off()
            time.sleep(1)

        print("LED test sequence completed")

    except KeyboardInterrupt:
        print("LED test stopped")

    finally:
        led.release()


if __name__ == "__main__":
    main()
