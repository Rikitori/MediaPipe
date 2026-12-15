import pygame

# Bo cuc 16:9 2 khu vuc chuan:
# [MAN HINH CHINH: 1108px (~81.5%)] | [BANG PHU DUY NHAT BEN PHAI: 252px (~18.5%)]
WIDTH, HEIGHT = 1360, 760
LEFT_PANEL_W = 0
RIGHT_PANEL_W = 252
PLAY_VIEWPORT = pygame.Rect(0, 0, WIDTH - RIGHT_PANEL_W, HEIGHT)
LEFT_PANEL_RECT = pygame.Rect(0, 0, 252, HEIGHT)
RIGHT_PANEL_RECT = pygame.Rect(WIDTH - RIGHT_PANEL_W, 0, RIGHT_PANEL_W, HEIGHT)

# 4 Tab cua Bang Phu Ben Phai (MINIMAP / MISSION / ITEMS / CREW)
_TAB_W = (RIGHT_PANEL_W - 20) // 4
RIGHT_TAB_RECTS = {
    "minimap": pygame.Rect(RIGHT_PANEL_RECT.x + 10 + 0 * _TAB_W, 12, _TAB_W - 2, 30),
    "mission": pygame.Rect(RIGHT_PANEL_RECT.x + 10 + 1 * _TAB_W, 12, _TAB_W - 2, 30),
    "items": pygame.Rect(RIGHT_PANEL_RECT.x + 10 + 2 * _TAB_W, 12, _TAB_W - 2, 30),
    "crew": pygame.Rect(RIGHT_PANEL_RECT.x + 10 + 3 * _TAB_W, 12, _TAB_W - 2, 30),
}

FPS = 60
WINDOW_TITLE = "ALIEN HUNTER – ABANDONED SPACE STATION"

# ====================================================================
# CAU HINH EASY MODE TAP TRUNG TAI MOT NOI (DE DIEU CHINH SAU NAY)
# ====================================================================
EASY_MODE_CONFIG = {
    "label": "EASY MODE",
    # 1. Kha nang song sot nguoi choi
    "player_max_hp": 150,                 # Tang tu 100 -> 150 HP
    "player_invuln_ms": 850,              # Chong bi ha qua nhanh khi bi danh
    "medkit_heal_hp": 50,                 # Medical Kit hoi 50 HP
    "medic_ally_heal_hp": 35,             # Medical Officer hoi 35 HP/luot
    "medic_ally_max_heals": 4,            # Gioi han 4 luot/man
    "medic_ally_cooldown_ms": 12000,      # Hoi 12s giua cac luot ho tro
    # 2. Giam suc manh quai vat
    "monster_damage_mult": 0.60,          # Giam 40% sat thuong moi loai quai
    "monster_speed_mult": 0.75,           # Giam 25% toc do di chuyen quai
    "monster_attack_cd_mult": 1.45,       # Giam tan suat & tang khoang nghi tan cong (+45%)
    "monster_hp_mult": {
        "alien_grunt": 0.70,              # Giam 30% HP
        "alien_ranged": 0.75,             # Giam 25% HP
        "alien_runner": 0.75,             # Giam 25% HP
        "alien_tank": 0.80,               # Giam 20% HP
    },
    "max_active_monsters": {1: 3, 2: 6, 3: 6},  # Giam so quai xuat hien cung luc, du nhip cho Man 2-3 (50 quai)
    "monster_spawn_rest_ms": 2200,              # Co thoi gian nghi giua cac dot quai
    "monster_min_spawn_dist": 260.0,            # Khong bao gio tao quai ngay sat nguoi choi
    # 3. Tang kha nang tan cong nguoi choi (+30% toc do ban Plasma)
    "fire_delay_ms": 200,                 # Giam tu 260ms -> 200ms (+30% toc do ban)
    "normal_shot_damage": 24.0,
    # 4. Ho tro tim & nhat vat pham + Giai cuu phi hanh doan + AI Scanner nhanh hon
    "pickup_radius": 132.0,               # Pham vi thu thap vat pham (5 ngon tay trai)
    "prompt_radius": 148.0,               # Hien thi thong bao som khi gan vat pham / phi hanh doan
    "rescue_radius": 118.0,               # Pham vi giai cuu phi hanh doan (2 ngon tay trai)
    "rescue_duration_ms": 1500,           # Thoi gian giu cu chi 2 ngon tay trai de giai cuu
    "scanner_interval_ms": 160,           # AI Scanner phan hoi nhanh hon
    "scanner_score_threshold": 0.45,      # De nhan dien vat the that hon, van khong cap ao
    "scanner_cooldown_ms": 3500,          # Cooldown chong cong lap hop ly
    # 5. Nhiem vu 6 man choi (Man 1-3 giu quai & Boss cu, Man 4-5 Boss moi 30k/50k HP, Man 6 Phong huan luyen)
    "map_objectives": {
        1: {
            "kills": {"alien_grunt": 9},
            "items": {"access_card": 1, "data_module": 1},
            "repairs": [],
            "rescue": ["security_officer"],
            "boss": "commander",
        },
        2: {
            "kills": {"alien_runner": 50},
            "items": {"energy_cell": 1, "repair_component": 1},
            "repairs": ["power_grid"],
            "rescue": ["engineer", "medical_officer"],
            "boss": "mutant_king",
        },
        3: {
            "kills": {"alien_tank": 50},
            "items": {"communication_device": 1, "navigation_chip": 1},
            "repairs": ["comms_array"],
            "rescue": ["scientist"],
            "boss": "overlord",
        },
        4: {
            "kills": {"alien_runner": 4, "alien_ranged": 2},
            "items": {"energy_cell": 1},
            "repairs": [],
            "rescue": [],
            "boss": "shadow_overlord",
        },
        5: {
            "kills": {"alien_tank": 4},
            "items": {"navigation_chip": 1},
            "repairs": [],
            "rescue": [],
            "boss": "void_emperor",
        },
        6: {
            "kills": {},
            "items": {},
            "repairs": [],
            "rescue": [],
            "boss": "training_dummy",
        },
    },
}

# Kich thuoc ban do mo rong theo tung man (giu nguyen kich thuoc cua so 1360x760)
MAP_DIMENSIONS = {
    1: (2000, 3000),
    2: (2500, 4000),
    3: (3000, 4500),
    4: (3500, 5000),
    5: (4000, 6000),
    6: (2500, 3500),
}

# Thong so 5 ky nang nhan vat (Skill 1-5)
SKILL_CONFIG = {
    1: {"name": "BÃO ĐẠN", "cooldown_ms": 1400, "duration_ms": 900, "damage": 38.0, "gesture": "Tay phải 1 ngón"},
    2: {"name": "KHIÊN NĂNG LƯỢNG", "cooldown_ms": 8000, "duration_ms": 4500, "shield_hp": 140.0, "gesture": "Tay phải 2 ngón"},
    3: {"name": "TÊN LỬA TRUY ĐUỔI", "cooldown_ms": 5000, "duration_ms": 2200, "damage": 180.0, "gesture": "Tay phải 3 ngón"},
    4: {"name": "PHÂN THÂN THIÊN LÔI", "cooldown_ms": 15000, "duration_ms": 5000, "seal_hold_ms": 700, "clones": 3, "gesture": "2 tay 1 ngón / Phím [4]"},
    5: {"name": "VÔ LƯỢNG KHÔNG XỨ", "cooldown_ms": 30000, "duration_ms": 5000, "seal_hold_ms": 800, "damage_per_tick": 220.0, "gesture": "2 tay 2 ngón / Phím [5]"},
    6: {"name": "MA ĐIỆN HUYẾT NGỤC", "cooldown_ms": 37500, "duration_ms": 5000, "damage_per_tick": 165.0, "radius": 440.0, "gesture": "2 tay 3 ngón / Phím [6]"},
    7: {"name": "ORBITAL ANNIHILATION", "cooldown_ms": 40000, "duration_ms": 5000, "damage": 1150.0, "radius": 960.0, "gesture": "2 tay nắm đấm / Phím [7]"},
}

NO_HAND_AUTO_PAUSE_MS = 3000

# Cau hinh do nhay & toc do di chuyen MediaPipe (pixel / giay, chay theo delta time on dinh moi FPS)
HAND_MOVE_DEADZONE = 0.08
HAND_MOVE_SMOOTHING = 0.42
HAND_MOVE_SENSITIVITY = 1.15
PLAYER_MOVE_SPEED = 450.0
PLAYER_MAX_HP = EASY_MODE_CONFIG["player_max_hp"]
NORMAL_SHOT_DAMAGE = EASY_MODE_CONFIG["normal_shot_damage"]
NORMAL_FIRE_DELAY_MS = EASY_MODE_CONFIG["fire_delay_ms"]
MAX_PLAYER_BULLETS = 28
MAX_ENEMY_BULLETS = 24
MAX_PARTICLES = 54
MAX_PARTICLES_LOW_FX = 20

# Khung webcam MediaPipe + Bang theo doi hai tay doc lap gon gang o goc duoi khu vuc gameplay (khong che khuat)
WEBCAM_SIZE = (160, 120)
WEBCAM_CARD_SIZE = (328, 154)
WEBCAM_CORNER_ORDER = ["play_bottom_right", "play_bottom_left", "hidden"]
WEBCAM_POSITIONS = {
    "play_bottom_right": (PLAY_VIEWPORT.right - WEBCAM_CARD_SIZE[0] - 8, PLAY_VIEWPORT.bottom - WEBCAM_CARD_SIZE[1] - 8),
    "play_bottom_left": (PLAY_VIEWPORT.left + 8, PLAY_VIEWPORT.bottom - WEBCAM_CARD_SIZE[1] - 8),
    "hidden": None,
}

# Bang mau Sci-Fi Pixel Art (Bang den kim loai, Cyan, Xanh duong cong nghe, Tim neon)
WHITE = (240, 248, 255)
BLACK = (5, 8, 15)
METAL_DARK = (7, 10, 18)
PANEL = (12, 18, 32)
BLUE = (42, 152, 255)
CYAN = (56, 232, 255)
PURPLE = (176, 86, 255)
RED = (255, 64, 88)
ORANGE = (255, 156, 56)
YELLOW = (255, 224, 82)
GREEN = (64, 238, 148)
PINK = (232, 86, 210)
GOLD = (255, 210, 78)
MUTED = (138, 158, 192)

# Nut tren Man hinh chinh (thiet ke lai: Bat dau, Chon man, Nguoi choi, AI tu choi, Huong dan, Cai dat, Thanh tich, Thoat)
HOME_PLAY_BUTTON = pygame.Rect(WIDTH // 2 - 220, 316, 440, 44)
HOME_STAGE_BUTTON = pygame.Rect(WIDTH // 2 - 220, 368, 440, 44)
HOME_MODE_PLAYER_BTN = pygame.Rect(WIDTH // 2 - 220, 420, 214, 42)
HOME_MODE_AI_BTN = pygame.Rect(WIDTH // 2 + 6, 420, 214, 42)
HOME_INTRO_BUTTON = pygame.Rect(WIDTH // 2 - 220, 470, 214, 42)
HOME_SETTINGS_BUTTON = pygame.Rect(WIDTH // 2 + 6, 470, 214, 42)
HOME_ACHIEVEMENTS_BUTTON = pygame.Rect(WIDTH // 2 - 220, 520, 214, 42)
HOME_CREW_BUTTON = pygame.Rect(WIDTH // 2 + 6, 520, 214, 42)
HOME_EXIT_BUTTON = pygame.Rect(WIDTH // 2 - 140, 572, 280, 42)

# Nut am thanh & giam hieu ung goc tren phai
AUDIO_MUTE_BUTTON = pygame.Rect(WIDTH - 228, 16, 134, 32)
AUDIO_VOL_DOWN_BUTTON = pygame.Rect(WIDTH - 88, 16, 32, 32)
AUDIO_VOL_UP_BUTTON = pygame.Rect(WIDTH - 50, 16, 32, 32)
LOW_FX_BUTTON = pygame.Rect(WIDTH - 228, 54, 210, 28)

# Nut chon 6 man choi (luoi 3x2 can deu tren 1360x760)
MAP_BUTTONS = {
    1: pygame.Rect(74, 178, 384, 240),
    2: pygame.Rect(488, 178, 384, 240),
    3: pygame.Rect(902, 178, 384, 240),
    4: pygame.Rect(74, 438, 384, 240),
    5: pygame.Rect(488, 438, 384, 240),
    6: pygame.Rect(902, 438, 384, 240),
}
BACK_BUTTON = pygame.Rect(24, 22, 148, 44)

# Nut trong giao dien Huong dan & Ho so
INTRO_HOW_TO_PLAY_BTN = pygame.Rect(WIDTH // 2 - 280, 206, 560, 72)
INTRO_ITEMS_BTN = pygame.Rect(WIDTH // 2 - 280, 294, 560, 72)
INTRO_ENEMIES_BTN = pygame.Rect(WIDTH // 2 - 280, 382, 560, 72)
INTRO_STORY_BTN = pygame.Rect(WIDTH // 2 - 280, 470, 560, 66)
INTRO_BACK_BUTTON = pygame.Rect(24, 20, 148, 42)
INTRO_MENU_BUTTON = pygame.Rect(WIDTH - 172, 20, 148, 42)

# Nut Cot truyen
STORY_CONTINUE_BUTTON = pygame.Rect(WIDTH // 2 - 280, 646, 265, 52)
STORY_SKIP_BUTTON = pygame.Rect(WIDTH // 2 + 15, 646, 265, 52)

# Nut trong Sidebar Ben Trai (duoi Minimap) & Modal AI Scanner
HUD_SCANNER_BUTTON = pygame.Rect(14, 650, 248, 40)
HUD_MEDKIT_BUTTON = pygame.Rect(14, 700, 248, 40)
SCANNER_CONFIRM_BUTTON = pygame.Rect(WIDTH // 2 - 42, 536, 232, 48)
SCANNER_RETRY_BUTTON = pygame.Rect(WIDTH // 2 + 200, 536, 138, 48)
SCANNER_CLOSE_BUTTON = pygame.Rect(WIDTH // 2 + 348, 536, 114, 48)

# Nut man hinh MISSION COMPLETED, PAUSE, VICTORY & GAME OVER (CHOI LAI / TIEP TUC / VE MENU)
MISSION_REPLAY_BUTTON = pygame.Rect(WIDTH // 2 - 330, 624, 210, 52)
MISSION_CONTINUE_BUTTON = pygame.Rect(WIDTH // 2 - 105, 624, 235, 52)
MISSION_HOME_BUTTON = pygame.Rect(WIDTH // 2 + 145, 624, 185, 52)

PAUSE_RESUME_BUTTON = pygame.Rect(WIDTH // 2 - 170, 328, 340, 46)
PAUSE_REPLAY_BUTTON = pygame.Rect(WIDTH // 2 - 170, 384, 340, 46)
PAUSE_STAGE_SELECT_BUTTON = pygame.Rect(WIDTH // 2 - 170, 440, 340, 46)
PAUSE_HOME_BUTTON = pygame.Rect(WIDTH // 2 - 170, 496, 340, 46)

# Nut trong Phong Huan Luyen (Man 6)
TRAIN_RESET_HP_BUTTON = pygame.Rect(PLAY_VIEWPORT.x + 14, 60, 165, 34)
TRAIN_RESET_CD_BUTTON = pygame.Rect(PLAY_VIEWPORT.x + 188, 60, 185, 34)

_TR_X = RIGHT_PANEL_RECT.x + 10
TRAIN_SKILL_RECTS = {
    sid: pygame.Rect(_TR_X + (sid % 4) * 59, 46 + (sid // 4) * 62, 55, 56)
    for sid in range(8)
}
TRAIN_USE_SKILL_BUTTON = pygame.Rect(_TR_X, 320, 232, 38)
TRAIN_TOGGLE_CD_BUTTON = pygame.Rect(_TR_X, 370, 112, 34)
TRAIN_TOGGLE_RES_BUTTON = pygame.Rect(_TR_X + 120, 370, 112, 34)
TRAIN_TOGGLE_GOD_BUTTON = pygame.Rect(_TR_X, 410, 112, 34)
TRAIN_TOGGLE_AOE_BUTTON = pygame.Rect(_TR_X + 120, 410, 112, 34)
TRAIN_SPAWN_ALIEN_BUTTON = pygame.Rect(_TR_X, 454, 112, 34)
TRAIN_SPAWN_BOSS_BUTTON = pygame.Rect(_TR_X + 120, 454, 112, 34)
TRAIN_RESPAWN_BUTTON = pygame.Rect(_TR_X, 494, 112, 34)
TRAIN_CLEAR_TARGETS_BUTTON = pygame.Rect(_TR_X + 120, 494, 112, 34)
TRAIN_RESET_ROOM_BUTTON = pygame.Rect(_TR_X, 538, 232, 36)

TRAINING_SKILL_META = {
    0: {"name": "PLASMA ATTACK", "cat": "Đòn cơ bản", "desc": "Bắn tia năng lượng Plasma về phía mục tiêu.", "dmg": "24", "range": "440 px"},
    1: {"name": "BÃO ĐẠN", "cat": "Thường 1", "desc": "Bắn loạt đạn Plasma đa hướng cực nhanh.", "dmg": "38 x5", "range": "520 px"},
    2: {"name": "KHIÊN NĂNG LƯỢNG", "cat": "Thường 2", "desc": "Tạo lá chắn bảo vệ hấp thụ sát thương.", "dmg": "Khiên 140", "range": "Bản thân"},
    3: {"name": "TÊN LỬA TRUY ĐUỔI", "cat": "Thường 3", "desc": "Phóng 3 tên lửa tự động truy đuổi mục tiêu.", "dmg": "180 x3", "range": "Toàn đấu trường"},
    4: {"name": "PHÂN THÂN THIÊN LÔI", "cat": "Đặc biệt 1", "desc": "Triệu hồi 3 phân thân sét tấn công liên hoàn.", "dmg": "34 / phát", "range": "380 px"},
    5: {"name": "VÔ LƯỢNG KHÔNG XỨ", "cat": "Đặc biệt 2", "desc": "Khống chế Boss & gây sát thương theo nhịp.", "dmg": "220 / nhịp", "range": "Toàn vùng"},
    6: {"name": "MA ĐIỆN HUYẾT NGỤC", "cat": "Đặc biệt 3", "desc": "Lãnh địa trảm kích đỏ đen liên tục.", "dmg": "165 / nhịp", "range": "440 px"},
    7: {"name": "ORBITAL ANNIHILATION", "cat": "Đặc biệt 4", "desc": "Tự khóa Alien đang tấn công & bắn tia plasma quỹ đạo.", "dmg": "1150", "range": "960 px"},
}

VICTORY_REPLAY_BUTTON = pygame.Rect(WIDTH // 2 - 340, 580, 215, 54)
VICTORY_STAGE_BUTTON = pygame.Rect(WIDTH // 2 - 110, 580, 220, 54)
VICTORY_HOME_BUTTON = pygame.Rect(WIDTH // 2 + 125, 580, 215, 54)

GAME_OVER_RETRY_BUTTON = pygame.Rect(WIDTH // 2 - 220, 444, 204, 54)
GAME_OVER_MENU_BUTTON = pygame.Rect(WIDTH // 2 + 16, 444, 204, 54)
