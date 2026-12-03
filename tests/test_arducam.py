
import cv2
import time

from vision.arducam_camera import ArducamCamera


def main():

    camera = ArducamCamera()

    print("Arducam camera test started")
    print("Press Q to exit")

    try:

        while True:

            start = time.monotonic()

            frame = camera.read_frame()

            if frame is not None:

                elapsed = time.monotonic() - start
                fps = 1 / max(elapsed, 0.001)

                cv2.putText(
                    frame,
                    f"FPS: {fps:.1f}",
                    (20, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )

                cv2.imshow("Arducam Camera Test", frame)

            else:
                print("Unable to capture frame")

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:

        camera.release()
        cv2.destroyAllWindows()

        print("Arducam camera test stopped")


if __name__ == "__main__":
    main()
