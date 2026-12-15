"""
Tao lai 5 file video MP4 (1280x720, 30 FPS, 16:9) hieu ung ky nang Anime 2D dien anh
cho KAEL trong assets/videos/, su dung truc tiep sprite KAEL & boi canh game.
"""

import math
import os
import random
import shutil
import cv2
import numpy as np
import pygame

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIDEOS_DIR = os.path.join(BASE_DIR, "assets", "videos")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

W, H = 1280, 720
FPS = 30


def _load_sprite(rel_path, size=None):
    p = os.path.join(ASSETS_DIR, rel_path)
    if not os.path.exists(p):
        return None
    img = pygame.image.load(p).convert_alpha()
    if size is not None:
        img = pygame.transform.smoothscale(img, size)
    return img


def _slice_sheet(rel_path, count, size=None):
    p = os.path.join(ASSETS_DIR, rel_path)
    if not os.path.exists(p):
        return []
    sh = pygame.image.load(p).convert_alpha()
    fw = sh.get_width() // count
    fh = sh.get_height()
    frames = []
    for i in range(count):
        sub = sh.subsurface((i * fw, 0, fw, fh)).copy()
        if size is not None:
            sub = pygame.transform.smoothscale(sub, size)
        frames.append(sub)
    return frames


def _write_video(out_path, duration_sec, render_frame_fn):
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(out_path, fourcc, float(FPS), (W, H))
    surf = pygame.Surface((W, H)).convert()
    total = int(duration_sec * FPS)
    for i in range(total):
        t = i / float(FPS)
        prog = i / float(max(1, total - 1))
        render_frame_fn(surf, i, t, prog)
        rgb = pygame.surfarray.array3d(surf)  # (W, H, 3)
        bgr = cv2.cvtColor(np.transpose(rgb, (1, 0, 2)), cv2.COLOR_RGB2BGR)
        writer.write(bgr)
    writer.release()
    print("Generated MP4:", os.path.basename(out_path), f"({total} frames @ {FPS}fps)")


def _draw_lightning(surf, p1, p2, col, width=3, jitter=22, seed=0):
    rng = random.Random(seed)
    pts = [p1]
    for s in range(1, 5):
        u = s / 5.0
        mx = p1[0] + (p2[0] - p1[0]) * u + rng.randint(-jitter, jitter)
        my = p1[1] + (p2[1] - p1[1]) * u + rng.randint(-jitter, jitter)
        pts.append((int(mx), int(my)))
    pts.append(p2)
    pygame.draw.lines(surf, col, False, pts, width)
    pygame.draw.lines(surf, (245, 252, 255), False, pts, max(1, width // 2))


def main():
    pygame.init()
    pygame.display.set_mode((W, H))
    os.makedirs(VIDEOS_DIR, exist_ok=True)

    bg4 = _load_sprite("backgrounds/stage_4/stage_4_bg.png", (W, H))
    bg5 = _load_sprite("backgrounds/stage_5/stage_5_bg.png", (W, H))
    kael_cast = _slice_sheet("characters/hunter/skill/hunter_cast_sheet.png", 4, (280, 280))
    kael_run = _slice_sheet("characters/hunter/run/hunter_run_sheet.png", 8, (260, 260))
    kael_idle = _load_sprite("characters/hunter/hunter_idle.png", (280, 280))

    # 1. SKILL 1 (4): PHAN THAN THIEN LOI (5s)
    def render_thunder(surf, idx, t, p):
        if bg4:
            surf.blit(bg4, (0, 0))
        else:
            surf.fill((12, 16, 36))
        dim = pygame.Surface((W, H), pygame.SRCALPHA)
        dim.fill((8, 18, 42, 120))
        surf.blit(dim, (0, 0))
        cx, cy = W // 2, int(H * 0.58)
        # Phase 1: Charge (0 - 1.4s)
        if t < 1.4:
            for k in range(6):
                ang = t * 5.0 + k * 1.05
                _draw_lightning(surf, (cx, cy), (cx + int(math.cos(ang) * 240), cy + int(math.sin(ang) * 140)), (60, 225, 255), 4, 28, idx * 7 + k)
            kimg = kael_cast[idx % len(kael_cast)] if kael_cast else kael_idle
            if kimg:
                surf.blit(kimg, kimg.get_rect(center=(cx, cy)))
        # Phase 2: 3 Clones Dash & Attack (1.4 - 4.0s)
        elif t < 4.0:
            u = (t - 1.4) / 2.6
            kimg = kael_cast[idx % len(kael_cast)] if kael_cast else kael_idle
            if kimg:
                surf.blit(kimg, kimg.get_rect(center=(cx, cy)))
            for c_i, (sx, sy, ex, ey) in enumerate(((220, 440, 960, 320), (1040, 440, 320, 340), (640, 200, 640, 500))):
                px_c = int(sx + (ex - sx) * ((u * 2.2 + c_i * 0.3) % 1.0))
                py_c = int(sy + (ey - sy) * ((u * 2.2 + c_i * 0.3) % 1.0))
                _draw_lightning(surf, (cx, cy), (px_c, py_c), (80, 235, 255), 3, 24, idx * 13 + c_i)
                if kael_run:
                    c_sp = kael_run[(idx + c_i * 2) % len(kael_run)].copy()
                    c_sp.fill((110, 235, 255, 215), special_flags=pygame.BLEND_RGBA_MULT)
                    surf.blit(c_sp, c_sp.get_rect(center=(px_c, py_c)))
        # Phase 3: Final Thunder Shockwave (4.0 - 5.0s)
        else:
            u = (t - 4.0) / 1.0
            rad = int(40 + u * 620)
            pygame.draw.circle(surf, (70, 230, 255), (cx, cy), rad, 12)
            pygame.draw.circle(surf, (245, 252, 255), (cx, cy), max(10, rad - 24), 4)
            for k in range(8):
                ang = k * (math.pi / 4.0) + t
                _draw_lightning(surf, (cx, cy), (cx + int(math.cos(ang) * rad), cy + int(math.sin(ang) * rad)), (90, 240, 255), 5, 32, idx * 19 + k)

    _write_video(os.path.join(VIDEOS_DIR, "skill_thunder_clones.mp4"), 5.0, render_thunder)

    # 2. SKILL 2 (5): VO LUONG KHONG XU (6s)
    def render_void(surf, idx, t, p):
        surf.fill((6, 4, 18))
        if bg5:
            b5 = bg5.copy()
            b5.set_alpha(95)
            surf.blit(b5, (0, 0))
        cx, cy = W // 2, H // 2
        dom_s = min(1.0, t / 1.2) * (min(1.0, (6.0 - t) / 0.8) if t > 5.2 else 1.0)
        for r_base, col, spd in ((150, (70, 225, 255), 1.2), (280, (175, 95, 255), -0.9), (420, (110, 165, 255), 0.6)):
            rr = max(12, int(r_base * dom_s))
            pygame.draw.circle(surf, col, (cx, cy), rr, 4)
            for a_i in range(6):
                aa = t * spd + a_i * (math.pi / 3.0)
                pygame.draw.line(surf, (235, 245, 255) if a_i % 2 == 0 else col, (cx, cy),
                                 (cx + int(math.cos(aa) * rr), cy + int(math.sin(aa) * rr * 0.78)), 2)
        for st in range(36):
            sa = t * (0.7 if st % 2 == 0 else -0.5) + st * 0.175
            sr = (70 + (st % 7) * 72) * dom_s
            pygame.draw.circle(surf, (255, 255, 255) if st % 3 == 0 else (100, 230, 255),
                               (cx + int(math.cos(sa) * sr), cy + int(math.sin(sa) * sr * 0.75)), 3)
        kimg = kael_cast[idx % len(kael_cast)] if kael_cast else kael_idle
        if kimg:
            surf.blit(kimg, kimg.get_rect(center=(cx, cy + 40)))
        if t > 5.3:
            fl = pygame.Surface((W, H), pygame.SRCALPHA)
            fl.fill((220, 235, 255, int(190 * ((t - 5.3) / 0.7))))
            surf.blit(fl, (0, 0))

    _write_video(os.path.join(VIDEOS_DIR, "skill_void_domain.mp4"), 6.0, render_void)

    # 3. SKILL 3 (6): MA DIEN HUYET NGUC (6s)
    def render_shrine(surf, idx, t, p):
        surf.fill((22, 4, 10))
        if bg4:
            b4 = bg4.copy()
            b4.set_alpha(80)
            surf.blit(b4, (0, 0))
        cx, cy = W // 2, int(H * 0.62)
        build_p = min(1.0, t / 1.5)
        ph = int(240 * build_p)
        if ph > 4:
            pygame.draw.rect(surf, (105, 14, 24), (cx - 170, cy - ph, 38, ph))
            pygame.draw.rect(surf, (105, 14, 24), (cx + 132, cy - ph, 38, ph))
        if build_p > 0.45:
            rw = int(460 * min(1.0, (build_p - 0.45) / 0.55))
            pygame.draw.rect(surf, (175, 24, 38), (cx - rw // 2, cy - 260, rw, 28), border_radius=8)
        kimg = kael_cast[idx % len(kael_cast)] if kael_cast else kael_idle
        if kimg:
            surf.blit(kimg, kimg.get_rect(center=(cx, cy + 10)))
        if 1.6 <= t <= 5.2:
            rng = random.Random(idx // 2)
            for _ in range(7):
                sx = rng.randint(140, W - 140)
                sy = rng.randint(100, H - 100)
                ang = rng.uniform(0, math.tau)
                ln = rng.randint(180, 380)
                dx, dy = int(math.cos(ang) * ln * 0.5), int(math.sin(ang) * ln * 0.5)
                pygame.draw.line(surf, (235, 32, 48), (sx - dx, sy - dy), (sx + dx, sy + dy), 10)
                pygame.draw.line(surf, (255, 220, 140), (sx - dx // 2, sy - dy // 2), (sx + dx // 2, sy + dy // 2), 3)
        elif t > 5.2:
            u = (t - 5.2) / 0.8
            pygame.draw.circle(surf, (235, 35, 50), (cx, cy), int(50 + u * 640), 16)

    _write_video(os.path.join(VIDEOS_DIR, "skill_crimson_shrine.mp4"), 6.0, render_shrine)

    # 4. SKILL 4 (7): HAC NGUYET CHUNG CUC - MUGETSU (5s)
    def render_dark_moon(surf, idx, t, p):
        surf.fill((6, 4, 14))
        cx, cy = W // 2, H // 2
        if t < 1.8:
            u = t / 1.8
            for k in range(12):
                a = t * 4.0 + k * (math.pi / 6.0)
                r_p = int(340 * (1.0 - u * 0.7))
                pygame.draw.line(surf, (170, 90, 255), (cx + int(math.cos(a) * r_p), cy + int(math.sin(a) * r_p)), (cx, cy), 3)
            kimg = kael_cast[idx % len(kael_cast)] if kael_cast else kael_idle
            if kimg:
                surf.blit(kimg, kimg.get_rect(center=(cx, cy)))
        elif t < 4.1:
            u = (t - 1.8) / 2.3
            sx_c = int(220 + u * 920)
            pts = []
            rad = 260
            for s in range(-10, 11):
                uu = s / 10.0
                a = uu * 1.15
                pts.append((sx_c + int(math.cos(a) * rad), cy + int(math.sin(a) * rad)))
            for s in range(10, -11, -1):
                uu = s / 10.0
                a = uu * 1.15
                ir = rad - 95 * (1.0 - uu * uu)
                pts.append((sx_c + int(math.cos(a) * ir), cy + int(math.sin(a) * ir)))
            pygame.draw.polygon(surf, (16, 8, 32), pts)
            pygame.draw.polygon(surf, (195, 115, 255), pts, 6)
            pygame.draw.line(surf, (150, 75, 245), (160, cy), (sx_c, cy), 28)
            pygame.draw.line(surf, (12, 6, 22), (160, cy), (sx_c, cy), 14)
        else:
            u = (t - 4.1) / 0.9
            fl = pygame.Surface((W, H), pygame.SRCALPHA)
            fl.fill((225, 195, 255, int(210 * (1.0 - u))))
            surf.blit(fl, (0, 0))
            pygame.draw.circle(surf, (185, 105, 255), (cx, cy), int(60 + u * 580), 10)

    _write_video(os.path.join(VIDEOS_DIR, "skill_dark_moon.mp4"), 5.0, render_dark_moon)

    # 5. SKILL 5 (8): THIEN THACH DIET GIOI - TENGAI SHINSEI (6s)
    def render_meteors(surf, idx, t, p):
        surf.fill((18, 8, 24))
        if bg4:
            b4 = bg4.copy()
            b4.set_alpha(95)
            surf.blit(b4, (0, 0))
        # Swirling vortex
        for vr in (120, 220, 320):
            pygame.draw.ellipse(surf, (155, 70, 200), (W // 2 - vr, 110 - vr // 4, vr * 2, vr // 2), 3)
        # Meteor 1 (1.0 - 3.6s) & Meteor 2 (2.2 - 5.0s)
        for m_i, (t0, t1, tx, ty, mr) in enumerate(((0.8, 3.3, 560, 540, 105), (2.0, 4.7, 780, 560, 145))):
            if t0 <= t <= t1:
                u = (t - t0) / (t1 - t0)
                my = int(-140 + (ty + 140) * u)
                pygame.draw.line(surf, (255, 120, 35), (tx, max(0, my - 220)), (tx, my), 44)
                pts_f = [(tx + int(math.cos(v * 0.52) * (mr + 18)), my + int(math.sin(v * 0.52) * (mr + 18))) for v in range(12)]
                pts_r = [(tx + int(math.cos(v * 0.52) * mr * (0.8 + 0.25 * (v % 3) / 2.0)), my + int(math.sin(v * 0.52) * mr * (0.8 + 0.25 * (v % 3) / 2.0))) for v in range(12)]
                pygame.draw.polygon(surf, (255, 115, 30), pts_f)
                pygame.draw.polygon(surf, (58, 38, 46), pts_r)
                pygame.draw.polygon(surf, (255, 205, 95), pts_r, 4)
            elif t > t1:
                u_ex = min(1.0, (t - t1) / 1.1)
                pygame.draw.circle(surf, (255, 140, 45), (tx, ty), int(40 + u_ex * 460), 14)

    _write_video(os.path.join(VIDEOS_DIR, "skill_twin_meteors.mp4"), 6.0, render_meteors)

    # Copy audio tracks for skills 7 & 8
    shutil.copyfile(os.path.join(ASSETS_DIR, "skills/skill_04_hac_nguyet_chung_cuc/audio/impact.wav"), os.path.join(VIDEOS_DIR, "skill_dark_moon.wav"))
    shutil.copyfile(os.path.join(ASSETS_DIR, "skills/skill_05_thien_thach_diet_gioi/audio/impact.wav"), os.path.join(VIDEOS_DIR, "skill_twin_meteors.wav"))
    pygame.quit()


if __name__ == "__main__":
    main()
