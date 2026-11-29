
import cv2

cap = cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION)

if not cap.isOpened():
    print("ERROR: Unable to open camera")
    exit()

print("Camera opened successfully")
print("Press Q to exit")

try:
    while True:
        ret, frame = cap.read()

        if not ret:
            print("ERROR: Unable to capture frame")
            break

        print(
            f"Frame brightness: {frame.mean():.2f}",
            end="\r"
        )

        cv2.imshow("Camera Test", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    cap.release()
    cv2.destroyAllWindows()
