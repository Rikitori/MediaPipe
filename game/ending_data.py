"""
Du lieu Ket Thuc dien anh cho ALIEN HUNTER – THE LAST SIGNAL (Nam 2297 – ECLIPSE-09).
"""

from game.config import CYAN, GOLD, GREEN, PURPLE, RED

ENDINGS = {
    "good": {
        "id": "good",
        "tag": "NHIỆM VỤ HOÀN THÀNH – THE LAST SIGNAL",
        "title": "CÁNH CỔNG ĐẦU TIÊN SỤP ĐỔ",
        "subtitle": "THE OVERLORD ĐÃ BỊ TIÊU DIỆT • TRẠM ECLIPSE-09 ĐƯỢC PHONG TỎA",
        "color": GREEN,
        "portrait": "alien_hunter",
        "lines": [
            "THE OVERLORD tan rã trong cơn bão năng lượng. Cánh cổng xâm lược bên trong khu trung tâm trạm ECLIPSE-09 sụp đổ hoàn toàn.",
            "Toàn bộ dữ liệu tuyệt mật về DỰ ÁN GENESIS đã được thu hồi — phơi bày sự thật rằng chính tham vọng vũ khí sinh học của nhân loại đã châm ngòi cho thảm họa năm 2297.",
            "[TÍN HIỆU MỚI PHÁT HIỆN]: Khi con tàu rút khỏi ECLIPSE-09, radar không gian sâu đột ngột bắt được một tín hiệu cổ đại khác đang tiến gần... Cuộc chiến vẫn chưa kết thúc.",
        ],
    },
    "secret": {
        "id": "secret",
        "tag": "KẾT THÚC BÍ ẨN – PROJECT GENESIS",
        "title": "TÍN HIỆU TỪ NGOÀI THIÊN HÀ",
        "subtitle": "GIẢI MÃ TOÀN BỘ 5 DỮ LIỆU BÍ MẬT ECLIPSE-09",
        "color": PURPLE,
        "portrait": "boss_void_emperor",
        "lines": [
            "Lời trăn trối của THE OVERLORD vang vọng trong khoang chỉ huy: 'Ngươi chỉ mới phá hủy cánh cổng đầu tiên...'",
            "Toàn bộ 5 tập tin bí mật từ The Watcher, Bio-Tyrant, Hive Queen và Genesis Core khớp lại thành một bản đồ sao dẫn tới 7 cánh cổng khác đang hoạt động ngoài hệ Mặt Trời.",
            "KAEL khởi động lại lõi giáp Plasma, hướng mũi tàu về phía tín hiệu bí ẩn vừa xuất hiện — mở ra chương tiếp theo của ALIEN HUNTER.",
        ],
    },
    "bad": {
        "id": "bad",
        "tag": "NHIỆM VỤ THẤT BẠI",
        "title": "TÍN HIỆU TẮT LỊM TRÊN ECLIPSE-09",
        "subtitle": "CÁNH CỔNG XÂM LƯỢC ĐÃ MỞ HOÀN TOÀN",
        "color": RED,
        "portrait": "boss_shadow_overlord",
        "lines": [
            "Đội đặc nhiệm thất bại ngay trong lòng trạm nghiên cứu ECLIPSE-09. Lõi GENESIS hoàn tất kích hoạt cánh cổng xâm lược.",
            "Hàng vạn sinh vật ngoài hành tinh tràn ra từ trạm không gian bỏ hoang, hướng thẳng về phía Trái Đất.",
            "Nhưng tín hiệu cầu cứu cuối cùng vẫn đang phát đi trong màn đêm vũ trụ — chờ một chiến binh khác đứng lên.",
        ],
    },
}


def resolve_ending_key(state, won=True):
    """Xac dinh ket thuc (Good / Secret / Bad) dua tren ket qua va tien trinh choi."""
    if not won:
        return "bad"
    all_5_done = all(m in getattr(state, "completed_maps", set()) for m in (1, 2, 3, 4, 5))
    hp_ratio = state.player_hp / max(1.0, float(state.player_max_hp))
    if all_5_done and len(getattr(state, "rescued_crew", set())) >= 3:
        return "secret"
    if hp_ratio >= 0.25:
        return "good"
    return "bad"
