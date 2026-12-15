"""
Bo tao tai nguyen Pixel Art 2D chat luong cao (pixel_factor=2, do chi tiet gap doi)
cho game KE SAN ALIEN (ALIEN HUNTER), bam sat hinh mau chi tiet moi:
- Xuat ca tung khung hinh PNG rieng le (nen trong suot RGBA)
- VA spritesheet ngang rieng cho tung hoat anh (*_sheet.png)
- Nhan vat Alien Hunter chi tiet giap xanh-trang-den, kinh cyan, sung Plasma hien dai (11 trang thai)
- 5 loai Alien: Thuong (1 mat xanh la), Nhanh (tim mong vuot dai), Tank (giap day MAT DO),
  Bay (xuc tu xanh-tim), Boss (khong lo, 8 xuc tu, loi do ruc, dang so)
- Hieu ung 5 ky nang (gon song khien khi bi danh, vong song bom tim, bao laser tim, hoi mau xanh la)
"""

import math
import os
import numpy as np
import pygame


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(BASE_DIR, "assets")


def makedir(*parts):
    p = os.path.join(ASSETS, *parts)
    os.makedirs(p, exist_ok=True)
    return p


def _px_outline(surf, outline_col=(10, 12, 24, 255)):
    w, h = surf.get_size()
    out = pygame.Surface((w, h), pygame.SRCALPHA)
    mask = pygame.mask.from_surface(surf, 24)
    ol = mask.to_surface(setcolor=outline_col, unsetcolor=(0, 0, 0, 0))
    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        out.blit(ol, (ox, oy))
    out.blit(surf, (0, 0))
    return out


def _pixelize(raw_surf, target_size, pixel_factor=2, add_outline=True):
    """Pixel Art 2D chi tiet cao (pixel_factor=2 -> net sac, nhieu chi tiet giap/bong do)."""
    tw, th = target_size
    lw = max(12, tw // pixel_factor)
    lh = max(12, th // pixel_factor)
    low = pygame.transform.smoothscale(raw_surf, (lw, lh))
    # Giu alpha sac net de khong co vien mo khi them outline
    arr = pygame.surfarray.pixels_alpha(low)
    arr[arr < 90] = 0
    arr[(arr >= 90) & (arr < 200)] = 210
    del arr
    if add_outline:
        low = _px_outline(low)
    return pygame.transform.scale(low, (tw, th))


def _pixelize_glow(raw_surf, target_size, pixel_factor=2):
    """Pixel Art cho hieu ung phat sang (giu alpha mem muot)."""
    tw, th = target_size
    lw = max(12, tw // pixel_factor)
    lh = max(12, th // pixel_factor)
    low = pygame.transform.smoothscale(raw_surf, (lw, lh))
    return pygame.transform.scale(low, (tw, th))


def _save_sequence_and_sheet(frames, out_dir, prefix):
    """Luu tung frame PNG rieng le VA tao 1 file spritesheet ngang rieng cho hoat anh."""
    if not frames:
        return 0
    w, h = frames[0].get_size()
    sheet = pygame.Surface((w * len(frames), h), pygame.SRCALPHA)
    for idx, img in enumerate(frames):
        pygame.image.save(img, os.path.join(out_dir, f"{prefix}{idx + 1}.png"))
        sheet.blit(img, (idx * w, 0))
    pygame.image.save(sheet, os.path.join(out_dir, f"{prefix}sheet.png"))
    return len(frames)


def _glow_circle(surf, center, radius, rgb, max_alpha=175):
    cx, cy = int(center[0]), int(center[1])
    for step in range(5, 0, -1):
        r = max(1, int(radius * step / 5))
        a = int(max_alpha * (1.0 - (step - 1) / 5.2))
        pygame.draw.circle(surf, (*rgb, a), (cx, cy), r)


# ====================================================================
# 1. ALIEN HUNTER — NHAN VAT CHINH (128x128, CHI TIET CAO, 11 TRANG THAI)
# ====================================================================
def _draw_hunter_frame(state, i, n):
    S = 128
    s = pygame.Surface((S, S), pygame.SRCALPHA)
    t = i / max(1, n)
    wave = math.sin(t * math.pi * 2)

    cx, cy = 64, 68
    bob_y = int(round(wave * 2.5))
    lean_x = 0
    facing = 1
    leg_swing = 0
    cape_wave = int(round(wave * 5))
    gun_recoil = 0
    arm_lift = 0
    hit_flash = False
    death_p = 0.0

    if state == "move_left":
        facing = -1
        lean_x = -4
        leg_swing = int(round(wave * 9))
        cape_wave = int(round(6 + wave * 4))
    elif state == "move_right":
        facing = 1
        lean_x = 4
        leg_swing = int(round(wave * 9))
        cape_wave = int(round(-6 + wave * 4))
    elif state == "move_up":
        bob_y = -4 + int(round(wave * 2))
    elif state == "move_down":
        bob_y = 4 + int(round(wave * 2))
    elif state == "shoot":
        gun_recoil = -5 if i in (1, 2) else 0
    elif state == "shield":
        arm_lift = -8 - i * 2
    elif state == "throw_bomb":
        arm_lift = -12 + i * 4
    elif state == "laser_storm":
        arm_lift = -16
        bob_y = -3 + int(round(wave * 2))
    elif state == "hit":
        lean_x = -6 if i % 2 == 0 else 4
        hit_flash = (i % 2 == 0)
    elif state == "death":
        death_p = i / max(1, n - 1)
        bob_y = int(death_p * 26)

    cx += lean_x
    cy += bob_y

    # Khung chet cuoi: nam guc + tia lua giap
    if state == "death" and i >= n - 1:
        pygame.draw.ellipse(s, (24, 34, 64), (cx - 28, cy + 8, 56, 20))
        pygame.draw.ellipse(s, (195, 220, 248), (cx - 22, cy + 4, 36, 16))
        pygame.draw.rect(s, (55, 225, 255), (cx + 4, cy + 9, 10, 5), border_radius=2)
        for k in range(8):
            ang = k * 0.8 + i
            pygame.draw.rect(s, (80, 240, 255), (int(cx + math.cos(ang) * 26), int(cy + 8 + math.sin(ang) * 14), 4, 4))
        return _pixelize(s, (S, S), pixel_factor=2, add_outline=True)

    # Ao choang xanh 2 lop co nep gap
    cdir = -facing
    cape_outer = [
        (cx + cdir * 8, cy - 12),
        (cx + cdir * (30 + abs(cape_wave)), cy + 4 + cape_wave // 2),
        (cx + cdir * (35 + abs(cape_wave)), cy + 28),
        (cx + cdir * 18, cy + 25),
        (cx + cdir * 5, cy + 12),
    ]
    pygame.draw.polygon(s, (18, 52, 138), cape_outer)
    pygame.draw.polygon(
        s,
        (42, 132, 238),
        [cape_outer[0], cape_outer[1], (cx + cdir * 22, cy + 18), cape_outer[4]],
    )
    pygame.draw.line(s, (100, 220, 255), cape_outer[0], cape_outer[1], 2)

    # Luong lua thruster khi bay len
    if state == "move_up":
        for lx in (cx - 12, cx + 12):
            pygame.draw.polygon(s, (255, 118, 35), [(lx - 6, cy + 36), (lx + 6, cy + 36), (lx, cy + 54 + (i % 2) * 5)])
            pygame.draw.polygon(s, (255, 238, 105), [(lx - 3, cy + 36), (lx + 3, cy + 36), (lx, cy + 46)])

    # Chan giap nhieu chi tiet: dui den-xam, dau goi xanh cyan, ong quyen trang-xanh, giay giap
    lf_x = cx - 12 - leg_swing // 2
    rf_x = cx + 12 + leg_swing // 2
    for fx, lift in ((lf_x, 0), (rf_x, -abs(leg_swing) // 3)):
        pygame.draw.rect(s, (22, 28, 48), (fx - 7, cy + 10, 14, 15), border_radius=3)
        pygame.draw.rect(s, (42, 54, 88), (fx - 5, cy + 12, 6, 10), border_radius=2)
        # Ong quyen trang co bong do xanh
        pygame.draw.rect(s, (192, 214, 240), (fx - 8, cy + 21 + lift, 16, 16), border_radius=4)
        pygame.draw.rect(s, (238, 248, 255), (fx - 6, cy + 22 + lift, 7, 11), border_radius=2)
        # Khoi goi phat sang cyan
        pygame.draw.rect(s, (38, 132, 232), (fx - 6, cy + 20 + lift, 12, 5), border_radius=2)
        pygame.draw.rect(s, (95, 245, 255), (fx - 3, cy + 21 + lift, 6, 3))
        # Giay giap den-xanh
        pygame.draw.rect(s, (28, 86, 178), (fx - 9, cy + 33 + lift, 18, 7), border_radius=3)
        pygame.draw.rect(s, (16, 22, 42), (fx - 9, cy + 37 + lift, 18, 4), border_radius=2)

    # Dai lung & bung giap den-xanh
    pygame.draw.rect(s, (20, 26, 46), (cx - 15, cy + 2, 30, 14), border_radius=4)
    pygame.draw.rect(s, (45, 138, 235), (cx - 15, cy + 6, 30, 5), border_radius=2)
    pygame.draw.rect(s, (95, 245, 255), (cx - 4, cy + 6, 8, 5), border_radius=1)

    # Giap nguc trang-xanh nhieu lop + lo phan ung cyan
    pygame.draw.rect(s, (190, 214, 242), (cx - 18, cy - 15, 36, 20), border_radius=6)
    pygame.draw.rect(s, (240, 248, 255), (cx - 15, cy - 13, 18, 9), border_radius=3)
    pygame.draw.polygon(s, (36, 122, 225), [(cx - 14, cy - 11), (cx + 14, cy - 11), (cx + 10, cy + 1), (cx - 10, cy + 1)])
    pygame.draw.circle(s, (18, 36, 70), (cx, cy - 5), 6)
    pygame.draw.circle(s, (75, 242, 255), (cx, cy - 5), 4)
    pygame.draw.circle(s, (245, 255, 255), (cx - 1, cy - 6), 2)

    # Giap vai (Pauldrons) lon chi tiet + vien cyan
    for sx in (-20, 20):
        pygame.draw.ellipse(s, (34, 118, 222), (cx + sx - 11, cy - 17, 22, 18))
        pygame.draw.ellipse(s, (226, 240, 255), (cx + sx - 9, cy - 15, 15, 9))
        pygame.draw.line(s, (90, 245, 255), (cx + sx - 7, cy - 4), (cx + sx + 7, cy - 4), 2)
        # Canh tay giap den-trang
        pygame.draw.rect(s, (24, 32, 56), (cx + sx - 5, cy - 2, 10, 13), border_radius=3)
        pygame.draw.rect(s, (215, 232, 250), (cx + sx - 6, cy + 4, 12, 8), border_radius=3)

    # Mu bao hiem Sci-Fi chi tiet: vom trang-xanh, mao dinh, tai nghe, kinh cyan phat sang
    hy = cy - 31
    pygame.draw.ellipse(s, (188, 212, 240), (cx - 17, hy - 16, 34, 32))
    pygame.draw.ellipse(s, (242, 250, 255), (cx - 13, hy - 14, 22, 16))
    # Mao dinh mu xanh duong
    pygame.draw.rect(s, (36, 125, 230), (cx - 5, hy - 18, 10, 12), border_radius=3)
    # Tai nghe 2 ben mu
    for ex in (-17, 13):
        pygame.draw.rect(s, (42, 132, 232), (cx + ex, hy - 5, 5, 11), border_radius=2)
    # Kinh mu phat sang xanh cyan + anh phan chieu trang
    vx = cx - 4 if facing == 1 else cx - 16
    pygame.draw.rect(s, (14, 30, 62), (vx - 2, hy - 6, 23, 14), border_radius=4)
    vcol = (115, 252, 255) if i % 2 == 0 else (68, 230, 255)
    pygame.draw.rect(s, vcol, (vx, hy - 4, 19, 10), border_radius=3)
    pygame.draw.rect(s, (248, 255, 255), (vx + 3, hy - 3, 11, 3), border_radius=1)
    pygame.draw.rect(s, (35, 170, 240), (vx + 1, hy + 3, 17, 2))

    # Vu khi & dong tac ky nang
    gx = cx + facing * (10 + gun_recoil)
    gy = cy - 1 + arm_lift
    if state == "throw_bomb":
        bx = cx + facing * (24 + i * 4)
        by = cy - 18 - i * 2
        _glow_circle(s, (bx, by), 15, (185, 65, 255), 175)
        pygame.draw.circle(s, (145, 42, 225), (bx, by), 9)
        pygame.draw.circle(s, (255, 65, 95), (bx, by), 5)
        pygame.draw.circle(s, (255, 240, 140), (bx - 2, by - 2), 2)
    elif state == "laser_storm":
        for side in (-1, 1):
            ax, ay = cx + side * 23, cy - 26
            pygame.draw.rect(s, (215, 232, 250), (ax - 5, ay, 10, 18), border_radius=3)
            _glow_circle(s, (ax, ay - 5), 14, (200, 75, 255), 210)
            pygame.draw.circle(s, (255, 235, 255), (ax, ay - 5), 4)
    else:
        # Sung Plasma hien dai: than den-xam, op trang, ong ngam, khe tan nhiet cyan phat sang
        gw = 38
        gun_x = gx if facing == 1 else gx - gw
        pygame.draw.rect(s, (22, 30, 54), (gun_x, gy - 6, gw, 14), border_radius=4)
        pygame.draw.rect(s, (195, 218, 246), (gun_x + 4, gy - 5, gw - 10, 5), border_radius=2)
        pygame.draw.rect(s, (42, 132, 232), (gun_x + 8, gy - 9, 14, 4), border_radius=2)  # scope
        # 3 khe nang luong cyan tren nong sung
        for vx_off in (10, 17, 24):
            pygame.draw.rect(s, (85, 248, 255), (gun_x + vx_off, gy + 1, 5, 4), border_radius=1)
        muzzle_x = gun_x + gw if facing == 1 else gun_x
        pygame.draw.rect(s, (120, 250, 255), (muzzle_x - (3 if facing == 1 else 0), gy - 3, 4, 7))
        if state == "shoot" and i in (1, 2):
            _glow_circle(s, (muzzle_x + facing * 4, gy), 16, (75, 240, 255), 230)
            pygame.draw.circle(s, (255, 255, 255), (muzzle_x + facing * 4, gy), 6)

    if hit_flash:
        tint = pygame.Surface((S, S), pygame.SRCALPHA)
        tint.fill((255, 85, 95, 115))
        s.blit(tint, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)

    return _pixelize(s, (S, S), pixel_factor=2, add_outline=True)


def generate_player_sprites():
    pdir = makedir("sprites", "player")
    states = {
        "idle": 4,
        "move_left": 4,
        "move_right": 4,
        "move_up": 4,
        "move_down": 4,
        "shoot": 4,
        "shield": 4,
        "throw_bomb": 4,
        "laser_storm": 4,
        "hit": 3,
        "death": 5,
    }
    total = 0
    for st, n in states.items():
        frames = [_draw_hunter_frame(st, i, n) for i in range(n)]
        total += _save_sequence_and_sheet(frames, pdir, f"player_{st}_")
    return total


# ====================================================================
# 2. 5 LOAI ALIEN CHAT LUONG CAO (CHI TIET + SPRITESHEET RIENG)
# ====================================================================
def _draw_alien_normal(mode, i, n):
    """Alien Thuong (96x96): xanh la, 1 mat lon co chieu sau, rang nhon, 4 chan."""
    S = 96
    s = pygame.Surface((S, S), pygame.SRCALPHA)
    t = i / max(1, n)
    bob = int(round(math.sin(t * math.pi * 2) * 3))
    cx, cy = 48, 50 + bob
    step = int(round(math.sin(t * math.pi * 2) * 6))

    if mode == "death":
        alpha = max(35, int(255 * (1.0 - t * 0.85)))
        _glow_circle(s, (cx, cy), int(26 * (1 - t * 0.5)), (90, 240, 100), alpha)
        for k in range(10):
            a = k * 0.65 + i * 0.5
            pygame.draw.rect(s, (125, 252, 130, alpha), (int(cx + math.cos(a) * (12 + i * 7)), int(cy + math.sin(a) * (12 + i * 7)), 5, 5))
        return _pixelize_glow(s, (S, S), 2)

    # 4 chan bo xanh la dam/sang
    for side in (-1, 1):
        for back in (0, 1):
            ox = side * (16 + back * 8)
            oy = 16 + (step // 2 if (side + back) % 2 == 0 else -step // 2)
            pygame.draw.lines(s, (32, 132, 48), False, [(cx + side * 12, cy + 8), (cx + ox, cy + 16), (cx + ox + side * 4, cy + 28 + oy // 3)], 7)
            pygame.draw.circle(s, (88, 225, 92), (cx + ox, cy + 16), 3)

    # Than & dau tron xanh la co bong sang + dom sinh hoc
    pygame.draw.ellipse(s, (42, 158, 58), (cx - 24, cy - 26, 48, 44))
    pygame.draw.ellipse(s, (88, 226, 86), (cx - 21, cy - 24, 42, 34))
    pygame.draw.ellipse(s, (150, 252, 135), (cx - 14, cy - 21, 18, 10))
    # 2 rau nho tren dinh dau
    for side in (-1, 1):
        pygame.draw.line(s, (56, 186, 68), (cx + side * 10, cy - 23), (cx + side * 15, cy - 32), 4)
        pygame.draw.circle(s, (165, 255, 145), (cx + side * 15, cy - 32), 3)

    # 1 MAT LON TRUNG TAM chi tiet
    pygame.draw.circle(s, (22, 68, 34), (cx, cy - 9), 13)
    pygame.draw.circle(s, (246, 252, 246), (cx, cy - 9), 11)
    px = cx + (3 if mode == "attack" else int(round(math.sin(t * math.pi * 2) * 2)))
    pygame.draw.circle(s, (24, 118, 62), (px, cy - 9), 6)
    pygame.draw.circle(s, (12, 20, 18), (px, cy - 9), 3)
    pygame.draw.circle(s, (255, 255, 255), (px - 2, cy - 11), 2)

    # Mieng rang nhon
    mh = 10 if (mode == "attack" and i in (1, 2)) else 6
    pygame.draw.ellipse(s, (26, 14, 24), (cx - 13, cy + 5, 26, mh + 3))
    for tx in (-9, -3, 3, 9):
        pygame.draw.polygon(s, (245, 252, 240), [(cx + tx - 2, cy + 6), (cx + tx + 2, cy + 6), (cx + tx, cy + 11)])

    if mode == "hit" and i % 2 == 0:
        s.fill((255, 110, 110, 100), special_flags=pygame.BLEND_RGBA_ADD)
    return _pixelize(s, (S, S), pixel_factor=2)


def _draw_alien_fast(mode, i, n):
    """Alien Nhanh (96x96): tim, gai lung, ham sac, mong vuot cong dai sac nhon."""
    S = 96
    s = pygame.Surface((S, S), pygame.SRCALPHA)
    t = i / max(1, n)
    bob = int(round(math.sin(t * math.pi * 2) * 4))
    cx, cy = 48, 48 + bob

    if mode == "death":
        alpha = max(35, int(255 * (1.0 - t * 0.85)))
        for k in range(12):
            a = k * 0.55 + i * 0.4
            pygame.draw.rect(s, (205, 85, 255, alpha), (int(cx + math.cos(a) * (12 + i * 7)), int(cy + math.sin(a) * (12 + i * 7)), 5, 5))
        return _pixelize_glow(s, (S, S), 2)

    # Gai lung & sung tim sang
    for gx, gy, h in ((-14, -18, 16), (-2, -22, 18), (10, -18, 14)):
        pygame.draw.polygon(s, (188, 72, 248), [(cx + gx, cy + gy - h), (cx + gx - 5, cy + gy), (cx + gx + 6, cy + gy)])
        pygame.draw.line(s, (240, 175, 255), (cx + gx, cy + gy - h), (cx + gx, cy + gy - 3), 2)

    # Than san moi lom nguoi
    pygame.draw.ellipse(s, (86, 22, 148), (cx - 24, cy - 16, 48, 34))
    pygame.draw.ellipse(s, (148, 48, 225), (cx - 20, cy - 18, 38, 24))
    pygame.draw.ellipse(s, (205, 115, 255), (cx - 14, cy - 15, 16, 8))

    # Mat sang sac nhon (do-vang) & ham rang
    for ex in (-12, 4):
        pygame.draw.polygon(s, (255, 55, 115), [(cx + ex, cy - 11), (cx + ex + 9, cy - 8), (cx + ex + 2, cy - 4)])
        pygame.draw.circle(s, (255, 245, 180), (cx + ex + 4, cy - 8), 2)
    pygame.draw.arc(s, (250, 225, 255), (cx - 12, cy - 3, 22, 10), 3.2, 6.2, 3)

    # 2 Canh tay mong vuot cong rat dai
    ext = 11 if mode == "attack" else int(round(math.sin(t * math.pi * 2) * 4))
    for side in (-1, 1):
        ax, ay = cx + side * 22, cy + 5
        pygame.draw.lines(s, (118, 34, 185), False, [(cx + side * 12, cy - 2), (ax, ay)], 8)
        for cf in (-5, 0, 5):
            tip = (ax + side * (13 + ext), ay + 14 + cf)
            pygame.draw.line(s, (220, 155, 255), (ax, ay + cf // 2), tip, 3)
            pygame.draw.line(s, (255, 245, 255), (ax + side * 6, ay + 6 + cf // 2), tip, 2)

    # Chan sau nhon
    for side in (-1, 1):
        pygame.draw.lines(s, (78, 20, 138), False, [(cx + side * 10, cy + 12), (cx + side * 16, cy + 26), (cx + side * 10, cy + 34)], 7)

    if mode == "hit" and i % 2 == 0:
        s.fill((255, 120, 150, 110), special_flags=pygame.BLEND_RGBA_ADD)
    return _pixelize(s, (S, S), pixel_factor=2)


def _draw_alien_tank(mode, i, n):
    """Alien Tank (160x160): khong lo, co bap xanh la dam, giap thep day, MAT DO RUC."""
    S = 160
    s = pygame.Surface((S, S), pygame.SRCALPHA)
    t = i / max(1, n)
    stomp = int(round(math.sin(t * math.pi * 2) * 3))
    cx, cy = 80, 84 + stomp

    if mode == "death":
        alpha = max(35, int(255 * (1.0 - t * 0.85)))
        for k in range(16):
            a = k * 0.42 + i * 0.4
            pygame.draw.rect(s, (65, 185, 82, alpha), (int(cx + math.cos(a) * (18 + i * 9)), int(cy + math.sin(a) * (16 + i * 8)), 7, 7))
        return _pixelize_glow(s, (S, S), 2)

    # 2 Chan tru khong lo boc giap kim loai
    for side in (-1, 1):
        lx, ly = cx + side * 24, cy + 26 + (side * stomp)
        pygame.draw.rect(s, (30, 118, 48), (lx - 15, ly, 30, 32), border_radius=7)
        pygame.draw.rect(s, (46, 56, 76), (lx - 16, ly + 13, 32, 16), border_radius=5)
        pygame.draw.rect(s, (95, 112, 142), (lx - 12, ly + 15, 24, 5), border_radius=2)

    # 2 Vai & canh tay co bap khong lo
    punch = 12 if (mode == "attack" and i in (1, 2)) else 0
    for side in (-1, 1):
        ax, ay = cx + side * 48, cy - 4 + punch
        pygame.draw.circle(s, (44, 162, 62), (ax, ay - 12), 22)
        pygame.draw.arc(s, (125, 240, 118), (ax - 18, ay - 30, 36, 36), 0.5, 2.5, 4)
        pygame.draw.rect(s, (32, 128, 52), (ax - 16, ay - 4, 32, 34), border_radius=8)
        pygame.draw.rect(s, (52, 62, 82), (ax - 17, ay + 12, 34, 16), border_radius=5)
        pygame.draw.rect(s, (108, 124, 152), (ax - 13, ay + 15, 26, 4), border_radius=2)

    # Than giap chinh day com + mang thep nguc
    pygame.draw.ellipse(s, (36, 138, 56), (cx - 44, cy - 38, 88, 74))
    pygame.draw.rect(s, (42, 50, 70), (cx - 34, cy - 20, 68, 44), border_radius=10)
    pygame.draw.rect(s, (78, 92, 118), (cx - 28, cy - 14, 56, 14), border_radius=4)
    pygame.draw.circle(s, (255, 65, 82), (cx, cy + 5), 8)
    pygame.draw.circle(s, (255, 210, 120), (cx, cy + 5), 4)

    # Dau quai xanh la du ton voi 2 MAT DO RUC (theo dung Phan 3!)
    pygame.draw.ellipse(s, (58, 186, 74), (cx - 26, cy - 54, 52, 38))
    pygame.draw.ellipse(s, (118, 238, 115), (cx - 18, cy - 50, 26, 12))
    for ex in (-13, 5):
        pygame.draw.polygon(s, (255, 38, 56), [(cx + ex, cy - 41), (cx + ex + 9, cy - 38), (cx + ex + 1, cy - 33)])
        pygame.draw.circle(s, (255, 220, 150), (cx + ex + 4, cy - 38), 2)
    pygame.draw.rect(s, (20, 18, 26), (cx - 15, cy - 27, 30, 10), border_radius=3)
    for tx in (-11, -4, 3, 10):
        pygame.draw.polygon(s, (245, 250, 238), [(cx + tx - 2, cy - 27), (cx + tx + 2, cy - 27), (cx + tx, cy - 21)])

    if mode == "hit" and i % 2 == 0:
        s.fill((255, 110, 110, 105), special_flags=pygame.BLEND_RGBA_ADD)
    return _pixelize(s, (S, S), pixel_factor=2)


def _draw_alien_flying(mode, i, n):
    """Alien Bay (96x96): vom xanh duong-tim, vien hong phat sang, xuc tu dien cyan uon luon."""
    S = 96
    s = pygame.Surface((S, S), pygame.SRCALPHA)
    t = i / max(1, n)
    hover = int(round(math.sin(t * math.pi * 2) * 5))
    cx, cy = 48, 34 + hover

    if mode == "death":
        alpha = max(35, int(255 * (1.0 - t * 0.85)))
        for k in range(12):
            a = k * 0.55 + i * 0.4
            pygame.draw.rect(s, (85, 235, 255, alpha), (int(cx + math.cos(a) * (12 + i * 7)), int(cy + 10 + math.sin(a) * (12 + i * 7)), 5, 5))
        return _pixelize_glow(s, (S, S), 2)

    # 6 xuc tu xanh cyan uon song phat sang
    for idx, ox in enumerate((-20, -12, -4, 4, 12, 20)):
        w1 = int(round(math.sin(t * math.pi * 2 + idx * 0.9) * 5))
        w2 = int(round(math.cos(t * math.pi * 2 + idx * 0.9) * 6))
        pts = [(cx + ox, cy + 12), (cx + ox + w1, cy + 28), (cx + ox + w2, cy + 44 + (idx % 2) * 6)]
        pygame.draw.lines(s, (42, 165, 248), False, pts, 5)
        pygame.draw.lines(s, (125, 248, 255), False, pts, 2)

    # Vom sinh vat bay xanh-tim trong suot
    pygame.draw.ellipse(s, (44, 118, 240), (cx - 28, cy - 20, 56, 32))
    pygame.draw.ellipse(s, (132, 212, 255), (cx - 20, cy - 16, 38, 16))
    pygame.draw.ellipse(s, (225, 248, 255), (cx - 12, cy - 13, 16, 6))
    # Vien dia hong-tim phat sang + cac cham den
    pygame.draw.ellipse(s, (195, 48, 215), (cx - 33, cy - 1, 66, 16))
    pygame.draw.ellipse(s, (255, 130, 245), (cx - 27, cy + 2, 54, 9))
    for lx in (-20, -7, 7, 20):
        pygame.draw.circle(s, (255, 235, 255), (cx + lx, cy + 6), 2)

    if mode == "attack" and i in (1, 2):
        _glow_circle(s, (cx, cy + 18), 14, (255, 85, 235), 215)
    if mode == "hit" and i % 2 == 0:
        s.fill((255, 120, 160, 105), special_flags=pygame.BLEND_RGBA_ADD)
    return _pixelize(s, (S, S), pixel_factor=2)


def _draw_alien_boss(mode, i, n):
    """Alien Boss (256x256): khong lo, 8 xuc tu gai tim-den, 4 cang do-tim, loi nguc do ruc dang so."""
    S = 256
    s = pygame.Surface((S, S), pygame.SRCALPHA)
    t = i / max(1, n)
    pulse = math.sin(t * math.pi * 2)
    cx, cy = 128, 124 + int(round(pulse * 4))

    if mode == "death":
        alpha = max(30, int(255 * (1.0 - t * 0.85)))
        _glow_circle(s, (cx, cy), int(38 + t * 88), (255, 65, 90), alpha)
        for k in range(22):
            a = k * 0.30 + i * 0.35
            dist = 20 + int(t * 98) + (k % 3) * 10
            col = (255, 195, 70, alpha) if k % 2 == 0 else (195, 55, 245, alpha)
            pygame.draw.rect(s, col, (int(cx + math.cos(a) * dist), int(cy + math.sin(a) * dist), 8, 8))
        return _pixelize_glow(s, (S, S), 2)

    is_rage = (mode == "rage")
    body_dark = (52, 12, 68) if is_rage else (36, 14, 62)
    body_mid = (162, 34, 178) if is_rage else (124, 42, 196)
    core_col = (255, 32, 62) if is_rage else (255, 58, 108)

    if mode == "appear":
        _glow_circle(s, (cx, cy), int(54 + t * 68), (185, 48, 245), 145)
    elif is_rage:
        _glow_circle(s, (cx, cy), int(106 + pulse * 10), (255, 35, 72), 135)

    # 8 Xuc tu khong lo co dot gai & nut phat sang
    tentacles = [
        (-38, -36, -96, -94, -114, -40),
        (-22, -46, -58, -108, -86, -88),
        (22, -46, 58, -108, 86, -88),
        (38, -36, 96, -94, 114, -40),
        (-54, -14, -108, -32, -118, 18),
        (54, -14, 108, -32, 118, 18),
        (-48, 14, -98, 26, -110, 62),
        (48, 14, 98, 26, 110, 62),
    ]
    for idx, (x0, y0, x1, y1, x2, y2) in enumerate(tentacles):
        w = int(round(math.sin(t * math.pi * 2 + idx * 0.85) * 10))
        slam = 22 if (mode == "attack" and i in (1, 2)) else 0
        p0, p1, p2 = (cx + x0, cy + y0), (cx + x1, cy + y1 + w), (cx + x2, cy + y2 + w + slam)
        pygame.draw.lines(s, body_dark, False, [p0, p1, p2], 18)
        pygame.draw.lines(s, body_mid, False, [p0, p1, p2], 11)
        pygame.draw.lines(s, (220, 102, 255), False, [p0, p1, p2], 4)
        pygame.draw.circle(s, (255, 85, 145), p1, 5)
        pygame.draw.circle(s, (255, 195, 115), p2, 6)

    # 4 Cang giap sac nhon do-tim ben duoi
    for side in (-1, 1):
        for li, (ox, reach) in enumerate(((44, 88), (22, 50))):
            kx, ky = cx + side * (ox + 26), cy + 34 + li * 8
            fx, fy = cx + side * reach, cy + 98 - (8 if mode == "attack" and i == 2 else 0)
            pygame.draw.lines(s, body_dark, False, [(cx + side * ox, cy + 20), (kx, ky), (fx, fy)], 16)
            pygame.draw.polygon(s, (225, 48, 95), [(kx, ky), (fx, fy), (fx - side * 13, fy - 18)])
            pygame.draw.line(s, (255, 155, 175), (kx, ky), (fx, fy), 3)

    # Than giap trung tam + mang xuong tim-den
    pygame.draw.ellipse(s, body_dark, (cx - 66, cy - 60, 132, 116))
    pygame.draw.ellipse(s, body_mid, (cx - 54, cy - 50, 108, 90))
    pygame.draw.polygon(s, (175, 68, 240), [(cx, cy - 88), (cx - 18, cy - 48), (cx + 18, cy - 48)])

    # 6 con mat do ac liet quanh loi
    for ex, ey, er in ((-38, -24, 7), (38, -24, 7), (-46, -6, 5), (46, -6, 5), (-26, -38, 4), (26, -38, 4)):
        pygame.draw.circle(s, (255, 42, 72), (cx + ex, cy + ey), er)
        pygame.draw.circle(s, (255, 242, 175), (cx + ex, cy + ey), max(2, er // 2))

    # LOI NANG LUONG DO RUC GIUA NGUC
    core_r = 28 + int(round(pulse * 3)) + (4 if is_rage else 0)
    _glow_circle(s, (cx, cy - 4), core_r + 16, core_col, 210)
    pygame.draw.circle(s, core_col, (cx, cy - 4), core_r)
    pygame.draw.circle(s, (255, 180, 195), (cx, cy - 4), core_r // 2)
    pygame.draw.line(s, (255, 255, 255), (cx - core_r, cy - 4), (cx + core_r, cy - 4), 4)
    pygame.draw.line(s, (255, 255, 255), (cx, cy - 4 - core_r), (cx, cy - 4 + core_r), 4)

    # Ham rang sac ben duoi loi
    pygame.draw.arc(s, (30, 8, 28), (cx - 28, cy + 20, 56, 22), 3.2, 6.2, 10)
    for tx in (-20, -10, 0, 10, 20):
        pygame.draw.polygon(s, (248, 235, 255), [(cx + tx - 3, cy + 26), (cx + tx + 3, cy + 26), (cx + tx, cy + 34)])

    if mode == "hit" and i % 2 == 0:
        s.fill((255, 130, 130, 115), special_flags=pygame.BLEND_RGBA_ADD)
    return _pixelize(s, (S, S), pixel_factor=2)


def generate_alien_sprites():
    total = 0
    specs = [
        ("alien_normal", _draw_alien_normal, {"move": 4, "attack": 4, "hit": 2, "death": 5}),
        ("alien_fast", _draw_alien_fast, {"move": 4, "attack": 4, "hit": 2, "death": 5}),
        ("alien_tank", _draw_alien_tank, {"move": 4, "attack": 4, "hit": 2, "death": 5}),
        ("alien_flying", _draw_alien_flying, {"move": 4, "attack": 4, "hit": 2, "death": 5}),
        ("alien_boss", _draw_alien_boss, {"appear": 5, "idle": 4, "attack": 4, "rage": 4, "hit": 2, "death": 6}),
    ]
    for folder, fn, modes in specs:
        out_dir = makedir("sprites", folder)
        for mode, n in modes.items():
            frames = [fn(mode, i, n) for i in range(n)]
            total += _save_sequence_and_sheet(frames, out_dir, f"{folder}_{mode}_")
    return total


# ====================================================================
# 3. DAN, HIEU UNG 5 KY NANG (CO GON SONG KHIEN & VONG SONG BOM) + SPRITESHEET
# ====================================================================
def generate_bullets():
    bdir = makedir("bullets")
    p_frames = []
    for i in range(4):
        s = pygame.Surface((32, 32), pygame.SRCALPHA)
        tail = 12 + (i % 2) * 3
        _glow_circle(s, (16, 11), 11, (55, 215, 255), 195)
        pygame.draw.polygon(s, (45, 175, 255, 220), [(11, 13), (21, 13), (16, 13 + tail)])
        pygame.draw.ellipse(s, (105, 248, 255), (10, 3, 12, 18))
        pygame.draw.ellipse(s, (255, 255, 255), (13, 6, 6, 11))
        p_frames.append(_pixelize_glow(s, (32, 32), 2))
    pygame.image.save(p_frames[0], os.path.join(bdir, "plasma_bullet.png"))
    _save_sequence_and_sheet(p_frames, bdir, "plasma_bullet_")

    a_frames = []
    for i in range(4):
        s = pygame.Surface((32, 32), pygame.SRCALPHA)
        col = (80, 245, 115) if i % 2 == 0 else (195, 72, 255)
        _glow_circle(s, (16, 16), 12, col, 195)
        pygame.draw.circle(s, col, (16, 16), 7)
        pygame.draw.circle(s, (245, 255, 235), (16, 16), 3)
        a_frames.append(_pixelize_glow(s, (32, 32), 2))
    pygame.image.save(a_frames[0], os.path.join(bdir, "alien_bullet.png"))
    _save_sequence_and_sheet(a_frames, bdir, "alien_bullet_")
    return len(p_frames) + len(a_frames)


def generate_skill_and_combat_effects():
    total = 0

    # 1. Plasma Shot: muzzle + blue starry explosion hit
    muzzle_frames = []
    for i in range(4):
        s = pygame.Surface((96, 96), pygame.SRCALPHA)
        r = 15 + i * 7
        _glow_circle(s, (48, 48), r, (65, 235, 255), int(235 - i * 45))
        for ang in range(0, 360, 45):
            rad = math.radians(ang + i * 15)
            pygame.draw.line(s, (220, 252, 255, int(240 - i * 48)), (48, 48), (48 + math.cos(rad) * (r + 10), 48 + math.sin(rad) * (r + 10)), 3)
        muzzle_frames.append(_pixelize_glow(s, (96, 96), 2))
    total += _save_sequence_and_sheet(muzzle_frames, makedir("skills", "plasma_shot"), "muzzle_")
    total += _save_sequence_and_sheet(muzzle_frames, makedir("effects", "hit"), "plasma_hit_")

    # 2. Energy Shield: blue hex sphere + RIPPLE WAVE when hit!
    shield_frames, hit_frames = [], []
    for i in range(4):
        for is_hit in (False, True):
            s = pygame.Surface((128, 128), pygame.SRCALPHA)
            base_col = (145, 252, 255) if is_hit else (55, 198, 255)
            _glow_circle(s, (64, 64), 58, base_col, 150 if is_hit else 95)
            pygame.draw.circle(s, (*base_col, 235 if is_hit else 195), (64, 64), 52, 4)
            rot = i * 0.14
            for hx, hy in ((64, 64), (42, 50), (86, 50), (42, 78), (86, 78), (64, 38), (64, 90)):
                pts = [(hx + math.cos(rot + k * math.pi / 3) * 14, hy + math.sin(rot + k * math.pi / 3) * 14) for k in range(6)]
                pygame.draw.polygon(s, (175, 248, 255, 215 if is_hit else 145), pts, 2)
            # Hieu ung gon song lan toa khi khien bi tan cong!
            if is_hit:
                for ring_i in range(2):
                    rr = 26 + ((i * 12 + ring_i * 18) % 34)
                    pygame.draw.circle(s, (235, 255, 255, max(60, 245 - rr * 3)), (64, 64), rr, 3)
            img = _pixelize_glow(s, (128, 128), 2)
            (hit_frames if is_hit else shield_frames).append(img)
    total += _save_sequence_and_sheet(shield_frames, makedir("skills", "energy_shield"), "shield_")
    total += _save_sequence_and_sheet(hit_frames, makedir("skills", "energy_shield"), "shield_hit_")
    total += _save_sequence_and_sheet(hit_frames, makedir("effects", "hit"), "shield_hit_")

    # 3. Plasma Bomb: purple-red core + expanding purple-orange-yellow shockwave explosion
    bomb_frames = []
    for i in range(4):
        s = pygame.Surface((64, 64), pygame.SRCALPHA)
        _glow_circle(s, (32, 32), 26 + (i % 2) * 3, (185, 55, 250), 195)
        pygame.draw.circle(s, (145, 40, 222), (32, 32), 16)
        pygame.draw.circle(s, (255, 62, 88), (32, 32), 9 + (i % 2) * 2)
        pygame.draw.circle(s, (255, 240, 125), (30, 30), 4)
        bomb_frames.append(_pixelize_glow(s, (64, 64), 2))
    total += _save_sequence_and_sheet(bomb_frames, makedir("skills", "plasma_bomb"), "bomb_")

    exp_large = []
    for i in range(6):
        t = i / 5.0
        s = pygame.Surface((192, 192), pygame.SRCALPHA)
        r = int(28 + t * 66)
        alpha = int(250 * (1.0 - t * 0.68))
        # Vong song nang luong tim lan rong + loi cam-vang
        pygame.draw.circle(s, (195, 72, 255, alpha), (96, 96), min(92, r + 16), 5)
        _glow_circle(s, (96, 96), r + 10, (180, 58, 245), int(alpha * 0.7))
        _glow_circle(s, (96, 96), r, (255, 130, 35), alpha)
        _glow_circle(s, (96, 96), int(r * 0.62), (255, 240, 105), alpha)
        for k in range(12):
            ang = k * 0.52 + i * 0.3
            pygame.draw.circle(s, (255, 205, 80, alpha), (int(96 + math.cos(ang) * r), int(96 + math.sin(ang) * r)), max(3, int(11 * (1 - t))))
        exp_large.append(_pixelize_glow(s, (192, 192), 2))
    total += _save_sequence_and_sheet(exp_large, makedir("skills", "plasma_bomb"), "explosion_")
    total += _save_sequence_and_sheet(exp_large, makedir("effects", "explosions"), "large_")

    exp_small = []
    for i in range(5):
        t = i / 4.0
        s = pygame.Surface((96, 96), pygame.SRCALPHA)
        r = int(14 + t * 30)
        alpha = int(245 * (1.0 - t * 0.72))
        _glow_circle(s, (48, 48), r, (255, 135, 45), alpha)
        _glow_circle(s, (48, 48), int(r * 0.55), (255, 245, 145), alpha)
        exp_small.append(_pixelize_glow(s, (96, 96), 2))
    total += _save_sequence_and_sheet(exp_small, makedir("effects", "explosions"), "small_")

    # 4. Laser Storm: warning -> purple beam -> fade
    d4 = makedir("skills", "laser_storm")
    warn_f, beam_f, fade_f = [], [], []
    for i in range(4):
        s = pygame.Surface((160, 72), pygame.SRCALPHA)
        r = 26 + i * 12
        pygame.draw.ellipse(s, (195, 70, 255, 100 + i * 30), (80 - r, 36 - r // 3, r * 2, r * 2 // 3))
        pygame.draw.ellipse(s, (255, 185, 255, 240), (80 - r, 36 - r // 3, r * 2, r * 2 // 3), 3)
        warn_f.append(_pixelize_glow(s, (160, 72), 2))
    for i in range(5):
        s = pygame.Surface((128, 256), pygame.SRCALPHA)
        w = 22 + (i % 2) * 8
        pygame.draw.rect(s, (168, 52, 245, 170), (64 - w, 0, w * 2, 256))
        pygame.draw.rect(s, (235, 140, 255, 235), (64 - w // 2, 0, w, 256))
        pygame.draw.rect(s, (255, 250, 255, 255), (64 - w // 4, 0, max(4, w // 2), 256))
        pygame.draw.ellipse(s, (225, 125, 255, 220), (14, 222, 100, 30))
        beam_f.append(_pixelize_glow(s, (128, 256), 2))
    for i in range(4):
        s = pygame.Surface((128, 256), pygame.SRCALPHA)
        w = max(2, 20 - i * 5)
        alpha = max(35, 210 - i * 50)
        pygame.draw.rect(s, (190, 95, 255, alpha), (64 - w, 0, w * 2, 256))
        fade_f.append(_pixelize_glow(s, (128, 256), 2))
    total += _save_sequence_and_sheet(warn_f, d4, "warning_")
    total += _save_sequence_and_sheet(beam_f, d4, "beam_")
    total += _save_sequence_and_sheet(fade_f, d4, "fade_")

    # 5. Emergency Recovery: green ground ring + plus signs + rising particles
    heal_f = []
    for i in range(6):
        t = i / 5.0
        s = pygame.Surface((144, 144), pygame.SRCALPHA)
        alpha = int(240 * (1.0 - t * 0.42))
        r = 42 + int(t * 14)
        pygame.draw.ellipse(s, (55, 245, 130, alpha // 2), (72 - r, 102 - 14, r * 2, 28))
        pygame.draw.ellipse(s, (140, 255, 185, alpha), (72 - r, 102 - 14, r * 2, 28), 3)
        py_c = int(72 - t * 24)
        pygame.draw.rect(s, (85, 252, 145, alpha), (66, py_c - 16, 12, 32), border_radius=2)
        pygame.draw.rect(s, (85, 252, 145, alpha), (56, py_c - 6, 32, 12), border_radius=2)
        for k in range(8):
            ang = k * 0.8 + i * 0.5
            px = int(72 + math.cos(ang) * 44)
            py = int(106 - ((i * 15 + k * 14) % 78))
            pygame.draw.rect(s, (175, 255, 200, alpha), (px, py, 5, 5))
        heal_f.append(_pixelize_glow(s, (144, 144), 2))
    total += _save_sequence_and_sheet(heal_f, makedir("skills", "emergency_recovery"), "heal_")
    total += _save_sequence_and_sheet(heal_f, makedir("effects", "healing"), "heal_aura_")

    # Hit / Death / Power-Up / Boss FX
    dhit = makedir("effects", "hit")
    ahit_f = [_pixelize_glow(_make_circle_fx(96, 16 + i * 6, (105, 255, 145), 225 - i * 45), (96, 96), 2) for i in range(4)]
    total += _save_sequence_and_sheet(ahit_f, dhit, "alien_hit_")

    pup_f = []
    for i in range(5):
        t = i / 4.0
        s = pygame.Surface((128, 128), pygame.SRCALPHA)
        r = int(24 + t * 34)
        pygame.draw.circle(s, (255, 225, 75, int(235 * (1 - t * 0.55))), (64, 64), r, 4)
        pygame.draw.circle(s, (90, 240, 255, int(215 * (1 - t * 0.55))), (64, 64), max(6, r - 10), 2)
        pup_f.append(_pixelize_glow(s, (128, 128), 2))
    total += _save_sequence_and_sheet(pup_f, dhit, "power_up_")

    death_f = []
    for i in range(6):
        t = i / 5.0
        s = pygame.Surface((128, 128), pygame.SRCALPHA)
        alpha = int(240 * (1.0 - t * 0.78))
        _glow_circle(s, (64, 64), int(18 + t * 38), (110, 245, 130), alpha)
        for k in range(12):
            a = k * 0.52 + i * 0.4
            pygame.draw.rect(s, (185, 95, 255, alpha), (int(64 + math.cos(a) * (10 + t * 44)), int(64 + math.sin(a) * (10 + t * 44)), 6, 6))
        death_f.append(_pixelize_glow(s, (128, 128), 2))
    total += _save_sequence_and_sheet(death_f, makedir("effects", "death"), "alien_death_")

    dboss = makedir("effects", "boss")
    ba_f, bd_f, slam_f, gw_f, gb_f, orb_f = [], [], [], [], [], []
    for i in range(6):
        t = i / 5.0
        s = pygame.Surface((256, 256), pygame.SRCALPHA)
        r = int(34 + t * 88)
        pygame.draw.circle(s, (220, 45, 110, int(235 * (1 - t * 0.5))), (128, 128), r, 6)
        pygame.draw.circle(s, (165, 55, 245, int(215 * (1 - t * 0.6))), (128, 128), max(10, r - 18), 4)
        ba_f.append(_pixelize_glow(s, (256, 256), 2))
    for i in range(8):
        t = i / 7.0
        s = pygame.Surface((256, 256), pygame.SRCALPHA)
        r = int(28 + t * 94)
        alpha = int(250 * (1.0 - t * 0.7))
        _glow_circle(s, (128, 128), r, (255, 65, 85), alpha)
        _glow_circle(s, (128, 128), int(r * 0.65), (255, 225, 85), alpha)
        bd_f.append(_pixelize_glow(s, (256, 256), 2))
    for i in range(6):
        t = i / 5.0
        s = pygame.Surface((220, 120), pygame.SRCALPHA)
        rx, ry = int(28 + t * 78), int(14 + t * 34)
        alpha = int(245 * (1.0 - t * 0.65))
        pygame.draw.ellipse(s, (255, 65, 95, alpha // 2), (110 - rx, 60 - ry, rx * 2, ry * 2))
        pygame.draw.ellipse(s, (255, 175, 85, alpha), (110 - rx, 60 - ry, rx * 2, ry * 2), 5)
        slam_f.append(_pixelize_glow(s, (220, 120), 2))
    for i in range(4):
        s = pygame.Surface((140, 140), pygame.SRCALPHA)
        r = 32 + i * 9
        pygame.draw.circle(s, (255, 45, 80, 75 + i * 28), (70, 70), r)
        pygame.draw.circle(s, (255, 200, 75, 240), (70, 70), r, 3)
        pygame.draw.line(s, (255, 225, 115, 220), (54, 70), (86, 70), 3)
        pygame.draw.line(s, (255, 225, 115, 220), (70, 54), (70, 86), 3)
        gw_f.append(_pixelize_glow(s, (140, 140), 2))
    for i in range(5):
        t = i / 4.0
        s = pygame.Surface((140, 140), pygame.SRCALPHA)
        alpha = int(245 * (1.0 - t * 0.7))
        _glow_circle(s, (70, 70), int(26 + t * 38), (255, 55, 95), alpha)
        _glow_circle(s, (70, 70), int(16 + t * 20), (255, 235, 115), alpha)
        gb_f.append(_pixelize_glow(s, (140, 140), 2))
    for i in range(4):
        s = pygame.Surface((48, 48), pygame.SRCALPHA)
        _glow_circle(s, (24, 24), 20, (255, 55, 120), 205)
        pygame.draw.circle(s, (180, 40, 240), (24, 24), 12)
        pygame.draw.circle(s, (255, 220, 115), (24, 24), 6 + (i % 2) * 2)
        orb_f.append(_pixelize_glow(s, (48, 48), 2))
    total += _save_sequence_and_sheet(ba_f, dboss, "boss_appear_")
    total += _save_sequence_and_sheet(bd_f, dboss, "boss_death_")
    total += _save_sequence_and_sheet(slam_f, dboss, "tentacle_slam_")
    total += _save_sequence_and_sheet(gw_f, dboss, "ground_hazard_warn_")
    total += _save_sequence_and_sheet(gb_f, dboss, "ground_hazard_burst_")
    total += _save_sequence_and_sheet(orb_f, dboss, "boss_orb_")
    return total


def _make_circle_fx(size, radius, rgb, alpha):
    s = pygame.Surface((size, size), pygame.SRCALPHA)
    _glow_circle(s, (size // 2, size // 2), radius, rgb, alpha)
    return s


# ====================================================================
# 4. ICON 5 KY NANG & 6 VAT PHAM PHAT SANG SAC NET (64x64)
# ====================================================================
def _icon_frame(border_col):
    s = pygame.Surface((64, 64), pygame.SRCALPHA)
    pygame.draw.rect(s, (12, 18, 44), (3, 3, 58, 58), border_radius=12)
    _glow_circle(s, (32, 32), 26, border_col, 70)
    pygame.draw.rect(s, border_col, (3, 3, 58, 58), 3, border_radius=12)
    return s


def generate_icons():
    sdir = makedir("icons", "skill_icons")
    bdir = makedir("icons", "buff_icons")
    count = 0

    # 5 Skill Icons
    s = _icon_frame((70, 238, 255))
    for y in (23, 41):
        _glow_circle(s, (41, y), 11, (65, 228, 255), 195)
        pygame.draw.ellipse(s, (105, 248, 255), (14, y - 4, 34, 8))
        pygame.draw.ellipse(s, (255, 255, 255), (30, y - 2, 16, 4))
    pygame.image.save(_pixelize_glow(s, (64, 64), 2), os.path.join(sdir, "plasma_shot.png"))
    count += 1

    s = _icon_frame((65, 205, 255))
    _glow_circle(s, (32, 32), 24, (55, 198, 255), 175)
    pygame.draw.circle(s, (140, 248, 255), (32, 32), 20, 3)
    for hx, hy in ((32, 32), (24, 25), (40, 25), (24, 39), (40, 39)):
        pts = [(hx + math.cos(k * math.pi / 3) * 7, hy + math.sin(k * math.pi / 3) * 7) for k in range(6)]
        pygame.draw.polygon(s, (215, 252, 255), pts, 2)
    pygame.image.save(_pixelize_glow(s, (64, 64), 2), os.path.join(sdir, "energy_shield.png"))
    count += 1

    s = _icon_frame((198, 85, 255))
    _glow_circle(s, (32, 34), 21, (255, 125, 45), 155)
    pygame.draw.circle(s, (148, 42, 224), (32, 34), 15)
    pygame.draw.circle(s, (255, 65, 88), (32, 34), 8)
    pygame.draw.line(s, (255, 230, 85), (36, 20), (45, 12), 3)
    pygame.draw.circle(s, (255, 250, 165), (46, 12), 4)
    pygame.image.save(_pixelize_glow(s, (64, 64), 2), os.path.join(sdir, "plasma_bomb.png"))
    count += 1

    s = _icon_frame((220, 75, 255))
    pygame.draw.ellipse(s, (210, 82, 255), (11, 42, 42, 12), 3)
    for lx in (19, 32, 45):
        pygame.draw.rect(s, (192, 65, 255), (lx - 3, 10, 6, 38))
        pygame.draw.rect(s, (255, 248, 255), (lx - 1, 10, 2, 38))
    pygame.image.save(_pixelize_glow(s, (64, 64), 2), os.path.join(sdir, "laser_storm.png"))
    count += 1

    s = _icon_frame((70, 248, 138))
    pygame.draw.ellipse(s, (78, 248, 148), (12, 44, 40, 10), 2)
    _glow_circle(s, (32, 30), 18, (65, 242, 135), 155)
    pygame.draw.rect(s, (130, 255, 175), (27, 16, 10, 28), border_radius=2)
    pygame.draw.rect(s, (130, 255, 175), (18, 25, 28, 10), border_radius=2)
    pygame.image.save(_pixelize_glow(s, (64, 64), 2), os.path.join(sdir, "emergency_recovery.png"))
    count += 1

    # 6 Buff Icons
    s = _icon_frame((245, 75, 90))
    pygame.draw.rect(s, (222, 42, 62), (14, 20, 36, 28), border_radius=5)
    pygame.draw.rect(s, (218, 228, 242), (24, 13, 16, 8), 3, border_radius=2)
    pygame.draw.rect(s, (255, 255, 255), (29, 25, 6, 18))
    pygame.draw.rect(s, (255, 255, 255), (23, 31, 18, 6))
    pygame.image.save(_pixelize_glow(s, (64, 64), 2), os.path.join(bdir, "medkit.png"))
    count += 1

    s = _icon_frame((70, 238, 255))
    pygame.draw.polygon(s, (55, 185, 255), [(20, 36), (38, 18), (48, 28), (30, 46)])
    pygame.draw.polygon(s, (170, 252, 255), [(25, 35), (38, 22), (43, 27), (30, 40)])
    pygame.draw.polygon(s, (218, 232, 248), [(16, 40), (20, 36), (30, 46), (26, 50)])
    pygame.draw.polygon(s, (218, 232, 248), [(38, 18), (42, 14), (52, 24), (48, 28)])
    pygame.image.save(_pixelize_glow(s, (64, 64), 2), os.path.join(bdir, "energy_cell.png"))
    count += 1

    s = _icon_frame((255, 110, 55))
    pygame.draw.polygon(s, (255, 118, 45), [(48, 14), (24, 38), (28, 42), (52, 18)])
    pygame.draw.polygon(s, (255, 238, 135), [(47, 17), (27, 37), (29, 39), (49, 19)])
    pygame.draw.line(s, (212, 228, 248), (18, 34), (32, 48), 5)
    pygame.draw.line(s, (128, 72, 48), (24, 42), (16, 50), 5)
    pygame.image.save(_pixelize_glow(s, (64, 64), 2), os.path.join(bdir, "damage_boost.png"))
    count += 1

    s = _icon_frame((255, 218, 60))
    pts = [(36, 10), (18, 34), (31, 34), (25, 54), (46, 28), (33, 28)]
    pygame.draw.polygon(s, (255, 198, 42), pts)
    pygame.draw.polygon(s, (255, 252, 195), pts, 2)
    pygame.image.save(_pixelize_glow(s, (64, 64), 2), os.path.join(bdir, "rapid_fire.png"))
    count += 1

    s = _icon_frame((65, 188, 255))
    sp = [(32, 11), (49, 18), (46, 39), (32, 53), (18, 39), (15, 18)]
    pygame.draw.polygon(s, (45, 158, 255), sp)
    pygame.draw.polygon(s, (175, 248, 255), sp, 3)
    pygame.draw.polygon(s, (120, 228, 255), [(32, 17), (43, 22), (41, 36), (32, 46)])
    pygame.image.save(_pixelize_glow(s, (64, 64), 2), os.path.join(bdir, "shield_booster.png"))
    count += 1

    s = _icon_frame((198, 82, 255))
    pygame.draw.polygon(s, (168, 55, 238), [(32, 11), (42, 26), (38, 49), (26, 49), (22, 26)])
    pygame.draw.polygon(s, (218, 128, 255), [(18, 25), (25, 32), (24, 49), (15, 49)])
    pygame.draw.polygon(s, (142, 45, 212), [(46, 25), (50, 49), (40, 49), (39, 32)])
    pygame.draw.polygon(s, (255, 232, 255), [(32, 15), (37, 26), (34, 44), (30, 44), (27, 26)])
    pygame.image.save(_pixelize_glow(s, (64, 64), 2), os.path.join(bdir, "plasma_core.png"))
    count += 1
    return count


def main():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    n_p = generate_player_sprites()
    n_a = generate_alien_sprites()
    n_b = generate_bullets()
    n_f = generate_skill_and_combat_effects()
    n_i = generate_icons()
    pygame.quit()
    print(f"HD_PIXEL_ART_PACK_OK: player={n_p}, aliens={n_a}, bullets={n_b}, effects={n_f}, icons={n_i}")


if __name__ == "__main__":
    main()
