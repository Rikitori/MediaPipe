"""
Bo sinh Sprite Sheet RGBA nen trong suot cho:
- 8 Ky nang (assets/skills/):
    1. plasma_shot/plasma_shot.png (8f)
    2. energy_shield/energy_shield.png (8f)
    3. plasma_bomb/plasma_bomb.png (10f)
    4. laser_storm/laser_storm.png (10f)
    5. recovery/recovery.png (8f)
    6. melee_attack/melee_attack.png (8f)
    7. ultimate_destruction/ultimate_destruction.png (24f - 4 giai doan cam-vang-tim)
    8. infinity_destruction/infinity_destruction.png (25f - 5 giai doan vu tru tim-xanh-trang-vang)
- 16 Hieu ung chien dau rieng biet (assets/effects/):
    explosion, particles, energy_trail, teleport, hit, death, poison, area_damage,
    fire, freeze, electric, shockwave, boss_warning, boss_spawn, boss_enrage, portal
- 8 Icon ky nang Sci-Fi Pixel Art (assets/ui/icons/)
- Tai lieu huong dan them sprite & bang thong so frame: assets/SPRITE_GUIDE.md
"""

import math
import os
import cv2
import numpy as np

from build_master_entities import ASSETS_DIR, SpriteFrame, save_sheet


def _hex_points(cx, cy, r, rot=0.0):
    return [(cx + r * math.cos(rot + k * math.pi / 3.0), cy + r * math.sin(rot + k * math.pi / 3.0)) for k in range(6)]


# ==============================================================================
# 8 SKILL SPRITESHEETS
# ==============================================================================
def build_skill_sheets():
    docs = []

    # 1. PLASMA SHOT (8f, 64x64)
    frames = []
    for i in range(8):
        f = SpriteFrame(32, 32)
        t = i / 7.0
        cx, cy = 16, 16
        f.add_glow(cx, cy, 13, (48, 205, 255), alpha=185)
        f.ellipse(cx, cy, 4 + int(3 * t), 9 + int(4 * math.sin(t * math.pi)), (62, 224, 255))
        f.ellipse(cx, cy, 2 + int(2 * t), 6, (230, 254, 255))
        for k in range(4):
            a = t * math.tau + k * 1.57
            f.px(cx + int(math.cos(a) * (6 + i)), cy + int(math.sin(a) * (6 + i)), (170, 248, 255))
        frames.append(f.upscale(2))
    p = os.path.join(ASSETS_DIR, "skills", "plasma_shot", "plasma_shot.png")
    sw, sh = save_sheet(frames, p)
    docs.append(("skills/plasma_shot/plasma_shot.png", 1, 8, sw // 8, sh, 16, "Plasma Shot projectile & burst"))

    # 2. ENERGY SHIELD (8f, 128x128)
    frames = []
    for i in range(8):
        f = SpriteFrame(64, 64)
        t = i / 8.0
        cx, cy = 32, 32
        f.add_glow(cx, cy, 29, (48, 205, 255), alpha=120 + int(35 * math.sin(t * math.tau)))
        f.ring(cx, cy, 26, (68, 232, 255), 2)
        f.ring(cx, cy, 24, (195, 250, 255), 1)
        # Luoi luc giac ben trong khien
        for ox, oy in [(0, 0), (-11, -6), (11, -6), (-11, 6), (11, 6), (0, -12), (0, 12)]:
            pts = _hex_points(cx + ox, cy + oy, 6, rot=t * 0.4)
            for k in range(6):
                p0, p1 = pts[k], pts[(k + 1) % 6]
                f.line(p0[0], p0[1], p1[0], p1[1], (80, 228, 255, 175), 1)
        # Tia dien chay tren vien khien
        ang = t * math.tau
        ex, ey = cx + int(math.cos(ang) * 25), cy + int(math.sin(ang) * 25)
        f.line(ex, ey, ex + int(math.cos(ang + 1.2) * 7), ey + int(math.sin(ang + 1.2) * 7), (230, 254, 255), 1)
        frames.append(f.upscale(2))
    p = os.path.join(ASSETS_DIR, "skills", "energy_shield", "energy_shield.png")
    sw, sh = save_sheet(frames, p)
    docs.append(("skills/energy_shield/energy_shield.png", 1, 8, sw // 8, sh, 12, "Hex Energy Shield sphere"))

    # 3. PLASMA BOMB (10f, 192x192)
    frames = []
    for i in range(10):
        f = SpriteFrame(64, 64)
        t = i / 9.0
        cx, cy = 32, 32
        if i < 3:
            r = 7 + i * 4
            f.add_glow(cx, cy, r + 10, (195, 72, 255), alpha=190)
            f.circle(cx, cy, r, (168, 52, 245))
            f.circle(cx, cy, max(2, r - 4), (255, 225, 255))
            f.ring(cx, cy, r + 5, (86, 232, 255), 1)
        else:
            et = (i - 2) / 7.0
            r = int(12 + et * 19)
            f.add_glow(cx, cy, min(31, r + 8), (255, 138, 52) if et < 0.6 else (188, 68, 255), alpha=int(230 * (1.0 - et * 0.6)))
            f.ring(cx, cy, min(30, r), (255, 195, 86, int(255 * (1.0 - et * 0.7))), 2)
            f.ring(cx, cy, max(4, min(28, r - 5)), (198, 72, 255, int(240 * (1.0 - et * 0.7))), 2)
            if et < 0.55:
                f.circle(cx, cy, max(3, int(13 * (1.0 - et))), (255, 245, 210))
            for k in range(10):
                a = k * (math.tau / 10.0) + et * 0.9
                px, py = cx + int(math.cos(a) * r), cy + int(math.sin(a) * r)
                f.circle(px, py, 2 if et < 0.6 else 1, (255, 215, 95) if k % 2 == 0 else (215, 96, 255))
        frames.append(f.upscale(3))
    p = os.path.join(ASSETS_DIR, "skills", "plasma_bomb", "plasma_bomb.png")
    sw, sh = save_sheet(frames, p)
    docs.append(("skills/plasma_bomb/plasma_bomb.png", 1, 10, sw // 10, sh, 15, "Plasma Bomb charge & shockwave explosion"))

    # 4. LASER STORM (10f, 128x256)
    frames = []
    for i in range(10):
        f = SpriteFrame(64, 128)
        t = i / 9.0
        cx = 32
        if i < 3:
            # Vong canh bao mat dat
            r = 14 + i * 4
            f.add_glow(cx, 108, r + 6, (182, 72, 255), alpha=165)
            f.ellipse(cx, 108, r, max(4, r // 3), (185, 78, 255, 190))
            f.ellipse(cx, 108, max(3, r - 6), max(2, r // 4), (245, 232, 255, 210))
        else:
            bt = (i - 3) / 6.0
            bw = int(14 * math.sin(max(0.08, (1.0 - bt) * math.pi * 0.85))) + 3
            f.rect(cx - bw, 0, bw * 2, 112, (72, 218, 255, int(225 * (1.0 - bt * 0.6))))
            f.rect(cx - max(2, bw // 2), 0, max(4, bw), 112, (242, 252, 255, int(250 * (1.0 - bt * 0.5))))
            # Tia dien chay doc cot laser
            for yy in range(6, 106, 16):
                zig = -bw if (yy // 16 + i) % 2 == 0 else bw
                f.line(cx - zig // 2, yy, cx + zig, yy + 10, (210, 120, 255), 1)
            f.add_glow(cx, 108, 24, (120, 225, 255), alpha=int(215 * (1.0 - bt * 0.5)))
            f.ellipse(cx, 108, 22, 8, (190, 95, 255, int(210 * (1.0 - bt * 0.6))))
        frames.append(f.upscale(2))
    p = os.path.join(ASSETS_DIR, "skills", "laser_storm", "laser_storm.png")
    sw, sh = save_sheet(frames, p)
    docs.append(("skills/laser_storm/laser_storm.png", 1, 10, sw // 10, sh, 14, "Laser Storm warning -> vertical beams -> fade"))

    # 5. RECOVERY (8f, 128x128)
    frames = []
    for i in range(8):
        f = SpriteFrame(64, 64)
        t = i / 7.0
        cx, cy = 32, 36
        f.add_glow(cx, cy - 4, 24, (65, 250, 138), alpha=int(180 * math.sin(max(0.15, t * math.pi))))
        # Cot sang xanh la & vong hoi phuc duoi chan
        f.rect(cx - 10, 8, 20, 44, (65, 245, 138, int(85 * (1.0 - t * 0.4))))
        f.ellipse(cx, 50, 22, 7, (78, 255, 148, 215))
        f.ellipse(cx, 50, 14, 4, (210, 255, 225, 230))
        # Bieu tuong dau cong (+) bay len
        py = int(42 - t * 24)
        f.rect(cx - 2, py - 7, 5, 15, (86, 255, 152))
        f.rect(cx - 7, py - 2, 15, 5, (86, 255, 152))
        f.rect(cx - 1, py - 5, 3, 11, (235, 255, 240))
        f.rect(cx - 5, py - 1, 11, 3, (235, 255, 240))
        for k in range(6):
            px = cx + int(math.cos(t * math.tau + k) * 16)
            qy = int(50 - ((t * 40 + k * 9) % 42))
            f.circle(px, qy, 1, (195, 255, 215))
        frames.append(f.upscale(2))
    p = os.path.join(ASSETS_DIR, "skills", "recovery", "recovery.png")
    sw, sh = save_sheet(frames, p)
    docs.append(("skills/recovery/recovery.png", 1, 8, sw // 8, sh, 12, "Emergency Recovery green healing ring & plus"))

    # 6. MELEE ATTACK (8f, 144x144 - Vet chem hinh luoi liem xanh cyan)
    frames = []
    for i in range(8):
        f = SpriteFrame(48, 48)
        t = i / 7.0
        cx, cy = 24, 28
        start_a = -2.4 + t * 0.9
        end_a = -0.3 + t * 1.1
        r = 13 + int(t * 7)
        al = int(255 * (1.0 - t * 0.65))
        for a in np.linspace(start_a, end_a, 24):
            px, py = cx + math.cos(a) * r, cy + math.sin(a) * r
            f.circle(px, py, 3 if t < 0.6 else 2, (58, 224, 255, al))
            f.circle(cx + math.cos(a) * (r - 2), cy + math.sin(a) * (r - 2), 1, (235, 254, 255, al))
        f.add_glow(cx, cy - 8, 18, (65, 225, 255), alpha=int(160 * (1.0 - t * 0.5)))
        frames.append(f.upscale(3))
    p = os.path.join(ASSETS_DIR, "skills", "melee_attack", "melee_attack.png")
    sw, sh = save_sheet(frames, p)
    docs.append(("skills/melee_attack/melee_attack.png", 1, 8, sw // 8, sh, 18, "Melee Attack crescent energy slash"))

    # 7. ULTIMATE DESTRUCTION (24f, 256x256 - Ky nang toi thuong CU: vang-cam-tim-xanh)
    frames = []
    for i in range(24):
        f = SpriteFrame(64, 64)
        t = i / 23.0
        cx, cy = 32, 34
        if i < 6:
            # Tich tu nang luong + vong ma tran vang-cam
            p0 = i / 5.0
            f.add_glow(cx, cy, 24, (255, 178, 52), alpha=int(110 + 100 * p0))
            f.ring(cx, cy, int(24 - p0 * 10), (255, 212, 78), 2)
            f.ellipse(cx, 52, int(24 * p0 + 6), int(8 * p0 + 3), (255, 138, 48, 210))
            f.circle(cx, cy, int(3 + p0 * 6), (255, 244, 200))
        elif i < 12:
            # Loi Plasma lon + Cot nang luong vang-trang choc troi
            p1 = (i - 6) / 5.0
            bw = int(8 + p1 * 12)
            f.rect(cx - bw, 0, bw * 2, 58, (255, 156, 48, 210))
            f.rect(cx - bw // 2, 0, bw, 58, (255, 248, 220, 245))
            f.circle(cx, cy, int(10 + p1 * 8), (255, 225, 120))
            f.ring(cx, cy, int(16 + p1 * 14), (195, 78, 255), 2)
            f.add_glow(cx, cy, 30, (255, 152, 58), alpha=220)
        elif i < 19:
            # Vu no dien rong + song xung kich cam-tim-xanh
            p2 = (i - 12) / 6.0
            r = int(12 + p2 * 19)
            f.add_glow(cx, cy, 31, (255, 118, 42), alpha=225)
            f.ring(cx, cy, min(30, r), (255, 212, 82), 2)
            f.ring(cx, cy, max(4, min(28, r - 5)), (86, 232, 255), 2)
            f.ring(cx, cy, max(4, min(26, r - 9)), (195, 72, 255), 2)
            f.circle(cx, cy, max(3, int(14 * (1.0 - p2 * 0.6))), (255, 250, 235))
            for k in range(12):
                a = k * (math.tau / 12.0) + p2 * 1.4
                f.circle(cx + int(math.cos(a) * r), cy + int(math.sin(a) * r), 2, (255, 185, 62))
        else:
            # Tan bien hat nang luong
            p3 = (i - 19) / 4.0
            al = int(220 * (1.0 - p3))
            f.ring(cx, cy, int(24 + p3 * 6), (255, 165, 68, al), 1)
            for k in range(14):
                a = k * (math.tau / 14.0) + p3 * 0.8
                d = int(14 + p3 * 16)
                f.circle(cx + int(math.cos(a) * d), cy + int(math.sin(a) * d), 1, (255, 224, 125, al))
        frames.append(f.upscale(4))
    p = os.path.join(ASSETS_DIR, "skills", "ultimate_destruction", "ultimate_destruction.png")
    sw, sh = save_sheet(frames, p)
    docs.append(("skills/ultimate_destruction/ultimate_destruction.png", 1, 24, sw // 24, sh, 16, "Ultimate Destruction (old ultimate, 24 frames)"))

    # 8. INFINITY DESTRUCTION (25f, 256x256 - Ky nang MOI: 5 giai doan x 5 frame, vu tru tim-xanh-trang-vang)
    frames = []
    for i in range(25):
        f = SpriteFrame(64, 64)
        cx, cy = 32, 32
        stage = i // 5  # 0..4 (5 giai doan)
        lt = (i % 5) / 4.0
        if stage == 0:
            # GIAI DOAN 1 - ENERGY GATHERING (Hoi tu nang luong xanh-tim)
            f.add_glow(cx, cy, 24, (86, 225, 255), alpha=int(120 + 95 * lt))
            f.ring(cx, cy, int(27 - lt * 13), (92, 238, 255), 2)
            f.ring(cx, cy, int(22 - lt * 9), (195, 78, 255), 1)
            for k in range(8):
                a = k * (math.tau / 8.0) + lt * 1.6
                d = int(26 - lt * 16)
                f.line(cx + int(math.cos(a) * d), cy + int(math.sin(a) * d), cx, cy, (140, 240, 255, 190), 1)
            f.circle(cx, cy, int(3 + lt * 5), (242, 252, 255))
        elif stage == 1:
            # GIAI DOAN 2 - INFINITY CORE (Loi vu tru khong lo + vong ma tran xoay + tia dien)
            f.add_glow(cx, cy, 28, (186, 72, 255), alpha=205)
            f.ellipse(cx, cy, 26, 10, (92, 238, 255, 220))
            f.ellipse(cx, cy, 10, 26, (255, 212, 86, 215))
            f.ring(cx, cy, 22, (205, 86, 255), 2)
            f.circle(cx, cy, int(8 + lt * 5), (255, 128, 245))
            f.circle(cx, cy, int(5 + lt * 3), (255, 255, 255))
            for k in range(6):
                a = lt * math.tau + k * 1.05
                f.line(cx, cy, cx + int(math.cos(a) * 24), cy + int(math.sin(a) * 24), (175, 248, 255), 1)
        elif stage == 2:
            # GIAI DOAN 3 - COSMIC RELEASE (Giai phong cot Plasma khong lo + song nang luong)
            bw = int(10 + lt * 14)
            f.add_glow(cx, cy, 31, (125, 228, 255), alpha=235)
            f.rect(cx - bw, 0, bw * 2, 64, (175, 78, 255, 220))
            f.rect(cx - int(bw * 0.65), 0, int(bw * 1.3), 64, (86, 235, 255, 235))
            f.rect(cx - max(2, bw // 3), 0, max(4, bw * 2 // 3), 64, (255, 255, 255, 250))
            f.ring(cx, cy, int(12 + lt * 18), (255, 228, 108), 2)
        elif stage == 3:
            # GIAI DOAN 4 - UNIVERSE ANNIHILATION (Vu no vu tru tim-xanh-trang-vang phu toan dau truong)
            r = int(14 + lt * 16)
            f.add_glow(cx, cy, 31, (215, 82, 255), alpha=245)
            f.add_glow(cx, cy, 24, (255, 224, 118), alpha=210)
            f.circle(cx, cy, min(30, r), (185, 62, 255, 195))
            f.ring(cx, cy, min(30, r), (255, 235, 128), 3)
            f.ring(cx, cy, max(4, min(28, r - 6)), (92, 242, 255), 2)
            f.circle(cx, cy, max(4, int(15 * (1.0 - lt * 0.5))), (255, 255, 255))
            for k in range(16):
                a = k * (math.tau / 16.0) + lt * 1.1
                f.line(cx, cy, cx + int(math.cos(a) * 30), cy + int(math.sin(a) * 30), (255, 238, 165) if k % 2 == 0 else (125, 242, 255), 1)
        else:
            # GIAI DOAN 5 - AFTERMATH (Anh sang giam dan, hat vu tru tan bien)
            al = int(230 * (1.0 - lt))
            f.add_glow(cx, cy, 26, (165, 86, 255), alpha=int(150 * (1.0 - lt)))
            f.ring(cx, cy, int(20 + lt * 10), (145, 228, 255, al), 1)
            for k in range(16):
                a = k * (math.tau / 16.0) + lt * 0.6
                d = int(10 + lt * 20)
                col = [(255, 232, 120, al), (110, 242, 255, al), (225, 110, 255, al)][k % 3]
                f.circle(cx + int(math.cos(a) * d), cy + int(math.sin(a) * d), 2 if lt < 0.5 else 1, col)
        frames.append(f.upscale(4))
    p = os.path.join(ASSETS_DIR, "skills", "infinity_destruction", "infinity_destruction.png")
    sw, sh = save_sheet(frames, p)
    docs.append(("skills/infinity_destruction/infinity_destruction.png", 1, 25, sw // 25, sh, 14, "Infinity Destruction (NEW 5-stage cosmic ultimate, 25 frames)"))

    return docs


# ==============================================================================
# 16 COMBAT VFX SPRITESHEETS (assets/effects/)
# ==============================================================================
def build_effect_sheets():
    docs = []
    specs = [
        ("explosion", "explosion/explosion.png", 10, (255, 138, 42), (255, 238, 128), "burst"),
        ("particles", "particles/particles.png", 8, (88, 235, 255), (220, 110, 255), "spark"),
        ("energy_trail", "energy_trail/energy_trail.png", 8, (64, 222, 255), (230, 252, 255), "trail"),
        ("teleport", "teleport/teleport.png", 8, (72, 218, 255), (210, 118, 255), "pillar"),
        ("poison", "poison/poison.png", 8, (76, 238, 92), (175, 255, 118), "cloud"),
        ("area_damage", "area_damage/area_damage.png", 8, (118, 255, 86), (255, 228, 86), "ring"),
        ("fire", "fire/fire.png", 8, (255, 92, 32), (255, 224, 96), "flame"),
        ("freeze", "freeze/freeze.png", 8, (92, 228, 255), (235, 252, 255), "crystal"),
        ("electric", "electric/electric.png", 8, (86, 228, 255), (242, 252, 255), "bolt"),
        ("hit", "hit/hit.png", 6, (92, 238, 255), (255, 255, 255), "spark"),
        ("death", "death/death.png", 8, (215, 78, 255), (255, 195, 255), "burst"),
        ("shockwave", "shockwave/shockwave.png", 8, (186, 86, 255), (96, 238, 255), "ring"),
        ("boss_warning", "boss_warning/boss_warning.png", 6, (255, 48, 72), (255, 215, 92), "warn"),
        ("boss_spawn", "boss_spawn/boss_spawn.png", 8, (220, 56, 255), (255, 215, 110), "pillar"),
        ("boss_enrage", "boss_enrage/boss_enrage.png", 8, (255, 42, 86), (255, 152, 52), "flame"),
        ("portal", "portal/portal.png", 8, (182, 68, 255), (86, 232, 255), "portal"),
    ]
    for name, rel, count, c1, c2, style in specs:
        frames = []
        for i in range(count):
            f = SpriteFrame(48, 48)
            t = i / float(max(1, count - 1))
            cx, cy = 24, 24
            al = int(255 * (1.0 - t * 0.55)) if style not in ("portal", "warn", "cloud") else 225
            if style == "burst":
                r = int(5 + t * 17)
                f.add_glow(cx, cy, min(23, r + 5), c1, alpha=int(215 * (1.0 - t * 0.5)))
                f.ring(cx, cy, r, c1 + (al,), 2)
                if t < 0.65:
                    f.circle(cx, cy, max(2, int(11 * (1.0 - t))), c2)
                for k in range(8):
                    a = k * 0.785 + t
                    f.circle(cx + int(math.cos(a) * r), cy + int(math.sin(a) * r), 2, c2 + (al,))
            elif style == "ring":
                r = int(6 + t * 16)
                f.add_glow(cx, cy, min(23, r + 4), c1, alpha=165)
                f.ring(cx, cy, r, c1 + (al,), 2)
                f.ring(cx, cy, max(2, r - 4), c2 + (al,), 1)
            elif style == "cloud":
                f.add_glow(cx, cy, 20, c1, alpha=145)
                for k in range(6):
                    a = k * 1.05 + t * math.tau
                    px = cx + int(math.cos(a) * 9)
                    py = cy + int(math.sin(a) * 6) - int((i + k) % 4)
                    f.circle(px, py, 6, c1 + (175,))
                    f.circle(px - 1, py - 1, 3, c2 + (195,))
            elif style == "pillar":
                w = int(6 + math.sin(t * math.pi) * 10)
                f.rect(cx - w, 2, w * 2, 44, c1 + (170,))
                f.rect(cx - max(1, w // 2), 2, max(2, w), 44, c2 + (225,))
                f.ellipse(cx, 40, w + 5, 5, c2 + (210,))
            elif style == "flame":
                for k in range(5):
                    ox = (k - 2) * 5
                    h = int(14 + 12 * math.sin(t * math.tau + k))
                    f.poly([(cx + ox - 5, 40), (cx + ox, 40 - h), (cx + ox + 5, 40)], c1 + (215,))
                    f.poly([(cx + ox - 2, 40), (cx + ox, 40 - h // 2), (cx + ox + 2, 40)], c2 + (230,))
                f.add_glow(cx, 30, 18, c1, alpha=165)
            elif style == "crystal":
                for k in range(-2, 3):
                    ox = k * 6
                    h = 18 - abs(k) * 3 + int(t * 4)
                    f.poly([(cx + ox - 4, 40), (cx + ox, 40 - h), (cx + ox + 4, 40)], c1 + (215,), (20, 42, 78))
                    f.line(cx + ox, 40 - h, cx + ox, 39, c2 + (235,), 1)
                f.add_glow(cx, 28, 17, c1, alpha=150)
            elif style == "bolt":
                pts = [(cx - 12, 8), (cx + (4 if i % 2 == 0 else -4), 18), (cx - (5 if i % 2 == 0 else -5), 29), (cx + 10, 40)]
                for k in range(len(pts) - 1):
                    f.line(pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1], c1, 3)
                    f.line(pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1], c2, 1)
                f.add_glow(cx, cy, 18, c1, alpha=170)
            elif style == "portal":
                f.add_glow(cx, cy, 21, c1, alpha=180)
                f.ellipse(cx, cy, 14, 19, c1 + (215,))
                f.ellipse(cx, cy, 10, 14, (22, 8, 44, 235))
                f.ring(cx, cy, 12, c2 + (225,), 1)
                for k in range(6):
                    a = t * math.tau + k * 1.05
                    f.circle(cx + int(math.cos(a) * 11), cy + int(math.sin(a) * 15), 2, c2)
            elif style == "warn":
                p = 0.5 + 0.5 * math.sin(t * math.tau)
                f.add_glow(cx, cy, 20, c1, alpha=int(120 + 95 * p))
                f.poly([(cx, 7), (41, 39), (7, 39)], c1 + (int(150 + 85 * p),), c2)
                f.rect(cx - 2, 17, 4, 11, c2)
                f.rect(cx - 2, 31, 4, 4, c2)
            elif style == "trail":
                for k in range(5):
                    ox = int((t * 14 + k * 6) % 36) + 6
                    oy = 10 + k * 7
                    f.line(ox - 6, oy, ox + 4, oy, c1 + (al,), 2)
                    f.px(ox + 4, oy, c2)
            else:  # spark
                for k in range(8):
                    a = k * 0.785 + t * 0.7
                    d = int(4 + t * 15)
                    f.line(cx + int(math.cos(a) * (d // 2)), cy + int(math.sin(a) * (d // 2)), cx + int(math.cos(a) * d), cy + int(math.sin(a) * d), c1 + (al,), 2)
                    f.px(cx + int(math.cos(a) * d), cy + int(math.sin(a) * d), c2 + (al,))
            frames.append(f.upscale(2))
        out = os.path.join(ASSETS_DIR, "effects", rel)
        sw, sh = save_sheet(frames, out)
        docs.append((f"effects/{rel}", 1, count, sw // count, sh, 14, f"{name} VFX"))
    return docs


# ==============================================================================
# 8 GLOWING SCI-FI SKILL ICONS (assets/ui/icons/)
# ==============================================================================
def build_ui_icons():
    icons = [
        ("plasma_shot", (56, 220, 255), "bolt"),
        ("energy_shield", (68, 210, 255), "hex"),
        ("plasma_bomb", (225, 78, 255), "bomb"),
        ("laser_storm", (185, 86, 255), "beams"),
        ("recovery", (72, 245, 138), "plus"),
        ("melee_attack", (255, 158, 62), "slash"),
        ("ultimate_destruction", (255, 188, 56), "ult"),
        ("infinity_destruction", (228, 92, 255), "inf"),
    ]
    out_dir = os.path.join(ASSETS_DIR, "ui", "icons")
    os.makedirs(out_dir, exist_ok=True)
    for name, col, sym in icons:
        f = SpriteFrame(32, 32)
        f.rect(1, 1, 30, 30, (12, 18, 42))
        f.add_glow(16, 16, 14, col, alpha=145)
        if sym == "bolt":
            f.line(7, 23, 24, 9, col, 3)
            f.circle(23, 10, 4, (235, 254, 255))
        elif sym == "hex":
            pts = _hex_points(16, 16, 10)
            for k in range(6):
                f.line(pts[k][0], pts[k][1], pts[(k + 1) % 6][0], pts[(k + 1) % 6][1], col, 2)
        elif sym == "bomb":
            f.circle(16, 17, 7, col, (255, 224, 110))
            f.circle(14, 15, 2, (255, 255, 255))
            f.line(20, 11, 24, 7, (255, 220, 90), 2)
        elif sym == "beams":
            for bx in (9, 16, 23):
                f.rect(bx - 1, 5, 3, 22, col)
                f.rect(bx, 5, 1, 22, (245, 252, 255))
        elif sym == "plus":
            f.rect(13, 6, 6, 20, col)
            f.rect(6, 13, 20, 6, col)
            f.rect(14, 8, 4, 16, (235, 255, 242))
            f.rect(8, 14, 16, 4, (235, 255, 242))
        elif sym == "slash":
            for a in np.linspace(-1.8, 1.3, 18):
                f.circle(14 + math.cos(a) * 10, 16 + math.sin(a) * 10, 2, col)
                f.px(14 + math.cos(a) * 10, 16 + math.sin(a) * 10, (255, 248, 225))
        elif sym == "ult":
            f.rect(13, 3, 6, 26, (255, 224, 98))
            f.ring(16, 17, 10, (255, 112, 48), 2)
            f.circle(16, 17, 5, (255, 252, 230))
        elif sym == "inf":
            f.circle(11, 16, 6, (92, 238, 255), col)
            f.circle(21, 16, 6, (92, 238, 255), col)
            f.circle(11, 16, 3, (14, 18, 42))
            f.circle(21, 16, 3, (14, 18, 42))
            f.circle(16, 16, 3, (255, 245, 160))
        # Vien khung icon neon
        f.line(1, 1, 30, 1, col, 1)
        f.line(1, 30, 30, 30, col, 1)
        f.line(1, 1, 1, 30, col, 1)
        f.line(30, 1, 30, 30, col, 1)
        up = f.upscale(2)
        cv2.imwrite(os.path.join(out_dir, f"{name}.png"), cv2.cvtColor(up, cv2.COLOR_RGBA2BGRA))


def write_sprite_guide(skill_docs, fx_docs):
    lines = [
        "# TÀI LIỆU SPRITE SHEET & HƯỚNG DẪN THÊM SPRITE — ALIEN HUNTER (MEDIAPIPE)",
        "",
        "Tất cả Sprite Sheet đều ở định dạng **PNG RGBA nền trong suốt**, xếp theo **1 hàng × N cột** (kích thước frame đồng nhất, không cắt nhân vật, không nền đen/trắng).",
        "",
        "## 1. Nhân vật chính (`assets/player/`)",
        "- Kích thước mỗi frame: `96×96` (1 hàng × N cột).",
        "- Các file: `idle/player_idle.png` (6f), `move/player_move.png` (8f), `move/player_move_{left,right,up,down,diagonal}.png` (6f), `shoot/player_shoot.png` (6f), `attack/player_attack.png` (6f), `shield/player_shield.png` (6f), `shoot/player_skill.png` (6f), `hit/player_hit.png` (4f), `death/player_death.png` (8f).",
        "",
        "## 2. Hệ thống 6 Quái vật (`assets/enemies/<loại>/`)",
        "- 6 thư mục riêng: `grunt`, `runner`, `tank`, `shooter`, `elite`, `mutant`.",
        "- Mỗi quái vật có 5 Sprite Sheet: `<loại>_idle.png` (5f), `<loại>_move.png` (6f), `<loại>_attack.png` (6f), `<loại>_hit.png` (4f), `<loại>_death.png` (8f).",
        "- Frame size: `72×72` (Grunt, Runner, Shooter, Elite) và `88×88` (Tank, Mutant).",
        "",
        "## 3. Hệ thống 4 Boss (`assets/bosses/<boss>/`)",
        "- 4 thư mục riêng: `commander`, `mutant_king`, `overlord`, `ultimate_destroyer`.",
        "- Mỗi Boss có 7 Sprite Sheet (`216×216` / frame): `boss_idle.png` (6f), `boss_move.png` (6f), `boss_attack.png` (8f), `boss_skill.png` (8f), `boss_hit.png` (4f), `boss_phase_change.png` (8f), `boss_death.png` (10f).",
        "",
        "## 4. Sprite Sheet Kỹ năng (`assets/skills/`)",
        "| File | Hàng | Cột (Frames) | Kích thước Frame | FPS | Mô tả |",
        "|------|------|--------------|------------------|-----|-------|",
    ]
    for rel, rows, cols, fw, fh, fps, desc in skill_docs:
        lines.append(f"| `{rel}` | {rows} | {cols} | {fw}×{fh} | {fps} | {desc} |")

    lines += [
        "",
        "## 5. Sprite Sheet Hiệu ứng chiến đấu (`assets/effects/`)",
        "| File | Hàng | Cột (Frames) | Kích thước Frame | FPS | Mô tả |",
        "|------|------|--------------|------------------|-----|-------|",
    ]
    for rel, rows, cols, fw, fh, fps, desc in fx_docs:
        lines.append(f"| `{rel}` | {rows} | {cols} | {fw}×{fh} | {fps} | {desc} |")

    lines += [
        "",
        "## 6. Cách thêm hoặc thay thế Sprite mới",
        "1. Chuẩn bị file PNG nền trong suốt (RGBA) xếp ngang `1 hàng × N cột`, mỗi frame rộng bằng nhau.",
        "2. Ghi đè đúng đường dẫn file tương ứng trong `assets/` hoặc thêm một mục mới vào `SHEET_SEQUENCES` trong `game/sprites.py` theo định dạng:",
        "   ```python",
        '   "ten_key": ("duong/dan/sheet.png", so_frame, (rong_dich, cao_dich)),',
        "   ```",
        "3. `SpriteManager` sẽ tự động tải 1 lần lúc khởi động bằng `pygame.image.load().convert_alpha()`, cắt frame và cache toàn bộ (không nạp lại trong vòng lặp game).",
    ]
    out_md = os.path.join(ASSETS_DIR, "SPRITE_GUIDE.md")
    with open(out_md, "w", encoding="utf-8") as fp:
        fp.write("\n".join(lines) + "\n")
    return out_md


def main():
    s_docs = build_skill_sheets()
    f_docs = build_effect_sheets()
    build_ui_icons()
    guide = write_sprite_guide(s_docs, f_docs)
    print(f"BUILT_SKILLS_VFX_OK: {len(s_docs)} skill sheets, {len(f_docs)} VFX sheets, 8 UI icons, guide -> {guide}")


if __name__ == "__main__":
    main()
