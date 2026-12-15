"""
Cot truyen chinh thuc cua KẺ SĂN ALIEN – DI SẢN HƯ VÔ (Anime 2D Sci-fi Action):
- The gioi: Sau tham hoa Sector-7 do Tap doan NOVA mo cong khong gian khai thac Nguon Nang Luong Hu Vo.
- Nhan vat chinh: KAEL, chien binh tinh nhue cua to chuc AEGIS.
- 6 Man choi lien ket chat che tu Thanh Pho Sup Do -> Hanh Tinh Nhiem Doc -> Phao Dai Alien
  -> Lanh Dia Hac Anh -> Vuong Quoc Hu Vo -> Phong Huan Luyen Doc Lap.
"""

STORY_TITLE = "ALIEN HUNTER – THE LAST SIGNAL"

STAGE_STORIES = {
    1: {
        "title": "MÀN 1: THE LOST STATION",
        "intro": "Năm 2297, trạm nghiên cứu không gian ECLIPSE-09 phát tín hiệu cầu cứu bí ẩn rồi mất liên lạc hoàn toàn.",
        "setting": "Các hành lang trạm ECLIPSE-09 hoang tàn, phi hành đoàn biến mất và Alien đang kiểm soát mọi khu vực.",
        "reason": "Chiến binh đặc nhiệm KAEL tiến vào trạm điều tra, tiêu diệt toàn bộ quái thường để buộc Boss THE WATCHER lộ diện.",
        "events": "Quét sạch quái thường → chạm trán THE WATCHER → thu thập dữ liệu bí mật về phòng thí nghiệm sinh học.",
        "pre_combat": "Tiêu diệt toàn bộ quái thường trong màn để kích hoạt trận chiến với THE WATCHER.",
        "next_link": "Dữ liệu The Watcher để lại dẫn thẳng tới phòng thí nghiệm sinh học bị nhiễm đột biến.",
    },
    2: {
        "title": "MÀN 2: BIOLOGICAL NIGHTMARE",
        "intro": "Phòng thí nghiệm sinh học trên ECLIPSE-09 bị Alien chiếm đóng, đầy rẫy bằng chứng thí nghiệm biến đổi sinh vật.",
        "setting": "Khu vực lò phản ứng và buồng nuôi cấy sinh học vỡ nát, tràn ngập các sinh vật đột biến tốc độ cao.",
        "reason": "KAEL quét sạch toàn bộ quái thường trong phòng thí nghiệm trước khi đối mặt Boss BIO-TYRANT.",
        "events": "Tiêu diệt toàn bộ quái thường → BIO-TYRANT xuất hiện và tiết lộ nguồn gốc các thí nghiệm đột biến.",
        "pre_combat": "Dọn sạch toàn bộ Alien để mở trận chiến Boss BIO-TYRANT.",
        "next_link": "Tín hiệu sinh học từ phòng thí nghiệm dẫn sâu vào Tổ Alien khổng lồ.",
    },
    3: {
        "title": "MÀN 3: THE ALIEN HIVE",
        "intro": "Một khu vực rộng lớn của ECLIPSE-09 đã bị cải tạo thành Tổ Alien khổng lồ do một thực thể tối cao điều khiển.",
        "setting": "Pháo đài sinh học phủ đầy mô ngoại lai và được canh giữ bởi đội quân Alien giáp nặng.",
        "reason": "Tiêu diệt toàn bộ đàn quái thường để ép Boss HIVE QUEEN xuất hiện.",
        "events": "HIVE QUEEN bị đánh bại và hé lộ sự tồn tại của một thủ lĩnh cổ đại đang thức tỉnh.",
        "pre_combat": "Quét sạch toàn bộ quái thường trong tổ để kích hoạt trận chiến HIVE QUEEN.",
        "next_link": "Dữ liệu mạng lưới tổ quái dẫn tới khu vực tối mật: Dự án GENESIS.",
    },
    4: {
        "title": "MÀN 4: PROJECT GENESIS",
        "intro": "KAEL phát hiện sự thật chấn động: chính con người đã tạo ra thảm họa qua dự án vũ khí sinh học GENESIS.",
        "setting": "Đấu trường lõi năng lượng mật nơi hệ thống GENESIS đang chuẩn bị mở cánh cổng liên kết thế giới Alien.",
        "reason": "Tiêu diệt toàn bộ lực lượng quái thường trước khi đối đầu Boss GENESIS CORE.",
        "events": "GENESIS CORE tiết lộ kế hoạch mở cánh cổng xâm lược khi bị phá hủy.",
        "pre_combat": "Dọn sạch quái thường rồi tung 4 kỹ năng đặc biệt để hạ GENESIS CORE.",
        "next_link": "Cánh cửa trung tâm mở ra — nơi THE OVERLORD đang chờ đợi.",
    },
    5: {
        "title": "MÀN 5: THE LAST GUARDIAN",
        "intro": "Khu vực trung tâm ECLIPSE-09, nơi thủ lĩnh tối cao THE OVERLORD chuẩn bị mở cánh cổng xâm lược Trái Đất.",
        "setting": "Không gian lõi cổng dịch chuyển khổng lồ — trận chiến quyết định vận mệnh nhân loại.",
        "reason": "Quét sạch toàn bộ quái thường và đánh bại Boss cuối THE OVERLORD.",
        "events": "Hạ THE OVERLORD để kích hoạt đoạn kết điện ảnh và hé lộ tín hiệu bí ẩn mới ngoài thiên hà.",
        "pre_combat": "Tiêu diệt toàn bộ quái thường, sau đó dùng toàn lực 4 kỹ năng đặc biệt đối đầu THE OVERLORD!",
        "next_link": "Khép lại chiến dịch THE LAST SIGNAL và hé lộ chương tiếp theo.",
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
        "title": "ALIEN HUNTER – THE LAST SIGNAL",
        "subtitle": "NĂM 2297 • TRẠM NGHIÊN CỨU ECLIPSE-09 • DỰ ÁN MẬT GENESIS",
        "final_button_label": "VÀO TRANG CHỦ [ENTER]",
        "slides": [
            (
                "TÍN HIỆU CẦU CỨU TỪ TRẠM ECLIPSE-09 (2297)",
                "boss_old_commander",
                (
                    "Năm 2297, nhân loại nhận được tín hiệu cầu cứu bí ẩn từ trạm nghiên cứu không gian ECLIPSE-09.\n\n"
                    "Khi đội đặc nhiệm tiến vào trạm, toàn bộ phi hành đoàn đã biến mất, các phòng thí nghiệm bị phá hủy và sinh vật ngoài hành tinh kiểm soát mọi khu vực."
                ),
                {"glitch": False, "alarm": False, "accent": "cyan", "tag": "BỐI CẢNH"},
            ),
            (
                "BÍ MẬT ĐẰNG SAU DỰ ÁN GENESIS",
                "boss_shadow_overlord",
                (
                    "CẢNH BÁO ĐỎ TRÊN TOÀN TRẠM!\n\n"
                    "Càng tiến sâu vào ECLIPSE-09, sự thật kinh hoàng dần lộ diện: chính con người đã tạo ra thảm họa này qua dự án vũ khí sinh học GENESIS."
                ),
                {"glitch": True, "alarm": True, "accent": "red", "tag": "BÍ MẬT"},
            ),
            (
                "CHIẾN BINH ĐẶC NHIỆM KAEL",
                "alien_hunter",
                (
                    "Được trang bị giáp Plasma và hệ thống vũ khí tối thượng, KAEL phải tiêu diệt toàn bộ quân đoàn Alien và đối đầu 5 thực thể thống trị ECLIPSE-09.\n\n"
                    "Số phận nhân loại phụ thuộc vào tín hiệu cuối cùng này."
                ),
                {"glitch": False, "alarm": False, "accent": "cyan", "tag": "NHIỆM VỤ"},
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
