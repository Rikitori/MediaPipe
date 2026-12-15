"""
Du lieu 3 Ket Thuc (Good / Secret / Bad Ending) cho KẺ SĂN ALIEN – DI SẢN HƯ VÔ.
"""

from game.config import CYAN, GOLD, GREEN, PURPLE, RED

ENDINGS = {
    "good": {
        "id": "good",
        "tag": "KẾT THÚC TỐT",
        "title": "ÁNH SÁNG SAU VẾT NỨT",
        "subtitle": "NGUỒN NĂNG LƯỢNG HƯ VÔ ĐÃ ĐƯỢC PHONG ẤN AN TOÀN",
        "color": GREEN,
        "portrait": "alien_hunter",
        "lines": [
            "Với đòn Vô Lượng Không Xứ cuối cùng, KAEL đã phong ấn hoàn toàn lõi Hư Vô và đánh bại Vương Chủ Hư Không.",
            "Cánh cổng không gian khép lại trên bầu trời Thành Phố Sụp Đổ. Tổ chức AEGIS công bố toàn bộ hồ sơ tội ác của Tập đoàn NOVA và Director Viktor Vance.",
            "Những chiến binh đồng đội còn sống sót trở về trong vinh quang. Di Sản Hư Vô từ nay thuộc về ánh sáng của nhân loại.",
        ],
    },
    "secret": {
        "id": "secret",
        "tag": "KẾT THÚC BÍ ẨN",
        "title": "DI SẢN THẬT SỰ CỦA KAEL",
        "subtitle": "GIẢI MÃ TOÀN BỘ BÍ MẬT TẬP ĐOÀN NOVA & CỔNG KHÔNG GIAN",
        "color": PURPLE,
        "portrait": "boss_void_emperor",
        "lines": [
            "Trong khoảnh khắc Vương Chủ Hư Không tan biến, lõi giáp của KAEL bất ngờ cộng hưởng với Di Sản Hư Vô!",
            "Hồ sơ tuyệt mật của Aiko tiết lộ sự thật chấn động: Nguồn Năng Lượng Hư Vô vốn là chìa khóa bảo vệ Trái Đất từ thời cổ đại, chứ không phải vũ khí hủy diệt.",
            "KAEL chấp nhận mang theo một phần ý thức Hư Vô, đứng gác tại ranh giới hai thế giới để bảo vệ hành tinh mãi mãi.",
        ],
    },
    "bad": {
        "id": "bad",
        "tag": "KẾT THÚC XẤU",
        "title": "BÓNG TỐI NUỐT CHỬNG",
        "subtitle": "HƯ VÔ TRÀN QUA RANH GIỚI — CHIẾN DỊCH THẤT BẠI",
        "color": RED,
        "portrait": "boss_shadow_overlord",
        "lines": [
            "Bộ giáp AEGIS của KAEL cạn kiệt năng lượng giữa Lãnh Địa Hắc Ảnh và Vương Quốc Hư Vô.",
            "Cổng không gian của Tập đoàn NOVA mở rộng không thể kiểm soát, nuốt chửng ánh sáng mặt trời cuối cùng.",
            "Nhưng tín hiệu cầu cứu cuối cùng của KAEL vẫn còn vang vọng — chờ một chiến binh khác đứng lên viết tiếp cuộc chiến...",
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
