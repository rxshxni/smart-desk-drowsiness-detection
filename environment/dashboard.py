import cv2
import numpy as np

from config import (
    TARGET_TEMP_F,
    MIN_TEMP_F,
    MAX_TEMP_F
)


class EnvironmentDashboard:

    WINDOW_NAME = "Smart Desk Environment Monitor"

    def draw_text(
        self, image, text, x, y,
        scale=0.6,
        color=(255, 255, 255),
        thickness=1
    ):
        cv2.putText(
            image,
            text,
            (x, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            scale,
            color,
            thickness,
            cv2.LINE_AA
        )

    def show(self, data, simulated=False):

        dashboard = np.zeros(
            (500, 680, 3),
            dtype=np.uint8
        )

        dashboard[:] = (28, 25, 22)

        white = (255, 255, 255)
        gray = (170, 170, 170)
        green = (80, 220, 80)

        # Dashboard title
        self.draw_text(
            dashboard,
            "SMART DESK ENVIRONMENT",
            20, 35, 0.8, white, 2
        )

        mode = (
            "SIMULATION MODE"
            if simulated
            else "LIVE SENSOR MONITORING"
        )

        self.draw_text(
            dashboard, mode,
            20, 65, 0.5, gray
        )

        cv2.line(
            dashboard,
            (20, 85), (660, 85),
            gray, 1
        )

        # Temperature
        temp_f = data["temperature_f"]
        temp_c = data["temperature_c"]

        self.draw_text(
            dashboard,
            "ROOM TEMPERATURE",
            20, 115, 0.6, gray
        )

        temp_text = (
            f"{temp_f:.1f} F / {temp_c:.1f} C"
            if temp_f is not None
            else "N/A"
        )

        self.draw_text(
            dashboard,
            temp_text,
            20, 165, 1.3,
            data["temp_color"], 2
        )

        self.draw_text(
            dashboard,
            data["temp_status"],
            20, 205, 0.65,
            data["temp_color"], 2
        )

        self.draw_text(
            dashboard,
            data["temp_advice"],
            20, 235, 0.65, white
        )

        self.draw_text(
            dashboard,
            f"Target: {TARGET_TEMP_F:.0f} F"
            f" | Range: {MIN_TEMP_F:.0f}-{MAX_TEMP_F:.0f} F",
            20, 265, 0.55, gray
        )

        cv2.line(
            dashboard,
            (20, 285), (660, 285),
            gray, 1
        )

        # Humidity
        humidity = data["humidity"]

        humidity_text = (
            f"{humidity:.1f}%"
            if humidity is not None
            else "N/A"
        )

        self.draw_text(
            dashboard,
            f"HUMIDITY: {humidity_text}",
            20, 320, 0.8, white, 2
        )

        self.draw_text(
            dashboard,
            data["humidity_status"],
            20, 350, 0.6, gray
        )

        # Ambient light
        light = data["light"]

        light_text = (
            f"{light:.1f}%"
            if light is not None
            else "N/A"
        )

        self.draw_text(
            dashboard,
            f"LIGHT LEVEL: {light_text}",
            20, 395, 0.8, white, 2
        )

        self.draw_text(
            dashboard,
            data["light_status"],
            20, 425, 0.6, gray
        )

        footer = (
            "W/S: Adjust simulated temperature | Q: Quit"
            if simulated
            else "Environmental monitoring active | Q: Quit"
        )

        self.draw_text(
            dashboard,
            footer,
            20, 480, 0.48, green
        )

        cv2.imshow(self.WINDOW_NAME, dashboard)
