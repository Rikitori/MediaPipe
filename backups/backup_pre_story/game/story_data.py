"""
Cot truyen chinh thuc cua ALIEN HUNTER – TIN HIEU CUOI CUNG (Tram khong gian ORION-09, Nam 2189).
"""

STORY_TITLE = "ALIEN HUNTER"

STORY_CHAPTERS = {
    "prologue": {
        "title": "ALIEN HUNTER",
        "subtitle": "TÍN HIỆU CUỐI CÙNG • TRẠM KHÔNG GIAN ORION-09",
        "final_button_label": "VỀ TRANG CHỦ [ENTER]",
        "slides": [
            (
                "TRẠM KHÔNG GIAN ORION-09 — NĂM 2189",
                "item_communication_device",
                (
                    "Năm 2189, con người đã xây dựng nhiều trạm nghiên cứu ngoài không gian.\n\n"
                    "ORION-09 là trung tâm nghiên cứu sinh học ngoài hành tinh quan trọng nhất của nhân loại.\n\n"
                    "Một ngày nọ, trạm không gian bất ngờ mất liên lạc với Trái Đất."
                ),
                {"glitch": False, "alarm": False, "accent": "cyan", "tag": "CỐT TRUYỆN"},
            ),
            (
                "TÍN HIỆU KHẨN CẤP – ORION-09",
                "st_alien_tank",
                (
                    "TÍN HIỆU KHẨN CẤP – ORION-09\n\n"
                    "MẤT KIỂM SOÁT!\n\n"
                    "Chúng tôi đang bị tấn công...\n"
                    "Sinh vật lạ đã xâm nhập các khu vực nghiên cứu...\n"
                    "Hãy tìm những người còn sống..."
                ),
                {"glitch": True, "alarm": True, "accent": "red", "tag": "CẢNH BÁO"},
            ),
            (
                "ĐỘI ĐẶC NHIỆM VŨ TRỤ — ALIEN HUNTER",
                "alien_hunter",
                (
                    "Bạn là thành viên của đội đặc nhiệm vũ trụ được Trái Đất cử đến điều tra sự cố.\n\n"
                    "Nhiệm vụ của bạn là tiêu diệt quái vật, thu thập vật phẩm và giải cứu phi hành đoàn."
                ),
                {"glitch": False, "alarm": False, "accent": "cyan", "tag": "NHÂN VẬT"},
            ),
            (
                "AI ORION — HỆ THỐNG ĐIỀU HÀNH TRẠM",
                "item_data_module",
                (
                    "Chào mừng, chiến binh!\n\n"
                    "Trạm không gian đã bị sinh vật ngoài hành tinh chiếm đóng.\n\n"
                    "Có 3 khu vực cần được khôi phục.\n\n"
                    "Hãy hoàn thành nhiệm vụ và giải cứu những người còn sống!"
                ),
                {"glitch": True, "alarm": False, "accent": "purple", "tag": "AI ORION"},
            ),
            (
                "HƯỚNG DẪN ĐIỀU KHIỂN — SẴN SÀNG TRIỂN KHAI",
                "crew_security_officer",
                (
                    "• TAY TRÁI — 1 ngón: Di chuyển  |  2 ngón: Giải cứu phi hành đoàn  |  5 ngón: Thu thập vật phẩm.\n"
                    "• TAY PHẢI — 5 ngón xòe: Bắn quái vật  |  Không nhận diện cử chỉ bắn: Ngừng bắn ngay.\n"
                    "• BÀN PHÍM DỰ PHÒNG — WASD / Mũi tên: Di chuyển  |  SPACE: Bắn  |  Giữ E: Giải cứu  |  O: AI Scanner.\n\n"
                    "Nhấn VỀ TRANG CHỦ để chọn nhiệm vụ, xem hồ sơ hoặc bắt đầu chiến đấu!"
                ),
                {"glitch": False, "alarm": False, "accent": "green", "tag": "ĐIỀU KHIỂN"},
            ),
        ],
    },
    "map_1_intro": {
        "title": "MAP 1 – RESEARCH LABORATORY",
        "subtitle": "KHU NGHIÊN CỨU BỎ HOANG • GIẢI CỨU SECURITY OFFICER",
        "slides": [
            (
                "HỆ THỐNG TRẠM KHÔNG GIAN",
                "st_alien_grunt",
                "Khu Nghiên Cứu đang bị bầy Alien Grunt chiếm giữ. Cửa An Ninh dẫn tới Khu Giải Cứu đã bị khóa chặt.",
            ),
            (
                "NHIỆM VỤ MÀN 1",
                "crew_security_officer",
                "Tiêu diệt 6 Alien Grunt, thu thập 1 Access Card và 1 Data Module (tại các phòng hoặc qua AI Scanner [O]), mở Cửa An Ninh và giải cứu Security Officer!",
            ),
        ],
    },
    "map_2_intro": {
        "title": "MAP 2 – POWER CONTROL",
        "subtitle": "KHU NĂNG LƯỢNG • KHÔI PHỤC ĐIỆN & GIẢI CỨU ENGINEER + MEDICAL",
        "slides": [
            (
                "CẢNH BÁO LÒ PHẢN ỨNG",
                "st_alien_runner",
                "Hệ thống điện toàn trạm đã ngắt! Đàn Alien Runner tốc độ cao đang tuần tra quanh Phòng Lò Phản Ứng và Buồng Máy Phát Điện.",
            ),
            (
                "NHIỆM VỤ MÀN 2",
                "crew_engineer",
                "Tiêu diệt 5 Alien Runner, thu thập 1 Energy Cell + 1 Repair Component, khôi phục hệ thống điện tại Lò Phản Ứng và giải cứu Engineer cùng Medical Officer!",
            ),
        ],
    },
    "map_3_intro": {
        "title": "MAP 3 – COMMAND CENTER",
        "subtitle": "TRUNG TÂM ĐIỀU KHIỂN • KHÔI PHỤC LIÊN LẠC & GIẢI CỨU CUỐI CÙNG",
        "slides": [
            (
                "TRUNG TÂM CHỈ HUY TRẠM",
                "st_alien_tank",
                "Các Alien Tank bọc giáp dày đang trấn giữ Nhà Chứa Tàu, Phòng Chỉ Huy và Trung Tâm Liên Lạc. Hãy tận dụng sự hỗ trợ của đồng đội đã giải cứu!",
            ),
            (
                "NHIỆM VỤ CUỐI CÙNG",
                "crew_scientist",
                "Tiêu diệt 3 Alien Tank, thu thập 1 Communication Device + 1 Navigation Chip, khôi phục hệ thống liên lạc và giải cứu Scientist cùng những người sống sót!",
            ),
        ],
    },
    "ending": {
        "title": "HOÀN THÀNH SỨ MỆNH — TRẠM KHÔNG GIAN AN TOÀN",
        "subtitle": "TOÀN BỘ PHI HÀNH ĐOÀN ĐÃ ĐƯỢC GIẢI CỨU THÀNH CÔNG",
        "slides": [
            (
                "TRUNG TÂM LIÊN LẠC TRÁI ĐẤT",
                "crew_scientist",
                "Tín hiệu liên lạc đã kết nối trở lại với Trái Đất! Toàn bộ dữ liệu nghiên cứu, năng lượng và điều hướng tàu thoát hiểm đều đã sẵn sàng.",
            ),
            (
                "PHI HÀNH ĐOÀN TRẠM KHÔNG GIAN",
                "crew_security_officer",
                "Cảm ơn Alien Hunter! Security Officer, Medical Officer, Engineer và Scientist cùng toàn bộ người sống sót đã an toàn rời khỏi khu vực nguy hiểm.",
            ),
            (
                "NHIỆM VỤ HOÀN TẤT",
                "alien_hunter",
                "Trạm không gian nghiên cứu năm 2158 đã được giải phóng hoàn toàn. Chúc mừng bạn đã hoàn thành ALIEN HUNTER – ABANDONED SPACE STATION!",
            ),
        ],
    },
}
