import cv2

from vision.camera import Camera
from vision.drowsiness_detection import DrowsinessDetector


def main():

    camera = Camera()
    detector = None

    try:
        detector = DrowsinessDetector()

        print("Smart Desk System Started")
        print("Press Q to exit")

        while True:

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

            # Display current status
            cv2.putText(
                frame,
                status,
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                color,
                2
            )

            # Display EAR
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

            # Display eye closure duration
            cv2.putText(
                frame,
                f"Eyes closed: {duration:.2f}s",
                (20, 110),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )

            # Display blink count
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

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        camera.release()

        if detector is not None:
            detector.release()

        cv2.destroyAllWindows()

        print("Smart Desk System Stopped")


if __name__ == "__main__":
    main()
