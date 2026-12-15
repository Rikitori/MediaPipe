"""
Generate Skill 6 icon (Ma Dien Huyet Nguc), SFX, and all 3 redesigned/new Full HD
(1920x1080, 30fps, MP4 + WAV) skill videos:
1. skill_thunder_clones.mp4/.wav (5.0s) - 2-hand seal -> cyan lightning -> 3 running/attacking clones -> electric dissolve
2. skill_void_domain.mp4/.wav    (6.0s) - 1-hand seal -> space warp -> concentric rings -> domain waves -> burst
3. skill_crimson_shrine.mp4/.wav (6.0s) - 2-hand multi-step seal -> ground fissures -> Crimson Shrine -> multi-dir slashes -> explosion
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
    FPS,
    H,
    OUT_DIR,
    W,
    draw_lightning_bolt,
    load_sprite_rgba,
    make_pixel_arena_bg,
    paste_centered,
    save_wav,
    write_video_frames,
)

SFX_OUT = os.path.join(ASSETS, "sounds", "sfx_crimson_shrine.wav")
ICON6_OUT = os.path.join(ASSETS, "ui", "skill_6_icon.png")


def build_skill6_icon_and_sfx():
    os.makedirs(os.path.dirname(ICON6_OUT), exist_ok=True)
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([8, 8, 120, 120], radius=22, fill=(22, 8, 18, 240), outline=(255, 58, 78, 255), width=4)
    d.rounded_rectangle([14, 14, 114, 114], radius=18, outline=(150, 32, 96, 180), width=2)

    fx = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fx)
    # Torii/Shrine silhouette + crimson slash arcs
    fd.rectangle([34, 42, 94, 48], fill=(255, 72, 90, 255))
    fd.rectangle([40, 52, 88, 56], fill=(220, 40, 68, 255))
    fd.rectangle([44, 46, 50, 96], fill=(255, 56, 76, 240))
    fd.rectangle([78, 46, 84, 96], fill=(255, 56, 76, 240))
    fd.line([(26, 88), (102, 34)], fill=(255, 190, 110, 255), width=5)
    fd.line([(28, 36), (100, 92)], fill=(255, 80, 95, 240), width=4)
    fx = fx.filter(ImageFilter.GaussianBlur(2))
    out = Image.alpha_composite(img, fx)
    out.save(ICON6_OUT)

    sr = 22050
    dur = 0.65
    t = np.linspace(0, dur, int(sr * dur), endpoint=False)
    sig = 0.45 * np.sin(2 * math.pi * (110 - 45 * t) * t) * np.exp(-3.5 * t)
    sig += 0.30 * np.sin(2 * math.pi * (920 - 1100 * t) * t) * np.exp(-9.0 * t)
    save_wav(SFX_OUT, sig, sr)


def draw_kael_hand_seal(draw, cx, cy, col, step=0, two_hands=True):
    """Draw clean Anime 2D hand-seal gesture icon/overlay in front of KAEL's chest."""
    if two_hands:
        sep = max(6, 24 - step * 8)
        draw.rounded_rectangle([cx - sep - 14, cy - 12, cx - sep + 4, cy + 12], radius=5, fill=(28, 42, 72, 235), outline=col, width=2)
        draw.rounded_rectangle([cx + sep - 4, cy - 12, cx + sep + 14, cy + 12], radius=5, fill=(28, 42, 72, 235), outline=col, width=2)
        # Fingers interlocking / extended per step
        for k in range(3):
            fy = cy - 8 + k * 6
            draw.line([(cx - sep + 4, fy), (cx + sep - 4, fy + (step % 2) * 3)], fill=(220, 250, 255, 255), width=2)
    else:
        draw.rounded_rectangle([cx - 10, cy - 16, cx + 10, cy + 12], radius=5, fill=(28, 42, 72, 235), outline=col, width=2)
        draw.line([(cx - 4, cy - 16), (cx + 5, cy - 30)], fill=(230, 245, 255, 255), width=3)
        draw.line([(cx + 4, cy - 16), (cx - 4, cy - 28)], fill=col, width=3)


def draw_crimson_shrine_bg(draw, cx, base_y, scale=1.0, alpha=210):
    """Draw imposing Crimson-Black Ma Dien (Shrine) structure behind KAEL."""
    w = int(420 * scale)
    h = int(340 * scale)
    col_body = (18, 6, 16, alpha)
    col_edge = (255, 48, 72, alpha)
    col_glow = (255, 130, 50, alpha)
    # Main pillars
    pw = int(36 * scale)
    draw.rectangle([cx - w // 2 + 40, base_y - h + 60, cx - w // 2 + 40 + pw, base_y], fill=col_body, outline=col_edge, width=3)
    draw.rectangle([cx + w // 2 - 40 - pw, base_y - h + 60, cx + w // 2 - 40, base_y], fill=col_body, outline=col_edge, width=3)
    # Upper curved roof beams
    draw.polygon([(cx - w // 2 - 30, base_y - h + 60), (cx + w // 2 + 30, base_y - h + 60), (cx + w // 2 - 10, base_y - h + 20), (cx - w // 2 + 10, base_y - h + 20)], fill=col_body, outline=col_edge)
    draw.rectangle([cx - w // 2 + 10, base_y - h + 95, cx + w // 2 - 10, base_y - h + 122], fill=col_body, outline=col_glow, width=2)
    # Central crimson eye/core
    draw.ellipse([cx - int(42 * scale), base_y - h + int(155 * scale), cx + int(42 * scale), base_y - h + int(235 * scale)], fill=(90, 10, 26, alpha), outline=col_glow, width=4)


def synth_audio_video1(path, dur=5.0, sr=22050):
    n = int(dur * sr)
    t = np.linspace(0, dur, n, endpoint=False)
    sig = np.zeros(n, dtype=np.float32)
    rng = np.random.default_rng(111)
    m0 = (t >= 0.0) & (t < 1.2)
    sig[m0] += 0.28 * np.sin(2 * math.pi * (150 + 380 * t[m0]) * t[m0]) * (t[m0] / 1.2)
    m1 = (t >= 1.2) & (t < 2.1)
    dt1 = t[m1] - 1.2
    sig[m1] += 0.48 * rng.uniform(-1, 1, len(dt1)) * np.exp(-6.5 * dt1)
    sig[m1] += 0.34 * np.sin(2 * math.pi * 660 * dt1) * np.exp(-4.0 * dt1)
    for st in (2.15, 2.45, 2.75, 3.05, 3.35, 3.65, 3.90):
        m = (t >= st) & (t < st + 0.22)
        dt = t[m] - st
        sig[m] += 0.40 * np.sin(2 * math.pi * (960 - 2500 * dt) * dt) * np.exp(-10.0 * dt)
    m4 = (t >= 4.1) & (t <= 5.0)
    dt4 = t[m4] - 4.1
    sig[m4] += 0.28 * np.sin(2 * math.pi * (540 - 320 * dt4) * dt4) * np.exp(-3.5 * dt4)
    save_wav(path, sig, sr)


def synth_audio_video2(path, dur=6.0, sr=22050):
    n = int(dur * sr)
    t = np.linspace(0, dur, n, endpoint=False)
    sig = np.zeros(n, dtype=np.float32)
    rng = np.random.default_rng(222)
    m0 = (t >= 0.0) & (t < 1.3)
    sig[m0] += 0.26 * np.sin(2 * math.pi * (95 + 210 * t[m0]) * t[m0]) * (t[m0] / 1.3)
    m1 = (t >= 1.3) & (t < 2.2)
    dt1 = t[m1] - 1.3
    sig[m1] += 0.34 * np.sin(2 * math.pi * 432 * dt1) * np.exp(-2.0 * dt1)
    m2 = (t >= 2.2) & (t < 4.2)
    dt2 = t[m2] - 2.2
    sig[m2] += 0.30 * np.sin(2 * math.pi * (68 + 10 * np.sin(5 * dt2)) * dt2) + 0.12 * rng.uniform(-1, 1, len(dt2))
    m4 = (t >= 4.2) & (t < 5.2)
    dt4 = t[m4] - 4.2
    sig[m4] += 0.56 * np.sin(2 * math.pi * (240 - 170 * dt4) * dt4) * np.exp(-3.0 * dt4)
    m5 = (t >= 5.2) & (t <= 6.0)
    dt5 = t[m5] - 5.2
    sig[m5] += 0.22 * np.sin(2 * math.pi * (380 - 200 * dt5) * dt5) * np.exp(-4.0 * dt5)
    save_wav(path, sig, sr)


def synth_audio_video3_shrine(path, dur=6.0, sr=22050):
    n = int(dur * sr)
    t = np.linspace(0, dur, n, endpoint=False)
    sig = np.zeros(n, dtype=np.float32)
    rng = np.random.default_rng(666)
    # 0-1.5s: Deep shrine resonance + seal chimes
    m0 = (t >= 0.0) & (t < 1.5)
    sig[m0] += 0.30 * np.sin(2 * math.pi * (72 + 40 * t[m0]) * t[m0])
    for st in (0.4, 0.85, 1.3):
        mc = (t >= st) & (t < st + 0.15)
        sig[mc] += 0.32 * np.sin(2 * math.pi * 880 * (t[mc] - st)) * np.exp(-18 * (t[mc] - st))
    # 1.5-2.5s: Shrine summon boom
    m1 = (t >= 1.5) & (t < 2.5)
    dt1 = t[m1] - 1.5
    sig[m1] += 0.52 * np.sin(2 * math.pi * (120 - 65 * dt1) * dt1) * np.exp(-2.8 * dt1)
    # 2.5-4.8s: Continuous crimson slash bursts
    for st in (2.55, 2.80, 3.05, 3.30, 3.55, 3.80, 4.05, 4.30, 4.55):
        m = (t >= st) & (t < st + 0.18)
        dt = t[m] - st
        sig[m] += 0.44 * np.sin(2 * math.pi * (1200 - 3400 * dt) * dt) * np.exp(-12.0 * dt)
        sig[m] += 0.18 * rng.uniform(-1, 1, int(np.sum(m))) * np.exp(-15.0 * dt)
    # 4.8-6.0s: Final crimson explosion + dissipate
    m4 = (t >= 4.8) & (t <= 6.0)
    dt4 = t[m4] - 4.8
    sig[m4] += 0.62 * rng.uniform(-1, 1, len(dt4)) * np.exp(-3.8 * dt4)
    sig[m4] += 0.45 * np.sin(2 * math.pi * (110 - 70 * dt4) * dt4) * np.exp(-2.8 * dt4)
    save_wav(path, sig, sr)


def render_skill4_video():
    kael_idle = load_sprite_rgba("characters/hunter/hunter_idle.png", (360, 400), pixelize=False)
    clones = [load_sprite_rgba(f"characters/clones/clone_{i}.png", (300, 340), pixelize=False) for i in (1, 2, 3)]
    base_bg = make_pixel_arena_bg(tint=(8, 16, 38), grid_col=(48, 196, 255))
    rng = random.Random(44)
    total = int(5.0 * FPS)

    def gen():
        for f in range(total):
            t = f / float(FPS)
            canvas = base_bg.copy()
            fx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            fd = ImageDraw.Draw(fx)
            kx, ky = W // 2 - 120, H // 2 + 50

            if t < 1.1:
                # Step 1-4: Prepare -> 2-hand seal -> cyan energy gathers & spreads
                p = t / 1.1
                paste_centered(canvas, kael_idle, kx, ky)
                draw_kael_hand_seal(fd, kx + 20, ky - 40, (56, 232, 255, 240), step=int(t * 4), two_hands=True)
                r = int(20 + 95 * p)
                fd.ellipse([kx + 20 - r, ky - 40 - r, kx + 20 + r, ky - 40 + r], outline=(56, 232, 255, 220), width=6)
                for _ in range(4):
                    ang = rng.uniform(0, math.tau)
                    draw_lightning_bolt(fd, (kx + int(math.cos(ang) * 220), ky + int(math.sin(ang) * 220)), (kx + 20, ky - 40), rng=rng)
            elif t < 2.1:
                # Step 5-6: Ground ring + 3 lightning pillars + 3 clones materialize
                p = t - 1.1
                fd.ellipse([kx - 260, ky + 80, kx + 260, ky + 190], outline=(56, 232, 255, 230), width=6)
                paste_centered(canvas, kael_idle, kx, ky)
                pos = [(kx - 280, ky - 110), (kx - 220, ky + 150), (kx + 210, ky - 160)]
                for idx, (cx, cy) in enumerate(pos):
                    if p < 0.45:
                        fd.line([(cx, cy - 420), (cx, cy + 120)], fill=(56, 232, 255, 235), width=22)
                        fd.line([(cx, cy - 420), (cx, cy + 120)], fill=(255, 255, 255, 255), width=8)
                    paste_centered(canvas, clones[idx], cx, cy, alpha=min(1.0, p * 2.2))
            elif t < 4.1:
                # Step 7-8: 3 clones run/bob and attack in coordination
                p = t - 2.1
                paste_centered(canvas, kael_idle, kx + rng.randint(-5, 5), ky)
                pos = [(kx - 280, ky - 110), (kx - 220, ky + 150), (kx + 210, ky - 160)]
                for idx, (cx, cy) in enumerate(pos):
                    run_dx = int(math.sin(p * 6 + idx) * 26)
                    run_dy = int(abs(math.cos(p * 6 + idx)) * -14)
                    paste_centered(canvas, clones[idx], cx + run_dx, cy + run_dy)
                    for b in range(3):
                        bx = cx + 110 + int(((p * 1350 + b * 280 + idx * 100) % 1150))
                        by = cy - 20 + (idx - 1) * 20
                        fd.rounded_rectangle([bx, by - 9, bx + 110, by + 9], radius=7, fill=(56, 232, 255, 245))
                        fd.rounded_rectangle([bx + 20, by - 4, bx + 95, by + 4], radius=3, fill=(255, 255, 255, 255))
            else:
                # Step 9-10: Clones dissolve into electric arcs, KAEL returns to stance
                p = (t - 4.1) / 0.9
                paste_centered(canvas, kael_idle, kx, ky)
                pos = [(kx - 280, ky - 110), (kx - 220, ky + 150), (kx + 210, ky - 160)]
                for idx, (cx, cy) in enumerate(pos):
                    if p < 0.65:
                        paste_centered(canvas, clones[idx], cx, cy, alpha=max(0.0, 1.0 - p / 0.65))
                    draw_lightning_bolt(fd, (cx - 60, cy - 60), (cx + 60, cy + 60), rng=rng)

            fx = fx.filter(ImageFilter.GaussianBlur(2))
            yield Image.alpha_composite(canvas, fx)

    write_video_frames(os.path.join(OUT_DIR, "skill_thunder_clones.mp4"), gen())
    synth_audio_video1(os.path.join(OUT_DIR, "skill_thunder_clones.wav"))


def render_skill5_video():
    kael_idle = load_sprite_rgba("characters/hunter/hunter_idle.png", (360, 400), pixelize=False)
    base_bg = make_pixel_arena_bg(tint=(10, 10, 32), grid_col=(145, 72, 255))
    rng = random.Random(55)
    total = int(6.0 * FPS)

    def gen():
        for f in range(total):
            t = f / float(FPS)
            canvas = base_bg.copy()
            fx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            fd = ImageDraw.Draw(fx)
            kx, ky = W // 2 - 200, H // 2 + 40
            ox, oy = kx + 140, ky - 70

            if t < 1.2:
                # 1-hand seal + blue-violet orb gathers
                p = t / 1.2
                paste_centered(canvas, kael_idle, kx, ky)
                draw_kael_hand_seal(fd, ox, oy, (176, 92, 255, 245), step=0, two_hands=False)
                r = int(18 + 75 * p)
                fd.ellipse([ox - r, oy - r, ox + r, oy + r], fill=(130, 80, 255, 175), outline=(56, 232, 255, 255), width=6)
            elif t < 2.2:
                # Space warp & expanding concentric ring
                p = t - 1.2
                paste_centered(canvas, kael_idle, kx, ky)
                for k in range(3):
                    rr = int(130 + k * 110 + p * 220)
                    fd.ellipse([ox - rr, oy - rr, ox + rr, oy + rr], outline=(176, 86, 255, 210), width=6)
            elif t < 4.2:
                # Cosmic domain + floating shards + energy waves
                p = (t - 2.2) / 2.0
                fd.rectangle([0, 0, W, H], fill=(42, 14, 96, 125))
                cx, cy = W // 2, H // 2
                for k in range(5):
                    rr = int((p * 950 + k * 210) % 1050)
                    fd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(176, 86, 255, 200) if k % 2 == 0 else (56, 232, 255, 200), width=6)
                for k in range(10):
                    ang = p * 3.0 + k * 0.62
                    sx = int(cx + math.cos(ang) * (240 + (k % 3) * 140))
                    sy = int(cy + math.sin(ang) * (160 + (k % 2) * 110))
                    fd.polygon([(sx, sy - 16), (sx + 14, sy), (sx, sy + 16), (sx - 14, sy)], fill=(190, 140, 255, 220))
                paste_centered(canvas, kael_idle, kx, ky)
            elif t < 5.2:
                # Domain contracts & releases cosmic burst
                p = t - 4.2
                rr = int(max(40, 620 * (1.0 - p)))
                fd.ellipse([W // 2 - rr, H // 2 - rr, W // 2 + rr, H // 2 + rr], outline=(220, 240, 255, 235), width=12)
                if p > 0.6:
                    fd.rectangle([0, 0, W, H], fill=(160, 130, 255, int(190 * ((1.0 - p) / 0.4))))
                paste_centered(canvas, kael_idle, kx, ky)
            else:
                paste_centered(canvas, kael_idle, kx, ky)

            fx = fx.filter(ImageFilter.GaussianBlur(2))
            yield Image.alpha_composite(canvas, fx)

    write_video_frames(os.path.join(OUT_DIR, "skill_void_domain.mp4"), gen())
    synth_audio_video2(os.path.join(OUT_DIR, "skill_void_domain.wav"))


def render_skill6_crimson_shrine_video():
    kael_idle = load_sprite_rgba("characters/hunter/hunter_idle.png", (360, 400), pixelize=False)
    kael_zoom = load_sprite_rgba("characters/hunter/hunter_idle.png", (480, 520), pixelize=False)
    boss = load_sprite_rgba("bosses/shadow_overlord/shadow_overlord_portrait.png", (440, 480), flip_x=True, pixelize=False)
    base_bg = make_pixel_arena_bg(tint=(18, 6, 16), grid_col=(180, 34, 62))
    rng = random.Random(66)
    total = int(6.0 * FPS)

    def gen():
        for f in range(total):
            t = f / float(FPS)
            canvas = base_bg.copy()
            fx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            fd = ImageDraw.Draw(fx)
            kx, ky = W // 2 - 180, H // 2 + 60
            bx, by = 1480, H // 2 + 40

            if t < 1.4:
                # Steps 1-5: Multi-step 2-hand seal + crimson-black energy + camera zoom
                p = t / 1.4
                step = min(3, int(p * 4))
                sp = kael_idle if p < 0.5 else kael_zoom
                paste_centered(canvas, sp, kx, ky)
                draw_kael_hand_seal(fd, kx + 28, ky - 46, (255, 62, 82, 245), step=step, two_hands=True)
                r = int(20 + 90 * p)
                fd.ellipse([kx + 28 - r, ky - 46 - r, kx + 28 + r, ky - 46 + r], fill=(120, 10, 24, 150), outline=(255, 80, 50, 245), width=6)
            elif t < 2.5:
                # Steps 6-9: Ground red seal rings + fissures + colossal Crimson Shrine summoned behind KAEL
                p = t - 1.4
                fd.rectangle([0, 0, W, H], fill=(32, 6, 16, int(130 * min(1.0, p * 2))))
                draw_crimson_shrine_bg(fd, kx, ky + 190, scale=0.85 + 0.35 * min(1.0, p), alpha=int(220 * min(1.0, p * 1.6)))
                fd.ellipse([kx - 340, ky + 95, kx + 340, ky + 215], outline=(255, 52, 72, 240), width=7)
                for _ in range(5):
                    a = rng.uniform(0, math.tau)
                    draw_lightning_bolt(fd, (kx, ky + 150), (kx + int(math.cos(a) * 520), ky + 150 + int(math.sin(a) * 200)), col=(255, 64, 80), width=5, rng=rng)
                paste_centered(canvas, kael_zoom, kx, ky)
                paste_centered(canvas, boss, bx, by)
            elif t < 4.7:
                # Steps 10-14: Continuous multi-directional crimson slash arcs hitting Boss with sparks & shockwaves
                p = t - 2.5
                fd.rectangle([0, 0, W, H], fill=(40, 6, 18, 145))
                draw_crimson_shrine_bg(fd, kx, ky + 190, scale=1.2, alpha=215)
                sx_j, sy_j = rng.randint(-10, 10), rng.randint(-10, 10)
                paste_centered(canvas, kael_idle, kx + sx_j // 2, ky)
                paste_centered(canvas, boss, bx + sx_j, by + sy_j)
                for k in range(6):
                    x0 = rng.randint(kx + 180, bx + 160)
                    y0 = rng.randint(by - 280, by + 260)
                    ang = rng.uniform(-1.1, 1.1)
                    x1 = x0 + int(math.cos(ang) * 320)
                    y1 = y0 + int(math.sin(ang) * 320)
                    fd.line([(x0, y0), (x1, y1)], fill=(255, 46, 72, 245), width=12)
                    fd.line([(x0, y0), (x1, y1)], fill=(255, 210, 120, 255), width=4)
                fd.ellipse([bx - 130, by - 130, bx + 130, by + 130], outline=(255, 110, 60, 230), width=8)
            else:
                # Steps 15-18: Domain contracts -> final crimson explosion -> Shrine dissolves -> KAEL combat stance
                p = (t - 4.7) / 1.3
                if p < 0.65:
                    er = int(90 + 650 * (p / 0.65))
                    fd.ellipse([bx - er, by - er, bx + er, by + er], fill=(220, 32, 54, int(200 * (1.0 - p / 0.65))), outline=(255, 180, 90, 240), width=14)
                paste_centered(canvas, kael_idle, kx, ky)

            fx = fx.filter(ImageFilter.GaussianBlur(2))
            yield Image.alpha_composite(canvas, fx)

    write_video_frames(os.path.join(OUT_DIR, "skill_crimson_shrine.mp4"), gen())
    synth_audio_video3_shrine(os.path.join(OUT_DIR, "skill_crimson_shrine.wav"))


def main():
    build_skill6_icon_and_sfx()
    render_skill4_video()
    render_skill5_video()
    render_skill6_crimson_shrine_video()
    print("SKILL6_AND_ALL_3_SKILL_VIDEOS_OK")


if __name__ == "__main__":
    main()
