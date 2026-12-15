"""
He thong hoi thoai dien anh cho ALIEN HUNTER – THE LAST SIGNAL (Nam 2297 – Tram nghien cuu ECLIPSE-09 – Du an GENESIS).
QUY TAC BAT BUOC CHO BOSS:
- Moi Boss CHI thoai dung 2 lan: (1) Khi Boss xuat hien (boss_intro) va (2) Khi Boss bi tieu diet (boss_death).
- Tuyet doi KHONG co thoai Boss trong luc chien dau, trung dan, mat HP, dung ky nang hay chuyen giai doan.
"""

from game.config import BLUE, CYAN, GOLD, GREEN, ORANGE, PURPLE, RED, WHITE

SECRET_DATA_LOGS = {
    1: {
        "code": "DATA LOG #01 – ECLIPSE-09",
        "title": "TÍN HIỆU CẦU CỨU TỪ TRẠM MẤT TÍCH",
        "body": "Dữ liệu The Watcher để lại cho thấy trạm ECLIPSE-09 không bị tấn công từ bên ngoài. Các cửa khoang phòng thí nghiệm sinh học đã bị mở khóa từ bên trong.",
    },
    2: {
        "code": "DATA LOG #02 – BIO-LAB",
        "title": "NHỮNG THÍ NGHIỆM BIẾN ĐỔI SINH VẬT",
        "body": "Hồ sơ phòng thí nghiệm tiết lộ các nhà khoa học đã cấy ghép ADN ngoài hành tinh vào sinh vật sống, tạo ra Bio-Tyrant và hàng loạt chủng Alien đột biến.",
    },
    3: {
        "code": "DATA LOG #03 – HIVE NETWORK",
        "title": "THỦ LĨNH CỔ ĐẠI SAU BẦY ALIEN",
        "body": "Hive Queen chỉ là trạm phát sóng sinh học. Tần số điều khiển đàn Alien dẫn thẳng tới khu trung tâm — nơi một thực thể cổ đại đang thức tỉnh.",
    },
    4: {
        "code": "DATA LOG #04 – PROJECT GENESIS",
        "title": "ÂM MƯU VŨ KHÍ SINH HỌC GENESIS",
        "body": "Sự thật chấn động: Chính con người khởi động dự án mật GENESIS nhằm biến Alien thành vũ khí sinh học và mở cánh cổng kết nối tới thế giới ngoài hành tinh.",
    },
    5: {
        "code": "DATA LOG #05 – THE LAST SIGNAL",
        "title": "SỰ THẬT CUỐI CÙNG & TÍN HIỆU MỚI",
        "body": "Cánh cổng xâm lược trên ECLIPSE-09 đã sụp đổ cùng The Overlord. Tuy nhiên, radar không gian sâu vừa bắt được một tín hiệu bí ẩn mới từ ngoài rìa thiên hà...",
    },
}

EVENT_DIALOGUES = {
    "game_open": [
        ("CHỈ HUY AEGIS", "crew_security_officer", CYAN, "Năm 2297 — Trạm nghiên cứu không gian ECLIPSE-09 vừa phát đi tín hiệu cầu cứu cuối cùng trước khi mất liên lạc hoàn toàn."),
        ("KAEL", "alien_hunter", CYAN, "Tôi đã sẵn sàng tiến vào ECLIPSE-09. Mọi sinh vật ngoài hành tinh tại đó sẽ bị quét sạch."),
    ],
    "stage_start": {
        1: ("KAEL", "alien_hunter", CYAN, "Màn 1 – THE LOST STATION. Trạm ECLIPSE-09 chìm trong im lặng... Tiêu diệt toàn bộ Alien trong khu vực trước!"),
        2: ("DR. VEYRA", "crew_medical_officer", GREEN, "Màn 2 – BIOLOGICAL NIGHTMARE. Các phòng thí nghiệm sinh học đã bị Alien chiếm đóng. Dọn sạch quái thường để lần ra nguồn gốc đột biến!"),
        3: ("VANGUARD LYRA", "crew_scientist", BLUE, "Màn 3 – THE ALIEN HIVE. Cả khu vực này đã biến thành tổ Alien khổng lồ. Quét sạch đàn quái để ép thực thể điều khiển lộ diện!"),
        4: ("KAEL", "alien_hunter", PURPLE, "Màn 4 – PROJECT GENESIS. Hồ sơ mật về vũ khí sinh học của con người nằm ngay tại đây. Tiêu diệt hết lực lượng bảo vệ!"),
        5: ("KAEL", "alien_hunter", RED, "Màn 5 – THE LAST GUARDIAN. Khu vực trung tâm cánh cổng xâm lược... Quét sạch toàn bộ quân đoàn trước khi đối mặt thủ lĩnh tối cao!"),
        6: ("TECH-OFFICER REN", "crew_engineer", GREEN, "Màn 6 – PHÒNG HUẤN LUYỆN AEGIS. Thử nghiệm kỹ năng và cử chỉ MediaPipe tự do trước khi bước vào ECLIPSE-09!"),
    },
    "boss_intro": {
        "commander": ("THE WATCHER", "boss_old_commander", CYAN, "Ngươi không nên bước chân vào nơi này... Con người!"),
        "mutant_king": ("BIO-TYRANT", "boss_old_mutant_king", GREEN, "Ta là thành quả cuối cùng của những thí nghiệm ngu xuẩn của các ngươi!"),
        "overlord": ("HIVE QUEEN", "boss_old_overlord", ORANGE, "Ngươi có thể tiêu diệt đàn con của ta... nhưng không thể tiêu diệt giống loài ta!"),
        "shadow_overlord": ("GENESIS CORE", "boss_shadow_overlord", PURPLE, "Dự án GENESIS đã hoàn thành. Nhân loại sẽ trở thành vật chủ tiếp theo!"),
        "void_emperor": ("THE OVERLORD", "boss_void_emperor", RED, "Kẻ phàm nhân... ngươi nghĩ mình có thể ngăn chặn cả một nền văn minh?"),
    },
    "boss_death": {
        "commander": ("THE WATCHER", "boss_old_commander", CYAN, "Không thể nào... tín hiệu... vẫn chưa kết thúc..."),
        "mutant_king": ("BIO-TYRANT", "boss_old_mutant_king", GREEN, "Cơ thể này... cuối cùng cũng được giải thoát..."),
        "overlord": ("HIVE QUEEN", "boss_old_overlord", ORANGE, "Tiếng gọi... của tổ tiên... đang thức tỉnh..."),
        "shadow_overlord": ("GENESIS CORE", "boss_shadow_overlord", PURPLE, "Hệ thống... sụp đổ... cánh cổng... không thể đóng..."),
        "void_emperor": ("THE OVERLORD", "boss_void_emperor", RED, "Ngươi... chỉ mới phá hủy... cánh cổng đầu tiên..."),
    },
    "stage_end": {
        1: ("DATA LOG #01", "crew_security_officer", GOLD, "Dữ liệu The Watcher để lại chỉ thẳng tới phòng thí nghiệm sinh học — nơi thảm họa bắt đầu."),
        2: ("DATA LOG #02", "crew_medical_officer", GREEN, "Bio-Tyrant là sản phẩm thí nghiệm biến đổi sinh học. Tần số đột biến dẫn tới Tổ Alien."),
        3: ("DATA LOG #03", "crew_scientist", GOLD, "Hive Queen đã bị hạ, nhưng tín hiệu cổ đại đang trỗi dậy từ lõi Dự án GENESIS."),
        4: ("DATA LOG #04", "crew_scientist", PURPLE, "Dự án GENESIS do chính con người tạo ra đã mở đường cho The Overlord. Tiến vào trung tâm ngay!"),
        5: ("THE LAST SIGNAL", "alien_hunter", GOLD, "The Overlord đã bị tiêu diệt và cánh cổng ECLIPSE-09 sụp đổ... nhưng một tín hiệu mới vừa vang lên từ sâu ngoài vũ trụ."),
    },
}
