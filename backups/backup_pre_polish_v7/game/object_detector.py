"""
Module AI Nhan Dien Do Vat thuc te cho ALIEN HUNTER - ABANDONED SPACE STATION
su dung MediaPipe Tasks ObjectDetector (mo hinh COCO: models/efficientdet_lite0.tflite).

Quy trinh chuan Phan V:
1. Nguoi choi mo che do Scanner [O] hoac click nut SCANNER.
2. Camera doc vat the that -> AI phan loai theo dung danh sach lop COCO duoc ho tro.
3. Hien thi ten vat the, do tin cay (%) va vat pham nhiem vu tuong ung.
4. Nguoi choi XAC NHAN THU THAP (nhan ENTER / C / click nut XAC NHAN) de cong vao kho do.
5. Chong cong vo han: co cooldown theo vat pham & chi chap nhan ket qua du do tin cay (>= 50%).
6. Neu camera khong thay vat the hop le -> thong bao ro rang, KHONG tu cap vat pham!
"""

import os
import threading
import cv2
import mediapipe as mp

from game.config import EASY_MODE_CONFIG
from game.items_data import COCO_TO_MISSION_ITEM, MISSION_ITEMS


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_MODEL_PATH = os.path.join(BASE_DIR, "models", "efficientdet_lite0.tflite")


class SpaceObjectDetector:
    """Bo quet AI nhan dien vat the thuc te qua webcam su dung MediaPipe Tasks ObjectDetector."""

    SCAN_INTERVAL_MS = EASY_MODE_CONFIG["scanner_interval_ms"]
    CONFIRM_COOLDOWN_MS = EASY_MODE_CONFIG["scanner_cooldown_ms"]

    def __init__(self, model_path=DEFAULT_MODEL_PATH, score_threshold=None):
        self.model_path = model_path
        self.score_threshold = float(
            EASY_MODE_CONFIG["scanner_score_threshold"] if score_threshold is None else score_threshold
        )
        self.enabled = False  # Bat khi nguoi choi mo che do Scanner [O]
        self.model_ready = False
        self.detector = None
        self.error_reason = ""
        self.status_text = "SCANNER: Tắt (Nhấn [O] mở chế độ quét AI)"

        self.last_scan_ms = 0
        self.last_detections = []
        self.candidate_item = None  # Vat pham hop le cao diem nhat dang cho nguoi choi xac nhan
        self._last_confirmed_by_item = {}
        self.total_scanned_items = 0
        self._lock = threading.Lock()

        self._load_model()

    def _load_model(self):
        if not os.path.exists(self.model_path):
            self.model_ready = False
            self.error_reason = "Thiếu file models/efficientdet_lite0.tflite"
            self.status_text = "SCANNER: Thiếu mô hình AI (models/efficientdet_lite0.tflite)"
            return

        try:
            from mediapipe.tasks.python import BaseOptions, vision

            options = vision.ObjectDetectorOptions(
                base_options=BaseOptions(model_asset_path=self.model_path),
                running_mode=vision.RunningMode.IMAGE,
                max_results=5,
                score_threshold=self.score_threshold,
            )
            self.detector = vision.ObjectDetector.create_from_options(options)
            self.model_ready = True
            self.status_text = "SCANNER AI: Sẵn sàng (Nhấn [O] để quét đồ vật)"
        except Exception as exc:
            self.model_ready = False
            self.detector = None
            self.error_reason = f"Lỗi nạp mô hình AI: {exc}"
            self.status_text = "SCANNER: Lỗi nạp mô hình Object Detection"

    def set_enabled(self, flag):
        with self._lock:
            self.enabled = bool(flag)
            if not self.enabled:
                self.last_detections = []
                self.candidate_item = None
                self.status_text = (
                    "SCANNER AI: Sẵn sàng (Nhấn [O] để mở)"
                    if self.model_ready
                    else self.status_text
                )
            else:
                if self.model_ready:
                    self.status_text = "SCANNER ĐANG QUÉT: Đưa vật thể vào trước camera..."
            return self.enabled

    def toggle(self):
        return self.set_enabled(not self.enabled)

    def retry_scan(self):
        """Cho phep nguoi choi thu nhan dien lai ngay lap tuc neu AI chua quet duoc vat the."""
        with self._lock:
            self.last_scan_ms = 0
            self.last_detections = []
            self.candidate_item = None
            if self.model_ready:
                self.status_text = "ĐANG QUÉT LẠI... Hãy đưa vật thể rõ hơn vào giữa camera!"
            return self.model_ready

    def get_cooldown_remaining_ms(self, item_id, now_ms):
        last_t = self._last_confirmed_by_item.get(item_id, -999999)
        return max(0, self.CONFIRM_COOLDOWN_MS - (now_ms - last_t))

    def confirm_collect(self, now_ms):
        """
        Nguoi choi chu dong xac nhan thu thap vat pham AI vua nhan dien.
        Khong bao gio tu cap vat pham neu khong co ket qua hop le tu camera!
        Tra ve (ok: bool, item_id_or_None, message: str).
        """
        with self._lock:
            if not self.enabled:
                return False, None, "Hãy mở chế độ SCANNER [O] trước khi thu thập!"
            if not self.model_ready:
                return False, None, f"Chưa sẵn sàng AI Scanner: {self.error_reason}"
            cand = self.candidate_item
            if cand is None or not cand.get("mission_item"):
                return False, None, "Không nhận diện được vật thể hợp lệ! Hãy đưa đúng đồ vật vào camera."
            if cand["score"] < self.score_threshold:
                return False, None, f"Độ tin cậy quá thấp ({int(cand['score'] * 100)}%), hãy giữ vật thể rõ hơn!"

            item_id = cand["mission_item"]
            rem_ms = self.get_cooldown_remaining_ms(item_id, now_ms)
            if rem_ms > 0:
                sec = max(1, int((rem_ms + 999) // 1000))
                return False, None, f"Chờ {sec}s trước khi quét lại {cand['vn_name']} (chống cộng vô hạn)!"

            self._last_confirmed_by_item[item_id] = now_ms
            self.total_scanned_items += 1
            return True, item_id, f"ĐÃ THU THẬP: {cand['item_name']} ({cand['label']} {int(cand['score'] * 100)}%)"

    def process_frame(self, rgb_frame, draw_bgr_frame, now_ms):
        """
        Quet vat the thuc te tren khung hinh webcam khi che do Scanner dang bat.
        KHONG tu dong cong vat pham -> luu candidate_item de nguoi choi xac nhan thu thap.
        """
        result = self.get_summary(now_ms)
        if not self.enabled or not self.model_ready or self.detector is None:
            return result

        if now_ms - self.last_scan_ms >= self.SCAN_INTERVAL_MS:
            self.last_scan_ms = now_ms
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
            det_res = self.detector.detect(mp_image)

            parsed = []
            best_valid = None
            for det in det_res.detections:
                if not det.categories:
                    continue
                cat = det.categories[0]
                label = (cat.category_name or "").strip().lower()
                score = float(cat.score or 0.0)
                if score < self.score_threshold:
                    continue
                bbox = det.bounding_box
                item_id = COCO_TO_MISSION_ITEM.get(label)
                spec = MISSION_ITEMS.get(item_id) if item_id else None
                entry = {
                    "label": label,
                    "score": score,
                    "bbox": (bbox.origin_x, bbox.origin_y, bbox.width, bbox.height),
                    "mission_item": item_id,
                    "item_name": spec["name"] if spec else label.upper(),
                    "vn_name": spec["vn_name"] if spec else f"Không hợp lệ ({label})",
                    "info": spec["usage"] if spec else "Vật thể này không thuộc danh sách nhiệm vụ trạm.",
                }
                parsed.append(entry)
                if item_id is not None and (best_valid is None or score > best_valid["score"]):
                    best_valid = entry

            with self._lock:
                self.last_detections = parsed
                self.candidate_item = best_valid
                if best_valid is not None:
                    self.status_text = (
                        f"AI NHẬN DIỆN: {best_valid['item_name']} ({best_valid['label']} {int(best_valid['score'] * 100)}%)"
                    )
                elif parsed:
                    top = parsed[0]
                    self.status_text = f"KHÔNG HỢP LỆ: {top['label']} ({int(top['score'] * 100)}%) — Đổi vật khác"
                else:
                    self.status_text = "KHÔNG NHẬN DIỆN ĐƯỢC VẬT THỂ — Đưa đồ vật vào camera"

        # Ve khung bao AI truc tiep len anh webcam
        with self._lock:
            dets_snap = list(self.last_detections)
        for det in dets_snap:
            x, y, w, h = det["bbox"]
            valid = det["mission_item"] is not None
            color = (82, 245, 145) if valid else (80, 180, 255)
            cv2.rectangle(draw_bgr_frame, (x, y), (x + w, y + h), color, 2)
            lbl_txt = f"{det['item_name'] if valid else det['label']} {int(det['score'] * 100)}%"
            cv2.putText(
                draw_bgr_frame,
                lbl_txt,
                (max(2, x), max(14, y - 4)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.40,
                color,
                1,
                cv2.LINE_AA,
            )

        return self.get_summary(now_ms)

    def get_summary(self, now_ms=0):
        with self._lock:
            cd_rem = 0
            if self.candidate_item and self.candidate_item.get("mission_item"):
                cd_rem = self.get_cooldown_remaining_ms(self.candidate_item["mission_item"], now_ms)
            return {
                "ready": self.model_ready,
                "enabled": self.enabled,
                "status_text": self.status_text,
                "detections": list(self.last_detections),
                "candidate_item": self.candidate_item,
                "candidate_cooldown_ms": cd_rem,
                "error_reason": self.error_reason,
                "claimed_item": None,
            }

    def close(self):
        if self.detector is not None:
            try:
                self.detector.close()
            except Exception:
                pass
            self.detector = None
