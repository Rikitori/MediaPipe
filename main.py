
import cv2
from hand_tracking import HandTracker

# Khoi tao webcam
webcam = cv2.VideoCapture(0)

# Khoi tao nhan dien ban tay
tracker = HandTracker()

while True:
    ret, frame = webcam.read()

    if not ret:
        print("Khong mo duoc webcam!")
        break

    # Lat hinh anh webcam
    frame = cv2.flip(frame, 1)

    # Nhan dien ban tay
    frame, x, y, found = tracker.detect_hand(frame)

    if found:
        height, width, _ = frame.shape

        # Chuyen toa do ban tay thanh pixel
        pos_x = int(x * width)
        pos_y = int(y * height)

        cv2.putText(
            frame,
            "DA NHAN DIEN BAN TAY",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )

        cv2.circle(
            frame,
            (pos_x, pos_y),
            12,
            (0, 0, 255),
            -1
        )

    else:
        cv2.putText(
            frame,
            "KHONG TIM THAY BAN TAY",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 0, 255),
            2
        )

    cv2.imshow("CHIEN BINH KHONG GIAN - HAND TRACKING", frame)

    # Nhan Q de thoat
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

webcam.release()
tracker.close()
cv2.destroyAllWindows()
