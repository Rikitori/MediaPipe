"""
Thiet ke lai toan bo do hoa Pixel Art 2D cho:
- Nhan vat chinh: ELITE ALIEN HUNTER (128x128/frame, 12+ trang thai & Front/Back/Side)
- 6 loai Alien khac biet hoan toan ve giai phau, ty le, mau sac va hieu ung:
  1. alien_grunt   (80x80)
  2. alien_runner  (72x72)
  3. alien_tank    (144x144)
  4. alien_shooter (96x96)
  5. alien_elite   (112x112)
  6. alien_mutant  (128x128)
"""

import math
import os
import cv2
import numpy as np

from pixel_art_engine import (
    ASSETS_DIR,
    RAMP_CRIMSON,
    RAMP_DARK_STEEL,
    RAMP_ELITE_ARMOR,
    RAMP_GRUNT_SKIN,
    RAMP_GUNMETAL,
    RAMP_MUTANT_PURPLE,
    RAMP_MUTANT_TOXIC,
    RAMP_NAVY,
    RAMP_RUNNER_SKIN,
    RAMP_SHOOTER_SKIN,
    RAMP_SILVER,
    RAMP_TANK_CHITIN,
    RAMP_TANK_HIDE,
    SculptCanvas,
    save_png,
    save_sheet,
)

CHAR_DIR = os.path.join(ASSETS_DIR, "characters")


# ==============================================================================
# 1. NHAN VAT CHINH: ELITE ALIEN HUNTER (64x64 -> 128x128)
# ==============================================================================
def draw_elite_hunter(state="idle", idx=0, total=6, view="front"):
    c = SculptCanvas(64, 64)
    t = idx / float(max(1, total))
    CY = (66, 238, 255)
    CY_HI = (218, 254, 255)

    # Dong hoc khop xuong theo trang thai
    is_move = state in ("walk", "run", "move", "move_left", "move_right", "move_up", "move_down", "move_diagonal")
    amp = 4.2 if state == "run" else (2.8 if is_move else 0.0)
    stride = math.sin(t * math.tau) * amp
    bob = -abs(math.sin(t * math.tau)) * (1.8 if state == "run" else 1.0) if is_move else math.sin(t * math.tau) * 0.8
    lean = 2.5 if state in ("run", "move_right", "move_diagonal") else (-2.5 if state == "move_left" else 0.0)
    recoil = -2.2 if (state == "shoot" and idx % 2 == 1) else 0.0
    facing = -1 if state == "move_left" else 1

    cx = 31.0 + lean * 0.5
    hip_y = 37.5 + bob

    if state == "death":
        # Guc xuong theo tung frame va tan bien thanh hat nang luong
        if idx < 5:
            p = idx / 4.0
            hip_y += p * 11.0
            lean -= p * 7.0
            cx -= p * 3.0
        else:
            # Nam do tren san + tan bien
            c.add_ground_shadow(32, 53, 18, 4)
            c.capsule(16, 48, 34, 49, 4.2, 3.8, RAMP_NAVY)
            c.capsule(34, 49, 47, 51, 3.2, 2.5, RAMP_SILVER)
            c.capsule(12, 46, 17, 47, 4.8, 4.4, RAMP_SILVER)
            c.line(10, 45, 15, 45, CY if idx < 7 else (42, 105, 130), 2)
            c.add_glow(28, 48, 13, CY, intensity=max(0.1, 0.75 - (idx - 5) * 0.14))
            c.apply_dissolve((idx - 4) / 6.0, CY)
            return c.finalize(scale=2)

    c.add_ground_shadow(cx, 57, 11, 3)

    # 1. Balo nang luong Plasma sau lung (2 khe sang xanh + loi rieng)
    bp_x = cx - facing * 8.5 if view != "back" else cx
    if view == "back":
        c.armor_poly([(cx - 8, hip_y - 16), (cx + 8, hip_y - 16), (cx + 7, hip_y - 2), (cx - 7, hip_y - 2)], RAMP_DARK_STEEL)
        c.line(cx - 4, hip_y - 14, cx - 4, hip_y - 5, CY, 2)
        c.line(cx + 4, hip_y - 14, cx + 4, hip_y - 5, CY, 2)
        c.energy_core(cx, hip_y - 9, 2.5, CY, CY_HI, glow_r=9, intensity=0.8)
    else:
        c.armor_poly(
            [(bp_x - 3, hip_y - 16), (bp_x + 3, hip_y - 16), (bp_x + 3.5, hip_y - 4), (bp_x - 3.5, hip_y - 4)],
            RAMP_DARK_STEEL,
        )
        c.line(bp_x, hip_y - 14, bp_x, hip_y - 6, CY, 1)
        c.add_glow(bp_x, hip_y - 10, 7 if state != "skill" else 13, CY, intensity=0.55 if state != "skill" else 1.0)

    # 2. Chan trai & Chan phai co khop dui -> dau goi -> ong chan -> giay chien dau
    for side, phase in ((-1, 1.0), (1, -1.0)):
        hx = cx + side * 4.2
        s_off = stride * phase
        lift = max(0.0, -s_off * 0.45) if is_move else 0.0
        kx = hx + s_off * 0.55 + side * 0.8
        ky = hip_y + 8.5 - lift * 0.6
        ax = hx + s_off + side * 1.2
        ay = 54.0 - lift

        # Giap dui (xanh dam + bac)
        c.capsule(hx, hip_y, kx, ky, 3.3, 2.8, RAMP_NAVY)
        c.capsule(hx, hip_y + 1, kx, ky - 1, 2.4, 2.0, RAMP_SILVER)
        # Giap dau goi
        c.capsule(kx, ky, kx, ky + 1, 2.6, 2.4, RAMP_DARK_STEEL)
        c.px(kx, ky, CY)
        # Giap ong chan
        c.capsule(kx, ky + 1, ax, ay, 2.7, 2.3, RAMP_SILVER)
        c.line(kx + side * 0.8, ky + 2, ax + side * 0.8, ay - 2, CY, 1)
        # Giay chien dau tuong lai + bo phan ho tro di chuyen
        boot_tip = ax + facing * 3.2
        c.armor_poly([(ax - 2.2, ay - 1), (ax + 2.2, ay - 1), (boot_tip + 1.5, ay + 2.8), (ax - 2.6, ay + 2.8)], RAMP_NAVY)
        c.px(ax - facing * 2, ay + 1, CY)

    # 3. Than: Giap bung phan tang + Giap nguc nhieu lop + Loi nang luong tron giua nguc
    chest_y = hip_y - 10.5
    # Giap bung phan tang (segmented abs)
    c.armor_poly([(cx - 5.5, hip_y - 6), (cx + 5.5, hip_y - 6), (cx + 4.8, hip_y + 1), (cx - 4.8, hip_y + 1)], RAMP_DARK_STEEL)
    for ay in (hip_y - 4.5, hip_y - 2.0):
        c.line(cx - 4, ay, cx + 4, ay, RAMP_SILVER[2], 1)
    # Giap nguc nhieu lop (trang bac + xanh duong dam)
    c.armor_poly(
        [(cx - 8.5, chest_y - 5.5), (cx + 8.5, chest_y - 5.5), (cx + 6.5, chest_y + 5.5), (cx - 6.5, chest_y + 5.5)],
        RAMP_NAVY,
    )
    c.armor_poly(
        [(cx - 6.8, chest_y - 4.5), (cx + 6.8, chest_y - 4.5), (cx + 5.0, chest_y + 3.2), (cx - 5.0, chest_y + 3.2)],
        RAMP_SILVER,
    )
    # Duong day nang luong chay doc co the + Loi nang luong giua nguc
    if view != "back":
        c.line(cx - 5, chest_y - 2, cx - 3, hip_y - 1, CY, 1)
        c.line(cx + 5, chest_y - 2, cx + 3, hip_y - 1, CY, 1)
        c.energy_core(cx, chest_y - 0.5, 2.2, CY, CY_HI, glow_r=9 if state != "skill" else 15, intensity=0.85)

    # 4. Co & Dau: Mu bao hiem kin khoa hoc vien tuong + Kinh Cyan + Cam bien 2 ben
    neck_y = chest_y - 6.5
    head_y = neck_y - 5.8
    c.capsule(cx, chest_y - 4.5, cx, neck_y, 3.0, 2.8, RAMP_DARK_STEEL)
    # Mu bao hiem dieu khac
    c.armor_poly(
        [
            (cx - 5.2, head_y - 6.5),
            (cx + 5.2, head_y - 6.5),
            (cx + 7.2, head_y - 1.5),
            (cx + 6.0, head_y + 4.8),
            (cx, head_y + 6.2),
            (cx - 6.0, head_y + 4.8),
            (cx - 7.2, head_y - 1.5),
        ],
        RAMP_SILVER,
    )
    # Mao dinh mu xanh duong dam + thiet bi cam bien 2 ben tai
    c.armor_poly([(cx - 3.2, head_y - 7.0), (cx + 3.2, head_y - 7.0), (cx + 2.2, head_y - 3.0), (cx - 2.2, head_y - 3.0)], RAMP_NAVY)
    c.capsule(cx - 7.2, head_y - 0.5, cx - 7.2, head_y + 2.0, 1.5, 1.5, RAMP_DARK_STEEL)
    c.capsule(cx + 7.2, head_y - 0.5, cx + 7.2, head_y + 2.0, 1.5, 1.5, RAMP_DARK_STEEL)
    c.px(cx - 7, head_y - 1, CY)
    c.px(cx + 7, head_y - 1, CY)

    if view == "back":
        # Khe tan nhiet sau mu
        for vy in (head_y - 2, head_y + 1, head_y + 3):
            c.line(cx - 3, vy, cx + 3, vy, (24, 34, 58), 1)
    else:
        # Kinh quan sat phat sang xanh Cyan
        vx0 = cx - 4.5 if view == "front" else cx - 1.5
        vx1 = cx + 4.5 if view == "front" else cx + 6.2
        c.armor_poly([(vx0, head_y - 2.2), (vx1, head_y - 2.2), (vx1 - 0.8, head_y + 1.8), (vx0 + 0.8, head_y + 1.8)], ((20, 120, 180), (48, 210, 250), CY, CY_HI), seam=False)
        c.line(vx0 + 1, head_y - 1.2, vx1 - 2, head_y - 1.2, CY_HI, 1)
        c.add_glow((vx0 + vx1) * 0.5, head_y, 7, CY, intensity=0.72)

    # 5. Giap vai lon nhieu lop (Pauldrons)
    lsx, lsy = cx - 9.2, chest_y - 3.8
    rsx, rsy = cx + 9.2, chest_y - 3.8
    c.armor_poly([(lsx - 3.5, lsy - 2.5), (lsx + 2.5, lsy - 3.5), (lsx + 3.0, lsy + 3.5), (lsx - 3.5, lsy + 3.0)], RAMP_NAVY)
    c.armor_poly([(lsx - 2.5, lsy - 2.0), (lsx + 1.8, lsy - 2.5), (lsx + 1.5, lsy + 1.2), (lsx - 2.5, lsy + 1.0)], RAMP_SILVER)
    c.px(lsx - 1, lsy, CY)

    c.armor_poly([(rsx - 2.5, rsy - 3.5), (rsx + 3.5, rsy - 2.5), (rsx + 3.5, rsy + 3.0), (rsx - 3.0, rsy + 3.5)], RAMP_NAVY)
    c.armor_poly([(rsx - 1.8, rsy - 2.5), (rsx + 2.5, rsy - 2.0), (rsx + 2.5, rsy + 1.0), (rsx - 1.5, rsy + 1.2)], RAMP_SILVER)
    c.px(rsx + 1, rsy, CY)

    # 6. Canh tay, gang tay cong nghe & Sung Plasma co lon / Khiên / Ky nang
    if state == "attack":
        # Vung luoi kiem Plasma hinh luoi liem sac net
        ang = -1.6 + t * 2.8
        el_x, el_y = rsx + 3, rsy + 5
        hd_x, hd_y = el_x + math.cos(ang) * 7.5, el_y + math.sin(ang) * 6.5
        c.capsule(lsx, lsy + 2, lsx - 3, lsy + 10, 2.3, 2.0, RAMP_SILVER)
        c.capsule(rsx, rsy + 2, el_x, el_y, 2.4, 2.1, RAMP_SILVER)
        c.capsule(el_x, el_y, hd_x, hd_y, 2.1, 2.2, RAMP_NAVY)
        for da in np.linspace(-0.75, 0.75, 20):
            a2 = ang + da
            sx = cx + math.cos(a2) * 19
            sy = chest_y + math.sin(a2) * 16
            c.px(sx, sy, CY_HI)
            c.px(sx + math.cos(a2), sy + math.sin(a2), CY)
        c.add_glow(cx + math.cos(ang) * 17, chest_y + math.sin(ang) * 15, 13, CY, intensity=0.95)
    elif state == "shield":
        # Dua gang tay cong nghe kich hoat khien luc giac
        c.capsule(lsx, lsy + 2, lsx - 2, lsy + 10, 2.3, 2.0, RAMP_SILVER)
        c.capsule(rsx, rsy + 2, rsx + 6, rsy + 4, 2.4, 2.2, RAMP_SILVER)
        c.energy_core(rsx + 8, rsy + 4, 2.0, CY, CY_HI, glow_r=10)
        c.add_ring_glow(rsx + 12, chest_y + 2, 7, 15, CY, t=2, glow_intensity=0.8)
    elif state == "skill":
        # Chap hai tay / tu nang luong toi thuong quanh co the
        c.capsule(lsx, lsy + 2, cx - 3, chest_y + 5, 2.3, 2.1, RAMP_SILVER)
        c.capsule(rsx, rsy + 2, cx + 3, chest_y + 5, 2.3, 2.1, RAMP_SILVER)
        c.energy_core(cx, chest_y + 5, 3.0 + math.sin(t * math.pi) * 2.5, (195, 86, 255), CY_HI, glow_r=17, intensity=1.1)
        c.add_ring_glow(cx, chest_y + 2, 16 + int(t * 6), 8 + int(t * 3), CY, t=1, glow_intensity=0.75)
        c.add_ring_glow(cx, chest_y + 2, 12 + int(t * 5), 18, (210, 88, 255), t=1, glow_intensity=0.65)
    else:
        # Hai tay cam Sung Plasma co lon (co nong phat sang & duong dan nang luong)
        arm_swing = stride * 0.35 if is_move else 0.0
        gx = cx + facing * 3.5 + recoil * facing
        gy = chest_y + 4.5 + arm_swing * 0.4
        # Tay sau do sung
        c.capsule(lsx, lsy + 2, cx - facing * 1.5, gy + 1.5, 2.3, 2.0, RAMP_SILVER)
        # Tay truoc nam co sung
        c.capsule(rsx, rsy + 2, gx + facing * 4.5, gy + 1.0, 2.4, 2.1, RAMP_NAVY)
        # Than Sung Plasma chi tiet nhieu lop
        gun_len = 16.5 * facing
        c.armor_poly(
            [
                (gx - 2 * facing, gy - 3.2),
                (gx + gun_len, gy - 2.6),
                (gx + gun_len + 1.5 * facing, gy + 1.5),
                (gx - 2 * facing, gy + 2.6),
            ],
            RAMP_GUNMETAL,
        )
        c.line(gx + 1 * facing, gy - 1.2, gx + gun_len - 2 * facing, gy - 1.2, RAMP_SILVER[2], 1)
        c.line(gx + 3 * facing, gy, gx + gun_len - 1 * facing, gy, CY, 1)
        muzzle_x = gx + gun_len + 2.0 * facing
        c.energy_core(muzzle_x, gy - 0.5, 1.5 if state != "shoot" else 3.2, CY, CY_HI, glow_r=7 if state != "shoot" else 14, intensity=0.65 if state != "shoot" else 1.25)

    if state == "hit":
        c.apply_hit_flash(0.68 if idx % 2 == 0 else 0.32, (255, 115, 130))
        c.add_glow(cx, chest_y, 16, (255, 62, 82), intensity=0.8)

    return c.finalize(scale=2)  # 128x128


# ==============================================================================
# 2. 6 LOAI ALIEN VOI CAU TRUC CO THE HOAN TOAN KHAC BIET
# ==============================================================================
def draw_alien_grunt(anim="idle", idx=0, total=6):
    """1. ALIEN GRUNT (40x40 -> 80x80): sinh hoc hinh nguoi lung cong, dau lon gan noi, 2 mat vang, rang nhon, tay dai vuot."""
    c = SculptCanvas(40, 40)
    t = idx / float(max(1, total))
    stride = math.sin(t * math.tau) * (3.2 if anim in ("walk", "run", "move") else 0.0)
    bob = math.sin(t * math.tau) * 1.0
    lunge = math.sin(t * math.pi) * 3.5 if anim in ("attack", "special_attack") else 0.0
    cx, hip_y = 20.0 + lunge * 0.4, 24.5 + bob

    c.add_ground_shadow(cx, 35, 9, 2.5)
    # 2 chan sinh hoc (digitigrade)
    for side, ph in ((-1, 1), (1, -1)):
        s = stride * ph
        kx, ky = cx + side * 4.5 + s * 0.5, hip_y + 5.0
        ax, ay = cx + side * 4.0 + s, 34.0
        c.capsule(cx + side * 3.2, hip_y, kx, ky, 2.4, 1.9, RAMP_GRUNT_SKIN)
        c.capsule(kx, ky, ax, ay, 1.9, 1.5, RAMP_GRUNT_SKIN)
        c.spine(ax, ay, ax + side * 1.5, ay + 2, 1.0, RAMP_DARK_STEEL)

    # Lung cong + gai sinh hoc nho sau lung
    chest_y = hip_y - 6.5
    for sy in (-3, 0, 3):
        c.spine(cx - 5, chest_y + sy, cx - 9, chest_y + sy - 2.5, 1.3, RAMP_GRUNT_SKIN)
    c.capsule(cx - 1.5, hip_y, cx + 1.5, chest_y, 5.2, 6.2, RAMP_GRUNT_SKIN)
    # Vung nang luong xanh o nguc
    c.energy_core(cx + 2, chest_y + 1, 2.0, (92, 255, 118), (225, 255, 210), glow_r=8, intensity=0.75)

    # Dau lon gan noi, 2 mat vang phat sang, ham rong rang nhon
    hx, hy = cx + 2.5, chest_y - 6.8
    c.capsule(hx - 1.5, hy - 1, hx + 2.0, hy + 0.5, 5.2, 4.6, RAMP_GRUNT_SKIN)
    c.line(hx - 3, hy - 4, hx + 2, hy - 3, RAMP_GRUNT_SKIN[3], 1)  # gan hop so
    c.energy_core(hx - 1.5, hy - 1.5, 1.2, (255, 232, 68), (255, 255, 220), glow_r=5, intensity=0.8)
    c.energy_core(hx + 3.2, hy - 1.5, 1.2, (255, 232, 68), (255, 255, 220), glow_r=5, intensity=0.8)
    # Mieng rong + rang sac nhon
    c.line(hx - 2, hy + 2.5, hx + 4.5, hy + 2.5, (28, 12, 22), 2)
    for rx in (hx - 1, hx + 1, hx + 3):
        c.px(rx, hy + 2, (245, 252, 230))

    # 2 canh tay dai huong ve phia truoc + mong vuot
    atk_y = -4.0 * math.sin(t * math.pi) if anim in ("attack", "special_attack") else 0.0
    for side in (-1, 1):
        sx, sy = cx + side * 5.2, chest_y - 1.5
        ex, ey = sx + side * 3.5 + lunge, sy + 5.5 + atk_y * 0.5
        wx, wy = ex + side * 2.2 + lunge, ey + 4.5 + atk_y
        c.capsule(sx, sy, ex, ey, 2.1, 1.7, RAMP_GRUNT_SKIN)
        c.capsule(ex, ey, wx, wy, 1.7, 1.4, RAMP_GRUNT_SKIN)
        for cl in (-1.5, 0.5, 2.0):
            c.spine(wx, wy, wx + side * 2.5, wy + cl + 1.5, 0.8, RAMP_SILVER)

    if anim == "special_attack":
        c.add_ring_glow(cx + 2, chest_y + 2, 11, 6, (92, 255, 118), t=1, glow_intensity=0.85)
    elif anim == "hit":
        c.apply_hit_flash(0.72 if idx % 2 == 0 else 0.3)
    elif anim == "death":
        c.apply_dissolve(t, (98, 255, 118))
    return c.finalize(scale=2)  # 80x80


def draw_alien_runner(anim="idle", idx=0, total=6):
    """2. ALIEN RUNNER (36x36 -> 72x72): nho gon, nghieng truoc, chan dai chay nhanh, dau thuon, tim dam + hong neon + motion trail."""
    c = SculptCanvas(36, 36)
    t = idx / float(max(1, total))
    is_fast = anim in ("walk", "run", "move", "attack", "special_attack")
    stride = math.sin(t * math.tau) * (4.8 if anim == "run" else (3.4 if is_fast else 0.6))
    cx, hip_y = 18.0, 21.0 + math.sin(t * math.tau) * 1.2

    # Motion Trail mau tim & hat hong khi chay
    if is_fast:
        for tr in (1, 2):
            c.add_glow(cx - tr * 4.5, hip_y - 3, 7 - tr, (215, 62, 255), intensity=0.45 / tr)
            c.line(cx - tr * 5 - 3, hip_y - 5 + tr * 2, cx - tr * 2, hip_y - 5 + tr * 2, (255, 96, 225, 175), 1)

    c.add_ground_shadow(cx, 32, 8, 2)
    # 2 chan dai chay toc do cao (khop dui -> khop co chan dai -> ban chan nhon)
    for side, ph in ((-1, 1), (1, -1)):
        s = stride * ph
        hx, hy = cx - 2.0 + side * 2.2, hip_y
        kx, ky = hx + 2.5 + s * 0.5, hy + 4.8
        ax, ay = hx - 1.5 + s * 0.9, hy + 8.5
        fx, fy = ax + 3.5 + s * 0.3, 31.5
        c.capsule(hx, hy, kx, ky, 1.9, 1.5, RAMP_RUNNER_SKIN)
        c.capsule(kx, ky, ax, ay, 1.5, 1.2, RAMP_RUNNER_SKIN)
        c.capsule(ax, ay, fx, fy, 1.2, 1.0, RAMP_RUNNER_SKIN)

    # Than manh nghieng manh ve phia truoc + gai nho sau lung + gan hong neon
    c.capsule(cx - 3.5, hip_y, cx + 4.5, hip_y - 5.5, 3.6, 3.8, RAMP_RUNNER_SKIN)
    c.line(cx - 2, hip_y - 1, cx + 4, hip_y - 5, (255, 92, 220), 1)
    for k in range(3):
        c.spine(cx - 2 + k * 2, hip_y - 3 - k * 1.5, cx - 5 + k * 1.5, hip_y - 7 - k * 1.5, 1.0, RAMP_CRIMSON)

    # Dau thuon dai ra phia truoc, mat do phat sang
    hx, hy = cx + 6.5, hip_y - 7.5
    c.capsule(hx - 4.0, hy - 1.5, hx + 3.2, hy + 1.0, 3.4, 2.2, RAMP_RUNNER_SKIN)
    c.energy_core(hx + 1.2, hy - 0.5, 1.1, (255, 52, 72), (255, 225, 225), glow_r=5, intensity=0.95)

    # Canh tay ngan sac nhon
    atk = math.sin(t * math.pi) * 3.0 if anim in ("attack", "special_attack") else 0.0
    c.capsule(cx + 3.0, hip_y - 3.5, cx + 7.5 + atk, hip_y - 0.5, 1.4, 1.1, RAMP_RUNNER_SKIN)
    c.spine(cx + 7.5 + atk, hip_y - 0.5, cx + 11.0 + atk, hip_y + 1.5, 0.9, RAMP_RUNNER_SKIN)

    if anim == "hit":
        c.apply_hit_flash(0.75 if idx % 2 == 0 else 0.3)
    elif anim == "death":
        c.apply_dissolve(t, (245, 86, 235))
    return c.finalize(scale=2)  # 72x72


def draw_alien_tank(anim="idle", idx=0, total=6):
    """3. ALIEN TANK (72x72 -> 144x144): khong lo, vai rat lon, giap xep chong xanh-den co vet nut cam, loi cam o nguc, mat do."""
    c = SculptCanvas(72, 72)
    t = idx / float(max(1, total))
    step = math.sin(t * math.tau) * (3.2 if anim in ("walk", "run", "move") else 0.0)
    bob = abs(math.sin(t * math.tau)) * (1.8 if anim in ("walk", "run", "move") else 0.6)
    cx, hip_y = 36.0, 45.0 - bob
    ORG = (255, 128, 42)
    ORG_HI = (255, 240, 175)

    c.add_ground_shadow(cx, 64, 20, 4.5)

    # 2 chan tru cuc ky chac chan + giap dau goi
    for side, ph in ((-1, 1), (1, -1)):
        s = step * ph
        hx = cx + side * 9.5
        kx, ky = hx + side * 1.5, hip_y + 9.0 + s * 0.35
        ax, ay = hx + side * 1.2, 62.5 + min(0.0, s * 0.4)
        c.capsule(hx, hip_y, kx, ky, 6.0, 5.2, RAMP_TANK_HIDE)
        c.armor_poly([(kx - 5, ky - 3), (kx + 5, ky - 3), (kx + 4, ky + 3), (kx - 4, ky + 3)], RAMP_TANK_CHITIN)
        c.capsule(kx, ky + 1, ax, ay, 5.4, 5.6, RAMP_TANK_CHITIN)
        c.line(kx - 2, ky, kx + 2, ky, ORG, 1)

    # Than rong & giap nguc nhieu lop xep chong
    chest_y = hip_y - 14.0
    c.capsule(cx, hip_y + 1, cx, chest_y - 2, 13.5, 16.5, RAMP_TANK_HIDE)
    # 3 tang tam giap nguc xep chong + vet nut cam phat sang
    for layer_y, w_top, w_bot in ((chest_y - 8, 16, 14), (chest_y - 1, 14, 12), (chest_y + 6, 12, 10)):
        c.armor_poly(
            [(cx - w_top, layer_y), (cx + w_top, layer_y), (cx + w_bot, layer_y + 6.5), (cx - w_bot, layer_y + 6.5)],
            RAMP_TANK_CHITIN,
        )
    c.line(cx - 9, chest_y - 5, cx - 4, chest_y + 2, ORG, 1)
    c.line(cx + 9, chest_y - 5, cx + 4, chest_y + 2, ORG, 1)
    # Loi nang luong mau cam ruc sang o giua nguc
    c.energy_core(cx, chest_y + 1, 4.2, ORG, ORG_HI, glow_r=14, intensity=0.95)

    # Giap vai KHONG LO nhieu lop + gai
    for side in (-1, 1):
        sx, sy = cx + side * 18.0, chest_y - 7.0
        c.armor_poly(
            [(sx - 7 * side, sy - 7), (sx + 6 * side, sy - 4), (sx + 8 * side, sy + 6), (sx - 5 * side, sy + 7)],
            RAMP_TANK_CHITIN,
        )
        c.spine(sx + 3 * side, sy - 5, sx + 9 * side, sy - 11, 2.5, RAMP_DARK_STEEL)
        c.line(sx - 2 * side, sy - 2, sx + 4 * side, sy + 3, ORG, 1)

    # Dau nho nam sau ben trong giap, mat do phat sang
    hy = chest_y - 11.5
    c.armor_poly([(cx - 7, hy - 5), (cx + 7, hy - 5), (cx + 6, hy + 4), (cx - 6, hy + 4)], RAMP_TANK_HIDE)
    c.energy_core(cx - 3.0, hy - 1, 1.4, (255, 48, 62), (255, 220, 220), glow_r=5, intensity=0.9)
    c.energy_core(cx + 3.0, hy - 1, 1.4, (255, 48, 62), (255, 220, 220), glow_r=5, intensity=0.9)

    # 2 canh tay cuc lon + giap cang tay + nam tay / song xung kich khi tan cong
    slam = math.sin(t * math.pi) * 8.0 if anim in ("attack", "special_attack") else 0.0
    for side in (-1, 1):
        sx, sy = cx + side * 19.0, chest_y - 1.0
        ex, ey = sx + side * 5.0, sy + 11.0 - slam * 0.4
        wx, wy = ex + side * 2.0, ey + 11.0 + slam * 0.6
        c.capsule(sx, sy, ex, ey, 5.2, 4.6, RAMP_TANK_HIDE)
        c.capsule(ex, ey, wx, wy, 5.4, 5.0, RAMP_TANK_CHITIN)
        for cl in (-3, 0, 3):
            c.spine(wx + cl, wy + 2, wx + cl * 1.2, wy + 6.5, 1.3, RAMP_SILVER)

    if anim in ("attack", "special_attack") and idx >= total // 2:
        c.add_ring_glow(cx, 62, 22, 6, ORG, t=2, glow_intensity=0.95)
    elif anim == "hit":
        c.apply_hit_flash(0.68 if idx % 2 == 0 else 0.3)
    elif anim == "death":
        c.apply_dissolve(t, ORG)
    return c.finalize(scale=2)  # 144x144


def draw_alien_shooter(anim="idle", idx=0, total=6):
    """4. ALIEN SHOOTER (48x48 -> 96x96): cao gay, dau lon 1 mat tim, ong nang luong vai, 1 tay bien doi thanh phao Plasma."""
    c = SculptCanvas(48, 48)
    t = idx / float(max(1, total))
    bob = math.sin(t * math.tau) * 1.3
    stride = math.sin(t * math.tau) * (2.5 if anim in ("walk", "run", "move") else 0.0)
    cx, hip_y = 22.0, 29.0 + bob
    VIO = (188, 86, 255)
    CY = (92, 224, 255)

    c.add_ground_shadow(cx, 43, 8, 2.2)
    # 2 chan dai manh
    for side, ph in ((-1, 1), (1, -1)):
        s = stride * ph
        kx, ky = cx + side * 3.5 + s * 0.5, hip_y + 6.5
        ax, ay = cx + side * 3.0 + s, 42.0
        c.capsule(cx + side * 2.5, hip_y, kx, ky, 2.0, 1.5, RAMP_SHOOTER_SKIN)
        c.capsule(kx, ky, ax, ay, 1.5, 1.2, RAMP_SHOOTER_SKIN)

    # Than gay + duong sang xanh-tim + loi nguc + ong nang luong tren vai
    chest_y = hip_y - 9.5
    c.capsule(cx, hip_y, cx, chest_y, 3.6, 4.6, RAMP_SHOOTER_SKIN)
    c.line(cx, hip_y - 1, cx, chest_y + 2, CY, 1)
    c.energy_core(cx, chest_y + 1, 2.2, VIO, (245, 225, 255), glow_r=9, intensity=0.85)
    # Ong nang luong tren 2 vai
    for side in (-1, 1):
        c.capsule(cx + side * 5.0, chest_y - 2, cx + side * 7.5, chest_y - 7.5, 1.5, 1.2, RAMP_DARK_STEEL)
        c.energy_core(cx + side * 7.5, chest_y - 7.5, 1.2, CY, glow_r=5, intensity=0.7)

    # Dau lon & 1 mat nang luong mau tim ruc sang
    hy = chest_y - 7.5
    c.capsule(cx, hy - 2.5, cx, hy + 2.0, 5.4, 4.2, RAMP_SHOOTER_SKIN)
    c.energy_core(cx + 1.0, hy - 0.5, 2.6, VIO, (255, 240, 255), glow_r=10, intensity=1.0)

    # Tay trai dai thuong
    c.capsule(cx - 4.5, chest_y - 1, cx - 9.0, chest_y + 7.5, 1.6, 1.2, RAMP_SHOOTER_SKIN)
    # Tay phai bien doi thanh PHAO NANG LUONG PLASMA SINH HOC + vong xoay quanh nong
    c.capsule(cx + 4.5, chest_y - 1, cx + 11.5, chest_y + 1.5, 2.4, 3.2, RAMP_SHOOTER_SKIN)
    c.armor_poly([(cx + 9, chest_y - 2), (cx + 19, chest_y - 1.5), (cx + 19, chest_y + 4.5), (cx + 9, chest_y + 4.5)], RAMP_DARK_STEEL)
    c.line(cx + 10, chest_y + 1.5, cx + 18, chest_y + 1.5, VIO, 2)
    charge = 3.2 if anim in ("attack", "special_attack") else 1.8
    c.energy_core(cx + 20, chest_y + 1.5, charge, VIO, (255, 248, 255), glow_r=11 if anim in ("attack", "special_attack") else 7, intensity=1.1)
    c.add_ring_glow(cx + 17, chest_y + 1.5, 2, 5 + (idx % 2), CY, t=1, glow_intensity=0.7)

    if anim == "hit":
        c.apply_hit_flash(0.72 if idx % 2 == 0 else 0.3)
    elif anim == "death":
        c.apply_dissolve(t, VIO)
    return c.finalize(scale=2)  # 96x96


def draw_alien_elite(anim="idle", idx=0, total=6):
    """5. ALIEN ELITE (56x56 -> 112x112): chien binh can doi, giap den-tim-do, mu 2 sung nang luong, mong vuot nang luong, aura do-tim."""
    c = SculptCanvas(56, 56)
    t = idx / float(max(1, total))
    bob = math.sin(t * math.tau) * 1.1
    stride = math.sin(t * math.tau) * (3.6 if anim in ("walk", "run", "move") else 0.0)
    cx, hip_y = 28.0, 34.0 + bob
    RED = (255, 52, 86)
    PUR = (195, 68, 255)

    # Aura chien binh do-tim
    c.add_glow(cx, hip_y - 8, 20, PUR, intensity=0.42 + 0.15 * math.sin(t * math.tau))
    c.add_ground_shadow(cx, 50, 11, 2.8)

    # Gai phat sang sau lung
    for side in (-1, 1):
        c.spine(cx + side * 4, hip_y - 14, cx + side * 12, hip_y - 23, 2.0, RAMP_CRIMSON)
        c.spine(cx + side * 5, hip_y - 10, cx + side * 14, hip_y - 15, 1.8, RAMP_ELITE_ARMOR)

    # 2 chan chien binh can doi
    for side, ph in ((-1, 1), (1, -1)):
        s = stride * ph
        kx, ky = cx + side * 4.5 + s * 0.5, hip_y + 7.5
        ax, ay = cx + side * 4.5 + s, 48.5
        c.capsule(cx + side * 3.8, hip_y, kx, ky, 2.8, 2.3, RAMP_ELITE_ARMOR)
        c.capsule(kx, ky, ax, ay, 2.3, 2.0, RAMP_DARK_STEEL)
        c.px(kx, ky, RED)

    # Than giap sinh hoc-may moc + loi nang luong DO o nguc
    chest_y = hip_y - 10.5
    c.armor_poly([(cx - 8, chest_y - 5), (cx + 8, chest_y - 5), (cx + 5.5, hip_y + 1), (cx - 5.5, hip_y + 1)], RAMP_ELITE_ARMOR)
    c.energy_core(cx, chest_y, 2.6, RED, (255, 225, 230), glow_r=10, intensity=0.95)

    # Giap vai lon + Mu giap 2 sung nang luong + mat do
    for side in (-1, 1):
        c.armor_poly(
            [(cx + side * 7, chest_y - 7), (cx + side * 14, chest_y - 4), (cx + side * 12, chest_y + 2), (cx + side * 7, chest_y + 1)],
            RAMP_ELITE_ARMOR,
        )
    hy = chest_y - 9.5
    c.armor_poly([(cx - 5, hy - 4), (cx + 5, hy - 4), (cx + 5.5, hy + 3), (cx, hy + 5), (cx - 5.5, hy + 3)], RAMP_ELITE_ARMOR)
    # 2 sung nang luong tren mu
    c.spine(cx - 4, hy - 3, cx - 10, hy - 11, 1.8, RAMP_CRIMSON)
    c.spine(cx + 4, hy - 3, cx + 10, hy - 11, 1.8, RAMP_CRIMSON)
    c.energy_core(cx - 2.2, hy, 1.1, RED, glow_r=4, intensity=0.95)
    c.energy_core(cx + 2.2, hy, 1.1, RED, glow_r=4, intensity=0.95)

    # 2 tay co MONG VUOT NANG LUONG phat sang
    sw = math.sin(t * math.pi) * 6.0 if anim in ("attack", "special_attack") else 0.0
    for side in (-1, 1):
        sx, sy = cx + side * 11.0, chest_y - 1.0
        wx, wy = sx + side * 5.0, sy + 9.0 - sw
        c.capsule(sx, sy, wx, wy, 2.2, 2.0, RAMP_ELITE_ARMOR)
        c.spine(wx, wy, wx + side * 7.5, wy + 5.0 - sw * 0.5, 1.6, RAMP_CRIMSON)
        c.add_glow(wx + side * 5, wy + 3, 7, RED, intensity=0.75)

    if anim == "special_attack":
        c.add_ring_glow(cx, chest_y + 2, 18, 9, RED, t=2, glow_intensity=0.9)
    elif anim == "hit":
        c.apply_hit_flash(0.72 if idx % 2 == 0 else 0.3)
    elif anim == "death":
        c.apply_dissolve(t, RED)
    return c.finalize(scale=2)  # 112x112


def draw_alien_mutant(anim="idle", idx=0, total=6):
    """6. ALIEN MUTANT (64x64 -> 128x128): bat doi xung, xanh la + tim, nhieu mat nho, tui doc lung, 1 tay vuot lon + 1 tay xuc tu."""
    c = SculptCanvas(64, 64)
    t = idx / float(max(1, total))
    bob = math.sin(t * math.tau) * 1.4
    stride = math.sin(t * math.tau) * (2.8 if anim in ("walk", "run", "move") else 0.0)
    cx, hip_y = 32.0, 41.0 + bob
    TOX = (88, 255, 96)
    TOX_HI = (224, 255, 195)

    # Vung doc & khoi doc duoi chan
    c.add_ground_shadow(cx, 57, 17, 4)
    c.add_ring_glow(cx, 56, 16, 4, TOX, t=1, glow_intensity=0.65)

    # Cac tui doc phat sang moc lech sau lung & vai (bat doi xung)
    for px, py, pr in ((cx - 11, hip_y - 20, 5.2), (cx - 4, hip_y - 24, 4.2), (cx + 12, hip_y - 18, 6.0), (cx + 6, hip_y - 22, 3.8)):
        c.capsule(px, py, px, py + 1, pr, pr * 0.9, RAMP_MUTANT_TOXIC)
        c.add_glow(px, py, int(pr * 2.2), TOX, intensity=0.55)

    # 2 chan dot bien khong doi xung
    for side, ph, rad in ((-1, 1, 4.6), (1, -1, 3.8)):
        s = stride * ph
        kx, ky = cx + side * 8.0 + s * 0.4, hip_y + 7.5
        ax, ay = cx + side * 7.5 + s, 55.5
        c.capsule(cx + side * 6.5, hip_y, kx, ky, rad, rad * 0.85, RAMP_MUTANT_PURPLE)
        c.capsule(kx, ky, ax, ay, rad * 0.85, rad * 0.9, RAMP_MUTANT_TOXIC)

    # Than bien dang sinh hoc + mach doc + loi doc o nguc
    chest_y = hip_y - 11.5
    c.capsule(cx - 2, hip_y + 1, cx + 2, chest_y - 2, 11.5, 13.5, RAMP_MUTANT_PURPLE)
    c.line(cx - 7, chest_y - 4, cx - 2, hip_y - 2, TOX, 1)
    c.line(cx + 8, chest_y - 2, cx + 2, hip_y - 3, TOX, 1)
    c.energy_core(cx, chest_y + 1, 4.2, TOX, TOX_HI, glow_r=15, intensity=1.0)

    # Dau co nhieu gai & nhieu mat nho phat sang
    hx, hy = cx - 1.5, chest_y - 10.5
    c.capsule(hx - 2, hy, hx + 3, hy + 1, 7.2, 6.2, RAMP_MUTANT_PURPLE)
    for gx, gy in ((-5, -7), (0, -9), (5, -6), (-7, -3)):
        c.spine(hx + gx * 0.6, hy + gy * 0.6, hx + gx * 1.4, hy + gy * 1.5, 1.5, RAMP_MUTANT_TOXIC)
    for ex, ey in ((-3, -1), (0, -3), (3, -1), (2, 1), (-2, 2)):
        c.energy_core(hx + ex, hy + ey, 1.0, TOX, TOX_HI, glow_r=3, intensity=0.85)

    # Tay trai: Canh tay vuot khong lo dot bien
    slam = math.sin(t * math.pi) * 6.0 if anim in ("attack", "special_attack") else 0.0
    c.capsule(cx - 12, chest_y - 2, cx - 19, chest_y + 9 - slam * 0.5, 5.2, 4.8, RAMP_MUTANT_PURPLE)
    c.capsule(cx - 19, chest_y + 9 - slam * 0.5, cx - 21, chest_y + 18 + slam * 0.4, 5.0, 4.4, RAMP_MUTANT_TOXIC)
    for cl in (-3, 0, 3):
        c.spine(cx - 21 + cl, chest_y + 20, cx - 22 + cl * 1.3, chest_y + 25, 1.2, RAMP_SILVER)

    # Tay phai: Canh tay XUC TU uon luon phong doc
    wob = math.sin(t * math.tau) * 4.5
    pts = [
        (cx + 12, chest_y - 1),
        (cx + 18, chest_y + 4 + wob * 0.4),
        (cx + 23, chest_y + 10 - wob * 0.5),
        (cx + 26, chest_y + 18 + wob * 0.7),
    ]
    for k in range(len(pts) - 1):
        c.capsule(pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1], 3.4 - k * 0.8, 2.6 - k * 0.7, RAMP_MUTANT_TOXIC)
    c.add_glow(pts[-1][0], pts[-1][1], 9, TOX, intensity=0.85)

    if anim == "special_attack":
        c.add_ring_glow(cx, chest_y + 12, 24, 9, TOX, t=2, glow_intensity=1.0)
    elif anim == "hit":
        c.apply_hit_flash(0.70 if idx % 2 == 0 else 0.3)
    elif anim == "death":
        c.apply_dissolve(t, TOX)
    return c.finalize(scale=2)  # 128x128


def main():
    os.makedirs(CHAR_DIR, exist_ok=True)
    # 1. ELITE ALIEN HUNTER standalone + Front/Back/Side + 12+ Sprite Sheets
    save_png(draw_elite_hunter("idle", 0, 6, "front"), os.path.join(CHAR_DIR, "player.png"))
    save_png(draw_elite_hunter("idle", 0, 6, "front"), os.path.join(ASSETS_DIR, "player", "player_front.png"))
    save_png(draw_elite_hunter("idle", 0, 6, "back"), os.path.join(ASSETS_DIR, "player", "player_back.png"))
    save_png(draw_elite_hunter("walk", 1, 8, "side"), os.path.join(ASSETS_DIR, "player", "player_side.png"))

    player_sheets = [
        ("idle", "idle/player_idle.png", 6, "front"),
        ("walk", "move/player_walk.png", 8, "side"),
        ("run", "move/player_run.png", 8, "side"),
        ("walk", "move/player_move.png", 8, "side"),
        ("move_left", "move/player_move_left.png", 6, "side"),
        ("move_right", "move/player_move_right.png", 6, "side"),
        ("move_up", "move/player_move_up.png", 6, "back"),
        ("move_down", "move/player_move_down.png", 6, "front"),
        ("move_diagonal", "move/player_move_diagonal.png", 6, "side"),
        ("shoot", "shoot/player_shoot.png", 8, "side"),
        ("attack", "attack/player_attack.png", 8, "side"),
        ("shield", "shield/player_shield.png", 6, "front"),
        ("skill", "shoot/player_skill.png", 10, "front"),
        ("hit", "hit/player_hit.png", 4, "front"),
        ("death", "death/player_death.png", 10, "front"),
    ]
    for st, rel, cnt, vw in player_sheets:
        frames = [draw_elite_hunter(st, i, cnt, vw) for i in range(cnt)]
        save_sheet(frames, os.path.join(ASSETS_DIR, "player", rel))

    # 2. 6 ALIENS standalone + 8 Sprite Sheets each (idle, walk, run, move, attack, special_attack, hit, death)
    aliens = [
        ("grunt", draw_alien_grunt),
        ("runner", draw_alien_runner),
        ("tank", draw_alien_tank),
        ("shooter", draw_alien_shooter),
        ("elite", draw_alien_elite),
        ("mutant", draw_alien_mutant),
    ]
    alien_anims = [
        ("idle", 6),
        ("walk", 8),
        ("run", 8),
        ("move", 8),
        ("attack", 8),
        ("special_attack", 10),
        ("hit", 4),
        ("death", 10),
    ]
    for name, fn in aliens:
        save_png(fn("idle", 0, 6), os.path.join(CHAR_DIR, f"alien_{name}.png"))
        for aname, cnt in alien_anims:
            frames = [fn(aname, i, cnt) for i in range(cnt)]
            save_sheet(frames, os.path.join(ASSETS_DIR, "enemies", name, f"{name}_{aname}.png"))

    print("REDESIGN_PLAYER_AND_6_ALIENS_OK")


if __name__ == "__main__":
    main()
