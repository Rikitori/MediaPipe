"""
He thong hoi thoai dien anh Anime 2D Sci-fi Action cho KẺ SĂN ALIEN – DI SẢN HƯ VÔ:
Moi su kien deu co chan dung, ten nhan vat, mau sac va loi thoai giau cam xuc.
"""

from game.config import BLUE, CYAN, GOLD, GREEN, ORANGE, PURPLE, RED, WHITE

EVENT_DIALOGUES = {
    "game_open": [
        ("COMMANDER SERA", "crew_security_officer", CYAN, "Kael, cổng không gian của Tập đoàn NOVA đã xé toạc bầu trời Thành Phố!"),
        ("KAEL", "alien_hunter", CYAN, "Nguồn năng lượng Hư Vô đang rò rỉ... Tôi sẽ tiến vào ngay. AEGIS không được phép lùi bước."),
    ],
    "stage_start": {
        1: ("KAEL", "alien_hunter", CYAN, "Màn 1 – Thành Phố Sụp Đổ. Mọi tuyến phòng thủ đều vỡ vụn, nhưng tôi phải tìm dữ liệu dự án ECLIPSE của NOVA."),
        2: ("DR. VEYRA", "crew_medical_officer", GREEN, "Màn 2 – Hành Tinh Nhiễm Độc. Bầu khí quyển ở đây bị Hư Vô ăn mòn, hãy thu thập lõi năng lượng và cẩn thận Alien độc!"),
        3: ("VANGUARD LYRA", "crew_scientist", BLUE, "Màn 3 – Pháo Đài Alien. Đây là trạm trung chuyển bí mật mà Viktor Vance dùng để cung cấp năng lượng cho cổng không gian!"),
        4: ("KAEL", "alien_hunter", PURPLE, "Màn 4 – Lãnh Địa Hắc Ảnh. Bóng tối đang cô đặc lại... Hắc Ảnh Thống Lĩnh đang chờ ở phía trước."),
        5: ("KAEL", "alien_hunter", RED, "Màn 5 – Vương Quốc Hư Vô. Trung tâm của mọi thảm kịch... Vương Chủ Hư Không, hôm nay tất cả sẽ chấm dứt!"),
        6: ("TECH-OFFICER REN", "crew_engineer", GREEN, "Màn 6 – Phòng Huấn Luyện Độc Lập AEGIS. Hãy thử nghiệm 5 kỹ năng và tinh chỉnh thủ ấn trước khi ra trận!"),
    },
    "secret_discovery": {
        1: ("AIKO", "crew_scientist", GOLD, "Kael! Tập tin mã hóa của NOVA cho thấy Viktor Vance không hề vô tình mở cổng — hắn cố ý đánh thức Hư Vô!"),
        2: ("DR. VEYRA", "crew_medical_officer", GREEN, "Cảnh báo! Tinh thể trên hành tinh này chính là tàn dư từ lõi giáp của Kael tại Sector-7 năm xưa!"),
        3: ("TECH-OFFICER REN", "crew_engineer", ORANGE, "Pháo đài này được xây bằng hợp kim Trái Đất! Tập đoàn NOVA đã bán đứng nhân loại cho quân đoàn Hư Vô!"),
        4: ("AIKO", "crew_scientist", PURPLE, "Kael, cẩn thận! Hắc Ảnh Thống Lĩnh được tạo ra từ nỗi sợ và ký ức của những người đã mất tại Sector-7!"),
        5: ("COMMANDER SERA", "crew_security_officer", GOLD, "Bằng chứng đã đủ rồi, Kael! Đánh bại Vương Chủ Hư Không để khép lại Di Sản Hư Vô mãi mãi!"),
    },
    "boss_first_meet": {
        "commander": ("ALIEN COMMANDER", "boss_old_commander", CYAN, "Chiến binh AEGIS bé nhỏ... Ngươi nghĩ khẩu súng Plasma đó có thể ngăn được làn sóng Hư Vô sao?"),
        "mutant_king": ("MUTANT KING", "boss_old_mutant_king", GREEN, "Khí độc của hành tinh này sẽ nghiền nát bộ giáp của ngươi thành tro bụi!"),
        "overlord": ("ALIEN OVERLORD", "boss_old_overlord", ORANGE, "Pháo đài này thuộc về liên minh NOVA và Hư Vô! Kẻ xâm nhập phải bị xóa sổ!"),
        "shadow_overlord": ("HẮC ẢNH THỐNG LĨNH", "boss_shadow_overlord", PURPLE, "Kael của AEGIS... Ta sinh ra từ bóng tối của dự án NOVA. Hãy xem ngươi chống đỡ ra sao trước Hắc Ảnh!"),
        "void_emperor": ("VƯƠNG CHỦ HƯ KHÔNG", "boss_void_emperor", RED, "Phàm nhân mang Di Sản Hư Vô... Cuối cùng ngươi cũng bước vào Ngai Vàng của ta. Hãy quỳ xuống trước Hư Không!"),
    },
    "boss_phase_2": {
        "shadow_overlord": ("HẮC ẢNH THỐNG LĨNH", "boss_shadow_overlord", PURPLE, "Khá lắm! Nhưng bóng tối không bao giờ gục ngã — GIAI ĐOẠN 2: HẮC ÁM THỨC TỈNH!"),
        "void_emperor": ("VƯƠNG CHỦ HƯ KHÔNG", "boss_void_emperor", PURPLE, "Ánh sáng nhỏ nhoi dám làm ta bị thương? Hãy nếm trải TRỌNG LỰC CỦA VŨ TRỤ!"),
        "default": ("BOSS", "boss_old_overlord", ORANGE, "Sức mạnh của Hư Vô đang dâng trào! Đừng hòng sống sót rời khỏi đây!"),
    },
    "boss_phase_3": {
        "shadow_overlord": ("HẮC ẢNH THỐNG LĨNH", "boss_shadow_overlord", RED, "KHÔNG THỂ NÀO! Ta sẽ thiêu rụi toàn bộ khu vực này cùng ngươi! HỦY DIỆT BÓNG TỐI!"),
        "void_emperor": ("VƯƠNG CHỦ HƯ KHÔNG", "boss_void_emperor", RED, "Ta sẽ xé toạc không gian và thời gian! KHÔNG GIAN SỤP ĐỔ — HÃY TAN BIẾN ĐI KAEL!"),
        "default": ("BOSS", "boss_old_overlord", RED, "CƠN THỊNH NỘ CUỐI CÙNG! Tất cả hãy chìm vào Hư Vô!"),
    },
    "boss_special_skill": {
        "shadow_clones": ("HẮC ẢNH THỐNG LĨNH", "boss_shadow_overlord", PURPLE, "Ảnh Phân Thân! Xem ngươi đối phó thế nào với ba bản sao từ bóng tối!"),
        "shadow_teleport": ("HẮC ẢNH THỐNG LĨNH", "boss_shadow_overlord", PURPLE, "Hắc Ảnh Dịch Chuyển! Ngươi chỉ đang bắn vào khoảng không thôi, Kael!"),
        "shadow_blast": ("HẮC ẢNH THỐNG LĨNH", "boss_shadow_overlord", RED, "Hủy Diệt Bóng Tối! Chạy thoát khỏi vụ nổ này nếu ngươi có thể!"),
        "void_beam": ("VƯƠNG CHỦ HƯ KHÔNG", "boss_void_emperor", CYAN, "Tia Hư Không! Ánh sáng này sẽ xóa sạch mọi vật chất trên đường đi!"),
        "black_hole": ("VƯƠNG CHỦ HƯ KHÔNG", "boss_void_emperor", PURPLE, "Trọng Lực Tuyệt Đối! Mọi thứ đều bị kéo vào lòng hố đen vĩnh cửu!"),
        "void_collapse": ("VƯƠNG CHỦ HƯ KHÔNG", "boss_void_emperor", RED, "Không Gian Sụp Đổ! Thực tại quanh ngươi đang vỡ vụn!"),
    },
    "kael_ultimate": {
        4: ("KAEL", "alien_hunter", CYAN, "Phân Thân Thiên Lôi! Ba chiến binh AEGIS cùng khai hỏa — xuyên thủng bóng tối!"),
        5: ("KAEL", "alien_hunter", PURPLE, "Khai triển: VÔ LƯỢNG KHÔNG XỨ! Không gian và thời gian tại đây đều thuộc quyền kiểm soát của ta!"),
    },
    "boss_low_hp": {
        "shadow_overlord": ("HẮC ẢNH THỐNG LĨNH", "boss_shadow_overlord", RED, "Lõi giáp của ta... đang nứt vỡ! Không thể nào, một con người lại có thể..."),
        "void_emperor": ("VƯƠNG CHỦ HƯ KHÔNG", "boss_void_emperor", RED, "Sức mạnh Hư Vô bên trong ngươi... Kael, ngươi rốt cuộc là ai?!"),
        "default": ("KAEL", "alien_hunter", GOLD, "Lõi năng lượng của Boss đã lộ điểm yếu! Dồn toàn lực kết liễu ngay!"),
    },
    "stage_end": {
        1: ("COMMANDER SERA", "crew_security_officer", GREEN, "Thành Phố Sụp Đổ đã tạm thời an toàn. Tín hiệu dẫn tới Hành Tinh Nhiễm Độc đang mở — chuẩn bị xuất phát, Kael!"),
        2: ("DR. VEYRA", "crew_medical_officer", GREEN, "Dữ liệu mẫu độc tố đã được giải mã. Pháo Đài Alien của NOVA đang ở ngay phía trước!"),
        3: ("VANGUARD LYRA", "crew_scientist", GOLD, "Cánh cổng Hư Vô bên trong Pháo Đài đã bị phá hủy, nhưng Hắc Ảnh Thống Lĩnh đã kéo chúng ta vào Lãnh Địa Hắc Ảnh!"),
        4: ("AIKO", "crew_scientist", PURPLE, "Kael, anh đã hạ được Hắc Ảnh Thống Lĩnh! Cánh cửa cuối cùng dẫn tới Vương Quốc Hư Vô đã mở ra!"),
        5: ("KAEL", "alien_hunter", GOLD, "Vương Chủ Hư Không đã bị đánh bại... Cuối cùng, ánh sáng bình minh cũng trở lại với nhân loại."),
    },
}
