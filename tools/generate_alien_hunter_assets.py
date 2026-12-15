"""
Tao tai nguyen do hoa Pixel Art / Sci-Fi 2D (PNG nen trong suot & background)
va am thanh SFX/BGM (WAV 16-bit stereo) cho game KE SAN ALIEN (ALIEN HUNTER).
Chay 1 lan de tao day du file trong assets/alien_hunter/ va assets/audio/.
"""

import math
import os
import wave
import numpy as np
import pygame


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(BASE_DIR, "assets", "alien_hunter")
ITEM_DIR = os.path.join(IMG_DIR, "items")
SKILL_DIR = os.path.join(IMG_DIR, "skills")
BG_DIR = os.path.join(IMG_DIR, "backgrounds")
AUDIO_DIR = os.path.join(BASE_DIR, "assets", "audio")


def ensure_dirs():
    for d in (IMG_DIR, ITEM_DIR, SKILL_DIR, BG_DIR, AUDIO_DIR):
        os.makedirs(d, exist_ok=True)


def save_pixel_grid(grid, palette, scale, out_path):
    """Ve luoi pixel art ra Surface RGBA va phong to sac net (nearest-neighbor)."""
    h = len(grid)
    w = len(grid[0])
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            col = palette.get(ch)
            if col is not None:
                surf.set_at((x, y), col)
    scaled = pygame.transform.scale(surf, (w * scale, h * scale))
    pygame.image.save(scaled, out_path)


# ====================================================================
# 1. SPRITE NHAN VAT CHINH, 5 LOAI ALIEN & KHOANG CUU HO PHI HANH DOAN
# ====================================================================
def generate_characters_and_aliens():
    # --- ALIEN HUNTER (Chien binh san Alien mac giap Sci-Fi + sung Plasma) ---
    hunter_grid = [
        "........CCCC........",
        ".......CBBBB........",
        "......CBBBBBB.......",
        ".....CBBYYYYBC......",
        ".....CBYYWWYBC......",
        "......CBBBBBC.......",
        "....DDCCBBCCDD......",
        "...DBBCCCCCCBBD..CC.",
        "..DBBCCCCCCCCBBD.CW.",
        "..DBCCBBCCBBCCBDCCW.",
        "..DBCCBBWWBBCCBDCWW.",
        "..DBBCCCCCCCCBBDCW..",
        "...DDCCBBBBCCDD.CC..",
        ".....CCBBBBCC.......",
        "....CCBB..BBCC......",
        "....CBB....BBC......",
        "...DDBB....BBDD.....",
        "...DDOO....OODD.....",
        "....OYY....YYO......",
        ".....Y......Y.......",
    ]
    hunter_pal = {
        "C": (60, 235, 255, 255),
        "B": (32, 85, 168, 255),
        "D": (22, 34, 68, 255),
        "Y": (255, 225, 80, 255),
        "W": (245, 252, 255, 255),
        "O": (255, 130, 45, 255),
    }
    save_pixel_grid(hunter_grid, hunter_pal, 4, os.path.join(IMG_DIR, "alien_hunter.png"))

    # --- ALIEN THUONG (Sinh vat ngoai hanh tinh mau xanh-tim, mat do, mong vuot) ---
    normal_grid = [
        "......DDDDDD......",
        "....DDGGGGGGDD....",
        "...DGGLLLLLLGGD...",
        "..DGGLLLLLLLLGGD..",
        "..DGLRRGLLGRRLGD..",
        "..DGLWGGLLGGWLGD..",
        "...DGGGGGGGGGGD...",
        "....DDGPPPGGDD....",
        "..DDGGPPPPPPGGDD..",
        ".DGGLGPPPPPPGGLGD.",
        ".DGG.GGPPPPGG.GGD.",
        ".DG..DDGGGGDD..GD.",
        ".....DGG..GGD.....",
        "....DGG....GGD....",
        "...DGG......GGD...",
        "...DD........DD...",
    ]
    normal_pal = {
        "D": (18, 36, 26, 255),
        "G": (55, 195, 95, 255),
        "L": (125, 245, 145, 255),
        "P": (128, 52, 185, 255),
        "R": (255, 55, 70, 255),
        "W": (255, 235, 190, 255),
    }
    save_pixel_grid(normal_grid, normal_pal, 4, os.path.join(IMG_DIR, "alien_normal.png"))

    # --- ALIEN NHANH (Bo sat co canh do-cam, toc do cao) ---
    fast_grid = [
        ".DD............DD.",
        "DRRD...DDDD...DRRD",
        "DRORD.DRRRRD.DRORD",
        ".DROORRRRRRRROORD.",
        "..DRRROYYYYORRRD..",
        "...DRRRYWWYRRRD...",
        "..DRRORRRRRRORRD..",
        ".DRR.DRRRRRRD.RRD.",
        "DRD...DRRRRD...DRD",
        "DD....DRYYRD....DD",
        "......DRRRRD......",
        ".....DRD..DRD.....",
        "....DRD....DRD....",
        "...DRD......DRD...",
        "...DD........DD...",
        ".................. ",
    ]
    fast_grid = [r[:18].ljust(18, ".") for r in fast_grid]
    fast_pal = {
        "D": (48, 12, 22, 255),
        "R": (235, 52, 72, 255),
        "O": (255, 145, 45, 255),
        "Y": (255, 230, 80, 255),
        "W": (255, 250, 235, 255),
    }
    save_pixel_grid(fast_grid, fast_pal, 4, os.path.join(IMG_DIR, "alien_fast.png"))

    # --- ALIEN TANK (Quai khong lo boc giap tim-xanh, loi nang luong) ---
    tank_grid = [
        ".....DDDDDDDDDD.....",
        "...DDPPPPPPPPPPDD...",
        "..DPPVVVVVVVVVVPPD..",
        ".DPVVBBBBBBBBBBVVPD.",
        ".DPVBBCCCCCCCCBBVPD.",
        "DPPVBCRRWBBWRRCBVPDD",
        "DPPVBCRRWBBWRRCBVPPD",
        "DPPVBBBBPPPPBBBBVPPD",
        "DPPPVVPPPPPPPPVPPPD.",
        "DDPPVVPPCCCCPPVVPPDD",
        ".DPPVVPPCCCCPPVVPPD.",
        ".DDPPVVPPPPPPVVPPDD.",
        "..DDPPVVVVVVVVPPDD..",
        "...DDPPPD..DPPPDD...",
        "...DDPPD....DPPDD...",
        "....DDD......DDD....",
    ]
    tank_grid = [r[:20].ljust(20, ".") for r in tank_grid]
    tank_pal = {
        "D": (24, 14, 42, 255),
        "P": (115, 45, 175, 255),
        "V": (172, 92, 245, 255),
        "B": (44, 58, 108, 255),
        "C": (65, 230, 255, 255),
        "R": (255, 55, 85, 255),
        "W": (255, 240, 245, 255),
    }
    save_pixel_grid(tank_grid, tank_pal, 4, os.path.join(IMG_DIR, "alien_tank.png"))

    # --- ALIEN BAY (Sinh vat bay dang ca duoi plasma xanh-tim, ban xa) ---
    flyer_grid = [
        ".......DDDDDD.......",
        ".....DDCCCCCCDD.....",
        "...DDCCBBBBBBCCDD...",
        ".DDCCBBPPPPPPBBCCDD.",
        "DCCBBPPCCCCCCPPBBCCD",
        "DCBBPPRWCCCCWRPPBBCD",
        "DCBBPPCCCCCCCCPPBBCD",
        ".DDCCBBPPPPPPBBCCDD.",
        "...DDCCBBBBBBCCDD...",
        ".....DDPPCCPPDD.....",
        "....DCP..CC..PCD....",
        "...DC....CC....CD...",
        "..DC.....YY.....CD..",
        ".........YY.........",
        "....................",
        "....................",
    ]
    flyer_pal = {
        "D": (14, 24, 52, 255),
        "C": (60, 235, 255, 255),
        "B": (35, 95, 195, 255),
        "P": (185, 65, 245, 255),
        "R": (255, 60, 95, 255),
        "W": (255, 250, 255, 255),
        "Y": (255, 225, 85, 255),
    }
    save_pixel_grid(flyer_grid, flyer_pal, 4, os.path.join(IMG_DIR, "alien_flyer.png"))

    # --- ALIEN BOSS: XENO OVERLORD (Kich thuoc lon, sung nang luong, mat do ruc, loi tim-do) ---
    boss_w, boss_h = 280, 156
    boss = pygame.Surface((boss_w, boss_h), pygame.SRCALPHA)
    cx, cy = boss_w // 2, boss_h // 2

    # Canh / xuong ngoai hanh tinh doi xung
    left_wing = [(cx - 34, cy - 18), (12, 16), (6, 62), (38, 108), (cx - 46, cy + 28)]
    right_wing = [(boss_w - x, y) for x, y in left_wing]
    for poly in (left_wing, right_wing):
        pygame.draw.polygon(boss, (58, 16, 78), poly)
        pygame.draw.polygon(boss, (175, 55, 230), poly, 3)

    # Xuc tu nang luong phia duoi
    for ox in (-78, -42, 42, 78):
        pts = [
            (cx + ox, cy + 16),
            (cx + ox + (-10 if ox < 0 else 10), cy + 50),
            (cx + ox, boss_h - 10),
        ]
        pygame.draw.lines(boss, (145, 38, 195), False, pts, 9)
        pygame.draw.lines(boss, (255, 70, 110), False, pts, 3)
        pygame.draw.circle(boss, (255, 210, 90), pts[-1], 5)

    # Than giap chinh hinh dau Alien khong lo
    body_pts = [
        (cx, 8),
        (cx - 58, 22),
        (cx - 92, 58),
        (cx - 70, 106),
        (cx - 24, 134),
        (cx, 144),
        (cx + 24, 134),
        (cx + 70, 106),
        (cx + 92, 58),
        (cx + 58, 22),
    ]
    pygame.draw.polygon(boss, (36, 12, 52), body_pts)
    pygame.draw.polygon(boss, (220, 48, 92), body_pts, 4)

    # Sung / mao tren dinh dau
    for side in (-1, 1):
        horn = [(cx + side * 26, 20), (cx + side * 62, 2), (cx + side * 46, 36)]
        pygame.draw.polygon(boss, (140, 28, 72), horn)
        pygame.draw.polygon(boss, (255, 110, 130), horn, 2)

    # Loi nang luong giua nguc
    pygame.draw.circle(boss, (140, 25, 190), (cx, cy + 6), 34)
    pygame.draw.circle(boss, (255, 55, 85), (cx, cy + 6), 24)
    pygame.draw.circle(boss, (255, 225, 100), (cx, cy + 6), 12)
    pygame.draw.circle(boss, (255, 255, 255), (cx, cy + 6), 5)

    # 4 con mat do ruc ac liet
    for side in (-1, 1):
        pygame.draw.ellipse(boss, (255, 45, 65), (cx + side * 42 - 14, cy - 26, 28, 13))
        pygame.draw.ellipse(boss, (255, 235, 140), (cx + side * 42 - 6, cy - 23, 12, 7))
        pygame.draw.circle(boss, (255, 70, 90), (cx + side * 62, cy - 8), 6)
        pygame.draw.circle(boss, (255, 240, 180), (cx + side * 62, cy - 8), 2)

    # 2 ong phao Plasma ben hong Boss
    for side in (-1, 1):
        gx = cx + side * 82
        pygame.draw.rect(boss, (55, 65, 115), (gx - 10, cy + 6, 20, 36), border_radius=5)
        pygame.draw.rect(boss, (80, 235, 255), (gx - 6, cy + 32, 12, 12), border_radius=3)

    pygame.image.save(boss, os.path.join(IMG_DIR, "alien_boss.png"))

    # --- KHOANG CUU HO PHI HANH DOAN (Man 2: Giai cuu phi hanh doan) ---
    pod = pygame.Surface((48, 48), pygame.SRCALPHA)
    pygame.draw.circle(pod, (40, 230, 190, 70), (24, 24), 23)
    pygame.draw.rect(pod, (28, 62, 105), (10, 6, 28, 36), border_radius=12)
    pygame.draw.rect(pod, (70, 245, 220), (10, 6, 28, 36), 2, border_radius=12)
    # Cua kinh thay phi hanh gia ben trong
    pygame.draw.circle(pod, (120, 245, 255), (24, 21), 9)
    pygame.draw.circle(pod, (245, 252, 255), (21, 18), 3)
    # Chu thap SOS / xanh la
    pygame.draw.rect(pod, (75, 245, 135), (21, 32, 6, 8), border_radius=2)
    pygame.draw.rect(pod, (75, 245, 135), (18, 35, 12, 3), border_radius=1)
    pygame.image.save(pod, os.path.join(IMG_DIR, "crew_pod.png"))

    # --- DAN PLASMA & BOM PLASMA ---
    # Dan Plasma Shot xanh duong phat sang
    p_shot = pygame.Surface((18, 36), pygame.SRCALPHA)
    pygame.draw.ellipse(p_shot, (50, 215, 255, 135), (1, 1, 16, 34))
    pygame.draw.ellipse(p_shot, (110, 245, 255, 255), (4, 4, 10, 26))
    pygame.draw.ellipse(p_shot, (255, 255, 255, 255), (6, 8, 6, 16))
    pygame.image.save(p_shot, os.path.join(IMG_DIR, "plasma_shot.png"))

    # Qua bom Plasma Bomb (tim-xanh ruc sang)
    p_bomb = pygame.Surface((36, 36), pygame.SRCALPHA)
    pygame.draw.circle(p_bomb, (180, 60, 255, 120), (18, 18), 17)
    pygame.draw.circle(p_bomb, (95, 230, 255, 240), (18, 18), 12)
    pygame.draw.circle(p_bomb, (255, 120, 255, 255), (18, 18), 8)
    pygame.draw.circle(p_bomb, (255, 255, 255, 255), (18, 18), 4)
    pygame.image.save(p_bomb, os.path.join(IMG_DIR, "plasma_bomb_proj.png"))


# ====================================================================
# 2. BIEU TUONG 6 VAT PHAM & 5 KY NANG SCI-FI
# ====================================================================
def _icon_base(color, bg=(16, 22, 50)):
    s = pygame.Surface((56, 56), pygame.SRCALPHA)
    pygame.draw.rect(s, bg, (4, 4, 48, 48), border_radius=12)
    pygame.draw.rect(s, color, (4, 4, 48, 48), 3, border_radius=12)
    return s


def generate_items_and_skills():
    # --- 6 VAT PHAM ---
    # 1. Medkit
    s = _icon_base((65, 240, 130))
    pygame.draw.rect(s, (235, 245, 255), (12, 15, 32, 26), border_radius=5)
    pygame.draw.rect(s, (180, 200, 225), (21, 10, 14, 6), 2, border_radius=2)
    pygame.draw.rect(s, (235, 45, 65), (25, 19, 6, 18))
    pygame.draw.rect(s, (235, 45, 65), (19, 25, 18, 6))
    pygame.image.save(s, os.path.join(ITEM_DIR, "item_medkit.png"))

    # 2. Energy Cell
    s = _icon_base((70, 235, 255))
    pygame.draw.rect(s, (30, 80, 130), (18, 12, 20, 34), border_radius=4)
    pygame.draw.rect(s, (180, 240, 255), (23, 8, 10, 5), border_radius=2)
    pygame.draw.rect(s, (70, 245, 255), (21, 16, 14, 8), border_radius=2)
    pygame.draw.rect(s, (70, 245, 255), (21, 26, 14, 8), border_radius=2)
    pygame.draw.rect(s, (255, 235, 95), (21, 36, 14, 7), border_radius=2)
    pygame.image.save(s, os.path.join(ITEM_DIR, "item_energy_cell.png"))

    # 3. Damage Boost
    s = _icon_base((255, 75, 95))
    pts = [(28, 10), (42, 26), (34, 26), (38, 45), (18, 45), (22, 26), (14, 26)]
    pygame.draw.polygon(s, (255, 85, 75), pts)
    pygame.draw.polygon(s, (255, 230, 110), pts, 2)
    pygame.image.save(s, os.path.join(ITEM_DIR, "item_damage_boost.png"))

    # 4. Rapid Fire
    s = _icon_base((255, 185, 55))
    for ox in (-10, 0, 10):
        pygame.draw.rect(s, (255, 210, 65), (25 + ox, 16, 6, 26), border_radius=3)
        pygame.draw.polygon(s, (255, 250, 210), [(28 + ox, 10), (25 + ox, 18), (31 + ox, 18)])
    pygame.image.save(s, os.path.join(ITEM_DIR, "item_rapid_fire.png"))

    # 5. Shield Booster
    s = _icon_base((55, 175, 255))
    shield_pts = [(28, 10), (43, 17), (40, 35), (28, 46), (16, 35), (13, 17)]
    pygame.draw.polygon(s, (45, 155, 255), shield_pts)
    pygame.draw.polygon(s, (185, 245, 255), shield_pts, 3)
    pygame.draw.circle(s, (255, 255, 255), (28, 26), 5)
    pygame.image.save(s, os.path.join(ITEM_DIR, "item_shield_booster.png"))

    # 6. Plasma Core
    s = _icon_base((195, 85, 255))
    pygame.draw.circle(s, (150, 50, 235), (28, 28), 16)
    pygame.draw.circle(s, (95, 235, 255), (28, 28), 11, 3)
    pygame.draw.circle(s, (255, 225, 110), (28, 28), 6)
    pygame.draw.circle(s, (255, 255, 255), (28, 28), 3)
    pygame.image.save(s, os.path.join(ITEM_DIR, "item_plasma_core.png"))

    # --- 5 KY NANG ---
    # 1. Plasma Shot
    s = _icon_base((70, 240, 255))
    pygame.draw.ellipse(s, (65, 220, 255), (20, 10, 16, 36))
    pygame.draw.ellipse(s, (255, 255, 255), (24, 15, 8, 24))
    pygame.image.save(s, os.path.join(SKILL_DIR, "skill_plasma_shot.png"))

    # 2. Energy Shield
    s = _icon_base((60, 210, 255))
    pygame.draw.circle(s, (40, 140, 245, 140), (28, 28), 17)
    pygame.draw.circle(s, (110, 245, 255), (28, 28), 17, 3)
    pygame.draw.circle(s, (255, 255, 255), (28, 28), 7, 2)
    pygame.image.save(s, os.path.join(SKILL_DIR, "skill_energy_shield.png"))

    # 3. Plasma Bomb
    s = _icon_base((190, 90, 255))
    pygame.draw.circle(s, (160, 55, 235), (28, 30), 14)
    pygame.draw.circle(s, (255, 110, 175), (28, 30), 8)
    pygame.draw.line(s, (255, 225, 80), (28, 16), (34, 10), 3)
    pygame.draw.circle(s, (255, 240, 120), (35, 10), 4)
    pygame.image.save(s, os.path.join(SKILL_DIR, "skill_plasma_bomb.png"))

    # 4. Laser Storm
    s = _icon_base((255, 85, 125))
    for bx in (15, 26, 37):
        pygame.draw.rect(s, (185, 70, 255), (bx, 9, 6, 38), border_radius=2)
        pygame.draw.rect(s, (255, 245, 180), (bx + 2, 9, 2, 38))
    pygame.image.save(s, os.path.join(SKILL_DIR, "skill_laser_storm.png"))

    # 5. Emergency Recovery
    s = _icon_base((65, 240, 130))
    pygame.draw.circle(s, (30, 115, 75), (28, 28), 17)
    pygame.draw.rect(s, (110, 255, 165), (24, 15, 8, 26), border_radius=2)
    pygame.draw.rect(s, (110, 255, 165), (15, 24, 26, 8), border_radius=2)
    pygame.image.save(s, os.path.join(SKILL_DIR, "skill_emergency_recovery.png"))


# ====================================================================
# 3. 4 BACKGROUNDS SCI-FI (HOME + 3 MAN CHOI TRAM KHONG GIAN)
# ====================================================================
def generate_backgrounds():
    W, H = 1000, 700
    rng = np.random.default_rng(42)

    def make_gradient(top_rgb, bot_rgb):
        arr = np.zeros((H, W, 3), dtype=np.uint8)
        t = np.linspace(0.0, 1.0, H).reshape(H, 1, 1)
        top = np.array(top_rgb, dtype=np.float32).reshape(1, 1, 3)
        bot = np.array(bot_rgb, dtype=np.float32).reshape(1, 1, 3)
        arr[:] = np.clip(top * (1 - t) + bot * t, 0, 255).astype(np.uint8)
        surf = pygame.surfarray.make_surface(arr.swapaxes(0, 1))
        return surf

    # --- HOME: Tram nghien cuu ngoai khong gian ---
    bg0 = make_gradient((6, 9, 26), (20, 12, 42))
    for _ in range(140):
        sx, sy = int(rng.integers(0, W)), int(rng.integers(0, H))
        c = int(rng.integers(130, 255))
        pygame.draw.rect(bg0, (c, c, 255), (sx, sy, 2, 2))
    # Hanh tinh tim-xanh xa xa & duong vien tram
    pygame.draw.circle(bg0, (36, 22, 74), (820, 165), 110)
    pygame.draw.circle(bg0, (68, 42, 135), (805, 150), 96, 3)
    pygame.draw.ellipse(bg0, (70, 210, 255), (670, 145, 300, 48), 2)
    # Luoi san Sci-fi phia duoi
    for x in range(0, W, 64):
        pygame.draw.line(bg0, (24, 42, 82), (x, 520), (x, H), 1)
    for y in range(520, H, 36):
        pygame.draw.line(bg0, (24, 42, 82), (0, y), (W, y), 1)
    pygame.image.save(bg0, os.path.join(BG_DIR, "bg_home_station.png"))

    # --- MAN 1: TRAM KHONG GIAN BO HOANG (Hanh lang kim loai xanh-den + den canh bao do) ---
    bg1 = make_gradient((8, 14, 30), (14, 24, 46))
    # Thanh tuong hanh lang 2 ben
    pygame.draw.rect(bg1, (20, 32, 58), (0, 0, 56, H))
    pygame.draw.rect(bg1, (20, 32, 58), (W - 56, 0, 56, H))
    pygame.draw.line(bg1, (50, 185, 240), (56, 0), (56, H), 2)
    pygame.draw.line(bg1, (50, 185, 240), (W - 56, 0), (W - 56, H), 2)
    # Tam kim loai san & vach canh bao
    for y in range(0, H, 70):
        pygame.draw.line(bg1, (22, 42, 72), (58, y), (W - 58, y), 2)
        pygame.draw.rect(bg1, (190, 42, 58), (16, y + 18, 22, 10), border_radius=2)
        pygame.draw.rect(bg1, (190, 42, 58), (W - 38, y + 18, 22, 10), border_radius=2)
    for x in range(140, W - 100, 120):
        pygame.draw.line(bg1, (18, 34, 62), (x, 0), (x, H), 1)
    # Duong dan trung tam hanh lang
    pygame.draw.line(bg1, (38, 110, 175), (W // 2 - 4, 0), (W // 2 - 4, H), 1)
    pygame.draw.line(bg1, (38, 110, 175), (W // 2 + 4, 0), (W // 2 + 4, H), 1)
    pygame.image.save(bg1, os.path.join(BG_DIR, "bg_stage1_corridor.png"))

    # --- MAN 2: PHONG THI NGHIEM ALIEN (Buong chua vo, anh sang tim-xanh sinh hoc) ---
    bg2 = make_gradient((14, 10, 34), (26, 14, 52))
    # Luoi san phong thi nghiem
    for x in range(0, W, 50):
        pygame.draw.line(bg2, (36, 24, 72), (x, 0), (x, H), 1)
    for y in range(0, H, 50):
        pygame.draw.line(bg2, (36, 24, 72), (0, y), (W, y), 1)
    # Cac ong thi nghiem chua Alien bi nut vo doc 2 ben
    for side_x in (26, W - 74):
        for ty in (75, 255, 435):
            pygame.draw.rect(bg2, (20, 48, 76), (side_x, ty, 48, 120), border_radius=10)
            pygame.draw.rect(bg2, (60, 225, 240), (side_x, ty, 48, 120), 2, border_radius=10)
            pygame.draw.rect(bg2, (95, 42, 165), (side_x + 6, ty + 46, 36, 66), border_radius=6)
            # Vet nut kinh
            pygame.draw.lines(
                bg2,
                (210, 250, 255),
                False,
                [(side_x + 12, ty + 20), (side_x + 26, ty + 48), (side_x + 18, ty + 78)],
                2,
            )
    # Vung nang luong sinh hoc phat sang giua phong lab
    lab_glow = pygame.Surface((W, H), pygame.SRCALPHA)
    pygame.draw.circle(lab_glow, (130, 55, 235, 38), (W // 2, H // 2), 230)
    pygame.draw.circle(lab_glow, (55, 220, 245, 28), (W // 2, H // 2), 140)
    bg2.blit(lab_glow, (0, 0))
    pygame.image.save(bg2, os.path.join(BG_DIR, "bg_stage2_lab.png"))

    # --- MAN 3: KHU VUC TO ALIEN (To sinh san do-tim-den, gan sinh hoc & trung Alien) ---
    bg3 = make_gradient((22, 6, 22), (38, 8, 28))
    hive_glow = pygame.Surface((W, H), pygame.SRCALPHA)
    pygame.draw.circle(hive_glow, (210, 35, 75, 45), (W // 2, 160), 260)
    pygame.draw.circle(hive_glow, (145, 35, 215, 40), (220, 480), 200)
    pygame.draw.circle(hive_glow, (145, 35, 215, 40), (780, 480), 200)
    bg3.blit(hive_glow, (0, 0))
    # Mang gan to Alien doc 2 ben
    for i in range(0, H, 56):
        pygame.draw.arc(bg3, (115, 26, 78), (-40, i, 140, 85), -1.1, 1.1, 4)
        pygame.draw.arc(bg3, (115, 26, 78), (W - 100, i, 140, 85), 2.0, 4.2, 4)
    # Trung Alien phat sang mo o goc
    for ex, ey in ((44, 150), (36, 360), (48, 540), (W - 44, 180), (W - 38, 410), (W - 46, 560)):
        pygame.draw.ellipse(bg3, (78, 20, 68), (ex - 16, ey - 22, 32, 44))
        pygame.draw.ellipse(bg3, (225, 58, 105), (ex - 16, ey - 22, 32, 44), 2)
        pygame.draw.circle(bg3, (255, 130, 90), (ex, ey - 4), 5)
    pygame.image.save(bg3, os.path.join(BG_DIR, "bg_stage3_hive.png"))


# ====================================================================
# 4. TONG HOP AM THANH SCI-FI (SFX + NHAC NEN 3 MAN & BOSS)
# ====================================================================
SR = 22050


def save_wav(filename, mono_float_arr):
    arr = np.clip(mono_float_arr, -1.0, 1.0)
    pcm = (arr * 32767.0).astype(np.int16)
    stereo = np.column_stack((pcm, pcm)).ravel()
    path = os.path.join(AUDIO_DIR, filename)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(stereo.tobytes())


def generate_audio():
    rng = np.random.default_rng(123)

    def t_arr(dur):
        return np.linspace(0.0, dur, int(SR * dur), endpoint=False)

    # 1. Plasma Shot: quick downward sci-fi laser chirp
    t = t_arr(0.11)
    freq = np.linspace(1150, 320, len(t))
    phase = 2 * np.pi * np.cumsum(freq) / SR
    sig = (0.55 * np.sin(phase) + 0.25 * np.sign(np.sin(phase))) * np.exp(-t * 24)
    save_wav("sfx_plasma_shot.wav", sig * 0.55)

    # 2. Energy Shield: rising shimmering harmonic hum
    t = t_arr(0.38)
    env = np.sin(np.pi * t / 0.38)
    sig = (
        0.45 * np.sin(2 * np.pi * (280 + 380 * t) * t)
        + 0.30 * np.sin(2 * np.pi * (560 + 520 * t) * t)
        + 0.15 * np.sin(2 * np.pi * 840 * t)
    ) * env
    save_wav("sfx_energy_shield.wav", sig * 0.65)

    # 3. Plasma Bomb: deep drop + explosive shockwave
    t = t_arr(0.55)
    freq = np.linspace(260, 48, len(t))
    phase = 2 * np.pi * np.cumsum(freq) / SR
    noise = rng.uniform(-1.0, 1.0, len(t))
    boom = (0.65 * np.sin(phase) + 0.45 * noise * np.exp(-t * 5.5)) * np.exp(-t * 3.8)
    save_wav("sfx_plasma_bomb.wav", boom * 0.8)

    # 4. Laser Storm: sweeping high-energy multi-beam roar
    t = t_arr(0.75)
    sweep = 420 + 320 * np.sin(2 * np.pi * 6.5 * t)
    phase = 2 * np.pi * np.cumsum(sweep) / SR
    noise = rng.uniform(-0.3, 0.3, len(t))
    env = np.minimum(1.0, t * 14) * np.exp(-np.maximum(0.0, t - 0.35) * 4.5)
    sig = (0.55 * np.sin(phase) + 0.30 * np.sin(phase * 1.5) + noise) * env
    save_wav("sfx_laser_storm.wav", sig * 0.72)

    # 5. Emergency Recovery: bright 3-note medical heal chime
    t = t_arr(0.42)
    sig = np.zeros_like(t)
    for i, f in enumerate((523.25, 659.25, 783.99)):
        mask = (t >= i * 0.11) & (t < i * 0.11 + 0.18)
        lt = t[mask] - i * 0.11
        sig[mask] += 0.55 * np.sin(2 * np.pi * f * lt) * np.exp(-lt * 10)
    save_wav("sfx_recovery.wav", sig * 0.7)

    # 6. Item Pickup: crisp 2-tone sci-fi chime
    t = t_arr(0.22)
    sig = np.zeros_like(t)
    for i, f in enumerate((740.0, 1110.0)):
        mask = (t >= i * 0.08) & (t < i * 0.08 + 0.13)
        lt = t[mask] - i * 0.08
        sig[mask] += 0.5 * np.sin(2 * np.pi * f * lt) * np.exp(-lt * 14)
    save_wav("sfx_item_pickup.wav", sig * 0.65)

    # 7. Alien Attack: acidic bio-zap
    t = t_arr(0.16)
    freq = np.linspace(540, 220, len(t)) + 60 * np.sin(2 * np.pi * 45 * t)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    sig = np.sign(np.sin(phase)) * 0.45 * np.exp(-t * 16)
    save_wav("sfx_alien_attack.wav", sig * 0.5)

    # 8. Alien Death: bio screech + pop
    t = t_arr(0.24)
    freq = np.linspace(680, 110, len(t))
    phase = 2 * np.pi * np.cumsum(freq) / SR
    noise = rng.uniform(-0.5, 0.5, len(t))
    sig = (0.5 * np.sin(phase) + 0.4 * noise) * np.exp(-t * 11)
    save_wav("sfx_alien_death.wav", sig * 0.6)

    # 9. Boss Appear: ominous alarm + low roar
    t = t_arr(1.1)
    siren = 190 + 90 * np.sin(2 * np.pi * 3.0 * t)
    p1 = 2 * np.pi * np.cumsum(siren) / SR
    roar = 0.55 * np.sin(2 * np.pi * 68 * t) + 0.35 * np.sign(np.sin(2 * np.pi * 52 * t))
    env = np.minimum(1.0, t * 4) * np.exp(-np.maximum(0.0, t - 0.7) * 2.5)
    sig = (0.45 * np.sin(p1) + 0.55 * roar) * env
    save_wav("sfx_boss_appear.wav", sig * 0.75)

    # 10. Boss Attack: heavy dark plasma cannon
    t = t_arr(0.30)
    freq = np.linspace(240, 75, len(t))
    phase = 2 * np.pi * np.cumsum(freq) / SR
    sig = (0.65 * np.sin(phase) + 0.35 * np.sign(np.sin(phase * 0.5))) * np.exp(-t * 8)
    save_wav("sfx_boss_attack.wav", sig * 0.65)

    # --- NHAC NEN VONG LAP CHO TUNG MAN & BOSS ---
    def make_loop_bgm(filename, bass_notes, lead_notes, bpm, mood_gain=0.22):
        step_dur = 60.0 / bpm / 2.0  # eighth note
        total_steps = len(lead_notes)
        total_dur = step_dur * total_steps
        buf = np.zeros(int(SR * total_dur), dtype=np.float32)

        for i in range(total_steps):
            start = int(i * step_dur * SR)
            end = min(len(buf), int((i + 1) * step_dur * SR))
            n = end - start
            if n <= 0:
                continue
            lt = np.linspace(0.0, n / SR, n, endpoint=False)

            bf = bass_notes[i % len(bass_notes)]
            if bf > 0:
                b_env = np.exp(-lt * 4.2)
                buf[start:end] += 0.45 * np.sin(2 * np.pi * bf * lt) * b_env
                buf[start:end] += 0.14 * np.sign(np.sin(2 * np.pi * bf * lt)) * b_env

            lf = lead_notes[i]
            if lf > 0:
                l_env = np.minimum(1.0, lt * 35) * np.exp(-lt * 5.2)
                buf[start:end] += 0.30 * np.sin(2 * np.pi * lf * lt) * l_env
                buf[start:end] += 0.12 * np.sin(2 * np.pi * lf * 2.0 * lt) * l_env

        # Soft fade edges for click-free loop
        fade = min(400, len(buf) // 10)
        buf[:fade] *= np.linspace(0.0, 1.0, fade)
        buf[-fade:] *= np.linspace(1.0, 0.0, fade)
        save_wav(filename, buf * mood_gain)

    # Stage 1: Eerie abandoned space station (A minor ambient synth pulse, 108 BPM)
    make_loop_bgm(
        "bgm_stage1.wav",
        [110, 0, 110, 0, 87.31, 0, 98.0, 0],
        [440, 0, 523.25, 0, 493.88, 0, 392.0, 0, 440, 0, 659.25, 0, 587.33, 523.25, 493.88, 0],
        bpm=108,
        mood_gain=0.22,
    )
    # Stage 2: Destroyed Alien Lab (D minor tense sci-fi arp, 122 BPM)
    make_loop_bgm(
        "bgm_stage2.wav",
        [146.83, 146.83, 0, 116.54, 130.81, 0, 110.0, 0],
        [587.33, 0, 698.46, 659.25, 587.33, 523.25, 440.0, 0, 587.33, 698.46, 880.0, 0, 783.99, 698.46, 659.25, 0],
        bpm=122,
        mood_gain=0.23,
    )
    # Stage 3: Alien Hive Nest (E Phrygian dark urgent synth, 132 BPM)
    make_loop_bgm(
        "bgm_stage3.wav",
        [82.41, 82.41, 87.31, 82.41, 98.0, 87.31, 82.41, 73.42],
        [329.63, 349.23, 392.0, 349.23, 329.63, 0, 493.88, 440.0, 392.0, 349.23, 329.63, 349.23, 392.0, 440.0, 349.23, 0],
        bpm=132,
        mood_gain=0.24,
    )
    # Boss Battle: Dramatic intense driving boss theme (150 BPM)
    make_loop_bgm(
        "bgm_boss.wav",
        [73.42, 73.42, 87.31, 73.42, 98.0, 92.5, 87.31, 65.41],
        [587.33, 587.33, 622.25, 587.33, 466.16, 523.25, 587.33, 0, 783.99, 739.99, 698.46, 622.25, 587.33, 523.25, 466.16, 440.0],
        bpm=150,
        mood_gain=0.26,
    )


def main():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    ensure_dirs()
    generate_characters_and_aliens()
    generate_items_and_skills()
    generate_backgrounds()
    generate_audio()
    pygame.quit()
    print("GENERATED_ALL_ALIEN_HUNTER_ASSETS_OK")


if __name__ == "__main__":
    main()
