import argparse
import cv2
import numpy as np

from vision.camera import Camera
from vision.drowsiness_detection import DrowsinessDetector

from environment.environment_monitor import EnvironmentMonitor
from environment.dashboard import EnvironmentDashboard

from hardware.simulation import SimulationController

from config import FRAME_WIDTH, FRAME_HEIGHT


CAMERA_WINDOW = "Smart Desk Drowsiness Detection"


def draw_text(frame, text, y, color=(255, 255, 255)):
    cv2.putText(
        frame,
        text,
        (20, y),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        color,
        2,
        cv2.LINE_AA
    )


def standby_screen(simulated, message=None):

    frame = np.zeros(
        (FRAME_HEIGHT, FRAME_WIDTH, 3),
        dtype=np.uint8
    )

    draw_text(
        frame,
        message or "CAMERA MONITORING OFF",
        60,
        (0, 200, 255)
    )

    instruction = (
        "Press T to activate monitoring"
        if simulated
        else "Touch sensor to activate monitoring"
    )

    draw_text(frame, instruction, 110)

    draw_text(
        frame,
        "Environment monitoring remains active",
        150
    )

    return frame


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--mode",
        choices=["simulation", "pi"],
        default="simulation"
    )

    args = parser.parse_args()

    simulated = args.mode == "simulation"

    controller = None
    camera = None
    detector = None

    monitor = EnvironmentMonitor()
    dashboard = EnvironmentDashboard()

    camera_failed = False

    try:

        if simulated:
            controller = SimulationController()

        else:
            from hardware.controller import HardwareController
            from vision.arducam_camera import ArducamCamera

            controller = HardwareController()

        print("Smart Desk System Started")
        print("Mode:", args.mode)

        if simulated:
            print("T: Toggle camera monitoring")
            print("W/S: Adjust temperature")
            print("H/J: Adjust humidity")
            print("L/K: Adjust light level")

        print("Q: Exit")

        while True:

            active = controller.monitoring_active()

            # =========================
            # ENVIRONMENT MONITORING
            # =========================

            temperature, humidity, light = (
                controller.read_environment()
            )

            environment_data = monitor.evaluate(
                temperature,
                humidity,
                light
            )

            dashboard.show(
                environment_data,
                simulated=simulated
            )

            # =========================
            # CAMERA ACTIVATION
            # =========================

            if active and camera is None and not camera_failed:

                try:
                    camera = (
                        Camera()
                        if simulated
                        else ArducamCamera()
                    )

                    detector = DrowsinessDetector()

                    print("Camera monitoring activated")

                except Exception as error:
                    print("Camera error:", error)

                    if camera is not None:
                        camera.release()
                        camera = None

                    camera_failed = True

            # =========================
            # CAMERA DEACTIVATION
            # =========================

            if not active:

                controller.update_alert(False)

                if camera is not None:
                    camera.release()
                    camera = None

                    print("Camera monitoring deactivated")

                if detector is not None:
                    detector.release()
                    detector = None

                camera_failed = False

            # =========================
            # DROWSINESS DETECTION
            # =========================

            if active and camera is not None:

                frame = camera.read_frame()

                if frame is None:

                    controller.update_alert(False)

                    frame = standby_screen(
                        simulated,
                        "CAMERA FRAME UNAVAILABLE"
                    )

                else:

                    result = detector.process_frame(frame)

                    frame = result["frame"]
                    ear = result["ear"]

                    draw_text(
                        frame,
                        result["status"],
                        40,
                        result["color"]
                    )

                    ear_text = (
                        f"EAR: {ear:.2f}"
                        if ear is not None
                        else "EAR: N/A"
                    )

                    draw_text(frame, ear_text, 80)

                    draw_text(
                        frame,
                        f"Eyes closed: "
                        f"{result['closed_duration']:.2f}s",
                        110
                    )

                    draw_text(
                        frame,
                        f"Blinks: {result['blink_count']}",
                        140
                    )

                    alert = result["alert"]

                    controller.update_alert(alert)

                    draw_text(
                        frame,
                        "LED: ON" if alert else "LED: OFF",
                        180,
                        (0, 0, 255) if alert else (180, 180, 180)
                    )

            else:

                controller.update_alert(False)

                message = (
                    "CAMERA ERROR - TOGGLE TO RETRY"
                    if camera_failed
                    else None
                )

                frame = standby_screen(simulated, message)

            cv2.imshow(CAMERA_WINDOW, frame)

            # =========================
            # KEYBOARD CONTROLS
            # =========================

            key = cv2.waitKey(10) & 0xFF

            if 65 <= key <= 90:
                key += 32

            if key != 255:
                print(f"Key received: {chr(key)} ({key})")

            if key == ord("q"):
                break

            controller.handle_key(key)

    finally:

        try:
            if controller is not None:
                controller.release()

        finally:
            try:
                if camera is not None:
                    camera.release()

            finally:
                try:
                    if detector is not None:
                        detector.release()

                finally:
                    cv2.destroyAllWindows()

        print("Smart Desk System Stopped")


if __name__ == "__main__":
    main()

