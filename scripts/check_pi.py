import os
import sys
import glob
import platform
import importlib


def check_module(module):

    try:

        imported = importlib.import_module(module)

        version = getattr(
            imported,
            "__version__",
            "Installed"
        )

        print(f"[PASS] {module}: {version}")

        return True

    except Exception as error:

        print(f"[FAIL] {module}: {error}")

        return False


def check_device(path):

    if os.path.exists(path):

        readable = os.access(path, os.R_OK)
        writable = os.access(path, os.W_OK)

        if readable and writable:
            print(f"[PASS] {path}: Accessible")
            return True

        print(f"[FAIL] {path}: Permission issue")
        return False

    print(f"[FAIL] {path}: Not found")
    return False


def main():

    print("================================")
    print("Smart Desk Hardware Diagnostics")
    print("================================")

    print("OS:", platform.system())
    print("Architecture:", platform.machine())
    print("Python:", sys.version.split()[0])

    model_path = "/proc/device-tree/model"

    if os.path.exists(model_path):

        with open(model_path, "rb") as file:

            model = file.read().decode(
                errors="replace"
            ).strip("\x00")

        print("Device:", model)

    print("\nPython Dependencies")

    modules = [
        "cv2",
        "mediapipe",
        "numpy",
        "gpiozero",
        "RPi.GPIO",
        "board",
        "adafruit_dht",
        "spidev",
        "smbus2"
    ]

    results = []

    for module in modules:
        results.append(check_module(module))

    print("\nCommunication Interfaces")

    devices = [
        "/dev/spidev0.0",
        "/dev/spidev0.1",
        "/dev/i2c-1"
    ]

    for device in devices:
        results.append(check_device(device))

    print("\nGPIO Devices")

    gpio_devices = glob.glob("/dev/gpiochip*")

    if gpio_devices:

        for device in gpio_devices:
            print("Found:", device)

    else:
        print("No gpiochip devices detected.")

    print("\n================================")

    passed = sum(results)

    print(f"Checks passed: {passed}/{len(results)}")

    if all(results):
        print("Dependency and interface checks passed.")
        print("Proceed with individual sensor testing.")
    else:
        print("Resolve failed checks before integration.")

    print("================================")

    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
