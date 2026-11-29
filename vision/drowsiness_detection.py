import cv2
import mediapipe as mp
import numpy as np
import time

from config import (
    EAR_THRESHOLD,
    WARNING_TIME,
    ALERT_TIME,
    LEFT_EYE,
    RIGHT_EYE,
    DETECTION_CONFIDENCE,
    TRACKING_CONFIDENCE
)


class DrowsinessDetector:

    def __init__(self):
        self.face_mesh = mp.solutions.face_mesh.FaceMesh(
            max_num_faces=1,
            min_detection_confidence=DETECTION_CONFIDENCE,
            min_tracking_confidence=TRACKING_CONFIDENCE
        )

        self.closed_start = None
        self.blink_count = 0
        self.was_closed = False

    def calculate_ear(self, eye):
        vertical1 = np.linalg.norm(eye[1] - eye[5])
        vertical2 = np.linalg.norm(eye[2] - eye[4])
        horizontal = np.linalg.norm(eye[0] - eye[3])

        return (vertical1 + vertical2) / (
            2.0 * max(horizontal, 1e-6)
        )

    def process_frame(self, frame):
        height, width = frame.shape[:2]

        rgb_frame = cv2.cvtColor(
            frame, cv2.COLOR_BGR2RGB
        )

        results = self.face_mesh.process(rgb_frame)

        status = "NO FACE DETECTED"
        color = (128, 128, 128)
        ear = None
        closed_duration = 0.0
        alert = False

        if results.multi_face_landmarks:

            landmarks = results.multi_face_landmarks[0]

            left_eye = np.array([
                [
                    landmarks.landmark[i].x * width,
                    landmarks.landmark[i].y * height
                ]
                for i in LEFT_EYE
            ])

            right_eye = np.array([
                [
                    landmarks.landmark[i].x * width,
                    landmarks.landmark[i].y * height
                ]
                for i in RIGHT_EYE
            ])

            left_ear = self.calculate_ear(left_eye)
            right_ear = self.calculate_ear(right_eye)

            ear = (left_ear + right_ear) / 2.0

            # Draw landmarks around both eyes
            for eye in [left_eye, right_eye]:
                for x, y in eye:
                    cv2.circle(
                        frame,
                        (int(x), int(y)),
                        2,
                        (0, 255, 0),
                        -1
                    )

            # Check for eye closure
            if ear < EAR_THRESHOLD:

                if self.closed_start is None:
                    self.closed_start = time.monotonic()

                closed_duration = (
                    time.monotonic() - self.closed_start
                )

                self.was_closed = True

                if closed_duration >= ALERT_TIME:
                    status = "WAKE UP!"
                    color = (0, 0, 255)
                    alert = True

                elif closed_duration >= WARNING_TIME:
                    status = "DROWSINESS DETECTED"
                    color = (0, 165, 255)

                else:
                    status = "EYES CLOSED"
                    color = (0, 255, 255)

            else:

                # Count short eye closures as blinks
                if self.was_closed:
                    duration = (
                        time.monotonic() - self.closed_start
                    )

                    if 0.08 <= duration <= 0.5:
                        self.blink_count += 1

                self.closed_start = None
                self.was_closed = False

                status = "AWAKE"
                color = (0, 255, 0)

        else:
            self.closed_start = None
            self.was_closed = False

        # Return results for other system components
        return {
            "frame": frame,
            "status": status,
            "color": color,
            "ear": ear,
            "closed_duration": closed_duration,
            "blink_count": self.blink_count,
            "alert": alert
        }

    def release(self):
        self.face_mesh.close()
