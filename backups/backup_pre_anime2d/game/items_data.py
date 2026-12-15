"""
Du lieu chuan cho ALIEN HUNTER - ABANDONED SPACE STATION:
- 3 loai quai vat duy nhat: ALIEN GRUNT, ALIEN RUNNER, ALIEN TANK
- 7 vat pham nhiem vu (gan voi cac lop COCO thuc te cua EfficientDet-Lite0)
- 4 nhan vat phi hanh doan ho tro co chuc nang thuc te
"""

from game.config import BLUE, CYAN, EASY_MODE_CONFIG, GOLD, GREEN, ORANGE, PINK, PURPLE, RED, WHITE, YELLOW


def _scaled_monster(base_hp, base_speed, base_dmg, base_cd, mtype, base_shot_cd=None, base_bullet_dmg=None):
    hp_m = EASY_MODE_CONFIG["monster_hp_mult"][mtype]
    spd_m = EASY_MODE_CONFIG["monster_speed_mult"]
    dmg_m = EASY_MODE_CONFIG["monster_damage_mult"]
    cd_m = EASY_MODE_CONFIG["monster_attack_cd_mult"]
    out = {
        "hp": float(round(base_hp * hp_m)),
        "speed": round(base_speed * spd_m, 2),
        "damage": max(1, int(round(base_dmg * dmg_m))),
        "attack_cooldown_ms": int(round(base_cd * cd_m)),
    }
    if base_shot_cd is not None:
        out["shot_interval_ms"] = int(round(base_shot_cd * cd_m))
    if base_bullet_dmg is not None:
        out["bullet_damage"] = max(1, int(round(base_bullet_dmg * dmg_m)))
    return out


# ====================================================================
# 1. DUNG 3 LOAI QUAI VAT (AP DUNG THONG SO TU EASY_MODE_CONFIG)
# ====================================================================
_G = _scaled_monster(60.0, 2.1, 8, 1150, "alien_grunt")
_R = _scaled_monster(95.0, 3.55, 12, 820, "alien_runner")
_T = _scaled_monster(260.0, 1.35, 20, 1450, "alien_tank", base_shot_cd=2100, base_bullet_dmg=15)

MONSTER_SPECS = {
    "alien_grunt": {
        "id": "alien_grunt",
        "name": "ALIEN GRUNT",
        "vn_name": "Quái Thường",
        "desc": "Quái vật cơ bản kích thước trung bình, máu thấp, di chuyển và tấn công theo nhóm.",
        "hp": _G["hp"],
        "speed": _G["speed"],
        "damage": _G["damage"],
        "attack_range": 46,
        "aggro_range": 300,
        "attack_cooldown_ms": _G["attack_cooldown_ms"],
        "can_shoot": False,
        "rect_size": (42, 42),
        "color": GREEN,
        "sprite_key": "st_alien_grunt",
        "anim_prefix": "st_alien_grunt",
    },
    "alien_runner": {
        "id": "alien_runner",
        "name": "ALIEN RUNNER",
        "vn_name": "Quái Nhanh",
        "desc": "Tốc độ di chuyển nhanh hơn Grunt, chủ động tiếp cận người chơi theo nhóm.",
        "hp": _R["hp"],
        "speed": _R["speed"],
        "damage": _R["damage"],
        "attack_range": 48,
        "aggro_range": 380,
        "attack_cooldown_ms": _R["attack_cooldown_ms"],
        "can_shoot": False,
        "rect_size": (44, 44),
        "color": PURPLE,
        "sprite_key": "st_alien_runner",
        "anim_prefix": "st_alien_runner",
    },
    "alien_tank": {
        "id": "alien_tank",
        "name": "ALIEN TANK",
        "vn_name": "Quái Giáp Dày",
        "desc": "Thân hình lớn bọc giáp dày, di chuyển chậm, máu cao, tấn công tầm gần và bắn năng lượng.",
        "hp": _T["hp"],
        "speed": _T["speed"],
        "damage": _T["damage"],
        "attack_range": 58,
        "aggro_range": 350,
        "attack_cooldown_ms": _T["attack_cooldown_ms"],
        "can_shoot": True,
        "shot_interval_ms": _T["shot_interval_ms"],
        "bullet_speed": 4.5,
        "bullet_damage": _T["bullet_damage"],
        "rect_size": (58, 58),
        "color": ORANGE,
        "sprite_key": "st_alien_tank",
        "anim_prefix": "st_alien_tank",
    },
}


# ====================================================================
# 2. 7 VAT PHAM NHIEM VU & ANH XA LOP COCO THUC TE (PHAN V)
# (Tat ca nhan ben duoi deu thuoc bo 80 lop COCO cua efficientdet_lite0.tflite)
# ====================================================================
MISSION_ITEMS = {
    "access_card": {
        "id": "access_card",
        "name": "ACCESS CARD",
        "vn_name": "Thẻ Mở Cửa An Ninh",
        "desc": "Thẻ từ bảo mật cấp cao dùng để mở khóa các cửa an ninh bị phong tỏa.",
        "usage": "Mở Cửa An Ninh trong Khu Nghiên Cứu (Map 1)",
        "icon_key": "item_access_card",
        "color": BLUE,
        "coco_classes": ("book", "handbag", "suitcase"),
        "scan_hint": "Sách / sổ tay / túi nhỏ (book, handbag)",
    },
    "energy_cell": {
        "id": "energy_cell",
        "name": "ENERGY CELL",
        "vn_name": "Lõi Năng Lượng",
        "desc": "Tế bào năng lượng mật độ cao dùng cấp nguồn lại cho lò phản ứng.",
        "usage": "Khôi phục hệ thống điện tại Phòng Lò Phản Ứng (Map 2)",
        "icon_key": "item_energy_cell",
        "color": CYAN,
        "coco_classes": ("bottle", "cup", "wine glass"),
        "scan_hint": "Chai nước / cốc / ly (bottle, cup)",
    },
    "repair_component": {
        "id": "repair_component",
        "name": "REPAIR COMPONENT",
        "vn_name": "Linh Kiện Sửa Chữa",
        "desc": "Bộ công cụ và linh kiện cơ khí để sửa chữa bảng mạch hư hại.",
        "usage": "Sửa chữa trạm năng lượng cùng Energy Cell (Map 2)",
        "icon_key": "item_repair_component",
        "color": ORANGE,
        "coco_classes": ("scissors", "toothbrush", "fork", "spoon", "knife"),
        "scan_hint": "Kéo / thìa / dĩa / bàn chải (scissors, fork, spoon)",
    },
    "data_module": {
        "id": "data_module",
        "name": "DATA MODULE",
        "vn_name": "Mô-đun Dữ Liệu",
        "desc": "Ổ lưu trữ dữ liệu nghiên cứu sinh học và nhật ký sự cố năm 2158.",
        "usage": "Hoàn thành thu thập dữ liệu nghiên cứu (Map 1)",
        "icon_key": "item_data_module",
        "color": PURPLE,
        "coco_classes": ("laptop", "keyboard", "tv"),
        "scan_hint": "Laptop / bàn phím (laptop, keyboard)",
    },
    "medical_kit": {
        "id": "medical_kit",
        "name": "MEDICAL KIT",
        "vn_name": "Bộ Cứu Thương",
        "desc": f"Vật tư y tế khẩn cấp dùng hỗ trợ giải cứu và hồi phục {EASY_MODE_CONFIG['medkit_heal_hp']} HP khi sử dụng.",
        "usage": f"Hỗ trợ giải cứu & nhấn [M] / click để hồi {EASY_MODE_CONFIG['medkit_heal_hp']} HP",
        "icon_key": "item_medical_kit",
        "color": RED,
        "coco_classes": ("backpack", "bowl", "vase", "potted plant"),
        "scan_hint": "Ba lô / bát / cốc lớn (backpack, bowl)",
    },
    "communication_device": {
        "id": "communication_device",
        "name": "COMMUNICATION DEVICE",
        "vn_name": "Thiết Bị Liên Lạc",
        "desc": "Bộ phát sóng lượng tử tầm xa để kết nối lại với bộ chỉ huy Trái Đất.",
        "usage": "Khôi phục Trung Tâm Liên Lạc (Map 3)",
        "icon_key": "item_communication_device",
        "color": YELLOW,
        "coco_classes": ("cell phone", "remote"),
        "scan_hint": "Điện thoại / điều khiển từ xa (cell phone, remote)",
    },
    "navigation_chip": {
        "id": "navigation_chip",
        "name": "NAVIGATION CHIP",
        "vn_name": "Chip Định Vị",
        "desc": "Vi mạch dẫn đường không gian cho tàu thoát hiểm tại Nhà Chứa Tàu.",
        "usage": "Khởi động định vị & liên lạc giải cứu cuối cùng (Map 3)",
        "icon_key": "item_navigation_chip",
        "color": GREEN,
        "coco_classes": ("mouse", "clock"),
        "scan_hint": "Chuột máy tính / đồng hồ (mouse, clock)",
    },
}

MISSION_ITEM_ORDER = [
    "access_card",
    "energy_cell",
    "repair_component",
    "data_module",
    "medical_kit",
    "communication_device",
    "navigation_chip",
]

# Tra cuu nhanh COCO class -> mission_item_id
COCO_TO_MISSION_ITEM = {}
for _item_id, _spec in MISSION_ITEMS.items():
    for _cls in _spec["coco_classes"]:
        COCO_TO_MISSION_ITEM[_cls] = _item_id


# ====================================================================
# 3. 4 NHAN VAT PHI HANH DOAN HO TRO (PHAN VI)
# ====================================================================
CREW_SPECS = {
    "security_officer": {
        "id": "security_officer",
        "name": "SECURITY OFFICER",
        "vn_name": "Nhân Viên An Ninh",
        "role": "Hỗ trợ chiến đấu",
        "ability_desc": "Đi theo bảo vệ người chơi và tự động bắn đạn tấn công quái vật gần đó.",
        "icon_key": "crew_security_officer",
        "color": BLUE,
        "home_map": 1,
    },
    "medical_officer": {
        "id": "medical_officer",
        "name": "MEDICAL OFFICER",
        "vn_name": "Nhân Viên Y Tế",
        "role": "Hồi phục HP",
        "ability_desc": (
            f"Tự động hồi +{EASY_MODE_CONFIG['medic_ally_heal_hp']} HP khi máu dưới 75% (hoặc nhấn [H]), "
            f"giới hạn {EASY_MODE_CONFIG['medic_ally_max_heals']} lần / màn."
        ),
        "icon_key": "crew_medical_officer",
        "color": GREEN,
        "home_map": 2,
    },
    "engineer": {
        "id": "engineer",
        "name": "ENGINEER",
        "vn_name": "Kỹ Sư Trạm",
        "role": "Sửa chữa & Mở cửa",
        "ability_desc": "Rút ngắn 50% thời gian khôi phục điện / liên lạc và hỗ trợ mở cửa kỹ thuật.",
        "icon_key": "crew_engineer",
        "color": ORANGE,
        "home_map": 2,
    },
    "scientist": {
        "id": "scientist",
        "name": "SCIENTIST",
        "vn_name": "Nhà Khoa Học",
        "role": "Phân tích & Định vị",
        "ability_desc": "Phân tích dữ liệu nhiệm vụ, hiển thị mũi tên radar dẫn đường tới vật phẩm & buồng cứu hộ.",
        "icon_key": "crew_scientist",
        "color": CYAN,
        "home_map": 3,
    },
}

CREW_ORDER = ["security_officer", "medical_officer", "engineer", "scientist"]
