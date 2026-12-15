"""
Cot truyen chinh thuc cua KẺ SĂN ALIEN – DI SẢN HƯ VÔ (Anime 2D Sci-fi Action):
- The gioi: Sau tham hoa Sector-7 do Tap doan NOVA mo cong khong gian khai thac Nguon Nang Luong Hu Vo.
- Nhan vat chinh: KAEL, chien binh tinh nhue cua to chuc AEGIS.
- 6 Man choi lien ket chat che tu Thanh Pho Sup Do -> Hanh Tinh Nhiem Doc -> Phao Dai Alien
  -> Lanh Dia Hac Anh -> Vuong Quoc Hu Vo -> Phong Huan Luyen Doc Lap.
"""

STORY_TITLE = "KẺ SĂN ALIEN – DI SẢN HƯ VÔ"

STAGE_STORIES = {
    1: {
        "title": "MÀN 1: THÀNH PHỐ SỤP ĐỔ",
        "intro": "Sau thí nghiệm cổng không gian thất bại của Tập đoàn NOVA, trung tâm đô thị bị quân đoàn Alien tràn vào tàn phá.",
        "setting": "Những tòa tháp chọc trời rực ánh neon nay chìm trong khói lửa và vết nứt Hư Vô.",
        "reason": "KAEL được AEGIS cử vào vùng tâm chấn để giải cứu Commander Sera và thu hồi dữ liệu dự án ECLIPSE.",
        "events": "Phát hiện bằng chứng Tập đoàn NOVA cố tình mở cổng không gian. Đụng độ Alien Commander.",
        "pre_combat": "Kiểm tra súng Plasma, sử dụng tay trái di chuyển và tay phải thi triển 3 kỹ năng chiến đấu.",
        "next_link": "Dữ liệu từ Thành Phố Sụp Đổ chỉ ra nguồn năng lượng Hư Vô đang được bơm từ Hành Tinh Nhiễm Độc.",
    },
    2: {
        "title": "MÀN 2: HÀNH TINH NHIỄM ĐỘC",
        "intro": "Một hành tinh ngoài rìa bị biến đổi hoàn toàn bởi bức xạ Hư Vô, phủ đầy tinh thể phát sáng và khí độc.",
        "setting": "Các tinh thể năng lượng Hư Vô mọc khắp mặt đất, nuôi dưỡng bầy Alien tốc độ cao.",
        "reason": "KAEL phải hộ tống Dr. Veyra & Tech-Officer Ren thu thập Lõi Năng Lượng và giải mã mẫu độc tố.",
        "events": "Khám phá ra tinh thể tại đây có cùng tần số với lõi giáp của KAEL. Hạ Mutant King.",
        "pre_combat": "Thu thập đủ vật phẩm nhiệm vụ, khôi phục hệ thống và tận dụng Buff khi giao chiến Boss.",
        "next_link": "Tọa độ truyền năng lượng dẫn thẳng tới Pháo Đài Alien — căn cứ bí mật của Tập đoàn NOVA.",
    },
    3: {
        "title": "MÀN 3: PHÁO ĐÀI ALIEN",
        "intro": "Pháo đài khổng lồ kết hợp công nghệ hợp kim Trái Đất của NOVA và sinh học ngoài hành tinh.",
        "setting": "Hành lang thép kiên cố được bảo vệ bởi các Alien Giáp Nặng và hệ thống phòng thủ Plasma.",
        "reason": "KAEL đột nhập để giải cứu Vanguard Lyra và cắt đứt đường tiếp tế năng lượng cho cổng không gian.",
        "events": "Phát hiện Viktor Vance đã ký hiệp ước với quân đoàn Hư Vô. Hạ Alien Overlord.",
        "pre_combat": "Chuẩn bị đối đầu hỏa lực hạng nặng; dùng Khiên Năng Lượng và Tên Lửa Truy Đuổi hợp lý.",
        "next_link": "Cánh cổng phụ phát nổ kéo KAEL bước thẳng vào chiều không gian tối: Lãnh Địa Hắc Ảnh.",
    },
    4: {
        "title": "MÀN 4: LÃNH ĐỊA HẮC ẢNH",
        "intro": "Vùng không gian bóng tối tím nơi thời gian méo mó, dưới sự thống trị của Hắc Ảnh Thống Lĩnh.",
        "setting": "Đấu trường không gian rộng lớn không vật cản; quân đoàn Hư Vô tiến công dồn dập từ phía Đông.",
        "reason": "KAEL buộc phải đánh bại Hắc Ảnh Thống Lĩnh (30.000 HP) để mở đường tiến vào lõi Hư Vô.",
        "events": "Hắc Ảnh Thống Lĩnh triệu hồi Ảnh Phân Thân, dịch chuyển tức thời và tung Hủy Diệt Bóng Tối.",
        "pre_combat": "Kích hoạt thủ ấn 2 tay: Phân Thân Thiên Lôi (3 phân thân người) để áp đảo Boss qua 3 giai đoạn.",
        "next_link": "Hắc Ảnh Thống Lĩnh tan biến dưới đòn hợp kích, hé lộ Ngai Vàng của Vương Chủ Hư Không.",
    },
    5: {
        "title": "MÀN 5: VƯƠNG QUỐC HƯ VÔ",
        "intro": "Trái tim của Di Sản Hư Vô — nơi Hố Đen vũ trụ xoay chuyển quanh Ngai Vàng Vương Chủ.",
        "setting": "Vũ trụ xanh tím bao la không vật cản; mọi đòn tấn công đều mang sức nặng trọng lực tuyệt đối.",
        "reason": "Trận chiến định đoạt số phận Trái Đất trước Vương Chủ Hư Không (50.000 HP).",
        "events": "Vương Chủ Hư Không thi triển Tia Hư Không, Trọng Lực Tuyệt Đối, Thiên Thạch và Không Gian Sụp Đổ.",
        "pre_combat": "Sử dụng thủ ấn 1 tay: Vô Lượng Không Xứ để khống chế Boss và tung đòn kết liễu cuối cùng!",
        "next_link": "Định đoạt một trong 3 kết thúc của KẺ SĂN ALIEN – DI SẢN HƯ VÔ.",
    },
    6: {
        "title": "MÀN 6: PHÒNG HUẤN LUYỆN ĐỘC LẬP",
        "intro": "Đấu trường mô phỏng công nghệ cao của tổ chức AEGIS dành riêng cho chiến binh KAEL.",
        "setting": "Không gian khép kín an toàn, trang bị Hình Nộm Boss và bảng kiểm tra thủ ấn MediaPipe.",
        "reason": "Rèn luyện phản xạ hai tay, thử nghiệm 5 kỹ năng liên tục trước khi bước vào thực chiến.",
        "events": "Không có quái tấn công, không có Buff, không có vật phẩm rơi, không thắng thua hay XP.",
        "pre_combat": "Nhấn [R] để đặt lại HP, thử thủ ấn 2 tay (Kỹ năng 4) và vắt ngón tay (Kỹ năng 5).",
        "next_link": "Quay về Chọn Màn để tham gia chiến dịch chính thức.",
    },
}

STORY_CHAPTERS = {
    "prologue": {
        "title": "KẺ SĂN ALIEN – DI SẢN HƯ VÔ",
        "subtitle": "TỔ CHỨC AEGIS • DỰ ÁN HƯ VÔ CỦA TẬP ĐOÀN NOVA",
        "final_button_label": "VÀO TRANG CHỦ [ENTER]",
        "slides": [
            (
                "THẢM HỌA SECTOR-7 & TẬP ĐOÀN NOVA",
                "boss_old_commander",
                (
                    "Tập đoàn công nghệ NOVA bí mật khởi động dự án ECLIPSE nhằm khai thác Nguồn Năng Lượng Hư Vô.\n\n"
                    "Khi Director Viktor Vance ép mở cổng không gian, ranh giới giữa hai thế giới bị xé toạc, mở đường cho quân đoàn Alien tràn xuống Trái Đất."
                ),
                {"glitch": False, "alarm": False, "accent": "cyan", "tag": "THẾ GIỚI"},
            ),
            (
                "TÍN HIỆU KHẨN TỪ THÀNH PHỐ SỤP ĐỔ",
                "boss_shadow_overlord",
                (
                    "BÁO ĐỘNG ĐỎ TOÀN CẦU!\n\n"
                    "Hắc Ảnh Thống Lĩnh và Vương Chủ Hư Không đang thức tỉnh từ bên kia vết nứt.\n"
                    "Nếu không phong ấn lõi Hư Vô kịp thời, toàn bộ nhân loại sẽ bị bóng tối nuốt chửng."
                ),
                {"glitch": True, "alarm": True, "accent": "red", "tag": "CẢNH BÁO"},
            ),
            (
                "KAEL — CHIẾN BINH CỦA TỔ CHỨC AEGIS",
                "alien_hunter",
                (
                    "KAEL — người sống sót duy nhất sau sự cố Sector-7, mang trong lõi giáp nguồn cộng hưởng của Di Sản Hư Vô.\n\n"
                    "Cùng Commander Sera, Dr. Veyra, Tech-Officer Ren, Vanguard Lyra và Aiko, KAEL bước vào 5 chiến trường sinh tử."
                ),
                {"glitch": False, "alarm": False, "accent": "cyan", "tag": "NHÂN VẬT"},
            ),
            (
                "NGŨ ĐẠI KỸ NĂNG & THỦ ẤN CHIẾN ĐẤU",
                "skill_icon_5",
                (
                    "• TAY TRÁI (1 ngón): Di chuyển  |  TAY PHẢI (5 ngón): Bắn Plasma.\n"
                    "• TAY PHẢI (1 / 2 / 3 ngón): Bão Đạn / Khiên Lục Giác / Tên Lửa Truy Đuổi.\n"
                    "• THỦ ẤN: Hai tay (Phân Thân Thiên Lôi) & Một tay vắt ngón (Vô Lượng Không Xứ)."
                ),
                {"glitch": False, "alarm": False, "accent": "purple", "tag": "KỸ NĂNG"},
            ),
        ],
    },
    "map_1_intro": {
        "title": "MÀN 1 – THÀNH PHỐ SỤP ĐỔ",
        "subtitle": "VÙNG TÂM CHẤN VẾT NỨT NOVA • GIẢI CỨU COMMANDER SERA",
        "slides": [
            (
                "BỐI CẢNH & LÝ DO TRIỂN KHAI",
                "boss_old_commander",
                STAGE_STORIES[1]["intro"] + "\n\n" + STAGE_STORIES[1]["reason"],
            ),
            (
                "MỤC TIÊU NHIỆM VỤ MÀN 1",
                "alien_hunter",
                STAGE_STORIES[1]["events"] + "\n\n" + STAGE_STORIES[1]["pre_combat"],
            ),
        ],
    },
    "map_2_intro": {
        "title": "MÀN 2 – HÀNH TINH NHIỄM ĐỘC",
        "subtitle": "TINH THỂ HƯ VÔ • HỘ TỐNG DR. VEYRA & TECH-OFFICER REN",
        "slides": [
            (
                "BỐI CẢNH & LÝ DO TRIỂN KHAI",
                "boss_old_mutant_king",
                STAGE_STORIES[2]["intro"] + "\n\n" + STAGE_STORIES[2]["reason"],
            ),
            (
                "SỰ KIỆN & NHIỆM VỤ MÀN 2",
                "crew_medical_officer",
                STAGE_STORIES[2]["events"] + "\n\n" + STAGE_STORIES[2]["pre_combat"],
            ),
        ],
    },
    "map_3_intro": {
        "title": "MÀN 3 – PHÁO ĐÀI ALIEN",
        "subtitle": "CĂN CỨ BÍ MẬT CỦA TẬP ĐOÀN NOVA • GIẢI CỨU VANGUARD LYRA",
        "slides": [
            (
                "BỐI CẢNH & LÝ DO TRIỂN KHAI",
                "boss_old_overlord",
                STAGE_STORIES[3]["intro"] + "\n\n" + STAGE_STORIES[3]["reason"],
            ),
            (
                "SỰ KIỆN & NHIỆM VỤ MÀN 3",
                "crew_scientist",
                STAGE_STORIES[3]["events"] + "\n\n" + STAGE_STORIES[3]["pre_combat"],
            ),
        ],
    },
    "map_4_intro": {
        "title": "MÀN 4 – LÃNH ĐỊA HẮC ẢNH",
        "subtitle": "CHIỀU KHÔNG GIAN BÓNG TỐI • BOSS HẮC ẢNH THỐNG LĨNH (30.000 HP)",
        "slides": [
            (
                "BỐI CẢNH & LÝ DO TRIỂN KHAI",
                "boss_shadow_overlord",
                STAGE_STORIES[4]["intro"] + "\n\n" + STAGE_STORIES[4]["reason"],
            ),
            (
                "ĐỐI ĐẦU HẮC ẢNH THỐNG LĨNH",
                "alien_hunter",
                STAGE_STORIES[4]["events"] + "\n\n" + STAGE_STORIES[4]["pre_combat"],
            ),
        ],
    },
    "map_5_intro": {
        "title": "MÀN 5 – VƯƠNG QUỐC HƯ VÔ",
        "subtitle": "TRÁI TIM DI SẢN HƯ VÔ • BOSS VƯƠNG CHỦ HƯ KHÔNG (50.000 HP)",
        "slides": [
            (
                "BỐI CẢNH & LÝ DO TRIỂN KHAI",
                "boss_void_emperor",
                STAGE_STORIES[5]["intro"] + "\n\n" + STAGE_STORIES[5]["reason"],
            ),
            (
                "TRẬN CHIẾN CUỐI CÙNG",
                "skill_icon_5",
                STAGE_STORIES[5]["events"] + "\n\n" + STAGE_STORIES[5]["pre_combat"],
            ),
        ],
    },
    "map_6_intro": {
        "title": "MÀN 6 – PHÒNG HUẤN LUYỆN ĐỘC LẬP",
        "subtitle": "ĐẤU TRƯỜNG MÔ PHỎNG AEGIS • THỬ NGHIỆM KỸ NĂNG",
        "slides": [
            (
                "PHÒNG HUẤN LUYỆN KAEL",
                "alien_hunter",
                STAGE_STORIES[6]["intro"] + "\n\n" + STAGE_STORIES[6]["events"] + "\n\n" + STAGE_STORIES[6]["pre_combat"],
            ),
        ],
    },
    "ending": {
        "title": "KẺ SĂN ALIEN – DI SẢN HƯ VÔ",
        "subtitle": "HỒI KẾT CỦA CHIẾN DỊCH AEGIS",
        "slides": [
            (
                "HỒI KẾT CHIẾN DỊCH",
                "alien_hunter",
                "Ánh sáng Hư Vô tan dần trên bầu trời. Mọi bí mật của Tập đoàn NOVA và tổ chức AEGIS đã bước sang chương cuối cùng...",
            ),
        ],
    },
}
