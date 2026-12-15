"""
Generate Ultimate Skill Packages 1, 2, and 3 under D:/MediaPipe/assets/skills/:
- skill_01_phan_than_thien_loi
- skill_02_vo_luong_khong_xu
- skill_03_ma_dien_huyet_nguc
Each package includes:
  preview_7s.mp4 (exactly 7.00s, 1920x1080, 30fps, 210 frames, NO text/watermark)
  frames/frame_00.png .. frame_23.png (transparent RGBA 320x320 VFX frames for Pygame)
  spritesheet.png (combined horizontal RGBA spritesheet)
  audio/charge.wav, audio/cast.wav, audio/impact.wav, audio/finish.wav
"""

import math
import os
import random
import wave
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from generate_cinematic_videos import (
    ASSETS,
    draw_lightning_bolt,
    load_sprite_rgba,
    paste_centered,
    save_wav,
)
from generate_skill6_and_videos import draw_crimson_shrine_bg, draw_kael_hand_seal

W, H = 1920, 1080
FPS = 30
DUR = 7.0
TOTAL_FRAMES = int(DUR * FPS)  # 210 frames exact
SKILLS_ROOT = os.path.join(ASSETS, "skills")


def write_mp4_7s(mp4_path, frames_iter):
    os.makedirs(os.path.dirname(mp4_path), exist_ok=True)
    vw = cv2.VideoWriter(mp4_path, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    if not vw.isOpened():
        raise RuntimeError(f"Cannot open VideoWriter for {mp4_path}")
    count = 0
    for pil_img in frames_iter:
        rgb = np.array(pil_img.convert("RGB"))
        vw.write(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
        count += 1
    vw.release()
    assert count == TOTAL_FRAMES, f"Expected {TOTAL_FRAMES} frames, wrote {count}"


def save_vfx_frames_and_sheet(skill_dir, vfx_frames):
    fdir = os.path.join(skill_dir, "frames")
    os.makedirs(fdir, exist_ok=True)
    fw, fh = vfx_frames[0].size
    sheet = Image.new("RGBA", (fw * len(vfx_frames), fh), (0, 0, 0, 0))
    for i, fr in enumerate(vfx_frames):
        fr.save(os.path.join(fdir, f"frame_{i:02d}.png"))
        sheet.paste(fr, (i * fw, 0), fr)
    sheet.save(os.path.join(skill_dir, "spritesheet.png"))


def make_dark_scifi_bg(base_rgb, glow_rgb):
    bg = Image.new("RGBA", (W, H), (*base_rgb, 255))
    d = ImageDraw.Draw(bg)
    # Subtle depth horizon & perspective grid lines
    hy = int(H * 0.60)
    for k in range(1, 10):
        y = hy + int(((k / 10.0) ** 1.5) * (H - hy))
        d.line([(0, y), (W, y)], fill=(*glow_rgb, 45), width=2)
    for i in range(-10, 11):
        d.line([(W // 2 + i * 60, hy), (W // 2 + i * 240, H)], fill=(*glow_rgb, 35), width=2)
    # Atmospheric top glow
    d.ellipse([W // 2 - 540, -260, W // 2 + 540, 420], fill=(*glow_rgb, 26))
    return bg


def synth_skill1_audio(adir):
    sr = 22050
    rng = np.random.default_rng(1001)
    # charge (1.5s)
    t = np.linspace(0, 1.5, int(sr * 1.5), endpoint=False)
    save_wav(os.path.join(adir, "charge.wav"), 0.30 * np.sin(2 * math.pi * (140 + 420 * t) * t) * (t / 1.5) + 0.08 * rng.uniform(-1, 1, len(t)) * (t / 1.5), sr)
    # cast (1.2s)
    t = np.linspace(0, 1.2, int(sr * 1.2), endpoint=False)
    save_wav(os.path.join(adir, "cast.wav"), 0.45 * rng.uniform(-1, 1, len(t)) * np.exp(-5.0 * t) + 0.30 * np.sin(2 * math.pi * 720 * t) * np.exp(-4.0 * t), sr)
    # impact (1.6s)
    t = np.linspace(0, 1.6, int(sr * 1.6), endpoint=False)
    save_wav(os.path.join(adir, "impact.wav"), 0.55 * rng.uniform(-1, 1, len(t)) * np.exp(-3.5 * t) + 0.40 * np.sin(2 * math.pi * (180 - 90 * t) * t) * np.exp(-2.8 * t), sr)
    # finish (1.0s)
    t = np.linspace(0, 1.0, int(sr * 1.0), endpoint=False)
    save_wav(os.path.join(adir, "finish.wav"), 0.25 * np.sin(2 * math.pi * (560 - 380 * t) * t) * np.exp(-3.5 * t), sr)


def synth_skill2_audio(adir):
    sr = 22050
    # charge (1.5s) - cosmic harmonic
    t = np.linspace(0, 1.5, int(sr * 1.5), endpoint=False)
    save_wav(os.path.join(adir, "charge.wav"), (0.20 * np.sin(2 * math.pi * 110 * t) + 0.15 * np.sin(2 * math.pi * (220 + 180 * t) * t)) * (t / 1.5), sr)
    # cast (1.5s) - space warp chime
    t = np.linspace(0, 1.5, int(sr * 1.5), endpoint=False)
    save_wav(os.path.join(adir, "cast.wav"), (0.30 * np.sin(2 * math.pi * 528 * t) + 0.18 * np.sin(2 * math.pi * 792 * t)) * np.exp(-1.8 * t), sr)
    # impact (1.8s) - deep void pulse
    t = np.linspace(0, 1.8, int(sr * 1.8), endpoint=False)
    save_wav(os.path.join(adir, "impact.wav"), 0.42 * np.sin(2 * math.pi * (68 + 14 * np.sin(6 * t)) * t) * np.exp(-1.4 * t), sr)
    # finish (1.2s) - ethereal fade
    t = np.linspace(0, 1.2, int(sr * 1.2), endpoint=False)
    save_wav(os.path.join(adir, "finish.wav"), 0.24 * np.sin(2 * math.pi * (440 - 220 * t) * t) * np.exp(-3.0 * t), sr)


def synth_skill3_audio(adir):
    sr = 22050
    rng = np.random.default_rng(3003)
    # charge (1.5s) - ominous shrine bell
    t = np.linspace(0, 1.5, int(sr * 1.5), endpoint=False)
    save_wav(os.path.join(adir, "charge.wav"), (0.34 * np.sin(2 * math.pi * 78 * t) + 0.16 * np.sin(2 * math.pi * 156 * t)) * np.minimum(1.0, t * 2.5), sr)
    # cast (1.4s) - heavy shrine rise
    t = np.linspace(0, 1.4, int(sr * 1.4), endpoint=False)
    save_wav(os.path.join(adir, "cast.wav"), 0.48 * np.sin(2 * math.pi * (120 - 55 * t) * t) * np.exp(-2.2 * t) + 0.22 * rng.uniform(-1, 1, len(t)) * np.exp(-4.0 * t), sr)
    # impact (1.8s) - relentless slash storm
    t = np.linspace(0, 1.8, int(sr * 1.8), endpoint=False)
    sig = np.zeros_like(t)
    for k in range(8):
        st = k * 0.20
        m = (t >= st) & (t < st + 0.16)
        dt = t[m] - st
        sig[m] += 0.42 * np.sin(2 * math.pi * (1350 - 3800 * dt) * dt) * np.exp(-13.0 * dt)
    save_wav(os.path.join(adir, "impact.wav"), sig, sr)
    # finish (1.2s) - crimson detonation
    t = np.linspace(0, 1.2, int(sr * 1.2), endpoint=False)
    save_wav(os.path.join(adir, "finish.wav"), 0.58 * rng.uniform(-1, 1, len(t)) * np.exp(-3.4 * t) + 0.40 * np.sin(2 * math.pi * (95 - 60 * t) * t) * np.exp(-2.5 * t), sr)


def build_skill_01():
    sdir = os.path.join(SKILLS_ROOT, "skill_01_phan_than_thien_loi")
    kael = load_sprite_rgba("characters/hunter/hunter_idle.png", (340, 380), pixelize=False)
    clones = [load_sprite_rgba(f"characters/clones/clone_{i}.png", (280, 320), pixelize=False) for i in (1, 2, 3)]
    bg = make_dark_scifi_bg((8, 14, 34), (56, 180, 255))
    rng = random.Random(101)

    def gen():
        for f in range(TOTAL_FRAMES):
            t = f / float(FPS)
            canvas = bg.copy()
            fx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            fd = ImageDraw.Draw(fx)
            kx, ky = W // 2, H // 2 + 70

            if t < 1.0:
                # 0-1s: Prepare + hand seal
                paste_centered(canvas, kael, kx, ky + 14)
                draw_kael_hand_seal(fd, kx, ky - 30, (56, 232, 255, 240), step=int(t * 3), two_hands=True)
            elif t < 2.5:
                # 1-2.5s: Blue-violet energy + lightning + glowing ground
                p = (t - 1.0) / 1.5
                fd.ellipse([kx - 360, ky + 95, kx + 360, ky + 210], outline=(140, 90, 255, 220), width=7)
                fd.ellipse([kx - 240, ky + 115, kx + 240, ky + 190], outline=(56, 232, 255, 240), width=5)
                for _ in range(6):
                    a = rng.uniform(0, math.tau)
                    draw_lightning_bolt(fd, (kx + int(math.cos(a) * 320), ky + int(math.sin(a) * 220)), (kx, ky - 20), col=(130, 210, 255), width=5, rng=rng)
                paste_centered(canvas, kael, kx, ky)
            elif t < 4.5:
                # 2.5-4.5s: 5 clones materialize, dash forward with motion blur & lightning storm web
                p = (t - 2.5) / 2.0
                paste_centered(canvas, kael, kx - int(p * 120), ky)
                offsets = [(-440, -140), (-300, 140), (260, -160), (420, 40), (140, 170)]
                pts = []
                for idx, (ox, oy) in enumerate(offsets):
                    cx = int(kx + ox + p * 380)
                    cy = int(ky + oy)
                    pts.append((cx, cy))
                    # Motion blur afterimage
                    paste_centered(canvas, clones[idx % 3], cx - 45, cy, alpha=0.35)
                    paste_centered(canvas, clones[idx % 3], cx, cy, alpha=0.95)
                for i in range(len(pts) - 1):
                    draw_lightning_bolt(fd, pts[i], pts[i + 1], col=(165, 110, 255), width=6, rng=rng)
            elif t < 6.0:
                # 4.5-6s: Massive multi-layer thunder explosion + camera shake
                p = (t - 4.5) / 1.5
                jx, jy = rng.randint(-12, 12), rng.randint(-12, 12)
                ex, ey = W // 2 + 240 + jx, H // 2 + jy
                for rad, col in ((int(120 + p * 540), (130, 80, 255, int(210 * (1 - p)))), (int(80 + p * 380), (56, 232, 255, int(240 * (1 - p)))), (int(40 + p * 210), (255, 255, 255, int(255 * (1 - p))))):
                    fd.ellipse([ex - rad, ey - rad, ex + rad, ey + rad], outline=col, width=14)
                for _ in range(7):
                    a = rng.uniform(0, math.tau)
                    draw_lightning_bolt(fd, (ex, ey), (ex + int(math.cos(a) * 480), ey + int(math.sin(a) * 380)), col=(180, 240, 255), width=6, rng=rng)
                paste_centered(canvas, kael, kx - 120, ky)
            else:
                # 6-7s: Smooth fade out
                p = (t - 6.0) / 1.0
                fd.rectangle([0, 0, W, H], fill=(56, 180, 255, int(60 * (1 - p))))
                paste_centered(canvas, kael, kx - int(120 * (1 - p)), ky)

            fx = fx.filter(ImageFilter.GaussianBlur(2))
            yield Image.alpha_composite(canvas, fx)

    write_mp4_7s(os.path.join(sdir, "preview_7s.mp4"), gen())
    # Export 24 transparent 320x320 VFX frames for Pygame
    vfx = []
    for i in range(24):
        im = Image.new("RGBA", (320, 320), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        p = i / 23.0
        r = int(40 + math.sin(p * math.pi) * 105)
        d.ellipse([160 - r, 160 - r, 160 + r, 160 + r], outline=(56, 232, 255, 230), width=5)
        for _ in range(4):
            a = rng.uniform(0, math.tau)
            draw_lightning_bolt(d, (160, 160), (160 + int(math.cos(a) * r), 160 + int(math.sin(a) * r)), col=(160, 120, 255), width=4, rng=rng)
        vfx.append(im.filter(ImageFilter.GaussianBlur(1)))
    save_vfx_frames_and_sheet(sdir, vfx)
    synth_skill1_audio(os.path.join(sdir, "audio"))


def build_skill_02():
    sdir = os.path.join(SKILLS_ROOT, "skill_02_vo_luong_khong_xu")
    kael = load_sprite_rgba("characters/hunter/hunter_idle.png", (340, 380), pixelize=False)
    bg = make_dark_scifi_bg((8, 8, 28), (150, 76, 255))
    rng = random.Random(202)
    stars = [(rng.randint(100, W - 100), rng.randint(80, H - 80), rng.randint(2, 5)) for _ in range(90)]

    def gen():
        for f in range(TOTAL_FRAMES):
            t = f / float(FPS)
            canvas = bg.copy()
            fx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            fd = ImageDraw.Draw(fx)
            kx, ky = W // 2 - 120, H // 2 + 50

            if t < 1.0:
                paste_centered(canvas, kael, kx, ky)
                draw_kael_hand_seal(fd, kx + 110, ky - 60, (176, 92, 255, 245), step=0, two_hands=False)
            elif t < 2.5:
                p = (t - 1.0) / 1.5
                for k in range(3):
                    rr = int(60 + k * 140 + p * 380)
                    fd.ellipse([kx - rr, ky - rr, kx + rr, ky + rr], outline=(176, 86, 255, 220), width=6)
                paste_centered(canvas, kael, kx, ky)
            elif t < 4.8:
                p = (t - 2.5) / 2.3
                cx, cy = W // 2, H // 2
                fd.rectangle([0, 0, W, H], fill=(28, 10, 72, 165))
                # Rotating spiral galaxy arms + stars
                for sx, sy, sz in stars:
                    dx, dy = sx - cx, sy - cy
                    ang = p * 1.4
                    nx = int(cx + dx * math.cos(ang) - dy * math.sin(ang))
                    ny = int(cy + dx * math.sin(ang) + dy * math.cos(ang))
                    fd.ellipse([nx - sz, ny - sz, nx + sz, ny + sz], fill=(220, 235, 255, 220))
                for k in range(5):
                    rr = int(((p * 1100 + k * 230) % 1150))
                    fd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(56, 232, 255, 210) if k % 2 == 0 else (186, 92, 255, 210), width=7)
                paste_centered(canvas, kael, kx, ky)
            elif t < 6.0:
                p = (t - 4.8) / 1.2
                rr = int(max(30, 820 * (1.0 - p)))
                fd.ellipse([W // 2 - rr, H // 2 - rr, W // 2 + rr, H // 2 + rr], outline=(240, 245, 255, 240), width=14)
                if p > 0.65:
                    fd.rectangle([0, 0, W, H], fill=(200, 170, 255, int(210 * ((1.0 - p) / 0.35))))
                paste_centered(canvas, kael, kx, ky)
            else:
                p = (t - 6.0) / 1.0
                fd.rectangle([0, 0, W, H], fill=(100, 70, 200, int(90 * (1.0 - p))))
                paste_centered(canvas, kael, kx, ky)

            fx = fx.filter(ImageFilter.GaussianBlur(2))
            yield Image.alpha_composite(canvas, fx)

    write_mp4_7s(os.path.join(sdir, "preview_7s.mp4"), gen())
    vfx = []
    for i in range(24):
        im = Image.new("RGBA", (320, 320), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        p = i / 23.0
        for k in range(3):
            r = int(((p * 140 + k * 45) % 145) + 10)
            d.ellipse([160 - r, 160 - r, 160 + r, 160 + r], outline=(176, 86, 255, 220) if k % 2 == 0 else (56, 232, 255, 220), width=4)
        vfx.append(im.filter(ImageFilter.GaussianBlur(1)))
    save_vfx_frames_and_sheet(sdir, vfx)
    synth_skill2_audio(os.path.join(sdir, "audio"))


def build_skill_03():
    sdir = os.path.join(SKILLS_ROOT, "skill_03_ma_dien_huyet_nguc")
    kael = load_sprite_rgba("characters/hunter/hunter_idle.png", (340, 380), pixelize=False)
    bg = make_dark_scifi_bg((16, 4, 12), (210, 36, 62))
    rng = random.Random(303)

    def gen():
        for f in range(TOTAL_FRAMES):
            t = f / float(FPS)
            canvas = bg.copy()
            fx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            fd = ImageDraw.Draw(fx)
            kx, ky = W // 2, H // 2 + 80

            if t < 1.0:
                paste_centered(canvas, kael, kx, ky)
                draw_kael_hand_seal(fd, kx, ky - 35, (255, 62, 82, 245), step=int(t * 4), two_hands=True)
            elif t < 2.5:
                p = (t - 1.0) / 1.5
                fd.ellipse([kx - 380, ky + 90, kx + 380, ky + 220], outline=(255, 48, 72, 235), width=8)
                draw_crimson_shrine_bg(fd, kx, ky + 190, scale=0.75 + 0.45 * p, alpha=int(220 * p))
                paste_centered(canvas, kael, kx, ky)
            elif t < 5.0:
                p = (t - 2.5) / 2.5
                fd.rectangle([0, 0, W, H], fill=(42, 6, 14, 140))
                draw_crimson_shrine_bg(fd, kx, ky + 190, scale=1.2, alpha=220)
                jx, jy = rng.randint(-8, 8), rng.randint(-8, 8)
                paste_centered(canvas, kael, kx + jx, ky + jy)
                for _ in range(10):
                    x0, y0 = rng.randint(180, W - 180), rng.randint(120, H - 120)
                    a = rng.uniform(-1.3, 1.3)
                    x1, y1 = x0 + int(math.cos(a) * 340), y0 + int(math.sin(a) * 340)
                    fd.line([(x0, y0), (x1, y1)], fill=(255, 42, 68, 245), width=10)
                    fd.line([(x0, y0), (x1, y1)], fill=(255, 210, 120, 255), width=3)
            elif t < 6.2:
                p = (t - 5.0) / 1.2
                jx, jy = rng.randint(-18, 18), rng.randint(-18, 18)
                er = int(120 + p * 760)
                fd.ellipse([W // 2 - er + jx, H // 2 - er + jy, W // 2 + er + jx, H // 2 + er + jy], fill=(200, 24, 48, int(190 * (1 - p))), outline=(255, 160, 80, 245), width=16)
                paste_centered(canvas, kael, kx, ky)
            else:
                p = (t - 6.2) / 0.8
                fd.rectangle([0, 0, W, H], fill=(60, 10, 20, int(110 * (1 - p))))
                paste_centered(canvas, kael, kx, ky)

            fx = fx.filter(ImageFilter.GaussianBlur(2))
            yield Image.alpha_composite(canvas, fx)

    write_mp4_7s(os.path.join(sdir, "preview_7s.mp4"), gen())
    vfx = []
    for i in range(24):
        im = Image.new("RGBA", (320, 320), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for _ in range(5):
            a = rng.uniform(0, math.tau)
            cx, cy = rng.randint(70, 250), rng.randint(70, 250)
            d.line([(cx - int(math.cos(a) * 75), cy - int(math.sin(a) * 75)), (cx + int(math.cos(a) * 75), cy + int(math.sin(a) * 75))], fill=(255, 50, 72, 235), width=6)
            d.line([(cx - int(math.cos(a) * 45), cy - int(math.sin(a) * 45)), (cx + int(math.cos(a) * 45), cy + int(math.sin(a) * 45))], fill=(255, 220, 130, 255), width=2)
        vfx.append(im.filter(ImageFilter.GaussianBlur(1)))
    save_vfx_frames_and_sheet(sdir, vfx)
    synth_skill3_audio(os.path.join(sdir, "audio"))


def main():
    build_skill_01()
    build_skill_02()
    build_skill_03()
    print("ULTIMATE_SKILLS_1_TO_3_OK")


if __name__ == "__main__":
    main()
