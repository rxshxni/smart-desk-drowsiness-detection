from config import (
    SIMULATED_TEMP_F,
    SIMULATED_HUMIDITY,
    SIMULATED_LIGHT
)


class SimulationController:

    def __init__(self):
        self.temperature_f = SIMULATED_TEMP_F
        self.humidity = SIMULATED_HUMIDITY
        self.light = SIMULATED_LIGHT

        self.active = True
        self.led_active = False

    def read_environment(self):
        temperature_c = (
            self.temperature_f - 32
        ) * 5 / 9

        return temperature_c, self.humidity, self.light

    def monitoring_active(self):
        return self.active

    def toggle_monitoring(self):
        self.active = not self.active

        if not self.active:
            self.update_alert(False)

    def update_alert(self, alert):
        alert = bool(alert and self.active)

        if alert != self.led_active:
            self.led_active = alert

            if alert:
                print("[SIMULATION] Red LED ON")
            else:
                print("[SIMULATION] Red LED OFF")

    def handle_key(self, key):

        if key == ord("w"):
            self.temperature_f += 1

        elif key == ord("s"):
            self.temperature_f -= 1

        elif key == ord("t"):
            self.toggle_monitoring()

        elif key == ord("h"):
            self.humidity = min(100, self.humidity + 5)

        elif key == ord("j"):
            self.humidity = max(0, self.humidity - 5)

        elif key == ord("l"):
            self.light = min(100, self.light + 10)

        elif key == ord("k"):
            self.light = max(0, self.light - 10)

    def release(self):
        self.update_alert(False)
