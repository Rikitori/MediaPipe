"""
Thiet ke lai toan bo do hoa Pixel Art 2D cap cao cho 3 BOSS CHINH & 1 FINAL BOSS:
  1. BOSS 1 - ALIEN COMMANDER    (256x256/frame -> assets/characters/alien_commander.png + assets/bosses/commander/)
  2. BOSS 2 - ALIEN MUTANT KING  (256x256/frame -> assets/characters/alien_mutant_king.png + assets/bosses/mutant_king/)
  3. BOSS 3 - ALIEN OVERLORD     (256x256/frame -> assets/characters/alien_overlord.png + assets/bosses/overlord/)
  4. FINAL BOSS - THE ULTIMATE DESTROYER (320x320/frame -> assets/characters/ultimate_destroyer.png +
     assets/bosses/ultimate_destroyer/, co 5 trang thai Phase rieng biet: Cosmic Awakening, Dimension Break,
     Galaxy Destruction, Absolute Rage, Final Judgment)

Moi Boss deu co cac Sprite Sheet rieng:
  idle (6f), walk (8f), move (8f), attack (8f), special_attack (10f), skill (10f),
  hit (4f), death (10f), spawn (12f), phase_change (12f), enrage (8f), ultimate_attack (10f)
"""

import math
import os
import numpy as np

from pixel_art_engine import (
    ASSETS_DIR,
    RAMP_CMD_ARMOR,
    RAMP_COSMIC,
    RAMP_CRIMSON,
    RAMP_DARK_STEEL,
    RAMP_GOLD,
    RAMP_GUNMETAL,
    RAMP_MUTANT_PURPLE,
    RAMP_MUTANT_TOXIC,
    RAMP_OVERLORD,
    RAMP_SILVER,
    SculptCanvas,
    save_png,
    save_sheet,
)

CHAR_DIR = os.path.join(ASSETS_DIR, "characters")


# ==============================================================================
# BOSS 1: ALIEN COMMANDER (128x128 -> 256x256)
# ==============================================================================
def draw_boss_commander(anim="idle", idx=0, total=6):
    c = SculptCanvas(128, 128)
    t = idx / float(max(1, total))
    pulse = 0.5 + 0.5 * math.sin(t * math.tau)
    bob = math.sin(t * math.tau) * 2.2
    stride = math.sin(t * math.tau) * (5.0 if anim in ("walk", "move") else 0.0)
    cx, hip_y = 64.0, 82.0 + bob
    ORG = (255, 118, 42)
    ORG_HI = (255, 244, 185)
    RED = (255, 48, 72)

    if anim == "spawn":
        c.add_ring_glow(cx, 108, 34, 9, ORG, t=2, glow_intensity=1.0)
        c.add_glow(cx, 64, 48, RED, intensity=0.8 * (1.0 - t * 0.4))
        hip_y -= (1.0 - t) * 22.0

    # Aura do cam quanh Boss
    c.add_glow(cx, hip_y - 24, 46 if anim != "enrage" else 56, ORG if anim != "enrage" else RED, intensity=0.45 + 0.25 * pulse)
    c.add_ground_shadow(cx, 114, 34, 7)

    # Bo phan phat sang sau lung + ao choang chien binh do sam
    c.armor_poly([(cx - 24, hip_y - 36), (cx + 24, hip_y - 36), (cx + 36, 110), (cx - 36, 110)], RAMP_CRIMSON)
    for side in (-1, 1):
        c.spine(cx + side * 14, hip_y - 42, cx + side * 28, hip_y - 62, 4.0, RAMP_DARK_STEEL)
        c.energy_core(cx + side * 26, hip_y - 59, 3.0, ORG, ORG_HI, glow_r=11)

    # 2 chan giap chien binh khong lo (dui -> goi -> ong chan -> giay boc bac)
    for side, ph in ((-1, 1), (1, -1)):
        s = stride * ph
        hx = cx + side * 12.0
        kx, ky = hx + side * 2.5, hip_y + 15.0 + s * 0.4
        ax, ay = hx + side * 2.0, 110.0 + min(0.0, s * 0.5)
        c.capsule(hx, hip_y, kx, ky, 7.8, 6.8, RAMP_CMD_ARMOR)
        c.armor_poly([(kx - 6, ky - 4), (kx + 6, ky - 4), (kx + 5, ky + 4), (kx - 5, ky + 4)], RAMP_SILVER)
        c.capsule(kx, ky + 2, ax, ay, 7.2, 6.8, RAMP_CMD_ARMOR)
        c.armor_poly([(ax - 7, ay - 2), (ax + 7, ay - 2), (ax + 9, ay + 6), (ax - 9, ay + 6)], RAMP_SILVER)

    # Than giap xanh den + mang giap kim loai bac nhieu lop + Loi Plasma cam ruc sang
    chest_y = hip_y - 24.0
    c.armor_poly([(cx - 16, hip_y - 12), (cx + 16, hip_y - 12), (cx + 12, hip_y + 3), (cx - 12, hip_y + 3)], RAMP_DARK_STEEL)
    c.armor_poly([(cx - 24, chest_y - 14), (cx + 24, chest_y - 14), (cx + 18, chest_y + 14), (cx - 18, chest_y + 14)], RAMP_CMD_ARMOR)
    c.armor_poly([(cx - 19, chest_y - 11), (cx + 19, chest_y - 11), (cx + 13, chest_y + 8), (cx - 13, chest_y + 8)], RAMP_SILVER)
    c.energy_core(cx, chest_y - 1, 6.5, ORG, ORG_HI, glow_r=22, intensity=1.05 + 0.2 * pulse)

    # Giap vai khong lo co thiet bi nang luong
    for side in (-1, 1):
        sx, sy = cx + side * 26.0, chest_y - 10.0
        c.armor_poly([(sx - 9 * side, sy - 10), (sx + 10 * side, sy - 6), (sx + 12 * side, sy + 9), (sx - 7 * side, sy + 10)], RAMP_CMD_ARMOR)
        c.armor_poly([(sx - 6 * side, sy - 8), (sx + 7 * side, sy - 5), (sx + 7 * side, sy + 3), (sx - 5 * side, sy + 3)], RAMP_SILVER)
        c.energy_core(sx + 2 * side, sy + 3, 2.5, ORG, ORG_HI, glow_r=9)

    # Dau chien binh co SUNG LON + mat do phat sang
    hy = chest_y - 22.0
    c.capsule(cx, chest_y - 12, cx, hy + 8, 6.5, 6.0, RAMP_DARK_STEEL)
    c.armor_poly([(cx - 10, hy - 9), (cx + 10, hy - 9), (cx + 12, hy + 2), (cx, hy + 10), (cx - 12, hy + 2)], RAMP_CMD_ARMOR)
    c.armor_poly([(cx - 7, hy - 8), (cx + 7, hy - 8), (cx + 6, hy - 2), (cx - 6, hy - 2)], RAMP_SILVER)
    # 2 sung lon cong len tren dau
    c.spine(cx - 8, hy - 7, cx - 22, hy - 24, 3.8, RAMP_SILVER)
    c.spine(cx + 8, hy - 7, cx + 22, hy - 24, 3.8, RAMP_SILVER)
    c.energy_core(cx - 4.5, hy + 1, 2.0, RED, (255, 225, 225), glow_r=7, intensity=1.0)
    c.energy_core(cx + 4.5, hy + 1, 2.0, RED, (255, 225, 225), glow_r=7, intensity=1.0)

    # Tay trai: ENERGY BLADE (kiem nang luong cam do) | Tay phai: PLASMA CANNON khong lo
    atk = math.sin(t * math.pi) * 10.0 if anim in ("attack", "special_attack", "skill", "ultimate_attack") else 0.0
    # Tay trai + Energy Blade
    c.capsule(cx - 28, chest_y - 2, cx - 38, chest_y + 16 - atk * 0.5, 6.2, 5.5, RAMP_CMD_ARMOR)
    c.capsule(cx - 38, chest_y + 16 - atk * 0.5, cx - 44, chest_y + 30 - atk, 5.5, 5.0, RAMP_SILVER)
    c.spine(cx - 44, chest_y + 30 - atk, cx - 54, chest_y + 52 - atk * 1.3, 4.2, RAMP_CRIMSON)
    c.line(cx - 44, chest_y + 30 - atk, cx - 53, chest_y + 50 - atk * 1.3, ORG_HI, 2)
    c.add_glow(cx - 49, chest_y + 42 - atk, 16, ORG, intensity=0.85)

    # Tay phai + Plasma Cannon
    c.capsule(cx + 28, chest_y - 2, cx + 38, chest_y + 14, 6.2, 5.6, RAMP_CMD_ARMOR)
    c.armor_poly([(cx + 32, chest_y + 12), (cx + 50, chest_y + 12), (cx + 52, chest_y + 34), (cx + 32, chest_y + 34)], RAMP_GUNMETAL)
    c.line(cx + 42, chest_y + 14, cx + 42, chest_y + 32, ORG, 3)
    c.energy_core(cx + 42, chest_y + 36, 4.0 + atk * 0.35, ORG, ORG_HI, glow_r=16 + int(atk), intensity=1.15)

    if anim in ("phase_change", "ultimate_attack"):
        c.add_ring_glow(cx, chest_y, 38 + int(t * 14), 16 + int(t * 6), ORG, t=2, glow_intensity=1.0)
    elif anim == "hit":
        c.apply_hit_flash(0.68 if idx % 2 == 0 else 0.3)
    elif anim == "death":
        c.apply_dissolve(t, ORG)
    return c.finalize(scale=2)  # 256x256


# ==============================================================================
# BOSS 2: ALIEN MUTANT KING (128x128 -> 256x256)
# ==============================================================================
def draw_boss_mutant_king(anim="idle", idx=0, total=6):
    c = SculptCanvas(128, 128)
    t = idx / float(max(1, total))
    pulse = 0.5 + 0.5 * math.sin(t * math.tau)
    bob = math.sin(t * math.tau) * 2.5
    stride = math.sin(t * math.tau) * (4.5 if anim in ("walk", "move") else 0.0)
    cx, hip_y = 64.0, 84.0 + bob
    TOX = (86, 255, 96)
    TOX_HI = (224, 255, 195)

    if anim == "spawn":
        c.add_ring_glow(cx, 112, 42, 11, TOX, t=2, glow_intensity=1.1)
        hip_y -= (1.0 - t) * 20.0

    # Poison Aura
    c.add_glow(cx, hip_y - 20, 52, TOX, intensity=0.45 + 0.22 * pulse)
    c.add_ground_shadow(cx, 116, 40, 8)

    # 4 Xuc tu khong lo uon luon tu 2 ben lung
    chest_y = hip_y - 24.0
    for side in (-1, 1):
        for k in range(2):
            wob = math.sin(t * math.tau + k * 1.8 + side) * 7.0
            p0 = (cx + side * 20, chest_y - 8 + k * 14)
            p1 = (cx + side * 38, chest_y - 18 + k * 18 + wob * 0.5)
            p2 = (cx + side * 52, chest_y - 6 + k * 24 - wob * 0.6)
            p3 = (cx + side * 56, chest_y + 12 + k * 22 + wob * 0.8)
            for j, (a, b) in enumerate(((p0, p1), (p1, p2), (p2, p3))):
                c.capsule(a[0], a[1], b[0], b[1], 5.6 - j * 1.4, 4.2 - j * 1.2, RAMP_MUTANT_PURPLE)
            c.energy_core(p3[0], p3[1], 2.5, TOX, TOX_HI, glow_r=9)

    # Gai lung & tui doc khong lo phia sau
    for ox, oy, r in ((-22, -26, 8.5), (-8, -34, 7.5), (10, -33, 8.0), (24, -24, 9.0)):
        c.capsule(cx + ox, chest_y + oy, cx + ox, chest_y + oy + 2, r, r * 0.9, RAMP_MUTANT_TOXIC)
        c.spine(cx + ox, chest_y + oy - r + 1, cx + ox * 1.25, chest_y + oy - r - 11, 3.0, RAMP_MUTANT_PURPLE)
        c.add_glow(cx + ox, chest_y + oy, 15, TOX, intensity=0.55)

    # 2 chan dot bien nang ne
    for side, ph in ((-1, 1), (1, -1)):
        s = stride * ph
        hx = cx + side * 14.0
        kx, ky = hx + side * 4.0, hip_y + 14.0 + s * 0.4
        ax, ay = hx + side * 3.0, 112.0 + min(0.0, s * 0.5)
        c.capsule(hx, hip_y, kx, ky, 8.8, 7.6, RAMP_MUTANT_PURPLE)
        c.capsule(kx, ky, ax, ay, 7.6, 8.2, RAMP_MUTANT_PURPLE)
        for cl in (-4, 0, 4):
            c.spine(ax + cl, ay + 2, ax + cl * 1.2, ay + 8, 1.8, RAMP_MUTANT_TOXIC)

    # Than khong lo mau tim den + loi doc khong lo trong long nguc
    c.capsule(cx, hip_y + 3, cx, chest_y - 6, 22.0, 27.0, RAMP_MUTANT_PURPLE)
    # Xuong suon sinh hoc om lay loi doc
    for ry in (-6, 1, 8):
        c.line(cx - 18, chest_y + ry, cx - 8, chest_y + ry + 2, RAMP_MUTANT_TOXIC[2], 2)
        c.line(cx + 18, chest_y + ry, cx + 8, chest_y + ry + 2, RAMP_MUTANT_TOXIC[2], 2)
    c.energy_core(cx, chest_y + 2, 9.5, TOX, TOX_HI, glow_r=28, intensity=1.15)

    # Dau sinh hoc bat thuong voi nhieu mat xanh la phat sang & ham rang khong lo
    hy = chest_y - 22.0
    c.capsule(cx - 4, hy, cx + 4, hy + 1, 14.5, 13.5, RAMP_MUTANT_PURPLE)
    for gx, gy in ((-10, -11), (0, -15), (10, -11)):
        c.spine(cx + gx * 0.7, hy + gy * 0.7, cx + gx * 1.4, hy + gy * 1.5, 3.2, RAMP_MUTANT_TOXIC)
    for ex, ey in ((-7, -3), (-2, -6), (3, -6), (7, -3), (0, -1), (-5, 1), (5, 1)):
        c.energy_core(cx + ex, hy + ey, 1.8, TOX, TOX_HI, glow_r=6, intensity=0.95)
    # Ham rang sac nhon
    c.armor_poly([(cx - 11, hy + 5), (cx + 11, hy + 5), (cx + 8, hy + 12), (cx - 8, hy + 12)], ((18, 6, 26), (30, 10, 40), (42, 14, 52), (55, 20, 66)), seam=False)
    for rx in range(-8, 9, 4):
        c.spine(cx + rx, hy + 5, cx + rx, hy + 9, 1.3, RAMP_SILVER)

    # 2 canh tay mong vuot khong lo
    slam = math.sin(t * math.pi) * 12.0 if anim in ("attack", "special_attack", "skill", "ultimate_attack") else 0.0
    for side in (-1, 1):
        sx, sy = cx + side * 26.0, chest_y - 4.0
        ex, ey = sx + side * 12.0, sy + 18.0 - slam * 0.4
        wx, wy = ex + side * 6.0, ey + 18.0 + slam * 0.5
        c.capsule(sx, sy, ex, ey, 8.2, 7.2, RAMP_MUTANT_PURPLE)
        c.capsule(ex, ey, wx, wy, 7.8, 6.8, RAMP_MUTANT_TOXIC)
        for cl in (-5, 0, 5):
            c.spine(wx + cl, wy + 2, wx + cl * 1.3, wy + 12, 2.0, RAMP_SILVER)

    if anim in ("phase_change", "ultimate_attack", "special_attack"):
        c.add_ring_glow(cx, 110, 48, 13, TOX, t=2, glow_intensity=1.1)
    elif anim == "hit":
        c.apply_hit_flash(0.68 if idx % 2 == 0 else 0.3)
    elif anim == "death":
        c.apply_dissolve(t, TOX)
    return c.finalize(scale=2)  # 256x256


# ==============================================================================
# BOSS 3: ALIEN OVERLORD (128x128 -> 256x256)
# ==============================================================================
def draw_boss_overlord(anim="idle", idx=0, total=6):
    c = SculptCanvas(128, 128)
    t = idx / float(max(1, total))
    pulse = 0.5 + 0.5 * math.sin(t * math.tau)
    bob = math.sin(t * math.tau) * 2.5
    cx, cy = 64.0, 66.0 + bob
    enraged = anim in ("enrage", "ultimate_attack", "phase_change")
    CORE = (255, 56, 118) if enraged else (196, 72, 255)
    CORE_HI = (255, 232, 248)
    ACCENT = (255, 148, 62) if enraged else (92, 224, 255)

    # Cac vong nang luong phia sau lung (doi mau khi cuong no / chuyen phase)
    c.add_ring_glow(cx, cy - 4, 48, 46, CORE, t=2, glow_intensity=0.85 if not enraged else 1.25)
    c.add_ring_glow(cx, cy - 4, 42, 20, ACCENT, t=1, rot_deg=t * 90.0, glow_intensity=0.65)
    c.add_glow(cx, cy - 4, 52, CORE, intensity=0.55 + 0.25 * pulse)

    # 4 canh tay co khi ket hop gai nang luong
    atk = math.sin(t * math.pi) * 9.0 if anim in ("attack", "special_attack", "skill", "ultimate_attack") else 0.0
    for side in (-1, 1):
        # Cap tay tren (sung/mong co khi)
        p0 = (cx + side * 20, cy - 12)
        p1 = (cx + side * 42, cy - 24 - atk * 0.5)
        p2 = (cx + side * 54, cy - 8 + atk * 0.4)
        c.capsule(p0[0], p0[1], p1[0], p1[1], 5.4, 4.6, RAMP_OVERLORD)
        c.capsule(p1[0], p1[1], p2[0], p2[1], 4.8, 4.0, RAMP_DARK_STEEL)
        c.spine(p2[0], p2[1], p2[0] + side * 8, p2[1] + 10, 2.8, RAMP_CRIMSON if enraged else RAMP_OVERLORD)
        c.energy_core(p2[0], p2[1], 3.0, CORE, CORE_HI, glow_r=12)
        # Cap tay duoi
        q0 = (cx + side * 18, cy + 4)
        q1 = (cx + side * 38, cy + 16)
        q2 = (cx + side * 48, cy + 34 + atk * 0.5)
        c.capsule(q0[0], q0[1], q1[0], q1[1], 5.0, 4.2, RAMP_DARK_STEEL)
        c.capsule(q1[0], q1[1], q2[0], q2[1], 4.4, 3.6, RAMP_OVERLORD)
        c.spine(q2[0], q2[1], q2[0] + side * 5, q2[1] + 12, 2.5, RAMP_SILVER)

    # Chan co khi duoi
    for side in (-1, 1):
        c.capsule(cx + side * 11, cy + 20, cx + side * 18, cy + 38, 6.2, 4.6, RAMP_OVERLORD)
        c.capsule(cx + side * 18, cy + 38, cx + side * 14, cy + 52, 4.8, 3.4, RAMP_DARK_STEEL)

    # Than giap kim loai nhieu lop den-tim + gai nang luong
    c.armor_poly([(cx - 24, cy - 20), (cx + 24, cy - 20), (cx + 20, cy + 20), (cx, cy + 28), (cx - 20, cy + 20)], RAMP_DARK_STEEL)
    c.armor_poly([(cx - 20, cy - 16), (cx + 20, cy - 16), (cx + 15, cy + 14), (cx, cy + 21), (cx - 15, cy + 14)], RAMP_OVERLORD)
    # Loi nang luong lon o giua nguc
    c.energy_core(cx, cy - 1, 9.0, CORE, CORE_HI, glow_r=26, intensity=1.15)
    c.add_ring_glow(cx, cy - 1, 13, 13, ACCENT, t=1, glow_intensity=0.7)

    # Dau co VUONG MIEN ALIEN + mat tim phat sang
    hy = cy - 30.0
    c.armor_poly([(cx - 11, hy - 8), (cx + 11, hy - 8), (cx + 12, hy + 5), (cx, hy + 12), (cx - 12, hy + 5)], RAMP_OVERLORD)
    # Vuong mien 5 dinh nhon
    for sx, sh in ((-11, 14), (-5, 19), (0, 23), (5, 19), (11, 14)):
        c.spine(cx + sx, hy - 7, cx + sx * 1.15, hy - 7 - sh, 2.4, RAMP_GOLD if enraged else RAMP_OVERLORD)
    c.energy_core(cx - 4.5, hy + 1, 2.2, CORE, CORE_HI, glow_r=7, intensity=1.0)
    c.energy_core(cx + 4.5, hy + 1, 2.2, CORE, CORE_HI, glow_r=7, intensity=1.0)

    if anim == "hit":
        c.apply_hit_flash(0.70 if idx % 2 == 0 else 0.3)
    elif anim == "death":
        c.apply_dissolve(t, CORE)
    return c.finalize(scale=2)  # 256x256


# ==============================================================================
# FINAL BOSS: THE ULTIMATE DESTROYER (160x160 -> 320x320, 5 TRANG THAI PHASE DOC NHAT)
# ==============================================================================
PHASE_PALETTES = {
    1: ((188, 72, 255), (92, 228, 255), RAMP_COSMIC, 0.9),   # Cosmic Awakening (tim + xanh vu tru)
    2: ((72, 224, 255), (255, 86, 215), RAMP_COSMIC, 1.05),  # Dimension Break (cong xanh + hong)
    3: ((255, 78, 195), (255, 208, 78), RAMP_COSMIC, 1.15),  # Galaxy Destruction (hong + vang vu tru)
    4: ((255, 42, 86), (255, 148, 52), RAMP_CRIMSON, 1.35),  # Absolute Rage (do ruc + cam)
    5: ((255, 228, 118), (255, 72, 225), RAMP_GOLD, 1.50),   # Final Judgment (trang vang + hong vu tru)
}


def draw_final_boss_destroyer(anim="idle", idx=0, total=6, phase=1):
    """
    THE ULTIMATE DESTROYER (160x160 -> 320x320):
    Thiet ke doc nhat hoan toan khac Overlord — thuc the vu tru co dai ket hop Alien + cong nghe:
    - Dau vuong mien khong gian + 6 mat phat sang hong tim.
    - Loi nang luong vu tru khong lo trang-hong giua nguc.
    - Tinh the vu tru tren vai, 6 canh tay dai mong vuot nang luong.
    - Nhieu vong nang luong xoay phia sau, thien thach & tinh the quay quanh, vet nut khong gian tren co the.
    """
    c = SculptCanvas(160, 160)
    t = idx / float(max(1, total))
    pulse = 0.5 + 0.5 * math.sin(t * math.tau)
    bob = math.sin(t * math.tau) * 3.0
    cx, cy = 80.0, 82.0 + bob

    if anim == "enrage":
        phase = 4
    elif anim == "ultimate_attack":
        phase = 5

    core_col, sec_col, accent_ramp, power = PHASE_PALETTES.get(phase, PHASE_PALETTES[1])
    WHT = (255, 250, 255)

    # 1. Nhieu vong nang luong khong lo xoay phia sau lung + manh thien thach/tinh the quay quanh
    c.add_ring_glow(cx, cy - 2, 66, 62, core_col, t=2, glow_intensity=0.85 * power)
    c.add_ring_glow(cx, cy - 2, 62, 24, sec_col, t=2, rot_deg=t * 180.0 + phase * 22, glow_intensity=0.75 * power)
    c.add_ring_glow(cx, cy - 2, 24, 62, core_col, t=1, rot_deg=-t * 120.0, glow_intensity=0.65 * power)
    # 8 manh thien thach & tinh the vu tru quay quanh quy dao
    for k in range(8):
        ang = t * math.tau + k * (math.tau / 8.0)
        ox = cx + math.cos(ang) * 65.0
        oy = cy - 2 + math.sin(ang) * 56.0
        if k % 2 == 0:
            c.spine(ox, oy + 4, ox, oy - 6, 3.0, accent_ramp)
            c.add_glow(ox, oy, 9, sec_col, intensity=0.7)
        else:
            c.capsule(ox - 2, oy, ox + 2, oy, 3.2, 2.8, RAMP_DARK_STEEL)
            c.px(ox, oy, core_col)

    # 2. 6 Canh tay vu tru dai voi mong vuot nang luong phat sang
    spread = math.sin(t * math.pi) * 11.0 if anim in ("attack", "special_attack", "skill", "ultimate_attack") else 0.0
    for side in (-1, 1):
        for k, (dy0, dy1, reach) in enumerate(((-20, -34, 62), (-2, 4, 66), (16, 34, 58))):
            wob = math.sin(t * math.tau + k * 1.4) * 4.5
            p0 = (cx + side * 20, cy + dy0)
            p1 = (cx + side * (reach * 0.65), cy + dy1 * 0.6 + wob)
            p2 = (cx + side * reach, cy + dy1 + spread * (1 if k > 0 else -0.6) - wob * 0.5)
            c.capsule(p0[0], p0[1], p1[0], p1[1], 5.5 - k * 0.5, 4.5 - k * 0.4, RAMP_COSMIC)
            c.capsule(p1[0], p1[1], p2[0], p2[1], 4.5 - k * 0.4, 3.4, accent_ramp)
            # Mong vuot nang luong dai
            for cl in (-4, 0, 4):
                c.spine(p2[0], p2[1] + cl * 0.5, p2[0] + side * 12, p2[1] + cl * 1.6 + 4, 1.5, accent_ramp)
            c.energy_core(p2[0], p2[1], 2.8, core_col, WHT, glow_r=11, intensity=0.95)

    # 3. Duoi & chan thuc the vu tru troi noi (khong phai chan robot thuong)
    c.armor_poly([(cx - 18, cy + 20), (cx + 18, cy + 20), (cx + 11, cy + 44), (cx, cy + 56), (cx - 11, cy + 44)], RAMP_COSMIC)
    c.line(cx, cy + 22, cx, cy + 52, sec_col, 2)
    c.add_glow(cx, cy + 46, 18, core_col, intensity=0.7)

    # 4. Than giap sinh hoc-cong nghe co dai + vet nut khong gian phat sang
    c.armor_poly(
        [(cx - 28, cy - 22), (cx + 28, cy - 22), (cx + 24, cy + 22), (cx, cy + 32), (cx - 24, cy + 22)],
        RAMP_DARK_STEEL,
    )
    c.armor_poly(
        [(cx - 24, cy - 18), (cx + 24, cy - 18), (cx + 19, cy + 16), (cx, cy + 25), (cx - 19, cy + 16)],
        RAMP_COSMIC,
    )
    # Tinh the vu tru moc tren 2 vai
    for side in (-1, 1):
        c.spine(cx + side * 20, cy - 16, cx + side * 38, cy - 42, 6.0, accent_ramp)
        c.spine(cx + side * 26, cy - 12, cx + side * 46, cy - 28, 4.5, RAMP_COSMIC)
        c.add_glow(cx + side * 34, cy - 32, 16, sec_col, intensity=0.85)

    # Vet nut khong gian phat sang chay tren co the
    for x0, y0, x1, y1 in (
        (cx - 20, cy - 12, cx - 10, cy + 6),
        (cx + 20, cy - 12, cx + 10, cy + 6),
        (cx - 14, cy + 12, cx - 4, cy + 22),
        (cx + 14, cy + 12, cx + 4, cy + 22),
    ):
        c.line(x0, y0, x1, y1, sec_col, 2)
        c.line(x0, y0, x1, y1, WHT, 1)

    # Loi nang luong khong lo o trung tam nguc (trang sang tai loi)
    c.energy_core(cx, cy, 12.5, core_col, WHT, glow_r=36, intensity=1.35 * power)
    c.line(cx - 22, cy, cx + 22, cy, WHT, 1)
    c.line(cx, cy - 22, cx, cy + 22, WHT, 1)
    c.add_ring_glow(cx, cy, 18, 18, sec_col, t=2, glow_intensity=0.95)

    # 5. Dau vuong mien khong gian + 6 mat phat sang hong tim
    hy = cy - 35.0
    c.armor_poly([(cx - 14, hy - 9), (cx + 14, hy - 9), (cx + 16, hy + 6), (cx, hy + 15), (cx - 16, hy + 6)], RAMP_COSMIC)
    # Vuong mien khong gian 7 dinh + vong hao quang dinh dau
    for sx, sh in ((-15, 16), (-9, 22), (-4, 27), (0, 32), (4, 27), (9, 22), (15, 16)):
        c.spine(cx + sx, hy - 8, cx + sx * 1.18, hy - 8 - sh, 2.6, accent_ramp)
    c.add_ring_glow(cx, hy - 22, 16, 5, sec_col, t=1, glow_intensity=0.8)
    # 6 mat phat sang mau hong tim
    for ex, ey in ((-9, -2), (-4, -5), (4, -5), (9, -2), (-5, 3), (5, 3)):
        c.energy_core(cx + ex, hy + ey, 2.0, core_col, WHT, glow_r=6, intensity=1.05)

    if anim in ("spawn", "phase_change"):
        c.add_ring_glow(cx, cy, 32 + int(t * 36), 32 + int(t * 36), sec_col, t=3, glow_intensity=1.2)
    elif anim == "hit":
        c.apply_hit_flash(0.68 if idx % 2 == 0 else 0.3)
    elif anim == "death":
        c.apply_dissolve(t, core_col)
    return c.finalize(scale=2)  # 320x320


def main():
    os.makedirs(CHAR_DIR, exist_ok=True)
    boss_anims = [
        ("idle", 6),
        ("walk", 8),
        ("move", 8),
        ("attack", 8),
        ("special_attack", 10),
        ("skill", 10),
        ("hit", 4),
        ("death", 10),
        ("spawn", 12),
        ("phase_change", 12),
        ("enrage", 8),
        ("ultimate_attack", 10),
    ]

    main_bosses = [
        ("commander", "alien_commander.png", draw_boss_commander),
        ("mutant_king", "alien_mutant_king.png", draw_boss_mutant_king),
        ("overlord", "alien_overlord.png", draw_boss_overlord),
    ]
    for bid, char_file, fn in main_bosses:
        save_png(fn("idle", 0, 6), os.path.join(CHAR_DIR, char_file))
        for aname, cnt in boss_anims:
            frames = [fn(aname, i, cnt) for i in range(cnt)]
            save_sheet(frames, os.path.join(ASSETS_DIR, "bosses", bid, f"boss_{aname}.png"))

    # FINAL BOSS: THE ULTIMATE DESTROYER (320x320/frame + 5 trang thai Phase rieng biet)
    save_png(draw_final_boss_destroyer("idle", 0, 6, phase=1), os.path.join(CHAR_DIR, "ultimate_destroyer.png"))
    for aname, cnt in boss_anims:
        ph = 4 if aname == "enrage" else (5 if aname == "ultimate_attack" else 1)
        frames = [draw_final_boss_destroyer(aname, i, cnt, phase=ph) for i in range(cnt)]
        save_sheet(frames, os.path.join(ASSETS_DIR, "bosses", "ultimate_destroyer", f"boss_{aname}.png"))

    # 5 Sprite Sheet rieng cho 5 giai doan cua Final Boss (Phan 5)
    phase_files = [
        (1, "boss_phase1_awakening.png"),
        (2, "boss_phase2_dimension_break.png"),
        (3, "boss_phase3_galaxy_destruction.png"),
        (4, "boss_phase4_absolute_rage.png"),
        (5, "boss_phase5_final_judgment.png"),
    ]
    for ph_num, fname in phase_files:
        frames = [draw_final_boss_destroyer("idle", i, 6, phase=ph_num) for i in range(6)]
        save_sheet(frames, os.path.join(ASSETS_DIR, "bosses", "ultimate_destroyer", fname))
        save_png(frames[0], os.path.join(CHAR_DIR, f"ultimate_destroyer_phase{ph_num}.png"))

    print("REDESIGN_4_BOSSES_AND_5_FINAL_PHASES_OK")


if __name__ == "__main__":
    main()
