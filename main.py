import cv2

from vision.camera import Camera
from vision.drowsiness_detection import DrowsinessDetector

from environment.environment_monitor import EnvironmentMonitor
from environment.dashboard import EnvironmentDashboard

from config import (
    SIMULATED_TEMP_F,
    SIMULATED_HUMIDITY,
    SIMULATED_LIGHT
)


def main():

    camera = None
    detector = None

    monitor = EnvironmentMonitor()
    dashboard = EnvironmentDashboard()

    temperature_f = SIMULATED_TEMP_F
    humidity = SIMULATED_HUMIDITY
    light = SIMULATED_LIGHT

    try:

        camera = Camera()
        detector = DrowsinessDetector()

        print("Smart Desk System Started")
        print("Environment: Simulation Mode")
        print("W: Increase simulated temperature")
        print("S: Decrease simulated temperature")
        print("Q: Exit")

        while True:

            # =========================
            # DROWSINESS DETECTION
            # =========================

            frame = camera.read_frame()

            if frame is None:
                print("Unable to capture frame")
                break

            result = detector.process_frame(frame)

            frame = result["frame"]
            status = result["status"]
            color = result["color"]
            ear = result["ear"]
            duration = result["closed_duration"]
            blinks = result["blink_count"]

            cv2.putText(
                frame,
                status,
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                color,
                2
            )

            ear_text = (
                f"EAR: {ear:.2f}"
                if ear is not None
                else "EAR: N/A"
            )

            cv2.putText(
                frame,
                ear_text,
                (20, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )

            cv2.putText(
                frame,
                f"Eyes closed: {duration:.2f}s",
                (20, 110),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )

            cv2.putText(
                frame,
                f"Blinks: {blinks}",
                (20, 140),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )

            cv2.imshow(
                "Smart Desk Drowsiness Detection",
                frame
            )

            # =========================
            # ENVIRONMENT MONITORING
            # =========================

            temperature_c = (
                temperature_f - 32
            ) * 5 / 9

            environment_data = monitor.evaluate(
                temperature_c,
                humidity,
                light
            )

            dashboard.show(
                environment_data,
                simulated=True
            )

            # =========================
            # KEYBOARD CONTROLS
            # =========================

            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):
                break

            elif key == ord("w"):
                temperature_f += 1

            elif key == ord("s"):
                temperature_f -= 1

    finally:

        if camera is not None:
            camera.release()

        if detector is not None:
            detector.release()

        cv2.destroyAllWindows()

        print("Smart Desk System Stopped")


if __name__ == "__main__":
    main()

