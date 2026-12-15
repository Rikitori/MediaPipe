
import os
import time
import cv2
import mediapipe as mp


_HAND_MODEL_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "models", "hand_landmarker.task"
)


class HandTracker:
    def __init__(self):
        self._use_tasks_api = False
        self.mp_hands = None
        self.mp_draw = None
        self.hands = None
        self.hand_landmarker = None
        self._last_ts_ms = 0

        if hasattr(mp, "solutions") and hasattr(mp.solutions, "hands"):
            self.mp_hands = mp.solutions.hands
            self.mp_draw = mp.solutions.drawing_utils
            self.hands = self.mp_hands.Hands(
                max_num_hands=1,
                min_detection_confidence=0.7,
                min_tracking_confidence=0.7,
            )
        else:
            from mediapipe.tasks.python import BaseOptions, vision

            options = vision.HandLandmarkerOptions(
                base_options=BaseOptions(model_asset_path=_HAND_MODEL_PATH),
                running_mode=vision.RunningMode.VIDEO,
                num_hands=1,
                min_hand_detection_confidence=0.7,
                min_tracking_confidence=0.7,
            )
            self.hand_landmarker = vision.HandLandmarker.create_from_options(options)
            self._connections = vision.HandLandmarksConnections.HAND_CONNECTIONS
            self._use_tasks_api = True

    def detect_hand(self, frame):
        # Chuyen anh BGR sang RGB
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        if self._use_tasks_api:
            now_ms = int(time.monotonic() * 1000)
            ts_ms = max(self._last_ts_ms + 1, now_ms)
            self._last_ts_ms = ts_ms
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            results = self.hand_landmarker.detect_for_video(mp_image, ts_ms)
            if results.hand_landmarks:
                lms = results.hand_landmarks[0]
                h, w = frame.shape[:2]
                for conn in self._connections:
                    p1 = (int(lms[conn.start].x * w), int(lms[conn.start].y * h))
                    p2 = (int(lms[conn.end].x * w), int(lms[conn.end].y * h))
                    cv2.line(frame, p1, p2, (255, 255, 255), 2)
                for lm in lms:
                    cv2.circle(frame, (int(lm.x * w), int(lm.y * h)), 4, (0, 0, 255), -1)
                palm = lms[9]
                return frame, palm.x, palm.y, True
            return frame, 0, 0, False

        # Nhan dien ban tay
        results = self.hands.process(rgb)

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:

                # Ve cac diem tren ban tay
                self.mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS
                )

                # Lay toa do tam long ban tay
                palm = hand_landmarks.landmark[9]

                x = palm.x
                y = palm.y

                return frame, x, y, True

        return frame, 0, 0, False

    def close(self):
        if self.hands is not None:
            self.hands.close()
            self.hands = None
        if self.hand_landmarker is not None:
            self.hand_landmarker.close()
            self.hand_landmarker = None
