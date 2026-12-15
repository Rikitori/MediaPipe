"""
Generate Ultimate Skill Packages 4 and 5 under D:/MediaPipe/assets/skills/:
- skill_04_hac_nguyet_chung_cuc  (Mugetsu-inspired: dark-purple shroud -> still pause -> colossal black crescent slash -> space tear)
- skill_05_thien_thach_diet_gioi (Tengai Shinsei-inspired: swirling storm -> sky rift -> twin colossal flaming meteors -> crater shockwave)
Each package includes:
  preview_7s.mp4 (exactly 7.00s, 1920x1080, 30fps, 210 frames, NO text/watermark)
  frames/frame_00.png .. frame_23.png (transparent RGBA 320x320 VFX frames for Pygame)
  spritesheet.png (combined horizontal RGBA spritesheet)
  audio/charge.wav, audio/cast.wav, audio/impact.wav, audio/finish.wav
"""

import math
import os
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from generate_cinematic_videos import load_sprite_rgba, paste_centered, save_wav
from generate_ultimate_skills_1_3 import (
    FPS,
    SKILLS_ROOT,
    TOTAL_FRAMES,
    W,
    H,
    make_dark_scifi_bg,
    save_vfx_frames_and_sheet,
    write_mp4_7s,
)


def synth_skill4_audio(adir):
    sr = 22050
    rng = np.random.default_rng(4004)
    # charge (1.6s): eerie dark-purple sub-bass swell
    t = np.linspace(0, 1.6, int(sr * 1.6), endpoint=False)
    save_wav(os.path.join(adir, "charge.wav"), (0.34 * np.sin(2 * math.pi * (58 + 24 * t) * t) + 0.12 * rng.uniform(-1, 1, len(t))) * (t / 1.6), sr)
    # cast (1.2s): sharp blade-draw resonance
    t = np.linspace(0, 1.2, int(sr * 1.2), endpoint=False)
    save_wav(os.path.join(adir, "cast.wav"), 0.44 * np.sin(2 * math.pi * (1480 - 920 * t) * t) * np.exp(-4.5 * t), sr)
    # impact (1.8s): supersonic void-tear slash + deep shockwave
    t = np.linspace(0, 1.8, int(sr * 1.8), endpoint=False)
    save_wav(os.path.join(adir, "impact.wav"), 0.60 * rng.uniform(-1, 1, len(t)) * np.exp(-3.0 * t) + 0.45 * np.sin(2 * math.pi * (92 - 60 * t) * t) * np.exp(-2.2 * t), sr)
    # finish (1.2s): haunting dark wind decay
    t = np.linspace(0, 1.2, int(sr * 1.2), endpoint=False)
    save_wav(os.path.join(adir, "finish.wav"), 0.25 * np.sin(2 * math.pi * (160 - 90 * t) * t) * np.exp(-2.8 * t), sr)


def synth_skill5_audio(adir):
    sr = 22050
    rng = np.random.default_rng(5005)
    # charge (1.6s): swirling storm & sky rift rumble
    t = np.linspace(0, 1.6, int(sr * 1.6), endpoint=False)
    save_wav(os.path.join(adir, "charge.wav"), (0.32 * np.sin(2 * math.pi * 64 * t) + 0.18 * rng.uniform(-1, 1, len(t))) * np.minimum(1.0, t * 1.8), sr)
    # cast (1.6s): roaring atmospheric descent
    t = np.linspace(0, 1.6, int(sr * 1.6), endpoint=False)
    save_wav(os.path.join(adir, "cast.wav"), (0.38 * rng.uniform(-1, 1, len(t)) + 0.25 * np.sin(2 * math.pi * (240 - 140 * t) * t)) * (0.4 + 0.6 * t / 1.6), sr)
    # impact (2.0s): twin earth-shattering meteor detonations
    t = np.linspace(0, 2.0, int(sr * 2.0), endpoint=False)
    sig = 0.64 * rng.uniform(-1, 1, len(t)) * np.exp(-2.4 * t) + 0.52 * np.sin(2 * math.pi * (82 - 52 * t) * t) * np.exp(-1.9 * t)
    m2 = t >= 0.65
    dt2 = t[m2] - 0.65
    sig[m2] += 0.55 * rng.uniform(-1, 1, len(dt2)) * np.exp(-2.6 * dt2)
    save_wav(os.path.join(adir, "impact.wav"), sig, sr)
    # finish (1.2s): crumbling debris fade
    t = np.linspace(0, 1.2, int(sr * 1.2), endpoint=False)
    save_wav(os.path.join(adir, "finish.wav"), 0.28 * rng.uniform(-1, 1, len(t)) * np.exp(-3.2 * t), sr)


def build_skill_04():
    sdir = os.path.join(SKILLS_ROOT, "skill_04_hac_nguyet_chung_cuc")
    kael = load_sprite_rgba("characters/hunter/hunter_idle.png", (360, 400), pixelize=False)
    kael_zoom = load_sprite_rgba("characters/hunter/hunter_idle.png", (480, 520), pixelize=False)
    bg = make_dark_scifi_bg((6, 4, 14), (118, 42, 196))
    rng = random.Random(404)

    def gen():
        for f in range(TOTAL_FRAMES):
            t = f / float(FPS)
            canvas = bg.copy()
            fx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            fd = ImageDraw.Draw(fx)
            kx, ky = W // 2 - 220, H // 2 + 50

            if t < 1.2:
                # 0-1.2s: KAEL bows head, ambient light dims
                p = t / 1.2
                fd.rectangle([0, 0, W, H], fill=(2, 2, 8, int(145 * p)))
                paste_centered(canvas, kael, kx, ky + int(10 * p))
            elif t < 2.6:
                # 1.2-2.6s: Dark-purple energy shroud & billowing ribbons (Hac Nguyet form)
                p = (t - 1.2) / 1.4
                fd.rectangle([0, 0, W, H], fill=(4, 2, 10, 175))
                for k in range(8):
                    ang = p * 4.0 + k * 0.78
                    x1 = kx + int(math.cos(ang) * (180 + p * 120))
                    y1 = ky + int(math.sin(ang) * (240 + p * 80))
                    fd.line([(kx, ky), (x1, y1)], fill=(140, 52, 235, 220), width=14)
                    fd.line([(kx, ky), (x1, y1)], fill=(12, 8, 18, 255), width=6)
                paste_centered(canvas, kael_zoom, kx, ky)
            elif t < 3.1:
                # 2.6-3.1s: Dramatic silent stillness + rapid zoom before slash
                fd.rectangle([0, 0, W, H], fill=(0, 0, 4, 215))
                fd.ellipse([kx - 90, ky - 90, kx + 90, ky + 90], outline=(190, 110, 255, 240), width=5)
                paste_centered(canvas, kael_zoom, kx, ky)
            elif t < 4.7:
                # 3.1-4.7s: Colossal jet-black & deep-purple crescent slash tears space open
                p = (t - 3.1) / 1.6
                fd.rectangle([0, 0, W, H], fill=(4, 2, 12, 210))
                sx = kx + 120 + int(p * 1550)
                # Colossal crescent blade
                fd.pieslice([sx - 340, H // 2 - 460, sx + 260, H // 2 + 460], start=295, end=65, fill=(10, 6, 18, 250), outline=(180, 82, 255, 255), width=16)
                # Space-tear rift behind the crescent
                fd.polygon([(kx + 120, H // 2 - 14), (sx, H // 2 - 48), (sx, H // 2 + 48), (kx + 120, H // 2 + 14)], fill=(8, 4, 16, 245), outline=(170, 86, 255, 240))
                paste_centered(canvas, kael_zoom, kx - 30, ky)
            elif t < 6.0:
                # 4.7-6s: Darkness then wide violet-black shockwave explosion
                p = (t - 4.7) / 1.3
                jx, jy = rng.randint(-14, 14), rng.randint(-14, 14)
                if p < 0.25:
                    fd.rectangle([0, 0, W, H], fill=(0, 0, 0, 240))
                else:
                    q = (p - 0.25) / 0.75
                    rr = int(140 + q * 880)
                    fd.ellipse([W // 2 - rr + jx, H // 2 - rr + jy, W // 2 + rr + jx, H // 2 + rr + jy], outline=(176, 86, 255, int(245 * (1 - q))), width=22)
                    fd.ellipse([W // 2 - rr // 2, H // 2 - rr // 2, W // 2 + rr // 2, H // 2 + rr // 2], fill=(24, 8, 44, int(190 * (1 - q))))
                paste_centered(canvas, kael, kx, ky)
            else:
                # 6-7s: Dark-purple energy shards dissolve
                p = (t - 6.0) / 1.0
                for _ in range(18):
                    sx = rng.randint(120, W - 120)
                    sy = rng.randint(120, H - 120)
                    fd.polygon([(sx, sy - 10), (sx + 10, sy), (sx, sy + 10), (sx - 10, sy)], fill=(150, 72, 235, int(200 * (1 - p))))
                paste_centered(canvas, kael, kx, ky)

            fx = fx.filter(ImageFilter.GaussianBlur(2))
            yield Image.alpha_composite(canvas, fx)

    write_mp4_7s(os.path.join(sdir, "preview_7s.mp4"), gen())
    vfx = []
    for i in range(24):
        im = Image.new("RGBA", (320, 320), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        p = i / 23.0
        ox = int(40 + p * 180)
        d.pieslice([ox - 90, 30, ox + 70, 290], start=295, end=65, fill=(16, 8, 28, 235), outline=(180, 82, 255, 255), width=6)
        vfx.append(im.filter(ImageFilter.GaussianBlur(1)))
    save_vfx_frames_and_sheet(sdir, vfx)
    synth_skill4_audio(os.path.join(sdir, "audio"))


def build_skill_05():
    sdir = os.path.join(SKILLS_ROOT, "skill_05_thien_thach_diet_gioi")
    kael = load_sprite_rgba("characters/hunter/hunter_idle.png", (320, 360), pixelize=False)
    bg = make_dark_scifi_bg((12, 8, 22), (170, 72, 220))
    rng = random.Random(505)

    def draw_meteor(fd, cx, cy, rad):
        # Blazing fire sheath + jagged dark asteroid core
        fd.ellipse([cx - rad - 36, cy - rad - 36, cx + rad + 36, cy + rad + 36], fill=(255, 110, 35, 165))
        fd.ellipse([cx - rad - 14, cy - rad - 14, cx + rad + 14, cy + rad + 14], fill=(255, 185, 65, 210))
        pts = []
        for k in range(12):
            a = k * (math.tau / 12)
            rr = rad * (0.86 + 0.18 * ((k * 7) % 3))
            pts.append((cx + int(math.cos(a) * rr), cy + int(math.sin(a) * rr)))
        fd.polygon(pts, fill=(38, 28, 42, 255), outline=(255, 130, 50, 240))

    def gen():
        for f in range(TOTAL_FRAMES):
            t = f / float(FPS)
            canvas = bg.copy()
            fx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            fd = ImageDraw.Draw(fx)
            kx, ky = 320, H - 240

            if t < 1.2:
                # 0-1.2s: KAEL raises hand to sky, dark violet storm clouds swirl
                p = t / 1.2
                fd.rectangle([0, 0, W, H], fill=(24, 10, 42, int(130 * p)))
                for k in range(4):
                    rr = int(260 + k * 140)
                    fd.ellipse([W // 2 - rr, 120 - rr // 3, W // 2 + rr, 120 + rr // 3], outline=(150, 72, 215, 160), width=8)
                paste_centered(canvas, kael, kx, ky)
            elif t < 2.6:
                # 1.2-2.6s: Massive spatial rift opens overhead + Meteor 1 appears
                p = (t - 1.2) / 1.4
                fd.polygon([(W // 2 - 420, 90), (W // 2 + 420, 60), (W // 2 + 300, 140), (W // 2 - 320, 150)], fill=(12, 4, 24, 240), outline=(186, 88, 255, 245))
                draw_meteor(fd, W // 2 + 120, int(120 + p * 180), int(120 + p * 80))
                paste_centered(canvas, kael, kx, ky)
            elif t < 4.5:
                # 2.6-4.5s: Twin colossal meteors descend with blazing fire & black smoke trails
                p = (t - 2.6) / 1.9
                m1_y = int(300 + (p ** 1.3) * 520)
                m2_y = int(-80 + (p ** 1.2) * 540)
                # Trailing black smoke
                fd.polygon([(W // 2 - 80, 60), (W // 2 + 320, 60), (W // 2 + 220, m1_y), (W // 2 + 20, m1_y)], fill=(18, 12, 24, 165))
                draw_meteor(fd, W // 2 + 260, m2_y, 240)
                draw_meteor(fd, W // 2 + 120, m1_y, 210)
                paste_centered(canvas, kael, kx, ky)
            elif t < 6.0:
                # 4.5-6s: Earth-shattering impact + shockwave rings + shattered ground + rock debris
                p = (t - 4.5) / 1.5
                jx, jy = rng.randint(-22, 22), rng.randint(-22, 22)
                ix, iy = W // 2 + 140 + jx, H - 220 + jy
                for rad, col in ((int(160 + p * 860), (255, 110, 40, int(230 * (1 - p)))), (int(100 + p * 620), (255, 215, 110, int(245 * (1 - p))))):
                    fd.ellipse([ix - rad, iy - rad // 2, ix + rad, iy + rad // 2], outline=col, width=18)
                # Flying rock debris
                for k in range(14):
                    ang = -math.pi * (0.1 + 0.8 * (k / 13.0))
                    dist = p * (360 + (k % 3) * 180)
                    rx = ix + int(math.cos(ang) * dist)
                    ry = iy + int(math.sin(ang) * dist * 0.8)
                    fd.polygon([(rx - 14, ry), (rx, ry - 18), (rx + 16, ry + 8)], fill=(46, 34, 48, int(240 * (1 - p))))
                paste_centered(canvas, kael, kx, ky)
            else:
                # 6-7s: Dust & embers settle
                p = (t - 6.0) / 1.0
                fd.rectangle([0, 0, W, H], fill=(40, 20, 18, int(110 * (1 - p))))
                paste_centered(canvas, kael, kx, ky)

            fx = fx.filter(ImageFilter.GaussianBlur(2))
            yield Image.alpha_composite(canvas, fx)

    write_mp4_7s(os.path.join(sdir, "preview_7s.mp4"), gen())
    vfx = []
    for i in range(24):
        im = Image.new("RGBA", (320, 320), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        p = i / 23.0
        if p < 0.55:
            my = int(60 + (p / 0.55) * 160)
            draw_meteor(d, 160, my, 48)
        else:
            q = (p - 0.55) / 0.45
            r = int(40 + q * 110)
            d.ellipse([160 - r, 210 - r // 2, 160 + r, 210 + r // 2], outline=(255, 130, 50, int(240 * (1 - q))), width=8)
        vfx.append(im.filter(ImageFilter.GaussianBlur(1)))
    save_vfx_frames_and_sheet(sdir, vfx)
    synth_skill5_audio(os.path.join(sdir, "audio"))


def main():
    build_skill_04()
    build_skill_05()
    print("ULTIMATE_SKILLS_4_TO_5_OK")


if __name__ == "__main__":
    main()
