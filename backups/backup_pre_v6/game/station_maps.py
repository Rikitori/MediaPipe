"""
Thiet ke lai HOAN TOAN 3 BAN DO TRAM KHONG GIAN thuc te (32x22 o = 1536x1056 px)
voi 3 kien truc hoan toan khac biet, day du tuong, hanh lang, phong rieng, cua thuong,
cua khoa, vat can, toa do quai, vat pham, phi hanh doan va lien thong 100%:

- MAP 1 – RESEARCH LABORATORY (Kien truc canh khoa hoc nhieu phong nho & hanh lang ngang)
- MAP 2 – POWER CONTROL       (Kien truc Lo Phan Ung trung tam lon & vong duong ong cong nghiep)
- MAP 3 – COMMAND CENTER      (Kien truc Dai sanh Chi Huy phia bac + Nha Chua Tau khong lo ben trai)
"""

import pygame

from game.config import EASY_MODE_CONFIG, MAP_DIMENSIONS

TILE_SIZE = 48
MAP_COLS = 32
MAP_ROWS = 22
WORLD_W = MAP_COLS * TILE_SIZE  # 1536 (mac dinh cho module import)
WORLD_H = MAP_ROWS * TILE_SIZE  # 1056


def _empty_grid():
    return [["#" for _ in range(MAP_COLS)] for _ in range(MAP_ROWS)]


def _carve_rect(grid, c0, r0, c1, r1, ch="."):
    for r in range(max(1, r0), min(MAP_ROWS - 1, r1 + 1)):
        for c in range(max(1, c0), min(MAP_COLS - 1, c1 + 1)):
            grid[r][c] = ch


def _tile_center(col, row):
    return (col * TILE_SIZE + TILE_SIZE // 2, row * TILE_SIZE + TILE_SIZE // 2)


def _tile_rect(col, row):
    return pygame.Rect(col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE)


# ====================================================================
# MAP 1 – RESEARCH LABORATORY
# Bo cuc nhieu phong nho ket noi bang hanh lang:
# Khu Xuat Phat (Tay) -> Khu Nghien Cuu (Trung tam) -> Phong Thi Nghiem (Tay Bac),
# Khu Y Te (Tay Nam), Phong Du Lieu (Dong Bac), Phong An Ninh (Giua Dong),
# Khu Giam Giu (Dong Nam - nhieu phong nho), Khu Giai Cuu Security Officer (Cuc Dong, khoa).
# ====================================================================
def _build_map_1_data():
    g = _empty_grid()

    _carve_rect(g, 2, 9, 5, 13)     # Khu Xuat Phat (Cua khoi hanh phia Tay)
    _carve_rect(g, 8, 7, 14, 14)    # Khu Nghien Cuu (Sanh khoa hoc)
    _carve_rect(g, 3, 2, 10, 5)     # Phong Thi Nghiem (Tay Bac)
    _carve_rect(g, 3, 16, 10, 19)   # Khu Y Te (Tay Nam)
    _carve_rect(g, 17, 2, 24, 5)    # Phong Du Lieu (Dong Bac)
    _carve_rect(g, 17, 8, 22, 13)   # Phong An Ninh (Giua Dong)
    # Khu Giam Giu (Dong Nam - 2 phong nho thong nhau bang hanh lang giam)
    _carve_rect(g, 16, 16, 19, 19)
    _carve_rect(g, 21, 16, 24, 19)
    _carve_rect(g, 20, 17, 20, 18)
    _carve_rect(g, 26, 7, 30, 14)   # Khu Giai Cuu Security Officer (Cuc Dong - bi khoa)

    # Hanh lang ket noi cac phong
    _carve_rect(g, 6, 10, 7, 12)    # Xuat phat -> Khu Nghien Cuu
    _carve_rect(g, 8, 6, 9, 6)      # Khu Nghien Cuu -> Phong Thi Nghiem (Cua thuong)
    _carve_rect(g, 8, 15, 9, 15)    # Khu Nghien Cuu -> Khu Y Te (Cua thuong)
    _carve_rect(g, 15, 9, 16, 11)   # Khu Nghien Cuu -> Phong An Ninh
    _carve_rect(g, 19, 6, 20, 7)    # Phong An Ninh -> Phong Du Lieu (Cua thuong)
    _carve_rect(g, 18, 14, 19, 15)  # Phong An Ninh -> Khu Giam Giu
    _carve_rect(g, 23, 10, 25, 11)  # Phong An Ninh -> Khu Giai Cuu (Cua An Ninh khoa!)

    # Vat can / Ban thi nghiem & thung thiet bi
    for c, r in [(10, 9), (12, 12), (6, 3), (6, 18), (20, 3), (19, 10), (22, 18)]:
        g[r][c] = "O"

    doors = [
        {
            "id": "m1_lab_door",
            "name": "Cửa Phòng Thí Nghiệm",
            "tiles": [(8, 6), (9, 6)],
            "locked": False,
            "requires_item": None,
            "requires_repair": False,
        },
        {
            "id": "m1_med_door",
            "name": "Cửa Khu Y Tế",
            "tiles": [(8, 15), (9, 15)],
            "locked": False,
            "requires_item": None,
            "requires_repair": False,
        },
        {
            "id": "m1_data_door",
            "name": "Cửa Phòng Dữ Liệu",
            "tiles": [(19, 6), (20, 6)],
            "locked": False,
            "requires_item": None,
            "requires_repair": False,
        },
        {
            "id": "lab_security_door",
            "name": "Cửa An Ninh — Khu Giải Cứu",
            "tiles": [(24, 10), (24, 11)],
            "locked": False,
            "requires_item": None,
            "requires_repair": False,
        },
    ]

    rooms = [
        {"name": "KHU XUẤT PHÁT", "center": _tile_center(3, 10), "color": (64, 238, 148)},
        {"name": "KHU NGHIÊN CỨU", "center": _tile_center(11, 8), "color": (56, 232, 255)},
        {"name": "PHÒNG THÍ NGHIỆM", "center": _tile_center(6, 2), "color": (56, 232, 255)},
        {"name": "KHU Y TẾ", "center": _tile_center(6, 16), "color": (82, 245, 168)},
        {"name": "PHÒNG DỮ LIỆU", "center": _tile_center(20, 2), "color": (176, 86, 255)},
        {"name": "PHÒNG AN NINH", "center": _tile_center(19, 8), "color": (255, 156, 56)},
        {"name": "KHU GIAM GIỮ", "center": _tile_center(20, 16), "color": (255, 120, 120)},
        {"name": "KHU GIẢI CỨU", "center": _tile_center(28, 8), "color": (255, 210, 78)},
    ]

    # 9 Alien Grunt (Man 1: 8-10 quai + Boss cu Commander)
    spawns_monsters = [
        ("alien_grunt", _tile_center(12, 11)),
        ("alien_grunt", _tile_center(13, 8)),
        ("alien_grunt", _tile_center(8, 4)),
        ("alien_grunt", _tile_center(9, 18)),
        ("alien_grunt", _tile_center(20, 4)),
        ("alien_grunt", _tile_center(21, 11)),
        ("alien_grunt", _tile_center(18, 17)),
        ("alien_grunt", _tile_center(22, 18)),
        ("alien_grunt", _tile_center(10, 13)),
    ]

    map_items = [
        {"id": "m1_card", "item_id": "access_card", "pos": _tile_center(21, 9), "room": "Phòng An Ninh"},
        {"id": "m1_data1", "item_id": "data_module", "pos": _tile_center(23, 3), "room": "Phòng Dữ Liệu"},
        {"id": "m1_med", "item_id": "medical_kit", "pos": _tile_center(4, 18), "room": "Khu Y Tế"},
    ]

    crew_pods = [
        {
            "crew_id": "security_officer",
            "pos": _tile_center(28, 11),
            "room": "Khu Giải Cứu",
            "requires_door_open": None,
            "requires_repair": False,
        }
    ]

    return {
        "id": 1,
        "code": "MÀN 1",
        "name": "FALLEN CITY",
        "vn_name": "THÀNH PHỐ SỤP ĐỔ",
        "theme": "lab",
        "bgm_key": "stage1",
        "grid": g,
        "spawn": _tile_center(3, 11),
        "rooms": rooms,
        "doors": doors,
        "monsters": spawns_monsters,
        "items": map_items,
        "terminals": [],
        "crew_pods": crew_pods,
        "objectives": EASY_MODE_CONFIG["map_objectives"][1],
        "briefing": "MÀN 1 – THÀNH PHỐ SỤP ĐỔ: Hạ 9 quái, thu thập dữ liệu dự án ECLIPSE, giải cứu Commander Sera và hạ Alien Commander.",
    }


# ====================================================================
# MAP 2 – POWER CONTROL
# Kien truc cong nghiep huong tam:
# Lo Phan Ung Trung Tam rong lon o chinh giua, bao quanh boi vong Duong Ong Nang Luong,
# noi ra Phong May Phat Dien (Tay), Phong Ky Thuat (Tay Bac - Medical Officer),
# Phong Sua Chua (Dong Bac), Kho Linh Kien (Dong Nam) va Khu Cuu Ho (Cuc Dong - khoa dien).
# ====================================================================
def _build_map_2_data():
    g = _empty_grid()

    _carve_rect(g, 13, 18, 18, 20)  # Khu Xuat Phat (phia Nam)
    _carve_rect(g, 11, 7, 20, 14)   # Lo Phan Ung Trung Tam (buong bat giac rong)
    # Vong Duong Ong Nang Luong bao quanh phia Bac, Tay va Nam Lo Phan Ung
    _carve_rect(g, 9, 4, 22, 5)     # Duong ong Bac
    _carve_rect(g, 8, 5, 9, 16)     # Duong ong Tay
    _carve_rect(g, 9, 16, 21, 16)   # Duong ong Nam
    _carve_rect(g, 22, 5, 22, 16)   # Duong ong Dong (tru doan cua khoa)

    _carve_rect(g, 2, 8, 6, 14)     # Phong May Phat Dien (Cuc Tay)
    _carve_rect(g, 2, 2, 7, 5)      # Phong Ky Thuat (Tay Bac - Medical Officer)
    _carve_rect(g, 24, 2, 30, 5)    # Phong Sua Chua (Dong Bac)
    _carve_rect(g, 24, 16, 30, 19)  # Kho Linh Kien (Dong Nam)
    _carve_rect(g, 25, 8, 30, 13)   # Khu Cuu Ho Engineer (Cuc Dong - bi khoa dien)

    # Hanh lang & cua ket noi vong duong ong voi cac phong
    _carve_rect(g, 15, 15, 16, 17)  # Xuat phat -> Duong ong Nam -> Lo Phan Ung
    _carve_rect(g, 15, 6, 16, 6)    # Lo Phan Ung -> Duong ong Bac
    _carve_rect(g, 10, 10, 10, 11)  # Lo Phan Ung -> Duong ong Tay
    _carve_rect(g, 7, 10, 7, 11)    # Duong ong Tay -> Phong May Phat Dien (Cua thuong)
    _carve_rect(g, 8, 3, 8, 4)      # Duong ong Tay Bac -> Phong Ky Thuat
    _carve_rect(g, 23, 4, 23, 5)    # Duong ong Bac -> Phong Sua Chua (Cua thuong)
    _carve_rect(g, 23, 16, 23, 17)  # Duong ong Dong -> Kho Linh Kien (Cua thuong)
    _carve_rect(g, 21, 10, 24, 11)  # Lo Phan Ung -> Duong ong Dong -> Khu Cuu Ho (Cua khoa dien!)

    # Tru Loi Lo Phan Ung o chinh giua + may phat + ke linh kien
    for c, r in [(14, 10), (17, 10), (14, 12), (17, 12), (4, 11), (27, 3), (27, 18)]:
        g[r][c] = "O"

    doors = [
        {
            "id": "m2_gen_door",
            "name": "Cửa Phòng Máy Phát Điện",
            "tiles": [(7, 10), (7, 11)],
            "locked": False,
            "requires_item": None,
            "requires_repair": False,
        },
        {
            "id": "m2_workshop_door",
            "name": "Cửa Phòng Sửa Chữa",
            "tiles": [(23, 4), (23, 5)],
            "locked": False,
            "requires_item": None,
            "requires_repair": False,
        },
        {
            "id": "power_rescue_door",
            "name": "Cửa Khu Cứu Hộ",
            "tiles": [(24, 10), (24, 11)],
            "locked": False,
            "requires_item": None,
            "requires_repair": False,
        },
    ]

    rooms = [
        {"name": "KHU XUẤT PHÁT", "center": _tile_center(15, 19), "color": (64, 238, 148)},
        {"name": "LÒ PHẢN ỨNG TRUNG TÂM", "center": _tile_center(15, 8), "color": (255, 156, 56)},
        {"name": "ĐƯỜNG ỐNG NĂNG LƯỢNG", "center": _tile_center(15, 4), "color": (56, 232, 255)},
        {"name": "PHÒNG MÁY PHÁT ĐIỆN", "center": _tile_center(4, 8), "color": (56, 232, 255)},
        {"name": "PHÒNG KỸ THUẬT", "center": _tile_center(4, 2), "color": (176, 86, 255)},
        {"name": "PHÒNG SỬA CHỮA", "center": _tile_center(27, 2), "color": (255, 224, 82)},
        {"name": "KHO LINH KIỆN", "center": _tile_center(27, 16), "color": (255, 156, 56)},
        {"name": "KHU CỨU HỘ", "center": _tile_center(27, 8), "color": (255, 210, 78)},
    ]

    # 11 Alien Runner (Man 2: 10-12 quai + Boss cu Mutant King)
    spawns_monsters = [
        ("alien_runner", _tile_center(12, 9)),
        ("alien_runner", _tile_center(19, 10)),
        ("alien_runner", _tile_center(4, 10)),
        ("alien_runner", _tile_center(6, 4)),
        ("alien_runner", _tile_center(26, 4)),
        ("alien_runner", _tile_center(14, 5)),
        ("alien_runner", _tile_center(19, 5)),
        ("alien_runner", _tile_center(9, 13)),
        ("alien_runner", _tile_center(26, 17)),
        ("alien_runner", _tile_center(18, 14)),
        ("alien_runner", _tile_center(4, 13)),
    ]

    map_items = [
        {"id": "m2_cell1", "item_id": "energy_cell", "pos": _tile_center(3, 13), "room": "Phòng Máy Phát Điện"},
        {"id": "m2_rep1", "item_id": "repair_component", "pos": _tile_center(29, 17), "room": "Kho Linh Kiện"},
        {"id": "m2_med", "item_id": "medical_kit", "pos": _tile_center(12, 13), "room": "Lò Phản Ứng Trung Tâm"},
    ]

    terminals = [
        {
            "id": "power_grid",
            "name": "TRẠM KHÔI PHỤC HỆ THỐNG ĐIỆN",
            "pos": _tile_center(15, 11),
            "room": "Lò Phản Ứng Trung Tâm",
            "requires_items": {"energy_cell": 1, "repair_component": 1},
            "duration_ms": 1800,
            "completed": False,
            "progress_ms": 0,
            "unlocks_door": "power_rescue_door",
        }
    ]

    crew_pods = [
        {
            "crew_id": "medical_officer",
            "pos": _tile_center(3, 3),
            "room": "Phòng Kỹ Thuật",
            "requires_door_open": None,
            "requires_repair": False,
        },
        {
            "crew_id": "engineer",
            "pos": _tile_center(28, 10),
            "room": "Khu Cứu Hộ",
            "requires_door_open": None,
            "requires_repair": False,
        },
    ]

    return {
        "id": 2,
        "code": "MÀN 2",
        "name": "TOXIC PLANET",
        "vn_name": "HÀNH TINH NHIỄM ĐỘC",
        "theme": "power",
        "bgm_key": "stage2",
        "grid": g,
        "spawn": _tile_center(15, 19),
        "rooms": rooms,
        "doors": doors,
        "monsters": spawns_monsters,
        "items": map_items,
        "terminals": terminals,
        "crew_pods": crew_pods,
        "objectives": EASY_MODE_CONFIG["map_objectives"][2],
        "briefing": "MÀN 2 – HÀNH TINH NHIỄM ĐỘC: Hạ 11 quái, thu thập Lõi Năng Lượng, giải cứu Dr. Veyra + Ren và hạ Mutant King.",
    }


# ====================================================================
# MAP 3 – COMMAND CENTER
# Kien truc Dai Sanh & Nha Chua Tau:
# Nha Chua Tau khong lo doc toan bo canh Tay, Phong Chi Huy rong lon phia Bac,
# Phong Dieu Khien o truc trung tam, Trung Tam Lien Lac (Dong Nam),
# Phong Du Lieu Toi Mat (Dong Bac), Khu Giai Cuu Cuoi Cung (Cuc Dong - khoa lien lac).
# ====================================================================
def _build_map_3_data():
    g = _empty_grid()

    _carve_rect(g, 14, 17, 19, 20)  # Khu Xuat Phat (Cua vao Nam)
    _carve_rect(g, 2, 3, 10, 18)    # Nha Chua Tau (sanh tau con thoi khong lo ben Tay)
    _carve_rect(g, 13, 2, 24, 6)    # Phong Chi Huy (Dai sanh chi huy rong phia Bac)
    _carve_rect(g, 13, 9, 21, 14)   # Phong Dieu Khien (Truc trung tam)
    _carve_rect(g, 22, 15, 29, 19)  # Trung Tam Lien Lac (Dong Nam)
    _carve_rect(g, 26, 2, 30, 6)    # Phong Du Lieu Toi Mat (Dong Bac)
    _carve_rect(g, 25, 8, 30, 13)   # Khu Giai Cuu Cuoi Cung (Cuc Dong - bi khoa)

    # Cac dai hanh lang lon ket noi
    _carve_rect(g, 11, 4, 12, 5)    # Nha Chua Tau -> Phong Chi Huy (Cua thuong)
    _carve_rect(g, 11, 11, 12, 12)  # Nha Chua Tau -> Phong Dieu Khien (Hanh lang lon)
    _carve_rect(g, 16, 7, 18, 8)    # Phong Chi Huy -> Phong Dieu Khien (Dai hanh lang bac-nam)
    _carve_rect(g, 16, 15, 17, 16)  # Xuat phat -> Phong Dieu Khien
    _carve_rect(g, 20, 17, 21, 18)  # Xuat phat -> Trung Tam Lien Lac
    _carve_rect(g, 25, 4, 25, 5)    # Phong Chi Huy -> Phong Du Lieu Toi Mat (Cua thuong)
    _carve_rect(g, 22, 10, 24, 11)  # Phong Dieu Khien -> Khu Giai Cuu Cuoi Cung (Cua khoa lien lac!)

    # Tau con thoi trong Nha Chua Tau + ban holo Phong Chi Huy + tram du lieu
    for c, r in [(5, 8), (6, 8), (5, 9), (6, 9), (5, 10), (6, 10), (18, 4), (19, 4), (17, 11), (28, 4)]:
        g[r][c] = "O"

    doors = [
        {
            "id": "m3_hangar_door",
            "name": "Cửa Nhà Chứa Tàu",
            "tiles": [(11, 4), (11, 5)],
            "locked": False,
            "requires_item": None,
            "requires_repair": False,
        },
        {
            "id": "m3_secret_door",
            "name": "Cửa Phòng Dữ Liệu Tối Mật",
            "tiles": [(25, 4), (25, 5)],
            "locked": False,
            "requires_item": None,
            "requires_repair": False,
        },
        {
            "id": "cmd_final_door",
            "name": "Cửa Khu Giải Cứu Cuối Cùng",
            "tiles": [(24, 10), (24, 11)],
            "locked": False,
            "requires_item": None,
            "requires_repair": False,
        },
    ]

    rooms = [
        {"name": "KHU XUẤT PHÁT", "center": _tile_center(16, 19), "color": (64, 238, 148)},
        {"name": "NHÀ CHỨA TÀU", "center": _tile_center(6, 4), "color": (56, 232, 255)},
        {"name": "PHÒNG CHỈ HUY", "center": _tile_center(18, 2), "color": (56, 232, 255)},
        {"name": "PHÒNG ĐIỀU KHIỂN", "center": _tile_center(17, 9), "color": (176, 86, 255)},
        {"name": "TRUNG TÂM LIÊN LẠC", "center": _tile_center(25, 15), "color": (255, 224, 82)},
        {"name": "PHÒNG DỮ LIỆU TỐI MẬT", "center": _tile_center(28, 2), "color": (176, 86, 255)},
        {"name": "KHU GIẢI CỨU CUỐI", "center": _tile_center(27, 8), "color": (255, 210, 78)},
    ]

    # 13 Alien Tank & Runner (Man 3: 12-15 quai + Boss cu Overlord)
    spawns_monsters = [
        ("alien_tank", _tile_center(4, 14)),
        ("alien_tank", _tile_center(15, 5)),
        ("alien_tank", _tile_center(27, 17)),
        ("alien_tank", _tile_center(8, 7)),
        ("alien_tank", _tile_center(19, 11)),
        ("alien_tank", _tile_center(22, 4)),
        ("alien_tank", _tile_center(5, 16)),
        ("alien_tank", _tile_center(14, 12)),
        ("alien_tank", _tile_center(24, 16)),
        ("alien_tank", _tile_center(28, 5)),
        ("alien_tank", _tile_center(8, 12)),
        ("alien_tank", _tile_center(20, 5)),
        ("alien_tank", _tile_center(16, 10)),
    ]

    map_items = [
        {"id": "m3_comm", "item_id": "communication_device", "pos": _tile_center(22, 3), "room": "Phòng Chỉ Huy"},
        {"id": "m3_nav", "item_id": "navigation_chip", "pos": _tile_center(3, 5), "room": "Nhà Chứa Tàu"},
        {"id": "m3_med", "item_id": "medical_kit", "pos": _tile_center(29, 3), "room": "Phòng Dữ Liệu Tối Mật"},
    ]

    terminals = [
        {
            "id": "comms_array",
            "name": "TRẠM KHÔI PHỤC HỆ THỐNG LIÊN LẠC",
            "pos": _tile_center(25, 17),
            "room": "Trung Tâm Liên Lạc",
            "requires_items": {"communication_device": 1, "navigation_chip": 1},
            "duration_ms": 2000,
            "completed": False,
            "progress_ms": 0,
            "unlocks_door": "cmd_final_door",
        }
    ]

    crew_pods = [
        {
            "crew_id": "scientist",
            "pos": _tile_center(28, 10),
            "room": "Khu Giải Cứu Cuối",
            "requires_door_open": None,
            "requires_repair": False,
        }
    ]

    return {
        "id": 3,
        "code": "MÀN 3",
        "name": "ALIEN FORTRESS",
        "vn_name": "PHÁO ĐÀI ALIEN",
        "theme": "cmd",
        "bgm_key": "stage3",
        "grid": g,
        "spawn": _tile_center(16, 19),
        "rooms": rooms,
        "doors": doors,
        "monsters": spawns_monsters,
        "items": map_items,
        "terminals": terminals,
        "crew_pods": crew_pods,
        "objectives": EASY_MODE_CONFIG["map_objectives"][3],
        "briefing": "MÀN 3 – PHÁO ĐÀI ALIEN: Hạ 13 quái, cắt đứt cổng NOVA, giải cứu Vanguard Lyra và hạ Alien Overlord.",
    }


def _build_map_4_data():
    """MAP 4 – SHADOW CITADEL (3500x5000): Ban do rong thong thoang, KHONG vat can, nhan vat ben TRAI, quai tu PHAI sang TRAI."""
    g = _empty_grid()
    _carve_rect(g, 1, 1, MAP_COLS - 2, MAP_ROWS - 2)
    return {
        "id": 4,
        "code": "MÀN 4",
        "name": "SHADOW REALM",
        "vn_name": "LÃNH ĐỊA HẮC ẢNH",
        "theme": "cmd",
        "bgm_key": "boss",
        "grid": g,
        "spawn": _tile_center(3, 10),
        "rooms": [
            {"name": "CỬA NGÕ HẮC ẢNH", "center": _tile_center(6, 10), "color": (56, 232, 255)},
            {"name": "LÃNH ĐỊA HẮC ẢNH", "center": _tile_center(16, 10), "color": (196, 86, 255)},
            {"name": "ĐÀI TRIỆU HỒI BÓNG TỐI", "center": _tile_center(27, 10), "color": (255, 86, 168)},
        ],
        "doors": [],
        "monsters": [
            ("alien_runner", _tile_center(26, 5)),
            ("alien_ranged", _tile_center(28, 8)),
            ("alien_runner", _tile_center(27, 10)),
            ("alien_ranged", _tile_center(28, 12)),
            ("alien_runner", _tile_center(26, 15)),
            ("alien_runner", _tile_center(29, 17)),
        ],
        "items": [
            {"id": "m4_cell", "item_id": "energy_cell", "pos": _tile_center(14, 10), "room": "Lãnh Địa Hắc Ảnh"},
            {"id": "m4_med1", "item_id": "medical_kit", "pos": _tile_center(10, 14), "room": "Cửa Ngõ Hắc Ảnh"},
        ],
        "terminals": [],
        "crew_pods": [],
        "objectives": EASY_MODE_CONFIG["map_objectives"][4],
        "briefing": "MÀN 4 – LÃNH ĐỊA HẮC ẢNH: Hạ HẮC ẢNH THỐNG LĨNH (30.000 HP) bằng Phân Thân Thiên Lôi!",
    }


def _build_map_5_data():
    """MAP 5 – VƯƠNG QUỐC HƯ VÔ (4000x6000): Ban do rong nhat, thong thoang, KHONG vat can, nhan vat ben TRAI, quai tu PHAI sang TRAI."""
    g = _empty_grid()
    _carve_rect(g, 1, 1, MAP_COLS - 2, MAP_ROWS - 2)
    return {
        "id": 5,
        "code": "MÀN 5",
        "name": "VOID KINGDOM",
        "vn_name": "VƯƠNG QUỐC HƯ VÔ",
        "theme": "cmd",
        "bgm_key": "boss",
        "grid": g,
        "spawn": _tile_center(3, 10),
        "rooms": [
            {"name": "BIÊN GIỚI KHÔNG GIAN", "center": _tile_center(6, 10), "color": (56, 232, 255)},
            {"name": "VƯƠNG QUỐC HƯ VÔ", "center": _tile_center(16, 10), "color": (112, 168, 255)},
            {"name": "NGAI VÀNG VƯƠNG CHỦ", "center": _tile_center(27, 10), "color": (196, 108, 255)},
        ],
        "doors": [],
        "monsters": [
            ("alien_tank", _tile_center(27, 5)),
            ("alien_tank", _tile_center(28, 9)),
            ("alien_tank", _tile_center(28, 12)),
            ("alien_tank", _tile_center(27, 16)),
        ],
        "items": [
            {"id": "m5_nav", "item_id": "navigation_chip", "pos": _tile_center(14, 10), "room": "Vương Quốc Hư Vô"},
            {"id": "m5_med", "item_id": "medical_kit", "pos": _tile_center(10, 6), "room": "Biên Giới Không Gian"},
        ],
        "terminals": [],
        "crew_pods": [],
        "objectives": EASY_MODE_CONFIG["map_objectives"][5],
        "briefing": "MÀN 5 – VƯƠNG QUỐC HƯ VÔ: Hạ VƯƠNG CHỦ HƯ KHÔNG (50.000 HP) bằng Vô Lượng Không Xứ!",
    }


def _build_map_6_data():
    """MAP 6 – PHÒNG HUẤN LUYỆN ĐỘC LẬP (2500x3500): Khong quai tan cong, khong buff, khong vat pham roi."""
    g = _empty_grid()
    _carve_rect(g, 3, 2, 28, 19)
    return {
        "id": 6,
        "code": "MÀN 6",
        "name": "TRAINING ARENA",
        "vn_name": "PHÒNG HUẤN LUYỆN ĐỘC LẬP",
        "theme": "lab",
        "bgm_key": "stage1",
        "grid": g,
        "spawn": _tile_center(15, 16),
        "rooms": [
            {"name": "ĐẤU TRƯỜNG MÔ PHỎNG AEGIS", "center": _tile_center(15, 10), "color": (64, 238, 178)},
            {"name": "HÌNH NỘM BOSS HUẤN LUYỆN", "center": _tile_center(15, 6), "color": (255, 210, 78)},
        ],
        "doors": [],
        "monsters": [],
        "items": [],
        "terminals": [],
        "crew_pods": [],
        "objectives": EASY_MODE_CONFIG["map_objectives"][6],
        "briefing": "PHÒNG HUẤN LUYỆN ĐỘC LẬP: Không quái tấn công, không Buff, không rơi đồ, thử 5 kỹ năng tự do.",
    }


MAP_BUILDERS = {
    1: _build_map_1_data,
    2: _build_map_2_data,
    3: _build_map_3_data,
    4: _build_map_4_data,
    5: _build_map_5_data,
    6: _build_map_6_data,
}

MAP_META = {
    1: {
        "name": "FALLEN CITY",
        "vn_name": "THÀNH PHỐ SỤP ĐỔ",
        "summary": "2000x3000 • 9 Quái • Commander Sera • Boss Commander",
        "accent": (56, 232, 255),
    },
    2: {
        "name": "TOXIC PLANET",
        "vn_name": "HÀNH TINH NHIỄM ĐỘC",
        "summary": "2500x4000 • 11 Quái • Dr. Veyra & Ren • Mutant King",
        "accent": (64, 238, 148),
    },
    3: {
        "name": "ALIEN FORTRESS",
        "vn_name": "PHÁO ĐÀI ALIEN",
        "summary": "3000x4500 • 13 Quái • Vanguard Lyra • Boss Overlord",
        "accent": (176, 86, 255),
    },
    4: {
        "name": "SHADOW REALM",
        "vn_name": "LÃNH ĐỊA HẮC ẢNH",
        "summary": "3500x5000 • 6 Quái • HẮC ẢNH THỐNG LĨNH (30.000 HP)",
        "accent": (212, 86, 255),
    },
    5: {
        "name": "VOID KINGDOM",
        "vn_name": "VƯƠNG QUỐC HƯ VÔ",
        "summary": "4000x6000 • 4 Quái • VƯƠNG CHỦ HƯ KHÔNG (50.000 HP)",
        "accent": (112, 168, 255),
    },
    6: {
        "name": "TRAINING ARENA",
        "vn_name": "PHÒNG HUẤN LUYỆN ĐỘC LẬP",
        "summary": "2500x3500 • Không quái, không Buff • Thử 5 kỹ năng",
        "accent": (64, 238, 178),
    },
}


class StationMap:
    """Ban do tram khong gian thuc te co va cham tuong/vat can/cua khoa & kiem tra duong nhin."""

    def __init__(self, map_id):
        mid = max(1, min(6, int(map_id)))
        data = MAP_BUILDERS[mid]()
        self.id = data["id"]
        self.code = data["code"]
        self.name = data["name"]
        self.vn_name = data["vn_name"]
        self.theme = data["theme"]
        self.bgm_key = data["bgm_key"]
        self.grid = data["grid"]

        # Mo rong kich thuoc ban do theo dung yeu cau tung man (2000x3000 -> 4000x6000)
        self.world_w, self.world_h = MAP_DIMENSIONS.get(mid, (WORLD_W, WORLD_H))
        self.tile_w = self.world_w / float(MAP_COLS)
        self.tile_h = self.world_h / float(MAP_ROWS)
        sx_scale = self.world_w / float(WORLD_W)
        sy_scale = self.world_h / float(WORLD_H)

        def _scale_pt(pt):
            return (int(round(pt[0] * sx_scale)), int(round(pt[1] * sy_scale)))

        self.spawn = _scale_pt(data["spawn"])
        self.rooms = [dict(r, center=_scale_pt(r["center"])) for r in data["rooms"]]
        self.doors = [dict(d, tiles=list(d["tiles"])) for d in data["doors"]]
        self.initial_monsters = [(mt, _scale_pt(pos)) for mt, pos in data["monsters"]]
        self.initial_items = [dict(it, pos=_scale_pt(it["pos"])) for it in data["items"]]
        self.terminals = [dict(t, pos=_scale_pt(t["pos"]), requires_items=dict(t["requires_items"])) for t in data["terminals"]]
        self.crew_pods = [
            dict(
                cp,
                pos=_scale_pt(cp["pos"]),
                duration_ms=float(cp.get("duration_ms", EASY_MODE_CONFIG.get("rescue_duration_ms", 1500))),
                progress_ms=0.0,
                rescuing=False,
                rescued=False,
            )
            for cp in data["crew_pods"]
        ]
        self.objectives = {
            "kills": dict(data["objectives"].get("kills", {})),
            "items": dict(data["objectives"].get("items", {})),
            "repairs": list(data["objectives"].get("repairs", [])),
            "rescue": list(data["objectives"].get("rescue", [])),
            "boss": data["objectives"].get("boss"),
        }
        self.briefing = data["briefing"]

        self.wall_rects = []
        self.obstacle_rects = []
        self.prop_obstacles = []
        self._solid_rects_cache = None
        self._solid_lock_sig = None
        self._build_static_colliders()

    def _scaled_tile_rect(self, col, row):
        x0 = int(round(col * self.tile_w))
        y0 = int(round(row * self.tile_h))
        x1 = int(round((col + 1) * self.tile_w))
        y1 = int(round((row + 1) * self.tile_h))
        return pygame.Rect(x0, y0, max(1, x1 - x0), max(1, y1 - y0))

    def _build_static_colliders(self):
        self.wall_rects.clear()
        self.obstacle_rects.clear()
        self.prop_obstacles.clear()
        stage_kinds = {
            1: [("metal_pillar", "metal", 26), ("military_crate", "metal", 18), ("nova_cabinet", "metal", 24), ("ruined_block", "concrete", 20)],
            2: [("toxic_crystal", "alien", 26), ("alien_hive", "alien", 22), ("bio_pod", "alien", 24), ("rock_pile", "concrete", 16)],
            3: [("energy_conduit", "alien", 24), ("alien_device", "alien", 26), ("tech_barrier", "metal", 20), ("bio_chamber", "alien", 28)],
            4: [("void_pillar", "alien", 30), ("shadow_monolith", "alien", 28), ("energy_fence", "metal", 22), ("dark_ruins", "concrete", 20)],
            5: [("void_core", "alien", 28), ("floating_meteor", "concrete", 22), ("cosmic_monolith", "alien", 30), ("warp_barrier", "metal", 22)],
            6: [("aegis_pillar", "metal", 26), ("holo_console", "metal", 22), ("tech_barrier", "metal", 20), ("target_block", "metal", 24)],
        }
        kinds = stage_kinds.get(self.id, stage_kinds[1])
        idx = 0
        for r in range(MAP_ROWS):
            for c in range(MAP_COLS):
                ch = self.grid[r][c]
                if ch == "#":
                    self.wall_rects.append(self._scaled_tile_rect(c, r))
                elif ch == "O":
                    orect = self._scaled_tile_rect(c, r).inflate(-8, -8)
                    self.obstacle_rects.append(orect)
                    kind, mat, top_h = kinds[idx % len(kinds)]
                    idx += 1
                    self.prop_obstacles.append(
                        {
                            "rect": orect,
                            "kind": kind,
                            "material": mat,
                            "top_h": top_h,
                        }
                    )

    def get_locked_door_rects(self):
        rects = []
        for door in self.doors:
            if door["locked"]:
                for c, r in door["tiles"]:
                    rects.append(self._scaled_tile_rect(c, r))
        return rects

    def get_all_solid_rects(self):
        lock_sig = tuple(bool(d["locked"]) for d in self.doors)
        if self._solid_rects_cache is None or lock_sig != self._solid_lock_sig:
            self._solid_lock_sig = lock_sig
            self._solid_rects_cache = self.wall_rects + self.obstacle_rects + self.get_locked_door_rects()
        return self._solid_rects_cache

    def get_door_by_id(self, door_id):
        for door in self.doors:
            if door["id"] == door_id:
                return door
        return None

    def get_door_center(self, door):
        if not door["tiles"]:
            return self.spawn
        xs = [(c + 0.5) * self.tile_w for c, _ in door["tiles"]]
        ys = [(r + 0.5) * self.tile_h for _, r in door["tiles"]]
        return (int(sum(xs) / len(xs)), int(sum(ys) / len(ys)))

    def move_rect_with_collision(self, rect, dx, dy):
        solids = self.get_all_solid_rects()
        min_x = int(round(self.tile_w))
        min_y = int(round(self.tile_h))
        max_x = self.world_w - min_x - rect.width
        max_y = self.world_h - min_y - rect.height
        if dx != 0:
            rect.x += int(round(dx))
            rect.x = max(min_x, min(max_x, rect.x))
            for wall in solids:
                if rect.colliderect(wall):
                    if dx > 0:
                        rect.right = wall.left
                    else:
                        rect.left = wall.right
                    # Corner-assist slide along Y if barely clipping corner
                    if dy == 0:
                        if 0 < wall.bottom - rect.top <= 10:
                            rect.y += 2
                        elif 0 < rect.bottom - wall.top <= 10:
                            rect.y -= 2
        if dy != 0:
            rect.y += int(round(dy))
            rect.y = max(min_y, min(max_y, rect.y))
            for wall in solids:
                if rect.colliderect(wall):
                    if dy > 0:
                        rect.bottom = wall.top
                    else:
                        rect.top = wall.bottom
                    # Corner-assist slide along X if barely clipping corner
                    if dx == 0:
                        if 0 < wall.right - rect.left <= 10:
                            rect.x += 2
                        elif 0 < rect.right - wall.left <= 10:
                            rect.x -= 2

    def point_hits_wall(self, x, y):
        pt = pygame.Rect(int(x) - 3, int(y) - 3, 6, 6)
        for wall in self.get_all_solid_rects():
            if wall.colliderect(pt):
                return True
        return False

    def point_hit_material(self, x, y):
        """Tra ve (hit_bool, material: 'metal'|'concrete'|'alien') cho hieu ung dan va cham."""
        pt = pygame.Rect(int(x) - 3, int(y) - 3, 6, 6)
        for prop in self.prop_obstacles:
            if prop["rect"].colliderect(pt):
                return True, prop["material"]
        for door in self.get_locked_door_rects():
            if door.colliderect(pt):
                return True, "metal"
        for wall in self.wall_rects:
            if wall.colliderect(pt):
                mat = "concrete" if self.id in (1, 2) else ("alien" if self.id in (3, 4, 5) else "metal")
                return True, mat
        return False, None

    def has_line_of_sight(self, p1, p2):
        solids = self.get_all_solid_rects()
        for wall in solids:
            if wall.clipline(p1, p2):
                return False
        return True
