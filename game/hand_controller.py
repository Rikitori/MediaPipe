"""
Bo dieu khien hai ban tay doc lap bang MediaPipe + OpenCV cho
ALIEN HUNTER - ABANDONED SPACE STATION (Toi uu da luong, do tre thap, tu dong tang sang):

KIEN TRUC XU LY BAT DONG BO & TACH BIET HAI TAY (leftHandState / rightHandState):
1. Capture Thread: Doc webcam lien tuc (CAP_DSHOW + MJPG 640x480 @ 30fps, buffer=1),
   ghi de ngay vao single-slot buffer de KHONG BAO GIO xu ly khung hinh cu.
2. MediaPipe Worker Thread:
   - Tu dong tang sang & tuong phan nhanh bang LUT (< 0.3ms) neu anh webcam bi toi.
   - Chay MediaPipe HandLandmarker / Solutions (toi da 2 ban tay) trong 1 lan suy luan dong thoi.
   - Phan loai handedness dung voi trang thai lat guong webcam (flip_mirror), KHONG mac dinh
     ban tay xuat hien truoc la tay trai, KHONG nham khi hai tay doi vi tri.
   - Quan ly bang ID rieng & tach biet hoan toan `leftHandState` va `rightHandState`:
     * TAY TRAI (leftHandState):
       - 1 ngon tay (ngon tro): Dieu khien nhan vat di chuyen 8 huong (One-Euro filter do tre thap).
       - 2 ngon tay (ngon tro va ngon giua): Giai cuu phi hanh doan (co tien trinh & tam dung).
       - 5 ngon tay: Thu thap vat pham nhiem vu.
       - Nam ban tay / cu chi khac: Dung di chuyen, khong kich hoat nham chuc nang.
     * TAY PHAI (rightHandState):
       - 5 ngon tay: Ban quai vat (sung Plasma).
       - Khi khong nhan dien duoc cu chi ban (<5 ngon, nam tay, mat tay): Ngung ban ngay lap tuc.
       - Khong bao gio de cu chi tay trai kich hoat ban sung va nguoc lai.
   - Chay AI ObjectDetector chi khi che do Scanner [O] dang bat.
3. Main Pygame Thread: Doc snapshot moi nhat (< 0.1ms), tai su dung surface khi co frame moi.
"""

import math
import os
import threading
import time
import cv2
import mediapipe as mp
import numpy as np
import pygame

from game.config import WEBCAM_SIZE
from game.object_detector import SpaceObjectDetector

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_HAND_MODEL_PATH = os.path.join(BASE_DIR, "models", "hand_landmarker.task")

_HAND_CONNS = (
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20), (0, 17),
)


class _LandmarkList:
    """Adapter giup ket qua HandLandmarker tuong thich voi .landmark cua mp.solutions."""

    __slots__ = ("landmark",)

    def __init__(self, landmarks):
        self.landmark = landmarks


class _ClassificationItem:
    __slots__ = ("label", "score")

    def __init__(self, label, score):
        self.label = label
        self.score = score


class _HandednessEntry:
    __slots__ = ("classification",)

    def __init__(self, classification):
        self.classification = classification


class _OneEuro2D:
    """Bo loc One-Euro thich ung toc do: giam rung khi dung yen, khong tre khi di chuyen nhanh."""

    def __init__(self, min_cutoff=1.8, beta=12.0, d_cutoff=1.0):
        self.min_cutoff = float(min_cutoff)
        self.beta = float(beta)
        self.d_cutoff = float(d_cutoff)
        self.x_prev = None
        self.y_prev = None
        self.dx_prev = 0.0
        self.dy_prev = 0.0
        self.t_prev = None

    def reset(self):
        self.x_prev = None
        self.y_prev = None
        self.dx_prev = 0.0
        self.dy_prev = 0.0
        self.t_prev = None

    @staticmethod
    def _alpha(cutoff, dt):
        tau = 1.0 / (2.0 * math.pi * max(1e-4, cutoff))
        return 1.0 / (1.0 + tau / max(1e-4, dt))

    def filter(self, x, y, t_sec):
        if self.x_prev is None or self.t_prev is None:
            self.x_prev, self.y_prev, self.t_prev = x, y, t_sec
            self.dx_prev, self.dy_prev = 0.0, 0.0
            return x, y
        dt = max(1e-3, min(0.25, t_sec - self.t_prev))
        self.t_prev = t_sec
        dx = (x - self.x_prev) / dt
        dy = (y - self.y_prev) / dt
        a_d = self._alpha(self.d_cutoff, dt)
        dx_hat = a_d * dx + (1.0 - a_d) * self.dx_prev
        dy_hat = a_d * dy + (1.0 - a_d) * self.dy_prev
        self.dx_prev, self.dy_prev = dx_hat, dy_hat
        speed = math.hypot(dx_hat, dy_hat)
        cutoff = self.min_cutoff + self.beta * speed
        a = self._alpha(cutoff, dt)
        x_hat = a * x + (1.0 - a) * self.x_prev
        y_hat = a * y + (1.0 - a) * self.y_prev
        self.x_prev, self.y_prev = x_hat, y_hat
        return x_hat, y_hat


class HandTrackState:
    """
    Trang thai doc lap cho tung ban tay (leftHandState hoac rightHandState).
    Moi ban tay co ID theo doi rieng, bo loc rieng va bien cu chi rieng, khong bao gio dung chung.
    """

    TRACK_LOST_GRACE_FRAMES = 6

    def __init__(self, role):
        self.role = "LEFT" if str(role).upper() == "LEFT" else "RIGHT"
        self.slot_id = "LEFT_HAND" if self.role == "LEFT" else "RIGHT_HAND"
        self.prefix = "L" if self.role == "LEFT" else "R"
        self.next_seq = 0
        self.track_id = None

        self.detected = False
        self.status_label = "NOT DETECTED"
        self.handedness_score = 0.0
        self.finger_count = 0
        self.gesture = "no_hand"
        self.gesture_label = "Không thấy tay"
        self.action_active = False
        self.action_label = "Chờ tay trái" if self.role == "LEFT" else "NGỪNG BẮN"
        self.status_text = (
            "CHƯA THẤY TAY TRÁI (WASD)" if self.role == "LEFT" else "NGỪNG BẮN (CHƯA THẤY TAY PHẢI)"
        )

        self.palm_center = None
        self.velocity = (0.0, 0.0)
        self.move_vec = (0.0, 0.0)
        self.smooth_pos = None
        self.move_anchor = None
        self.smoother = _OneEuro2D(min_cutoff=2.6, beta=18.5, d_cutoff=1.4)
        self.candidate_gesture = "no_hand"
        self.candidate_since_t = 0.0
        self.confirm_streak = 0
        self.rescue_active = False
        self.collect_active = False
        self.pickup_locked = False
        self.pending_pickup = False
        self.missed_frames = 0
        self.last_seen_t = 0.0

    def touch_tracking(self, palm_pt, score, now_t):
        if self.track_id is None:
            self.next_seq += 1
            self.track_id = f"{self.prefix}-{self.next_seq}"
        if self.palm_center is not None and palm_pt is not None:
            self.velocity = (palm_pt[0] - self.palm_center[0], palm_pt[1] - self.palm_center[1])
        else:
            self.velocity = (0.0, 0.0)
        self.palm_center = palm_pt
        self.handedness_score = float(score)
        self.missed_frames = 0
        self.last_seen_t = float(now_t)
        self.detected = True
        self.status_label = "DETECTED"

    def mark_missing(self):
        self.detected = False
        self.status_label = "NOT DETECTED"
        self.handedness_score = 0.0
        self.finger_count = 0
        self.gesture = "no_hand"
        self.gesture_label = "Không thấy tay"
        self.action_active = False
        self.move_vec = (0.0, 0.0)
        self.smooth_pos = None
        self.move_anchor = None
        self.smoother.reset()
        self.candidate_gesture = "no_hand"
        self.candidate_since_t = 0.0
        self.confirm_streak = 0
        self.rescue_active = False
        self.collect_active = False
        self.pickup_locked = False
        if self.role == "LEFT":
            self.action_label = "Chờ tay trái"
            self.status_text = "CHƯA THẤY TAY TRÁI (WASD)"
        else:
            self.action_label = "NGỪNG BẮN (NGHỈ)"
            self.status_text = "NGỪNG BẮN (CHƯA THẤY TAY PHẢI)"

        self.missed_frames += 1
        if self.missed_frames > self.TRACK_LOST_GRACE_FRAMES:
            self.track_id = None
            self.palm_center = None
            self.velocity = (0.0, 0.0)

    def update_gesture_confirmation(self, raw_gesture, now_t, min_frames=2, min_sec=0.065):
        """Bo xac nhan cu chi theo ca so frame va thoi gian (giay) de tranh nhan dien sai ma van phan hoi tuc thi."""
        if raw_gesture != self.candidate_gesture:
            self.candidate_gesture = raw_gesture
            self.candidate_since_t = float(now_t)
            self.confirm_streak = 1
        else:
            self.confirm_streak += 1
        elapsed = max(0.0, float(now_t) - self.candidate_since_t)
        return (self.confirm_streak >= min_frames) or (elapsed >= min_sec and self.confirm_streak >= 2)

    def to_dict(self):
        return {
            "role": self.role,
            "slot_id": self.slot_id,
            "track_id": self.track_id,
            "detected": self.detected,
            "status_label": self.status_label,
            "handedness_score": self.handedness_score,
            "finger_count": self.finger_count,
            "gesture": self.gesture,
            "gesture_label": self.gesture_label,
            "action_active": self.action_active,
            "action_label": self.action_label,
            "status_text": self.status_text,
            "palm_center": self.palm_center,
            "move_vec": self.move_vec,
            "rescue_active": self.rescue_active,
            "collect_active": self.collect_active,
        }


def _dist2d(a, b, aspect=1.0):
    return math.hypot((a.x - b.x) * aspect, a.y - b.y)


def _palm_scale(lm, aspect=1.0):
    return max(0.04, _dist2d(lm[0], lm[9], aspect))


def _is_finger_extended(lm, tip_idx, pip_idx, mcp_idx, aspect=1.0):
    wrist = lm[0]
    d_tip_w = _dist2d(lm[tip_idx], wrist, aspect)
    d_pip_w = _dist2d(lm[pip_idx], wrist, aspect)
    d_tip_m = _dist2d(lm[tip_idx], lm[mcp_idx], aspect)
    d_pip_m = _dist2d(lm[pip_idx], lm[mcp_idx], aspect)
    return (d_tip_w > d_pip_w * 1.10) and (d_tip_m > d_pip_m * 1.24)


def _is_finger_folded(lm, tip_idx, pip_idx, mcp_idx, aspect=1.0):
    wrist = lm[0]
    scale = _palm_scale(lm, aspect)
    d_tip_w = _dist2d(lm[tip_idx], wrist, aspect)
    d_pip_w = _dist2d(lm[pip_idx], wrist, aspect)
    d_tip_m = _dist2d(lm[tip_idx], lm[mcp_idx], aspect)
    return (d_tip_w < d_pip_w * 1.07) or (d_tip_m < scale * 0.66)


def _is_thumb_extended(lm, aspect=1.0):
    scale = _palm_scale(lm, aspect)
    d_tip_pinky = _dist2d(lm[4], lm[17], aspect)
    d_ip_pinky = _dist2d(lm[3], lm[17], aspect)
    d_tip_idx_mcp = _dist2d(lm[4], lm[5], aspect)
    return (d_tip_pinky > d_ip_pinky * 1.06) and (d_tip_idx_mcp > scale * 0.43)


def _extract_finger_flags(landmarks, aspect=4.0 / 3.0):
    lm = landmarks.landmark
    thumb_ext = _is_thumb_extended(lm, aspect)
    idx_ext = _is_finger_extended(lm, 8, 6, 5, aspect)
    mid_ext = _is_finger_extended(lm, 12, 10, 9, aspect)
    ring_ext = _is_finger_extended(lm, 16, 14, 13, aspect)
    pinky_ext = _is_finger_extended(lm, 20, 18, 17, aspect)

    idx_fold = _is_finger_folded(lm, 8, 6, 5, aspect)
    mid_fold = _is_finger_folded(lm, 12, 10, 9, aspect)
    ring_fold = _is_finger_folded(lm, 16, 14, 13, aspect)
    pinky_fold = _is_finger_folded(lm, 20, 18, 17, aspect)

    total = int(thumb_ext) + int(idx_ext) + int(mid_ext) + int(ring_ext) + int(pinky_ext)
    all_folded = (total == 0) and idx_fold and mid_fold and ring_fold and pinky_fold
    return {
        "thumb_ext": thumb_ext,
        "idx_ext": idx_ext,
        "mid_ext": mid_ext,
        "ring_ext": ring_ext,
        "pinky_ext": pinky_ext,
        "idx_fold": idx_fold,
        "mid_fold": mid_fold,
        "ring_fold": ring_fold,
        "pinky_fold": pinky_fold,
        "total": total,
        "all_folded": all_folded,
    }


def phan_loai_so_ngon(landmarks, aspect=4.0 / 3.0):
    """
    Phan loai chinh xac tu the ngon tay:
    - "fist" (0): Nam chat ca 5 ngon (khong bao gio nham voi mat tay).
    - "1"    (1): Chi gio 1 ngon tro, 4 ngon con lai gap.
    - "2"    (2): Gio 2 ngon (tro + giua), 3 ngon con lai gap.
    - "3"    (3): Gio 3 ngon (tro + giua + nhan), ut & cai gap.
    - "4"    (4): Gio 4 ngon (tro + giua + nhan + ut), ngon cai gap.
    - "5"    (5): Xoe du 5 ngon.
    - "other"(n): Tu the trung gian / khac.
    """
    f = _extract_finger_flags(landmarks, aspect)
    if f["total"] == 5:
        return "5", 5
    if (
        f["idx_ext"]
        and f["mid_ext"]
        and f["ring_ext"]
        and f["pinky_ext"]
        and (not f["thumb_ext"])
    ):
        return "4", 4
    if (
        f["idx_ext"]
        and f["mid_ext"]
        and f["ring_ext"]
        and (not f["pinky_ext"])
        and (not f["thumb_ext"])
        and f["pinky_fold"]
    ):
        return "3", 3
    if (
        f["idx_ext"]
        and f["mid_ext"]
        and (not f["thumb_ext"])
        and (not f["ring_ext"])
        and (not f["pinky_ext"])
        and f["ring_fold"]
        and f["pinky_fold"]
    ):
        return "2", 2
    if (
        f["idx_ext"]
        and (not f["thumb_ext"])
        and (not f["mid_ext"])
        and (not f["ring_ext"])
        and (not f["pinky_ext"])
        and f["mid_fold"]
        and f["ring_fold"]
        and f["pinky_fold"]
    ):
        return "1", 1
    if f["all_folded"]:
        return "fist", 0
    return "other", f["total"]


def phan_loai_tay_trai(landmarks, aspect=4.0 / 3.0):
    """
    Phan loai cu chi TAY TRAI doc lap:
    - "index_move" (1) : 1 ngon tro -> Di chuyen 8 huong
    - "rescue_2"   (2) : 2 ngon -> Giai cuu dong doi (hoac ghep Special Skill 2)
    - "three_3"    (3) : 3 ngon (ghep Special Skill 3)
    - "four_4"     (4) : 4 ngon (ghep Special Skill 4)
    - "open_5"     (5) : 5 ngon -> Thu thap vat pham
    - "fist"       (0) : Nam dam (ghep Special Skill 5)
    """
    pose, cnt = phan_loai_so_ngon(landmarks, aspect)
    mapping = {
        "5": "open_5",
        "4": "four_4",
        "3": "three_3",
        "2": "rescue_2",
        "1": "index_move",
        "fist": "fist",
    }
    return mapping.get(pose, "other"), cnt


def phan_loai_tay_phai(landmarks, aspect=4.0 / 3.0):
    """
    Phan loai cu chi TAY PHAI doc lap:
    - "skill_1"     (1) : 1 ngon tro -> Ky nang thuong 1
    - "skill_2"     (2) : 2 ngon -> Ky nang thuong 2
    - "skill_3"     (3) : 3 ngon -> Ky nang thuong 3
    - "four_4"      (4) : 4 ngon (ghep Special Skill 4)
    - "fire_5"      (5) : 5 ngon -> Ban Plasma lien tuc
    - "fist"        (0) : Nam dam -> Ngung ban (hoac ghep Special Skill 5)
    - "less_than_5" (n) : Khac -> Ngung ban
    """
    pose, cnt = phan_loai_so_ngon(landmarks, aspect)
    mapping = {
        "5": "fire_5",
        "4": "four_4",
        "3": "skill_3",
        "2": "skill_2",
        "1": "skill_1",
        "fist": "fist",
    }
    return mapping.get(pose, "less_than_5"), cnt


def ve_khung_xuong_ban_tay(
    bgr_frame,
    hand_landmarks,
    color=(70, 235, 255),
    highlight_index_tip=False,
    tag_text="",
):
    h, w = bgr_frame.shape[:2]
    lms = hand_landmarks.landmark
    pts = [(int(lm.x * w), int(lm.y * h)) for lm in lms]
    for a, b in _HAND_CONNS:
        cv2.line(bgr_frame, pts[a], pts[b], color, 3, cv2.LINE_AA)
    for i, pt in enumerate(pts):
        if highlight_index_tip and i == 8:
            cv2.circle(bgr_frame, pt, 9, (68, 255, 150), -1)
            cv2.circle(bgr_frame, pt, 12, (255, 255, 255), 2)
        else:
            cv2.circle(bgr_frame, pt, 4, (255, 255, 255), -1)

    if tag_text:
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        tx = max(6, min(w - 150, min(xs)))
        ty = max(24, min(ys) - 10)
        (tw, th), _ = cv2.getTextSize(tag_text, cv2.FONT_HERSHEY_SIMPLEX, 0.58, 2)
        cv2.rectangle(bgr_frame, (tx - 4, ty - th - 6), (tx + tw + 6, ty + 4), (10, 16, 30), -1)
        cv2.rectangle(bgr_frame, (tx - 4, ty - th - 6), (tx + tw + 6, ty + 4), color, 1)
        cv2.putText(bgr_frame, tag_text, (tx + 1, ty - 1), cv2.FONT_HERSHEY_SIMPLEX, 0.58, color, 2, cv2.LINE_AA)


class HandController:
    """Quan ly webcam OpenCV bat dong bo, MediaPipe 2 tay doc lap & AI ObjectDetector."""

    HANDEDNESS_MIN_SCORE = 0.54
    HANDEDNESS_KEEP_SCORE = 0.48
    HANDEDNESS_PAIR_MIN_SCORE = 0.42
    LEFT_DEADZONE = 0.02
    LEFT_MAX_DEFLECT = 0.12
    LEFT_MOVE_CONFIRM_FRAMES = 1
    LEFT_RESCUE2_CONFIRM_FRAMES = 2
    LEFT_RESCUE2_CONFIRM_SEC = 0.070
    LEFT_OPEN5_CONFIRM_FRAMES = 2
    LEFT_OPEN5_CONFIRM_SEC = 0.075
    RIGHT_FIRE_CONFIRM_FRAMES = 2
    RIGHT_FIRE_CONFIRM_SEC = 0.045
    NORMAL_SKILL_CONFIRM_FRAMES = 4
    NORMAL_SKILL_CONFIRM_SEC = 0.35
    SPECIAL_SKILL_CONFIRM_FRAMES = 6
    SPECIAL_SKILL_CONFIRM_SEC = 0.70
    RECONNECT_INTERVAL_SEC = 2.0

    # Cac muc do phan giai suy luan MediaPipe thich ung theo hieu nang CPU
    _INFER_TIERS = ((448, 336), (384, 288), (320, 240))

    def __init__(self, flip_mirror=True, swap_handedness=False, open_camera_threads=True):
        self.flip_mirror = flip_mirror
        self.swap_handedness = swap_handedness
        self.camera = None
        self.camera_ok = False
        self.camera_status = "connecting" if open_camera_threads else "offline"
        self._last_video_ts_ms = 0

        # Backend MediaPipe (khoi tao 1 lan duy nhat)
        self.mp_hands = None
        self.hands = None
        self.hand_landmarker = None
        self._use_tasks_api = False

        if hasattr(mp, "solutions") and hasattr(mp.solutions, "hands"):
            self.mp_hands = mp.solutions.hands
            self.hands = self.mp_hands.Hands(
                static_image_mode=False,
                max_num_hands=2,
                model_complexity=0,
                min_detection_confidence=0.52,
                min_tracking_confidence=0.50,
            )
        else:
            from mediapipe.tasks.python import BaseOptions, vision

            if not os.path.exists(DEFAULT_HAND_MODEL_PATH):
                raise FileNotFoundError(
                    f"Thieu mo hinh MediaPipe HandLandmarker: {DEFAULT_HAND_MODEL_PATH}"
                )
            options = vision.HandLandmarkerOptions(
                base_options=BaseOptions(model_asset_path=DEFAULT_HAND_MODEL_PATH),
                running_mode=vision.RunningMode.VIDEO,
                num_hands=2,
                min_hand_detection_confidence=0.50,
                min_hand_presence_confidence=0.50,
                min_tracking_confidence=0.50,
            )
            self.hand_landmarker = vision.HandLandmarker.create_from_options(options)
            self._use_tasks_api = True

        self.object_detector = SpaceObjectDetector()

        # Tach rieng hoan toan trang thai va co che quan ly ID cua hai ban tay
        self.leftHandState = HandTrackState("LEFT")
        self.rightHandState = HandTrackState("RIGHT")

        # Thuoc tinh tuong thich (phan anh rieng tu leftHandState / rightHandState)
        self.left_found = False
        self.left_smooth_pos = None
        self.left_move_vec = (0.0, 0.0)
        self.left_gesture = "no_hand"
        self.left_fingers = 0
        self.left_status_text = self.leftHandState.status_text

        self.right_found = False
        self.right_fingers = 0
        self.right_firing = False
        self.right_confirmed_gesture = "no_hand"
        self.gesture_text = self.rightHandState.status_text

        # Trang thai he thong 3 ky nang thuong & 5 ky nang dac biet (dong bo 2 tay)
        self.clone_seal_hold_ms = 0.0
        self.clone_seal_ready = False
        self.void_seal_hold_ms = 0.0
        self.void_seal_ready = False
        self.special_candidate_skill = 0
        self.special_hold_ms = 0.0
        self.special_confirm_frames = 0
        self.special_release_locked = False
        self.special_triggered_skill = 0
        self.normal_skill_candidate = 0
        self.normal_skill_hold_ms = 0.0
        self.normal_skill_confirm_frames = 0
        self.normal_skill_locked = 0
        self.right_skill_triggered = 0
        self.detected_skill_id = 0
        self.detected_skill_name = "Không có"
        self.skill_detect_status = "WAITING"
        self.skill_activated_flash_ms = 0.0
        self.last_hand_seen_ms = 0
        self.no_hand_duration_ms = 0
        self._last_seal_tick_t = None

        # Telemetry & Surface preview (tai su dung, tranh cap phat lai moi frame)
        self.camera_fps = 0.0
        self.mediapipe_fps = 0.0
        self.infer_ms = 0.0
        self.avg_brightness = 128.0
        self.brightness_boosted = False
        self._infer_tier_idx = 1  # Khoi dau o 384x288 sieu muot cho may pho thong (~12-16ms voi 2 tay)
        self.infer_size = self._INFER_TIERS[self._infer_tier_idx]
        self._ema_infer_ms = 16.0
        self._ema_luma = None
        self._lut_gamma = 1.0
        self._lut_gain = 1.0
        self._lut_table = None

        self.webcam_surface = None
        self.webcam_large_surface = None
        self._last_uploaded_seq = -1

        # Dong bo da luong
        self._stop_event = threading.Event()
        self._new_frame_evt = threading.Event()
        self._raw_lock = threading.Lock()
        self._state_lock = threading.Lock()
        self._latest_raw = None  # (frame_bgr, frame_id, capture_t)
        self._raw_seq = 0
        self._scanner_needed = False

        # Snapshot moi nhat cho luong game chinh
        self._latest_snapshot = self._make_default_snapshot()
        self._latest_preview_small = None  # (bytes, (w, h), seq)
        self._latest_preview_large = None  # (bytes, (w, h), seq)

        self._capture_thread = None
        self._worker_thread = None
        if open_camera_threads:
            self._capture_thread = threading.Thread(
                target=self._capture_loop, name="WebcamCaptureThread", daemon=True
            )
            self._worker_thread = threading.Thread(
                target=self._process_loop, name="MediaPipeWorkerThread", daemon=True
            )
            self._capture_thread.start()
            self._worker_thread.start()

    def _make_default_snapshot(self):
        return {
            "leftHandState": self.leftHandState.to_dict(),
            "rightHandState": self.rightHandState.to_dict(),
            "left_found": False,
            "left_fingers": 0,
            "left_gesture": "no_hand",
            "left_move": (0.0, 0.0),
            "left_rescue_active": False,
            "left_collect_active": False,
            "left_pickup_triggered": False,
            "left_status": self.leftHandState.status_text,
            "right_found": False,
            "right_fingers": 0,
            "right_gesture": "no_hand",
            "right_fire": False,
            "right_skill": 0,
            "special_skill": 0,
            "special_progress": 0.0,
            "detected_skill_id": 0,
            "detected_skill_name": "Không có",
            "skill_detect_status": "WAITING",
            "special_combo_active": False,
            "right_status": self.rightHandState.status_text,
            "clone_seal_progress": 0.0,
            "clone_seal_triggered": False,
            "void_seal_progress": 0.0,
            "void_seal_triggered": False,
            "no_hand_duration_ms": 0,
            "object_scan": self.object_detector.get_summary(0),
            "camera_ok": False,
            "camera_status": self.camera_status,
            "camera_fps": 0.0,
            "mediapipe_fps": 0.0,
            "infer_ms": 0.0,
            "avg_brightness": 128.0,
            "brightness_boosted": False,
            "tracking_active": False,
        }

    def _open_camera(self):
        if self.camera is not None:
            try:
                self.camera.release()
            except Exception:
                pass
            self.camera = None

        cam = None
        if os.name == "nt":
            try:
                cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)
                if not cam.isOpened():
                    cam.release()
                    cam = None
            except Exception:
                cam = None
        if cam is None:
            try:
                cam = cv2.VideoCapture(0)
            except Exception:
                cam = None

        if cam is None or not cam.isOpened():
            if cam is not None:
                try:
                    cam.release()
                except Exception:
                    pass
            self.camera = None
            return False

        # Yeu cau MJPG + 640x480 @ 30fps + buffer=1 de giam do tre va tranh toi/lag
        try:
            cam.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        except Exception:
            pass
        cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cam.set(cv2.CAP_PROP_FPS, 30)
        cam.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        try:
            cam.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.75)
        except Exception:
            pass

        self.camera = cam
        return True

    def _capture_loop(self):
        last_reconnect_t = 0.0
        fail_count = 0
        fps_count = 0
        fps_t0 = time.perf_counter()

        while not self._stop_event.is_set():
            now_t = time.perf_counter()
            if self.camera is None or not self.camera.isOpened():
                if now_t - last_reconnect_t >= self.RECONNECT_INTERVAL_SEC:
                    last_reconnect_t = now_t
                    with self._state_lock:
                        self.camera_status = "connecting"
                    ok_open = self._open_camera()
                    with self._state_lock:
                        self.camera_ok = ok_open
                        self.camera_status = "online" if ok_open else "offline"
                        if not ok_open:
                            self.camera_fps = 0.0
                    fail_count = 0
                    fps_count = 0
                    fps_t0 = time.perf_counter()
                else:
                    self._stop_event.wait(0.15)
                continue

            ok, frame = False, None
            try:
                ok, frame = self.camera.read()
            except Exception:
                ok = False

            if not ok or frame is None:
                fail_count += 1
                if fail_count >= 12:
                    try:
                        self.camera.release()
                    except Exception:
                        pass
                    self.camera = None
                    with self._state_lock:
                        self.camera_ok = False
                        self.camera_status = "offline"
                        self.camera_fps = 0.0
                    last_reconnect_t = time.perf_counter()
                else:
                    self._stop_event.wait(0.01)
                continue

            fail_count = 0
            if self.flip_mirror:
                frame = cv2.flip(frame, 1)

            cap_t = time.perf_counter()
            fps_count += 1
            elapsed = cap_t - fps_t0
            if elapsed >= 0.5:
                cur_fps = fps_count / elapsed
                with self._state_lock:
                    self.camera_ok = True
                    self.camera_status = "online"
                    self.camera_fps = cur_fps
                fps_count = 0
                fps_t0 = cap_t

            # Ghi de ngay vao single-slot buffer de bo qua frame cu
            with self._raw_lock:
                self._raw_seq += 1
                self._latest_raw = (frame, self._raw_seq, cap_t)
            self._new_frame_evt.set()

    def _enhance_brightness_if_needed(self, bgr_frame):
        """Tu dong tang sang bang bang LUT (< 0.3ms) neu anh webcam bi toi."""
        sample = bgr_frame[::8, ::8]
        luma = float(
            0.114 * sample[:, :, 0].mean()
            + 0.587 * sample[:, :, 1].mean()
            + 0.299 * sample[:, :, 2].mean()
        )
        if self._ema_luma is None:
            self._ema_luma = luma
        else:
            self._ema_luma = self._ema_luma * 0.78 + luma * 0.22

        if self._ema_luma >= 116.0:
            self.brightness_boosted = False
            return bgr_frame, self._ema_luma, False

        deficit = max(0.0, min(1.0, (116.0 - self._ema_luma) / 88.0))
        target_gamma = max(0.46, 1.0 - deficit * 0.54)
        target_gain = 1.0 + deficit * 0.30

        if (
            self._lut_table is None
            or abs(target_gamma - self._lut_gamma) > 0.025
            or abs(target_gain - self._lut_gain) > 0.025
        ):
            self._lut_gamma = target_gamma
            self._lut_gain = target_gain
            inv = np.arange(256, dtype=np.float32) / 255.0
            table = np.clip((np.power(inv, target_gamma) * target_gain) * 255.0, 0, 255).astype(np.uint8)
            self._lut_table = table

        return cv2.LUT(bgr_frame, self._lut_table), self._ema_luma, True

    def _update_adaptive_tier(self, infer_ms):
        """Tu dong dieu chinh kich thuoc anh cho MediaPipe theo hieu nang may."""
        if infer_ms > 32.0 and self._infer_tier_idx < len(self._INFER_TIERS) - 1:
            self._infer_tier_idx += 1
        elif infer_ms < 22.0 and self._infer_tier_idx > 0:
            self._infer_tier_idx -= 1
        self.infer_size = self._INFER_TIERS[self._infer_tier_idx]

    def process_bgr_frame(self, frame_bgr, now_ms=None, cap_t=None, seq=1, draw_preview=True):
        """
        Xu ly tron ven 1 khung hinh BGR (dong thoi nhan dien 2 tay -> cap nhat doc lap
        leftHandState va rightHandState -> cap nhat snapshot an toan luong).
        """
        if now_ms is None:
            now_ms = int(time.monotonic() * 1000)
        if cap_t is None:
            cap_t = time.perf_counter()

        enhanced_bgr, avg_luma, boosted = self._enhance_brightness_if_needed(frame_bgr)
        ih, iw = enhanced_bgr.shape[:2]
        draw_bgr = enhanced_bgr.copy() if (draw_preview and enhanced_bgr is frame_bgr) else enhanced_bgr

        # 1. AI Object Detection (chi chuyen RGB full-frame va suy luan khi che do Scanner [O] dang bat)
        scanner_active = bool(self._scanner_needed or self.object_detector.enabled)
        if scanner_active:
            rgb_full = cv2.cvtColor(enhanced_bgr, cv2.COLOR_BGR2RGB)
            obj_summary = self.object_detector.process_frame(rgb_full, draw_bgr, now_ms)
        else:
            rgb_full = None
            obj_summary = self.object_detector.get_summary(now_ms)

        # 2. MediaPipe Hands trong 1 lan suy luan duy nhat cho toi da 2 ban tay (resize BGR truoc -> cvtColor cuc nhanh)
        tw, th = self.infer_size
        if rgb_full is not None:
            rgb_infer = cv2.resize(rgb_full, (tw, th), interpolation=cv2.INTER_LINEAR) if (iw != tw or ih != th) else rgb_full
        else:
            bgr_infer = cv2.resize(enhanced_bgr, (tw, th), interpolation=cv2.INTER_LINEAR) if (iw != tw or ih != th) else enhanced_bgr
            rgb_infer = cv2.cvtColor(bgr_infer, cv2.COLOR_BGR2RGB)
        aspect = iw / float(max(1, ih))

        t_mp0 = time.perf_counter()
        left_det, right_det = self._detect_and_separate_hands(rgb_infer, now_ms)
        t_mp1 = time.perf_counter()

        cur_infer_ms = (t_mp1 - t_mp0) * 1000.0
        self._ema_infer_ms = self._ema_infer_ms * 0.8 + cur_infer_ms * 0.2
        self._update_adaptive_tier(self._ema_infer_ms)

        if draw_preview:
            fh, fw = draw_bgr.shape[:2]
            dz_r = int(self.LEFT_DEADZONE * min(fw, fh))
            anchor = self.leftHandState.move_anchor or (0.5, 0.5)
            dz_center = (int(anchor[0] * fw), int(anchor[1] * fh))
            cv2.circle(draw_bgr, dz_center, max(6, dz_r), (70, 210, 255), 1, cv2.LINE_AA)

        # 3. Tinh dt & kiem tra Uu tien 2 tay cho 5 Ky nang Dac biet TRUOC (Muc 6)
        if self._last_seal_tick_t is None:
            dt_seal_ms = 33.0
        else:
            dt_seal_ms = max(0.0, min(150.0, (cap_t - self._last_seal_tick_t) * 1000.0))
        self._last_seal_tick_t = cap_t
        if self.skill_activated_flash_ms > 0.0:
            self.skill_activated_flash_ms = max(0.0, self.skill_activated_flash_ms - dt_seal_ms)

        both_hands = (left_det is not None) and (right_det is not None)
        raw_special = 0
        if both_hands:
            l_pose, _ = phan_loai_so_ngon(left_det[0], aspect=aspect)
            r_pose, _ = phan_loai_so_ngon(right_det[0], aspect=aspect)
            # Thu tu uu tien 4 ky nang dac biet: 2 nam dam (7: Orbital) -> 2x3 ngon (6) -> 2x2 ngon (5) -> 2x1 ngon (4); 2x4 khong kich hoat
            if l_pose == "fist" and r_pose == "fist":
                raw_special = 7
            elif l_pose == "3" and r_pose == "3":
                raw_special = 6
            elif l_pose == "2" and r_pose == "2":
                raw_special = 5
            elif l_pose == "1" and r_pose == "1":
                raw_special = 4

        if raw_special == 0:
            self.special_candidate_skill = 0
            self.special_hold_ms = 0.0
            self.special_confirm_frames = 0
            self.special_release_locked = False
            if not both_hands:
                self.special_triggered_skill = 0
        else:
            if raw_special != self.special_candidate_skill:
                self.special_candidate_skill = raw_special
                self.special_hold_ms = 0.0
                self.special_confirm_frames = 1
                self.special_release_locked = False
            else:
                self.special_confirm_frames += 1
                if not self.special_release_locked:
                    self.special_hold_ms = min(self.SPECIAL_SKILL_CONFIRM_SEC * 1000.0, self.special_hold_ms + dt_seal_ms)
                    if (
                        self.special_hold_ms >= self.SPECIAL_SKILL_CONFIRM_SEC * 1000.0
                        and self.special_confirm_frames >= self.SPECIAL_SKILL_CONFIRM_FRAMES
                    ):
                        self.special_triggered_skill = raw_special
                        self.special_release_locked = True
                        self.skill_activated_flash_ms = 550.0

        special_combo_active = (raw_special != 0)

        # 4. Xu ly TAY TRAI va TAY PHAI (tam ngung di chuyen & ky nang thuong khi dang giu to hop dac biet)
        self._process_left_hand(
            left_det,
            draw_bgr if draw_preview else None,
            cap_t,
            aspect,
            suppress_action=special_combo_active,
        )
        self._process_right_hand(
            right_det,
            draw_bgr if draw_preview else None,
            cap_t,
            aspect,
            dt_seal_ms=dt_seal_ms,
            suppress_action=special_combo_active,
        )

        # Cap nhat trang thai nhan dien ky nang tong hop cho HUD
        _skill_names = {
            1: "Thường 1: BÃO ĐẠN",
            2: "Thường 2: KHIÊN NĂNG LƯỢNG",
            3: "Thường 3: TÊN LỬA TRUY ĐUỔI",
            4: "Đặc biệt 1: PHÂN THÂN THIÊN LÔI",
            5: "Đặc biệt 2: VÔ LƯỢNG KHÔNG XỨ",
            6: "Đặc biệt 3: MA ĐIỆN HUYẾT NGỤC",
            7: "Đặc biệt 4: ORBITAL ANNIHILATION",
        }
        if special_combo_active:
            self.detected_skill_id = raw_special
            self.detected_skill_name = _skill_names.get(raw_special, f"Đặc biệt {raw_special - 3}")
            if self.skill_activated_flash_ms > 0.0 or self.special_release_locked:
                self.skill_detect_status = "ACTIVATED"
            else:
                self.skill_detect_status = "DETECTING"
        elif self.normal_skill_candidate in (1, 2, 3):
            self.detected_skill_id = self.normal_skill_candidate
            self.detected_skill_name = _skill_names.get(self.normal_skill_candidate, "")
            if self.skill_activated_flash_ms > 0.0 or self.normal_skill_locked == self.normal_skill_candidate:
                self.skill_detect_status = "ACTIVATED"
            else:
                self.skill_detect_status = "DETECTING"
        else:
            self.detected_skill_id = 0
            self.detected_skill_name = "Không có"
            self.skill_detect_status = "ACTIVATED" if self.skill_activated_flash_ms > 0.0 else "WAITING"

        self.clone_seal_hold_ms = self.special_hold_ms if raw_special == 4 else 0.0
        self.clone_seal_ready = (self.special_triggered_skill == 4)
        self.void_seal_hold_ms = self.special_hold_ms if raw_special == 5 else 0.0
        self.void_seal_ready = (self.special_triggered_skill == 5)

        if self.leftHandState.detected or self.rightHandState.detected:
            self.last_hand_seen_ms = now_ms
            self.no_hand_duration_ms = 0
        else:
            if self.last_hand_seen_ms == 0:
                self.last_hand_seen_ms = now_ms
            self.no_hand_duration_ms = max(0, now_ms - self.last_hand_seen_ms)

        small_bytes = None
        large_bytes = None
        if draw_preview:
            # Resize BGR xuong kich thuoc nho truoc khi doi sang RGB -> tiet kiem ~90% CPU preview
            small_bgr = cv2.resize(draw_bgr, WEBCAM_SIZE, interpolation=cv2.INTER_AREA)
            small_rgb = cv2.cvtColor(small_bgr, cv2.COLOR_BGR2RGB)
            small_bytes = small_rgb.tobytes()
            if scanner_active:
                large_bgr = cv2.resize(draw_bgr, (360, 270), interpolation=cv2.INTER_LINEAR)
                large_rgb = cv2.cvtColor(large_bgr, cv2.COLOR_BGR2RGB)
                large_bytes = large_rgb.tobytes()

        with self._state_lock:
            left_dict = self.leftHandState.to_dict()
            right_dict = self.rightHandState.to_dict()

            self.left_found = self.leftHandState.detected
            self.left_gesture = self.leftHandState.gesture
            self.left_fingers = self.leftHandState.finger_count
            self.left_move_vec = self.leftHandState.move_vec
            self.left_smooth_pos = self.leftHandState.smooth_pos
            self.left_status_text = self.leftHandState.status_text

            self.right_found = self.rightHandState.detected
            self.right_fingers = self.rightHandState.finger_count
            self.right_firing = self.rightHandState.action_active
            self.right_confirmed_gesture = self.rightHandState.gesture
            self.gesture_text = self.rightHandState.status_text

            self.infer_ms = self._ema_infer_ms
            self.avg_brightness = avg_luma
            self.brightness_boosted = boosted

            snap = {
                "leftHandState": left_dict,
                "rightHandState": right_dict,
                "left_found": self.leftHandState.detected,
                "left_fingers": self.leftHandState.finger_count,
                "left_gesture": self.leftHandState.gesture,
                "left_move": self.leftHandState.move_vec,
                "left_rescue_active": self.leftHandState.rescue_active,
                "left_collect_active": self.leftHandState.collect_active,
                "left_pickup_triggered": self.leftHandState.pending_pickup,
                "left_status": self.leftHandState.status_text,
                "right_found": self.rightHandState.detected,
                "right_fingers": self.rightHandState.finger_count,
                "right_gesture": self.rightHandState.gesture,
                "right_fire": self.rightHandState.action_active,
                "right_skill": int(self.right_skill_triggered),
                "special_skill": int(self.special_triggered_skill),
                "special_progress": min(1.0, self.special_hold_ms / (self.SPECIAL_SKILL_CONFIRM_SEC * 1000.0)),
                "detected_skill_id": int(self.detected_skill_id),
                "detected_skill_name": str(self.detected_skill_name),
                "skill_detect_status": str(self.skill_detect_status),
                "special_combo_active": bool(special_combo_active),
                "right_status": self.rightHandState.status_text,
                "clone_seal_progress": min(1.0, self.special_hold_ms / 700.0) if raw_special == 4 else 0.0,
                "clone_seal_triggered": bool(self.special_triggered_skill == 4),
                "void_seal_progress": min(1.0, self.special_hold_ms / 700.0) if raw_special == 5 else 0.0,
                "void_seal_triggered": bool(self.special_triggered_skill == 5),
                "no_hand_duration_ms": int(self.no_hand_duration_ms),
                "object_scan": obj_summary,
                "camera_ok": self.camera_ok,
                "camera_status": self.camera_status,
                "camera_fps": self.camera_fps,
                "mediapipe_fps": self.mediapipe_fps,
                "infer_ms": self._ema_infer_ms,
                "avg_brightness": avg_luma,
                "brightness_boosted": boosted,
                "tracking_active": self.leftHandState.detected or self.rightHandState.detected,
            }
            self._latest_snapshot = snap
            if small_bytes is not None:
                self._latest_preview_small = (small_bytes, WEBCAM_SIZE, seq)
            if large_bytes is not None:
                self._latest_preview_large = (large_bytes, (360, 270), seq)
            else:
                self._latest_preview_large = None
            return snap

    def _process_loop(self):
        last_seq = -1
        mp_count = 0
        mp_t0 = time.perf_counter()

        while not self._stop_event.is_set():
            self._new_frame_evt.wait(timeout=0.05)
            self._new_frame_evt.clear()
            if self._stop_event.is_set():
                break

            with self._raw_lock:
                raw_item = self._latest_raw
            if raw_item is None:
                continue

            frame_bgr, seq, cap_t = raw_item
            if seq == last_seq:
                continue
            last_seq = seq

            now_ms = int(time.monotonic() * 1000)
            self.process_bgr_frame(frame_bgr, now_ms=now_ms, cap_t=cap_t, seq=seq, draw_preview=True)

            mp_count += 1
            t_end = time.perf_counter()
            mp_elapsed = t_end - mp_t0
            if mp_elapsed >= 0.5:
                cur_mp_fps = mp_count / mp_elapsed
                with self._state_lock:
                    self.mediapipe_fps = cur_mp_fps
                mp_count = 0
                mp_t0 = t_end

    def _resolve_handedness_probs(self, handedness_entry):
        """
        Tinh xac suat Left/Right thuc te tu ket qua handedness cua MediaPipe,
        xu ly chuan xac khi anh webcam bi lat guong (flip_mirror) hoac dao thu cong.
        KHONG phan biet trai/phai theo vi tri X tren khung hinh!
        """
        if not handedness_entry or not handedness_entry.classification:
            return 0.0, 0.0

        raw_left = None
        raw_right = None
        for cls in handedness_entry.classification:
            lbl = str(cls.label or "").strip().lower()
            sc = max(0.0, min(1.0, float(cls.score)))
            if lbl == "left":
                raw_left = sc if raw_left is None else max(raw_left, sc)
            elif lbl == "right":
                raw_right = sc if raw_right is None else max(raw_right, sc)

        if raw_left is None and raw_right is None:
            return 0.0, 0.0
        if raw_left is None:
            raw_left = 1.0 - raw_right
        if raw_right is None:
            raw_right = 1.0 - raw_left

        # MediaPipe gia dinh anh da lat guong (selfie view):
        # - Khi flip_mirror=True -> anh da lat guong -> nhan "Left"/"Right" la chinh xac ban tay that.
        # - Khi flip_mirror=False -> anh chua lat -> can dao nhan "Left" <-> "Right".
        need_swap = (not self.flip_mirror) ^ self.swap_handedness
        if need_swap:
            return raw_right, raw_left
        return raw_left, raw_right

    def _resolve_hand_label(self, handedness_entry):
        p_left, p_right = self._resolve_handedness_probs(handedness_entry)
        if p_left == 0.0 and p_right == 0.0:
            return None, 0.0
        if p_left >= p_right:
            lbl, score = "Left", p_left
        else:
            lbl, score = "Right", p_right
        if score < self.HANDEDNESS_MIN_SCORE:
            return None, score
        return lbl, score

    @staticmethod
    def _palm_xy(lm_list):
        palm = lm_list.landmark[9]
        return (float(palm.x), float(palm.y))

    @staticmethod
    def _track_continuity_bonus(track_state, palm_xy):
        if track_state.palm_center is None or palm_xy is None:
            return 0.0
        px = track_state.palm_center[0] + track_state.velocity[0] * 0.5
        py = track_state.palm_center[1] + track_state.velocity[1] * 0.5
        dist = math.hypot(palm_xy[0] - px, palm_xy[1] - py)
        return max(0.0, 0.14 - dist * 0.45)

    def _assign_left_right_hands(self, multi_lms, multi_handedness):
        """
        Phan tach chinh xac ban tay trai va ban tay phai:
        - 1 tay: Luon dung handedness cua MediaPipe (KHONG mac dinh tay dau tien la tay trai).
        - 2 tay: Toi uu ghep cap doc quyen (1 Left + 1 Right) dua tren xac suat handedness
          cua MediaPipe, nen van dung tuyet doi khi hai tay doi vi tri. Chi dung continuity
          khi xac suat handedness cua hai phuong an gan bang nhau (mo ho nhat thoi).
        """
        items = []
        for lm, hd in zip(multi_lms, multi_handedness):
            p_left, p_right = self._resolve_handedness_probs(hd)
            if p_left == 0.0 and p_right == 0.0:
                continue
            items.append((lm, p_left, p_right, self._palm_xy(lm)))

        if not items:
            return None, None

        if len(items) == 1:
            lm, p_left, p_right, palm = items[0]
            if p_left >= p_right:
                lbl, score, prev_state = "Left", p_left, self.leftHandState
            else:
                lbl, score, prev_state = "Right", p_right, self.rightHandState

            min_req = self.HANDEDNESS_MIN_SCORE
            if prev_state.detected and prev_state.palm_center is not None:
                if math.hypot(palm[0] - prev_state.palm_center[0], palm[1] - prev_state.palm_center[1]) < 0.25:
                    min_req = self.HANDEDNESS_KEEP_SCORE
            if score < min_req:
                return None, None
            det = (lm, score)
            return (det, None) if lbl == "Left" else (None, det)

        # >= 2 ban tay trong cung khung hinh: xet moi cap doc quyen (i -> Left, j -> Right)
        pair_scores = []
        n = len(items)
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                hd_sum = items[i][1] + items[j][2]
                cont = (
                    self._track_continuity_bonus(self.leftHandState, items[i][3])
                    + self._track_continuity_bonus(self.rightHandState, items[j][3])
                )
                pair_scores.append((hd_sum, cont, i, j))

        pair_scores.sort(key=lambda x: x[0], reverse=True)
        best = pair_scores[0]
        if len(pair_scores) > 1 and (best[0] - pair_scores[1][0]) < 0.25:
            # Chi tie-break bang vi tri theo doi khi handedness cua 2 cap qua sat nhau
            candidates = [p for p in pair_scores if (best[0] - p[0]) < 0.25]
            best = max(candidates, key=lambda x: x[0] + x[1])

        _, _, i_left, j_right = best
        p_l = items[i_left][1]
        p_r = items[j_right][2]

        left_det = (items[i_left][0], p_l) if p_l >= self.HANDEDNESS_PAIR_MIN_SCORE else None
        right_det = (items[j_right][0], p_r) if p_r >= self.HANDEDNESS_PAIR_MIN_SCORE else None

        # Neu chi giu duoc 1 tay thi tay do phai dat nguong HANDEDNESS_MIN_SCORE
        if left_det is not None and right_det is None and p_l < self.HANDEDNESS_MIN_SCORE:
            left_det = None
        if right_det is not None and left_det is None and p_r < self.HANDEDNESS_MIN_SCORE:
            right_det = None
        return left_det, right_det

    def _detect_and_separate_hands(self, rgb, now_ms):
        """Nhan dien va phan tach tay trai/tay phai bang mp.solutions hoac MediaPipe Tasks HandLandmarker."""
        if self._use_tasks_api:
            if self.hand_landmarker is None:
                return None, None
            ts_ms = max(self._last_video_ts_ms + 1, int(now_ms))
            self._last_video_ts_ms = ts_ms
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            res = self.hand_landmarker.detect_for_video(mp_image, ts_ms)
            if not res.hand_landmarks or not res.handedness:
                return None, None
            multi_lms = [_LandmarkList(lms) for lms in res.hand_landmarks]
            multi_hd = [
                _HandednessEntry([
                    _ClassificationItem(
                        label=(cat.category_name or cat.display_name or ""),
                        score=float(cat.score or 0.0),
                    )
                    for cat in cats
                ])
                for cats in res.handedness
            ]
            return self._assign_left_right_hands(multi_lms, multi_hd)

        if self.hands is None:
            return None, None
        mp_res = self.hands.process(rgb)
        if mp_res.multi_hand_landmarks and mp_res.multi_handedness:
            return self._assign_left_right_hands(
                mp_res.multi_hand_landmarks, mp_res.multi_handedness
            )
        return None, None

    def _compute_left_index_move(self, sx, sy, anchor=(0.5, 0.5)):
        dx = sx - anchor[0]
        dy = sy - anchor[1]
        radial = math.hypot(dx, dy)
        if radial <= self.LEFT_DEADZONE:
            return (0.0, 0.0), "GIỮA (DỪNG)", "TRÁI 1 NGÓN: GIỮA (DỪNG)"

        norm_mag = min(1.0, (radial - self.LEFT_DEADZONE) / max(0.05, self.LEFT_MAX_DEFLECT))
        eff_mag = 0.24 + 0.76 * (norm_mag ** 1.15)
        ux = dx / radial
        uy = dy / radial
        vx = ux * eff_mag
        vy = uy * eff_mag

        # Chia deu 8 huong (45 do / huong, sin(22.5 deg) = 0.3827)
        dirs = []
        if uy < -0.3827:
            dirs.append("LÊN")
        elif uy > 0.3827:
            dirs.append("XUỐNG")
        if ux < -0.3827:
            dirs.append("TRÁI")
        elif ux > 0.3827:
            dirs.append("PHẢI")
        dir_txt = "+".join(dirs) if dirs else "DI CHUYỂN"
        return (vx, vy), f"Đi {dir_txt}", f"TRÁI 1 NGÓN: {dir_txt}"

    def _process_left_hand(self, left_det, draw_bgr, cap_t, aspect, suppress_action=False):
        """
        Xu ly doc lap hoan toan cho TAY TRAI (self.leftHandState):
        - 1 ngon tro (index_move): Di chuyen 8 huong
        - 2 ngon tay (rescue_2)  : Giai cuu phi hanh doan
        - 5 ngon tay (open_5)    : Thu thap vat pham nhiem vu
        Khi suppress_action=True (dang giu to hop ky nang dac biet 2 tay), tam ngung di chuyen.
        """
        st = self.leftHandState
        if left_det is None:
            st.mark_missing()
            return

        left_lm, score = left_det
        palm_pt = self._palm_xy(left_lm)
        st.touch_tracking(palm_pt, score, cap_t)

        gest, f_cnt = phan_loai_tay_trai(left_lm, aspect=aspect)
        st.finger_count = f_cnt
        st.gesture = gest

        if gest != "index_move" or suppress_action:
            st.move_anchor = None

        if suppress_action:
            st.pickup_locked = False
            st.rescue_active = False
            st.collect_active = False
            st.move_vec = (0.0, 0.0)
            st.smooth_pos = None
            st.smoother.reset()
            st.gesture_label = "Nắm đấm (0 ngón)" if gest == "fist" else f"{f_cnt} ngón (Tổ hợp)"
            st.action_active = False
            st.action_label = "Tổ hợp kỹ năng ĐB"
            st.status_text = f"TRÁI {st.gesture_label.upper()} – KÍCH HOẠT ĐB"
        elif gest == "index_move":
            st.update_gesture_confirmation("index_move", cap_t, min_frames=self.LEFT_MOVE_CONFIRM_FRAMES, min_sec=0.025)
            st.pickup_locked = False
            st.rescue_active = False
            st.collect_active = False
            tip8 = (float(left_lm.landmark[8].x), float(left_lm.landmark[8].y))
            sx, sy = st.smoother.filter(tip8[0], tip8[1], cap_t)
            st.smooth_pos = (sx, sy)
            if st.move_anchor is None:
                st.move_anchor = (sx, sy)
            vec, act_lbl, status_txt = self._compute_left_index_move(sx, sy, st.move_anchor)
            st.move_vec = vec
            st.gesture_label = "1 ngón trỏ"
            st.action_active = math.hypot(vec[0], vec[1]) > 0.01
            st.action_label = act_lbl
            st.status_text = status_txt
        elif gest == "rescue_2":
            st.move_vec = (0.0, 0.0)
            st.smooth_pos = None
            st.smoother.reset()
            st.pickup_locked = False
            st.collect_active = False
            st.gesture_label = "2 ngón (Trỏ+Giữa)"
            confirmed = st.update_gesture_confirmation(
                "rescue_2",
                cap_t,
                min_frames=self.LEFT_RESCUE2_CONFIRM_FRAMES,
                min_sec=self.LEFT_RESCUE2_CONFIRM_SEC,
            )
            st.rescue_active = confirmed
            st.action_active = confirmed
            if confirmed:
                st.action_label = "Giải cứu đồng đội"
                st.status_text = "TRÁI 2 NGÓN – ĐANG GIẢI CỨU!"
            else:
                st.action_label = "Xác nhận giải cứu..."
                st.status_text = "TRÁI 2 NGÓN (XÁC NHẬN...)"
        elif gest == "open_5":
            st.move_vec = (0.0, 0.0)
            st.smooth_pos = None
            st.smoother.reset()
            st.rescue_active = False
            st.gesture_label = "5 ngón xòe"
            confirmed = st.update_gesture_confirmation(
                "open_5",
                cap_t,
                min_frames=self.LEFT_OPEN5_CONFIRM_FRAMES,
                min_sec=self.LEFT_OPEN5_CONFIRM_SEC,
            )
            st.collect_active = confirmed
            if st.pickup_locked:
                st.action_active = True
                st.action_label = "Thu thập vật phẩm"
                st.status_text = "TRÁI 5 NGÓN – THU THẬP VẬT PHẨM"
            elif confirmed:
                st.pickup_locked = True
                st.pending_pickup = True
                st.action_active = True
                st.action_label = "Thu thập vật phẩm"
                st.status_text = "TRÁI 5 NGÓN – THU THẬP VẬT PHẨM!"
            else:
                st.action_active = False
                st.action_label = "Xác nhận nhặt..."
                st.status_text = "TRÁI 5 NGÓN (XÁC NHẬN...)"
        elif gest == "fist":
            st.update_gesture_confirmation("fist", cap_t, min_frames=1, min_sec=0.0)
            st.pickup_locked = False
            st.rescue_active = False
            st.collect_active = False
            st.move_vec = (0.0, 0.0)
            st.smooth_pos = None
            st.smoother.reset()
            st.gesture_label = "Nắm bàn tay"
            st.action_active = False
            st.action_label = "Dừng di chuyển"
            st.status_text = "TRÁI NẮM TAY – DỪNG DI CHUYỂN"
        else:
            # Cac cu chi khac (3-4 ngon / chi ngon cai) -> KHONG kich hoat chuc nang nao
            st.update_gesture_confirmation("other", cap_t, min_frames=1, min_sec=0.0)
            st.pickup_locked = False
            st.rescue_active = False
            st.collect_active = False
            st.move_vec = (0.0, 0.0)
            st.smooth_pos = None
            st.smoother.reset()
            st.gesture_label = f"Khác ({f_cnt} ngón)"
            st.action_active = False
            st.action_label = "Không kích hoạt"
            st.status_text = f"TRÁI {f_cnt} NGÓN – CHỜ 1F / 2F / 5F"

        if draw_bgr is not None:
            if gest == "index_move":
                col_l = (255, 225, 70)
            elif gest == "rescue_2":
                col_l = (68, 250, 175)
            elif gest == "open_5":
                col_l = (80, 220, 255)
            else:
                col_l = (160, 175, 200)
            if gest == "index_move" and st.smooth_pos is not None:
                fh, fw = draw_bgr.shape[:2]
                anchor = st.move_anchor or (0.5, 0.5)
                cv2.line(
                    draw_bgr,
                    (int(anchor[0] * fw), int(anchor[1] * fh)),
                    (int(st.smooth_pos[0] * fw), int(st.smooth_pos[1] * fh)),
                    (80, 240, 255),
                    2,
                    cv2.LINE_AA,
                )
            ve_khung_xuong_ban_tay(
                draw_bgr,
                left_lm,
                color=col_l,
                highlight_index_tip=(gest == "index_move"),
                tag_text=f"L[{st.track_id}] {f_cnt}F",
            )

    def _process_right_hand(self, right_det, draw_bgr, cap_t, aspect, dt_seal_ms=33.0, suppress_action=False):
        """
        Xu ly doc lap cho TAY PHAI (self.rightHandState):
        - 5 ngon: Ban Plasma lien tuc (phan hoi nhanh, <5 ngon hoac mat tay ngung ngay)
        - 1/2/3 ngon: Ky nang thuong 1/2/3 (xac nhan 0.35s, chong lap khi giu nguyen)
        - Khi suppress_action=True (dang giu to hop dac biet 2 tay): tam khoa ky nang thuong & ban.
        """
        st = self.rightHandState
        if right_det is None:
            self.normal_skill_candidate = 0
            self.normal_skill_hold_ms = 0.0
            self.normal_skill_confirm_frames = 0
            self.normal_skill_locked = 0
            self.right_skill_triggered = 0
            st.mark_missing()
            return

        right_lm, score = right_det
        palm_pt = self._palm_xy(right_lm)
        st.touch_tracking(palm_pt, score, cap_t)

        gest, f_cnt = phan_loai_tay_phai(right_lm, aspect=aspect)
        st.finger_count = f_cnt
        st.gesture = gest
        st.rescue_active = False
        st.collect_active = False

        if suppress_action:
            self.normal_skill_candidate = 0
            self.normal_skill_hold_ms = 0.0
            self.normal_skill_confirm_frames = 0
            st.gesture_label = "Nắm đấm (0 ngón)" if gest == "fist" else f"{f_cnt} ngón (Tổ hợp)"
            st.action_active = False
            st.action_label = "Tổ hợp kỹ năng ĐB"
            st.status_text = f"PHẢI {st.gesture_label.upper()} – KÍCH HOẠT ĐB"
        elif gest == "fire_5" and f_cnt == 5:
            self.normal_skill_candidate = 0
            self.normal_skill_hold_ms = 0.0
            self.normal_skill_confirm_frames = 0
            self.normal_skill_locked = 0
            is_firing = st.update_gesture_confirmation(
                "fire_5",
                cap_t,
                min_frames=self.RIGHT_FIRE_CONFIRM_FRAMES,
                min_sec=self.RIGHT_FIRE_CONFIRM_SEC,
            )
            st.gesture_label = "5 ngón xòe"
            st.action_active = is_firing
            st.action_label = "ĐANG BẮN PLASMA" if is_firing else "CHUẨN BỊ BẮN..."
            st.status_text = "PHẢI 5 NGÓN – ĐANG BẮN PLASMA" if is_firing else "PHẢI 5 NGÓN (XÁC NHẬN...)"
        elif gest in ("skill_1", "skill_2", "skill_3"):
            sid = 1 if gest == "skill_1" else (2 if gest == "skill_2" else 3)
            sk_labels = {
                1: ("1 ngón (KN 1)", "KỸ NĂNG 1: BÃO ĐẠN", "PHẢI 1 NGÓN – BÃO ĐẠN!"),
                2: ("2 ngón (KN 2)", "KỸ NĂNG 2: KHIÊN", "PHẢI 2 NGÓN – KHIÊN NĂNG LƯỢNG!"),
                3: ("3 ngón (KN 3)", "KỸ NĂNG 3: TÊN LỬA", "PHẢI 3 NGÓN – TÊN LỬA TRUY ĐUỔI!"),
            }
            g_lbl, act_lbl, st_txt = sk_labels[sid]
            st.gesture_label = g_lbl
            st.action_active = False
            if self.normal_skill_locked != 0 and self.normal_skill_locked != sid:
                self.normal_skill_locked = 0
            if self.normal_skill_candidate != sid:
                self.normal_skill_candidate = sid
                self.normal_skill_hold_ms = 0.0
                self.normal_skill_confirm_frames = 1
            else:
                self.normal_skill_confirm_frames += 1
                if self.normal_skill_locked != sid:
                    self.normal_skill_hold_ms = min(self.NORMAL_SKILL_CONFIRM_SEC * 1000.0, self.normal_skill_hold_ms + dt_seal_ms)
                    if (
                        self.normal_skill_hold_ms >= self.NORMAL_SKILL_CONFIRM_SEC * 1000.0
                        and self.normal_skill_confirm_frames >= self.NORMAL_SKILL_CONFIRM_FRAMES
                    ):
                        self.right_skill_triggered = sid
                        self.normal_skill_locked = sid
                        self.skill_activated_flash_ms = 420.0
            if self.normal_skill_locked == sid:
                st.action_label = act_lbl
                st.status_text = st_txt
            else:
                pct_n = int(min(100, round(self.normal_skill_hold_ms / (self.NORMAL_SKILL_CONFIRM_SEC * 1000.0) * 100)))
                st.action_label = f"XÁC NHẬN KN {sid} ({pct_n}%)"
                st.status_text = f"PHẢI {sid} NGÓN – GIỮ ({pct_n}%)"
        elif gest == "fist":
            self.normal_skill_candidate = 0
            self.normal_skill_hold_ms = 0.0
            self.normal_skill_confirm_frames = 0
            self.normal_skill_locked = 0
            st.update_gesture_confirmation("fist", cap_t, min_frames=1, min_sec=0.0)
            st.gesture_label = "Nắm đấm (0 ngón)"
            st.action_active = False
            st.action_label = "NGỪNG BẮN (NGHỈ)"
            st.status_text = "PHẢI NẮM ĐẤM – NGỪNG BẮN"
        else:
            self.normal_skill_candidate = 0
            self.normal_skill_hold_ms = 0.0
            self.normal_skill_confirm_frames = 0
            self.normal_skill_locked = 0
            st.update_gesture_confirmation("less_than_5", cap_t, min_frames=1, min_sec=0.0)
            st.gesture_label = f"{f_cnt} ngón"
            st.action_active = False
            st.action_label = "NGỪNG BẮN"
            st.status_text = f"PHẢI {f_cnt}/5 NGÓN – NGỪNG BẮN"

        if draw_bgr is not None:
            col_r = (82, 245, 148) if st.action_active else (90, 150, 240)
            tag_r = f"R[{st.track_id}] {f_cnt}F" + (" FIRE" if st.action_active else "")
            ve_khung_xuong_ban_tay(
                draw_bgr,
                right_lm,
                color=col_r,
                tag_text=tag_r,
            )

    def _update_left_state(self, raw_gesture, index_tip_pos, t_sec=None):
        """Giu tuong thich neu co module ngoai goi truc tiep."""
        if t_sec is None:
            t_sec = time.perf_counter()
        st = self.leftHandState
        st.gesture = raw_gesture
        if raw_gesture == "index_move" and index_tip_pos is not None:
            st.confirm_streak = 0
            st.pickup_locked = False
            st.rescue_active = False
            st.collect_active = False
            sx, sy = st.smoother.filter(index_tip_pos[0], index_tip_pos[1], t_sec)
            st.smooth_pos = (sx, sy)
            if st.move_anchor is None:
                st.move_anchor = (sx, sy)
            vec, _, st_txt = self._compute_left_index_move(sx, sy, st.move_anchor)
            st.move_vec = vec
            return vec, False, st_txt
        st.move_anchor = None
        if raw_gesture == "rescue_2":
            st.smooth_pos = None
            st.smoother.reset()
            st.pickup_locked = False
            st.collect_active = False
            st.move_vec = (0.0, 0.0)
            confirmed = st.update_gesture_confirmation(
                "rescue_2",
                t_sec,
                min_frames=self.LEFT_RESCUE2_CONFIRM_FRAMES,
                min_sec=self.LEFT_RESCUE2_CONFIRM_SEC,
            )
            st.rescue_active = confirmed
            return (0.0, 0.0), False, ("TRÁI 2 NGÓN – ĐANG GIẢI CỨU!" if confirmed else "TRÁI 2 NGÓN (XÁC NHẬN...)")
        if raw_gesture == "open_5":
            st.smooth_pos = None
            st.smoother.reset()
            st.rescue_active = False
            if st.pickup_locked:
                return (0.0, 0.0), False, "TRÁI 5 NGÓN – THU THẬP VẬT PHẨM"
            st.confirm_streak += 1
            if st.confirm_streak >= self.LEFT_OPEN5_CONFIRM_FRAMES:
                st.pickup_locked = True
                st.collect_active = True
                st.confirm_streak = 0
                return (0.0, 0.0), True, "TRÁI 5 NGÓN – THU THẬP VẬT PHẨM!"
            return (0.0, 0.0), False, "TRÁI 5 NGÓN (XÁC NHẬN...)"
        st.confirm_streak = 0
        st.pickup_locked = False
        st.rescue_active = False
        st.collect_active = False
        st.smooth_pos = None
        st.smoother.reset()
        st.move_vec = (0.0, 0.0)
        if raw_gesture == "no_hand":
            return (0.0, 0.0), False, "CHƯA THẤY TAY TRÁI (WASD)"
        if raw_gesture == "fist":
            return (0.0, 0.0), False, "TRÁI NẮM TAY – DỪNG DI CHUYỂN"
        return (0.0, 0.0), False, "TRÁI: 1F ĐI / 2F CỨU / 5F NHẶT"

    def _update_right_state(self, raw_gesture, finger_count):
        """Giu tuong thich neu co module ngoai goi truc tiep."""
        st = self.rightHandState
        st.finger_count = finger_count
        st.gesture = raw_gesture
        if raw_gesture == "fire_5" and finger_count == 5:
            st.confirm_streak += 1
            is_firing = st.confirm_streak >= self.RIGHT_FIRE_CONFIRM_FRAMES
            st.action_active = is_firing
            self.right_firing = is_firing
            return is_firing, ("PHẢI 5 NGÓN – ĐANG BẮN PLASMA" if is_firing else "PHẢI 5 NGÓN (XÁC NHẬN...)")
        st.confirm_streak = 0
        st.action_active = False
        self.right_firing = False
        if raw_gesture == "no_hand":
            return False, "NGỪNG BẮN (CHƯA THẤY TAY PHẢI)"
        if raw_gesture == "fist":
            return False, "PHẢI NẮM TAY – NGỪNG BẮN (NGHỈ)"
        return False, f"PHẢI {finger_count}/5 NGÓN – NGỪNG BẮN"

    def toggle_object_detector(self):
        res = self.object_detector.toggle()
        self._scanner_needed = res
        return res

    def set_scanner_enabled(self, flag):
        res = self.object_detector.set_enabled(flag)
        self._scanner_needed = res
        return res

    def confirm_scanned_item(self, now_ms=None):
        if now_ms is None:
            now_ms = pygame.time.get_ticks()
        return self.object_detector.confirm_collect(now_ms)

    def retry_object_scan(self):
        return self.object_detector.retry_scan()

    def nhan_dien_hai_tay(self, now_ms=None):
        """
        Doc ket qua moi nhat tu worker thread (< 0.1ms) — KHONG bao gio block main thread.
        """
        if now_ms is None:
            now_ms = pygame.time.get_ticks()

        with self._state_lock:
            snap = dict(self._latest_snapshot)
            snap["leftHandState"] = dict(snap.get("leftHandState") or self.leftHandState.to_dict())
            snap["rightHandState"] = dict(snap.get("rightHandState") or self.rightHandState.to_dict())
            # Doc & xoa one-shot trigger an toan (khong mat su kien giua cac frame worker)
            snap["left_rescue_active"] = bool(self.leftHandState.rescue_active)
            snap["left_collect_active"] = bool(self.leftHandState.collect_active)
            snap["left_pickup_triggered"] = bool(self.leftHandState.pending_pickup)
            self.leftHandState.pending_pickup = False
            self._latest_snapshot["left_pickup_triggered"] = False

            snap["right_skill"] = int(self.right_skill_triggered)
            self.right_skill_triggered = 0
            self._latest_snapshot["right_skill"] = 0

            snap["special_skill"] = int(self.special_triggered_skill)
            self.special_triggered_skill = 0
            self._latest_snapshot["special_skill"] = 0
            small_item = self._latest_preview_small
            large_item = self._latest_preview_large
            snap["object_scan"] = self.object_detector.get_summary(now_ms)

        if small_item is not None:
            s_bytes, s_size, seq = small_item
            if seq != self._last_uploaded_seq:
                self._last_uploaded_seq = seq
                raw_surf = pygame.image.frombuffer(s_bytes, s_size, "RGB")
                self.webcam_surface = raw_surf.convert() if pygame.display.get_surface() is not None else raw_surf.copy()
                if large_item is not None:
                    l_bytes, l_size, _ = large_item
                    l_surf = pygame.image.frombuffer(l_bytes, l_size, "RGB")
                    self.webcam_large_surface = l_surf.convert() if pygame.display.get_surface() is not None else l_surf.copy()

        return snap

    def close(self):
        self._stop_event.set()
        self._new_frame_evt.set()
        for t in (self._capture_thread, self._worker_thread):
            if t is not None and t.is_alive():
                t.join(timeout=1.2)

        try:
            self.object_detector.close()
        except Exception:
            pass
        for attr in ("hands", "hand_landmarker"):
            backend = getattr(self, attr, None)
            if backend is not None:
                try:
                    backend.close()
                except Exception:
                    pass
                setattr(self, attr, None)
        if self.camera is not None:
            try:
                self.camera.release()
            except Exception:
                pass
            self.camera = None


def nhan_dien_hai_tay(hand_ctrl, now_ms=None):
    return hand_ctrl.nhan_dien_hai_tay(now_ms=now_ms)
