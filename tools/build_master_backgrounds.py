"""
Tao 4 anh background Pixel Art 2D (1000x700) hoan toan rieng biet cho 4 man choi ALIEN HUNTER:
  - Stage 1: MAN 1 - HANH TINH BI XAM LUOC (assets/backgrounds/stage_1/bg_stage_1.png + stage_1_background.png)
  - Stage 2: MAN 2 - TRAM KHONG GIAN BI AN (assets/backgrounds/stage_2/bg_stage_2.png + stage_2_background.png)
  - Stage 3: MAN 3 - VUNG KHONG GIAN HUY DIET (assets/backgrounds/stage_3/bg_stage_3.png + stage_3_background.png)
  - Stage 4: MAN DAC BIET - COSMIC APOCALYPSE: THE FINAL DIMENSION
             (assets/backgrounds/special_stage/bg_special_stage.png + special_stage_background.png)
"""

import math
import os
import random
import shutil
import cv2
import numpy as np

from build_stage_backgrounds import BG_DIR, PH, PW, PixelCanvas


def _draw_planet(c, cx, cy, r, ocean_col, land_col, rim_col, cracked=False):
    c.add_glow_circle(cx, cy, r + 11, rim_col, intensity=0.52)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d2 = dx * dx + dy * dy
            if d2 <= r * r:
                nx, ny = dx / float(r), dy / float(r)
                lit = max(0.0, -0.55 * nx - 0.50 * ny + 0.52)
                swirl = math.sin(nx * 5.0 + math.cos(ny * 4.2) * 1.3) + math.cos(ny * 6.0 - nx * 2.2)
                if cracked and abs(math.sin(nx * 7.2 + ny * 3.5)) < 0.13:
                    col = (255, 118, 42)
                    shade = 1.0
                else:
                    col = land_col if swirl > 0.55 else ocean_col
                    shade = 0.25 + 0.85 * min(1.0, lit)
                    if d2 > (r - 2) ** 2 and lit > 0.3:
                        col = rim_col
                        shade = 1.0
                c.px(cx + dx, cy + dy, tuple(int(min(255, v * shade)) for v in col))


def build_stage_1_invaded_planet():
    """MAN 1 - HANH TINH BI XAM LUOC: can cu khoa hoc, hanh tinh xanh, tau vu tru & thien thach."""
    rng = random.Random(401)
    c = PixelCanvas(bg=(7, 14, 34))
    c.vgrad(0, 0, PW, 118, (6, 12, 34), (16, 42, 88))
    for _ in range(95):
        c.px(rng.randint(2, PW - 3), rng.randint(2, 95), rng.choice([(140, 210, 255), (255, 255, 255), (90, 165, 240)]))

    # Hanh tinh xanh lon tren bau troi & thien thach
    _draw_planet(c, 92, 48, 28, (24, 118, 218), (44, 185, 165), (125, 232, 255))
    for mx, my, mr in [(152, 26, 5), (176, 44, 4), (206, 32, 6), (38, 28, 4)]:
        c.circle(mx, my, mr, (96, 118, 152))
        c.circle(mx - 1, my - 1, max(1, mr - 2), (146, 174, 212))
        # Duoi lua thien thach
        c.line(mx + mr, my - mr, mx + mr + 10, my - mr - 7, (85, 215, 255), 1)

    # Tau vu tru bay tren cao
    for sx, sy in [(140, 56), (186, 62)]:
        c.poly([(sx - 12, sy + 1), (sx - 5, sy - 4), (sx + 6, sy - 4), (sx + 13, sy + 1), (sx + 6, sy + 4), (sx - 6, sy + 4)], (54, 88, 144), (12, 20, 42))
        c.rect(sx - 8, sy, 16, 1, (110, 235, 255))
        c.add_glow_circle(sx, sy, 9, (65, 195, 255), intensity=0.35)

    # Cac thap cong trinh khoa hoc tuong lai 2 ben
    for bx, bw, bh in [(4, 34, 62), (40, 22, 44), (188, 24, 48), (214, 32, 68)]:
        by = 108 - bh
        c.bevel_panel(bx, by, bw, bh, (26, 44, 82), (76, 124, 182), (14, 24, 48), (8, 12, 26), rivets=True)
        for wy in range(by + 8, 100, 10):
            c.rect(bx + 5, wy, bw - 10, 3, (72, 228, 255))
            c.add_glow_rect(bx + 5, wy, bw - 10, 3, (40, 188, 255), radius=5, intensity=0.35)

    # Mat dat can cu kim loai & duong dan nang luong xanh
    c.rect(0, 106, PW, 3, (74, 225, 255))
    c.vgrad(0, 109, PW, PH - 109, (22, 40, 74), (9, 16, 36))
    for gy in (118, 130, 145, 162):
        c.rect(0, gy, PW, 1, (14, 26, 52))
        c.rect(0, gy + 1, PW, 1, (44, 72, 118))
    for bx in range(-70, PW + 90, 26):
        c.line(int(125 + (bx - 125) * 0.5), 109, bx, PH - 1, (18, 34, 64), 1)
    for nx in range(16, PW - 16, 38):
        c.rect(nx, 111, 18, 2, (72, 232, 255))
        c.add_glow_rect(nx, 111, 18, 2, (42, 188, 255), radius=6, intensity=0.4)

    out = os.path.join(BG_DIR, "stage_1_background.png")
    c.finalize_and_save(out, darken_playfield=0.14)
    return out


def build_stage_2_mysterious_station():
    """MAN 2 - TRAM KHONG GIAN BI AN: hanh lang kim loai, den canh bao do, cong nang luong, neon tim."""
    rng = random.Random(402)
    c = PixelCanvas(bg=(12, 10, 28))
    c.vgrad(0, 18, PW, 90, (14, 12, 36), (34, 18, 66))

    # Cua so vu tru neon tim
    for _ in range(75):
        c.px(rng.randint(40, 210), rng.randint(22, 92), rng.choice([(210, 145, 255), (140, 225, 255), (255, 255, 255)]))
    c.add_glow_circle(68, 56, 34, (165, 48, 235), intensity=0.45)
    c.add_glow_circle(182, 52, 32, (92, 58, 228), intensity=0.42)

    # Tran kim loai & den canh bao do nhap nhay
    c.bevel_panel(0, 0, PW, 20, (24, 22, 46), (78, 72, 124), (12, 12, 28), (6, 6, 16))
    c.pipe_h(0, 4, PW, 5, (20, 18, 40), (54, 46, 94), (132, 108, 196))
    for rx in (18, 74, 166, 222):
        c.rect(rx, 13, 12, 3, (255, 52, 74))
        c.add_glow_rect(rx, 13, 12, 3, (255, 42, 68), radius=9, intensity=0.62)

    # Cong nang luong tim-xanh khong lo o trung tam hanh lang
    cx, cy = PW // 2, 64
    c.circle(cx, cy, 32, (20, 16, 42))
    c.circle(cx, cy, 28, (76, 34, 138))
    c.circle(cx, cy, 22, (152, 62, 245))
    c.circle(cx, cy, 16, (72, 215, 255))
    c.circle(cx, cy, 10, (208, 246, 255))
    c.add_glow_circle(cx, cy, 42, (168, 68, 255), intensity=0.72)
    c.add_glow_circle(cx, cy, 24, (72, 220, 255), intensity=0.55)

    # Tru kim loai & may moc 2 ben
    for px in (6, 42, 192, 226):
        c.bevel_panel(px, 20, 18, 86, (30, 28, 56), (86, 78, 136), (16, 14, 34), (8, 8, 18), rivets=True)
        for ly in range(30, 96, 12):
            c.rect(px + 6, ly, 6, 3, (195, 86, 255) if px in (42, 192) else (255, 62, 82))
            c.add_glow_rect(px + 6, ly, 6, 3, (175, 68, 255), radius=5, intensity=0.35)

    # San kim loai phan chieu anh neon tim
    c.rect(0, 106, PW, 3, (186, 86, 255))
    c.vgrad(0, 109, PW, PH - 109, (28, 20, 52), (10, 8, 24))
    for gy in (118, 130, 144, 160):
        c.rect(0, gy, PW, 1, (16, 12, 34))
        c.rect(0, gy + 1, PW, 1, (62, 42, 104))
    for bx in range(-70, PW + 90, 28):
        c.line(int(cx + (bx - cx) * 0.52), 109, bx, PH - 1, (22, 16, 46), 1)
    for nx in range(14, PW - 14, 40):
        c.rect(nx, 111, 18, 2, (196, 92, 255))
        c.add_glow_rect(nx, 111, 18, 2, (172, 68, 255), radius=7, intensity=0.42)

    out = os.path.join(BG_DIR, "stage_2_background.png")
    c.finalize_and_save(out, darken_playfield=0.14)
    return out


def build_stage_3_destroyed_space():
    """MAN 3 - VUNG KHONG GIAN HUY DIET: thien ha pha huy, hanh tinh vo vun, khong gian do & tim, vet nut."""
    rng = random.Random(403)
    c = PixelCanvas(bg=(20, 6, 24))
    c.vgrad(0, 0, PW, 114, (28, 6, 28), (68, 16, 46))

    # Dam may bui vu tru do-cam-tim
    c.add_glow_circle(76, 48, 52, (235, 58, 42), intensity=0.55)
    c.add_glow_circle(178, 56, 48, (175, 36, 215), intensity=0.48)
    for _ in range(90):
        c.px(rng.randint(2, PW - 3), rng.randint(2, 100), rng.choice([(255, 185, 120), (255, 108, 155), (255, 255, 255)]))

    # Hanh tinh vo vun boc chay o goc tren trai
    _draw_planet(c, 74, 46, 26, (158, 34, 38), (224, 92, 36), (255, 168, 72), cracked=True)
    # Cac manh vo hanh tinh bay lo lung
    for fx, fy, fr in [(106, 30, 5), (114, 48, 4), (104, 62, 3), (156, 36, 5), (212, 42, 6)]:
        c.circle(fx, fy, fr, (118, 46, 62))
        c.px(fx - 1, fy - 1, (255, 138, 68))

    # Cac vet nut khong gian do-tim xe toac bau troi
    rifts = [
        [(134, 10), (146, 32), (138, 56), (158, 82), (150, 104)],
        [(206, 12), (194, 38), (204, 64), (188, 92)],
    ]
    for rpts in rifts:
        for i in range(len(rpts) - 1):
            c.line(rpts[i][0], rpts[i][1], rpts[i + 1][0], rpts[i + 1][1], (255, 62, 145), 2)
            c.line(rpts[i][0], rpts[i][1], rpts[i + 1][0], rpts[i + 1][1], (255, 232, 245), 1)
            c.add_glow_line(rpts[i][0], rpts[i][1], rpts[i + 1][0], rpts[i + 1][1], (255, 48, 118), radius=5, intensity=0.62)

    # San da thien thach do-tim va khe nut dung nham
    c.rect(0, 106, PW, 3, (235, 68, 108))
    c.vgrad(0, 109, PW, PH - 109, (46, 16, 42), (18, 6, 22))
    for gy in (118, 132, 148, 164):
        c.rect(0, gy, PW, 1, (20, 6, 24))
        c.rect(0, gy + 1, PW, 1, (76, 28, 64))
    for fpts in [
        [(32, 114), (48, 128), (38, 144), (58, 166)],
        [(122, 112), (130, 128), (118, 146), (134, 168)],
        [(208, 116), (192, 132), (204, 150), (186, 168)],
    ]:
        for i in range(len(fpts) - 1):
            c.line(fpts[i][0], fpts[i][1], fpts[i + 1][0], fpts[i + 1][1], (255, 78, 42), 2)
            c.line(fpts[i][0], fpts[i][1], fpts[i + 1][0], fpts[i + 1][1], (255, 215, 128), 1)
            c.add_glow_line(fpts[i][0], fpts[i][1], fpts[i + 1][0], fpts[i + 1][1], (255, 58, 48), radius=4, intensity=0.52)

    out = os.path.join(BG_DIR, "stage_3_background.png")
    c.finalize_and_save(out, darken_playfield=0.14)
    return out


def build_stage_4_cosmic_apocalypse():
    """MAN DAC BIET - COSMIC APOCALYPSE: THE FINAL DIMENSION: thien ha sup do, cong khong gian, vong nang luong vu tru."""
    rng = random.Random(404)
    c = PixelCanvas(bg=(10, 4, 24))
    c.vgrad(0, 0, PW, PH, (14, 6, 34), (24, 8, 42))

    cx, cy = PW // 2, 68
    # Ho den & xoan oc thien ha sup do (tim, do, xanh, vang)
    c.add_glow_circle(cx, cy, 92, (168, 42, 255), intensity=0.62)
    c.add_glow_circle(cx - 56, cy - 10, 48, (64, 165, 255), intensity=0.45)
    c.add_glow_circle(cx + 58, cy + 8, 50, (255, 52, 118), intensity=0.48)
    c.add_glow_circle(cx, cy, 34, (255, 215, 92), intensity=0.55)

    # Cac vong nang luong khong lo dong tam & nghieng
    for rx, ry, col in [
        (82, 26, (195, 86, 255)),
        (64, 20, (82, 232, 255)),
        (46, 15, (255, 198, 86)),
        (28, 28, (255, 78, 178)),
    ]:
        cv2.ellipse(c.img, (cx, cy), (rx, ry), 0, 0, 360, col, 1, lineType=cv2.LINE_8)
    c.circle(cx, cy, 12, (24, 6, 46))
    c.circle(cx, cy, 9, (255, 72, 168))
    c.circle(cx, cy, 5, (255, 248, 255))

    # 2 Cong khong gian (Dimension Portals) hai ben
    for px, py, col in [(36, 62, (72, 224, 255)), (214, 62, (255, 86, 195))]:
        cv2.ellipse(c.img, (px, py), (14, 24), 0, 0, 360, col, 2, lineType=cv2.LINE_8)
        cv2.ellipse(c.img, (px, py), (9, 17), 0, 0, 360, (240, 248, 255), 1, lineType=cv2.LINE_8)
        c.add_glow_circle(px, py, 24, col, intensity=0.58)

    # Cac hanh tinh vo vun troi noi quanh dau truong vu tru
    _draw_planet(c, 58, 26, 13, (82, 42, 168), (195, 72, 235), (255, 178, 255), cracked=True)
    _draw_planet(c, 196, 24, 14, (36, 98, 198), (78, 218, 255), (195, 248, 255), cracked=False)

    # Nhieu ngoi sao & tia nang luong vu tru ruc ro
    for _ in range(130):
        sx, sy = rng.randint(2, PW - 3), rng.randint(2, PH - 3)
        col = rng.choice([(255, 242, 155), (125, 240, 255), (240, 125, 255), (255, 110, 145), (255, 255, 255)])
        c.px(sx, sy, col)

    # San chieu khong gian vo cuc (Floating cosmic arena deck)
    c.rect(0, 114, PW, 2, (195, 110, 255))
    c.rect_alpha(0, 116, PW, PH - 116, (18, 6, 36), 0.72)
    for gy in (126, 140, 156):
        c.rect(0, gy, PW, 1, (92, 48, 148))
    for bx in range(-60, PW + 80, 30):
        c.line(int(cx + (bx - cx) * 0.45), 116, bx, PH - 1, (68, 32, 118), 1)
    # Vong ma tran vu tru tren san dau
    cv2.ellipse(c.img, (cx, 144), (62, 18), 0, 0, 360, (255, 206, 96), 1, lineType=cv2.LINE_8)
    cv2.ellipse(c.img, (cx, 144), (44, 12), 0, 0, 360, (86, 235, 255), 1, lineType=cv2.LINE_8)

    out = os.path.join(BG_DIR, "special_stage_background.png")
    c.finalize_and_save(out, darken_playfield=0.14)
    return out


def main():
    os.makedirs(BG_DIR, exist_ok=True)
    p1 = build_stage_1_invaded_planet()
    p2 = build_stage_2_mysterious_station()
    p3 = build_stage_3_destroyed_space()
    p4 = build_stage_4_cosmic_apocalypse()

    pairs = [
        (p1, os.path.join(BG_DIR, "stage_1", "bg_stage_1.png")),
        (p2, os.path.join(BG_DIR, "stage_2", "bg_stage_2.png")),
        (p3, os.path.join(BG_DIR, "stage_3", "bg_stage_3.png")),
        (p4, os.path.join(BG_DIR, "special_stage", "bg_special_stage.png")),
    ]
    for src, dst in pairs:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)

    print("BUILT_4_STAGE_BACKGROUNDS_OK:")
    for p in (p1, p2, p3, p4):
        img = cv2.imread(p)
        print(f"  - {p} -> {img.shape[1]}x{img.shape[0]}")


if __name__ == "__main__":
    main()
