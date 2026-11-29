import cv2
from config import CAMERA_INDEX, FRAME_WIDTH, FRAME_HEIGHT


class Camera:

    def __init__(self):
        self.cap = cv2.VideoCapture(CAMERA_INDEX)

        self.cap.set(
            cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH
        )
        self.cap.set(
            cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT
        )

        if not self.cap.isOpened():
            self.cap.release()
            raise RuntimeError("Unable to open camera")

    def read_frame(self):
        ret, frame = self.cap.read()

        if not ret:
            return None

        return cv2.flip(frame, 1)

    def release(self):
        self.cap.release()
