import time

from config import LED_PIN
from actuators.led_alert import LEDAlert


def main():

    led = LEDAlert(LED_PIN)

    print("================================")
    print("Red LED Hardware Test")
    print(f"BCM GPIO: {LED_PIN}")
    print("LED should turn ON and OFF five times.")
    print("================================")

    try:

        for cycle in range(5):

            print(f"Cycle {cycle + 1}: LED ON")
            led.on()
            time.sleep(1)

            print(f"Cycle {cycle + 1}: LED OFF")
            led.off()
            time.sleep(1)

        print("LED test sequence completed.")

    except KeyboardInterrupt:
        print("\nLED test interrupted.")

    finally:
        led.release()


if __name__ == "__main__":
    main()

