"""
Generate 3 Full HD (1920x1080, 16:9, 30fps) cinematic skill/finisher MP4 videos
and 3 synchronized WAV audio tracks for ALIEN HUNTER - MEDIAPIPE:
1. skill_thunder_clones.mp4 + .wav (5.0s) - Phan Than Thien Loi
2. skill_void_domain.mp4 + .wav    (6.0s) - Vo Luong Khong Xu
3. boss_finisher.mp4 + .wav        (6.0s) - Ket Lieu Boss (Vietnamese text only)
Style: 70% Pixel Art crisp sci-fi + 30% Anime 3D cinematic glow (blue/white/purple).
"""

import math
import os
import random
import wave
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ASSETS = r"d:\MediaPipe\assets"
OUT_DIR = os.path.join(ASSETS, "videos")
W, H = 1920, 1080
FPS = 30


def save_wav(path, samples, sr=22050):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pcm = np.clip(samples * 32767.0, -32767, 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def synth_audio_video1(path, dur=5.0, sr=22050):
    """0-1s charge, 1-2s clone summon + thunder, 2-4s plasma shots + electric bursts, 4-5s dissipate."""
    n = int(dur * sr)
    t = np.linspace(0, dur, n, endpoint=False)
    sig = np.zeros(n, dtype=np.float32)

    # 0-1s rising electric charge
    m0 = (t >= 0.0) & (t < 1.0)
    sig[m0] += 0.28 * np.sin(2 * math.pi * (140 + 420 * t[m0]) * t[m0]) * (t[m0] / 1.0)

    # 1-2s thunder crack + summon chime
    m1 = (t >= 1.0) & (t < 2.0)
    dt1 = t[m1] - 1.0
    rng = np.random.default_rng(101)
    sig[m1] += 0.50 * rng.uniform(-1, 1, len(dt1)) * np.exp(-7.0 * dt1)
    sig[m1] += 0.35 * np.sin(2 * math.pi * 660 * dt1) * np.exp(-4.0 * dt1)

    # 2-4s rapid plasma shots + electric arcs
    for st in (2.05, 2.30, 2.55, 2.80, 3.05, 3.30, 3.55, 3.80):
        m = (t >= st) & (t < st + 0.22)
        dt = t[m] - st
        sig[m] += 0.42 * np.sin(2 * math.pi * (960 - 2600 * dt) * dt) * np.exp(-11.0 * dt)
        sig[m] += 0.16 * rng.uniform(-1, 1, int(np.sum(m))) * np.exp(-14.0 * dt)

    # 4-5s energy dissipate
    m4 = (t >= 4.0) & (t <= 5.0)
    dt4 = t[m4] - 4.0
    sig[m4] += 0.26 * np.sin(2 * math.pi * (520 - 340 * dt4) * dt4) * np.exp(-3.5 * dt4)

    save_wav(path, sig, sr)


def synth_audio_video2(path, dur=6.0, sr=22050):
    """0-1s cosmic charge, 1-2s ring expansion, 2-4s spatial tremor + arcs, 4-5s shockwave release, 5-6s fade."""
    n = int(dur * sr)
    t = np.linspace(0, dur, n, endpoint=False)
    sig = np.zeros(n, dtype=np.float32)
    rng = np.random.default_rng(202)

    # 0-1s cosmic orb charge
    m0 = (t >= 0.0) & (t < 1.0)
    sig[m0] += 0.25 * np.sin(2 * math.pi * (90 + 220 * t[m0]) * t[m0]) * t[m0]

    # 1-2s domain rings appear
    m1 = (t >= 1.0) & (t < 2.0)
    dt1 = t[m1] - 1.0
    sig[m1] += 0.34 * np.sin(2 * math.pi * 440 * dt1) * np.exp(-2.2 * dt1)
    sig[m1] += 0.25 * np.sin(2 * math.pi * 110 * dt1)

    # 2-4s spatial rumble + electric arcs
    m2 = (t >= 2.0) & (t < 4.0)
    dt2 = t[m2] - 2.0
    sig[m2] += 0.32 * np.sin(2 * math.pi * (68 + 12 * np.sin(6 * dt2)) * dt2)
    sig[m2] += 0.12 * rng.uniform(-1, 1, len(dt2)) * (0.4 + 0.6 * np.abs(np.sin(8 * dt2)))

    # 4-5s massive shockwave energy release
    m4 = (t >= 4.0) & (t < 5.0)
    dt4 = t[m4] - 4.0
    sig[m4] += 0.58 * np.sin(2 * math.pi * (240 - 180 * dt4) * dt4) * np.exp(-3.0 * dt4)
    sig[m4] += 0.40 * rng.uniform(-1, 1, len(dt4)) * np.exp(-5.0 * dt4)

    # 5-6s dissipate shimmer
    m5 = (t >= 5.0) & (t <= 6.0)
    dt5 = t[m5] - 5.0
    sig[m5] += 0.22 * np.sin(2 * math.pi * (380 - 200 * dt5) * dt5) * np.exp(-4.0 * dt5)

    save_wav(path, sig, sr)


def synth_audio_video3(path, dur=6.0, sr=22050):
    """0-1s Boss roar, 1-2s charge + lock, 2-4s plasma beam + impact, 4-5s explosion, 5-6s victory fanfare."""
    n = int(dur * sr)
    t = np.linspace(0, dur, n, endpoint=False)
    sig = np.zeros(n, dtype=np.float32)
    rng = np.random.default_rng(303)

    # 0-1s Boss roar
    m0 = (t >= 0.0) & (t < 1.0)
    sig[m0] += 0.38 * np.sin(2 * math.pi * (95 - 30 * t[m0]) * t[m0]) * np.sin(math.pi * t[m0])
    sig[m0] += 0.15 * rng.uniform(-1, 1, int(np.sum(m0))) * np.sin(math.pi * t[m0])

    # 1-2s plasma charge + weapon click at 1.75s
    m1 = (t >= 1.0) & (t < 2.0)
    dt1 = t[m1] - 1.0
    sig[m1] += 0.32 * np.sin(2 * math.pi * (220 + 680 * dt1) * dt1) * dt1
    mc = (t >= 1.75) & (t < 1.85)
    sig[mc] += 0.45 * np.sin(2 * math.pi * 1320 * (t[mc] - 1.75)) * np.exp(-35 * (t[mc] - 1.75))

    # 2-4s piercing plasma beam + heavy impact
    m2 = (t >= 2.0) & (t < 4.0)
    dt2 = t[m2] - 2.0
    sig[m2] += 0.36 * np.sin(2 * math.pi * (480 - 120 * dt2) * dt2) + 0.18 * rng.uniform(-1, 1, len(dt2))

    # 4-5s huge explosion
    m4 = (t >= 4.0) & (t < 5.0)
    dt4 = t[m4] - 4.0
    sig[m4] += 0.65 * rng.uniform(-1, 1, len(dt4)) * np.exp(-4.2 * dt4)
    sig[m4] += 0.50 * np.sin(2 * math.pi * (120 - 80 * dt4) * dt4) * np.exp(-3.0 * dt4)

    # 5-6s victory fanfare chord
    m5 = (t >= 5.0) & (t <= 6.0)
    dt5 = t[m5] - 5.0
    for f in (523.25, 659.25, 783.99, 1046.5):
        sig[m5] += 0.15 * np.sin(2 * math.pi * f * dt5) * np.minimum(1.0, dt5 * 8.0)

    save_wav(path, sig, sr)


def load_sprite_rgba(rel_path, max_size, flip_x=False, pixelize=True):
    p = os.path.join(ASSETS, rel_path)
    img = Image.open(p).convert("RGBA")
    if flip_x:
        img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    w, h = img.size
    ratio = min(max_size[0] / max(1, w), max_size[1] / max(1, h))
    nw, nh = max(1, int(w * ratio)), max(1, int(h * ratio))
    if pixelize:
        # 70% Pixel Art crisp feel: downsample slightly then nearest-neighbor upscale
        pw, ph = max(24, nw // 3), max(24, nh // 3)
        img = img.resize((pw, ph), Image.Resampling.BILINEAR).resize((nw, nh), Image.Resampling.NEAREST)
    else:
        img = img.resize((nw, nh), Image.Resampling.LANCZOS)
    return img


def make_pixel_arena_bg(tint=(16, 28, 58), grid_col=(42, 130, 220)):
    """70% Pixel Art sci-fi grid backdrop + 30% cinematic vignette."""
    bg = Image.new("RGBA", (W, H), (*tint, 255))
    d = ImageDraw.Draw(bg)
    # Pixel grid tiles (48px scaled to 64px)
    step = 64
    for x in range(0, W, step):
        d.line([(x, 0), (x, H)], fill=(*grid_col, 55), width=2)
    for y in range(0, H, step):
        d.line([(0, y), (W, y)], fill=(*grid_col, 55), width=2)
    # Horizon glow band
    for y in range(H // 2 - 140, H // 2 + 140):
        dist = abs(y - H // 2) / 140.0
        a = int(70 * (1.0 - dist))
        d.line([(0, y), (W, y)], fill=(*grid_col, a))
    return bg


def draw_lightning_bolt(draw, p1, p2, col=(140, 245, 255), width=5, rng=None):
    rng = rng or random
    pts = [p1]
    segs = 6
    for i in range(1, segs):
        t = i / segs
        x = p1[0] + (p2[0] - p1[0]) * t + rng.randint(-28, 28)
        y = p1[1] + (p2[1] - p1[1]) * t + rng.randint(-28, 28)
        pts.append((x, y))
    pts.append(p2)
    draw.line(pts, fill=col, width=width)
    draw.line(pts, fill=(255, 255, 255, 255), width=max(1, width // 2))


def paste_centered(canvas, sprite, cx, cy, alpha=1.0):
    if alpha < 0.99:
        sp = sprite.copy()
        r, g, b, a = sp.split()
        a = a.point(lambda v: int(v * max(0.0, min(1.0, alpha))))
        sp.putalpha(a)
    else:
        sp = sprite
    canvas.paste(sp, (int(cx - sp.width // 2), int(cy - sp.height // 2)), sp)


def write_video_frames(mp4_path, frames_iter):
    os.makedirs(os.path.dirname(mp4_path), exist_ok=True)
    vw = cv2.VideoWriter(mp4_path, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    if not vw.isOpened():
        raise RuntimeError(f"Cannot open VideoWriter for {mp4_path}")
    for pil_img in frames_iter:
        rgb = np.array(pil_img.convert("RGB"))
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        vw.write(bgr)
    vw.release()


def render_video_1():
    kael = load_sprite_rgba("characters/hunter/hunter_idle.png", (380, 420), pixelize=True)
    clones = [load_sprite_rgba(f"characters/clones/clone_{i}.png", (320, 360), pixelize=True) for i in (1, 2, 3)]
    base_bg = make_pixel_arena_bg(tint=(8, 16, 38), grid_col=(48, 196, 255))
    rng = random.Random(11)
    total_frames = int(5.0 * FPS)

    def gen():
        for f in range(total_frames):
            t = f / float(FPS)
            canvas = base_bg.copy()
            fx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            fd = ImageDraw.Draw(fx)
            kx, ky = W // 2 - 140, H // 2 + 40

            if t < 1.0:
                # 0-1s: Charge cyan electric energy
                rad = int(60 + 180 * t)
                fd.ellipse([kx - rad, ky - rad, kx + rad, ky + rad], outline=(56, 232, 255, 220), width=8)
                for _ in range(5):
                    ang = rng.uniform(0, math.tau)
                    draw_lightning_bolt(fd, (kx + int(math.cos(ang) * 260), ky + int(math.sin(ang) * 260)), (kx, ky), rng=rng)
                paste_centered(canvas, kael, kx, ky)
            elif t < 2.0:
                # 1-2s: 3 clones materialize
                p = t - 1.0
                if p < 0.2:
                    fd.rectangle([0, 0, W, H], fill=(180, 245, 255, int(180 * (1.0 - p / 0.2))))
                paste_centered(canvas, kael, kx, ky)
                pos = [(kx - 280, ky - 140), (kx - 240, ky + 170), (kx + 180, ky - 190)]
                for idx, (cx, cy) in enumerate(pos):
                    paste_centered(canvas, clones[idx], cx, cy, alpha=min(1.0, p * 2.5))
                    draw_lightning_bolt(fd, (kx, ky), (cx, cy), width=6, rng=rng)
            elif t < 4.0:
                # 2-4s: Clones + KAEL unleash plasma bolts
                p = t - 2.0
                shake_x = rng.randint(-8, 8)
                shake_y = rng.randint(-8, 8)
                paste_centered(canvas, kael, kx + shake_x, ky + shake_y)
                pos = [(kx - 280, ky - 140), (kx - 240, ky + 170), (kx + 180, ky - 190)]
                for idx, (cx, cy) in enumerate(pos):
                    paste_centered(canvas, clones[idx], cx + shake_x, cy + shake_y)
                    # Rapid plasma bolts shooting right
                    for b in range(4):
                        bx = cx + 110 + int(((p * 1400 + b * 240 + idx * 90) % 1200))
                        by = cy - 24 + (idx - 1) * 18
                        fd.rounded_rectangle([bx, by - 10, bx + 110, by + 10], radius=8, fill=(56, 232, 255, 245))
                        fd.rounded_rectangle([bx + 20, by - 4, bx + 95, by + 4], radius=4, fill=(240, 255, 255, 255))
                    if f % 3 == 0:
                        draw_lightning_bolt(fd, (kx, ky), (cx, cy), width=4, rng=rng)
            else:
                # 4-5s: Clones dissolve into blue sparks
                p = t - 4.0
                paste_centered(canvas, kael, kx, ky)
                pos = [(kx - 280, ky - 140), (kx - 240, ky + 170), (kx + 180, ky - 190)]
                for idx, (cx, cy) in enumerate(pos):
                    if p < 0.7:
                        paste_centered(canvas, clones[idx], cx, cy, alpha=max(0.0, 1.0 - p / 0.7))
                    for _ in range(6):
                        sx = cx + rng.randint(-120, 120)
                        sy = cy + rng.randint(-120, 120)
                        fd.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=(90, 240, 255, int(240 * (1.0 - p))))

            fx = fx.filter(ImageFilter.GaussianBlur(2))
            yield Image.alpha_composite(canvas, fx)

    write_video_frames(os.path.join(OUT_DIR, "skill_thunder_clones.mp4"), gen())
    synth_audio_video1(os.path.join(OUT_DIR, "skill_thunder_clones.wav"))


def render_video_2():
    kael = load_sprite_rgba("characters/hunter/hunter_idle.png", (380, 420), pixelize=True)
    base_bg = make_pixel_arena_bg(tint=(10, 10, 32), grid_col=(145, 72, 255))
    rng = random.Random(22)
    total_frames = int(6.0 * FPS)

    def gen():
        for f in range(total_frames):
            t = f / float(FPS)
            canvas = base_bg.copy()
            fx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            fd = ImageDraw.Draw(fx)
            kx, ky = W // 2 - 220, H // 2 + 40
            ox, oy = kx + 150, ky - 60

            if t < 1.0:
                # 0-1s: Blue-purple orb forms in hand
                r = int(20 + 75 * t)
                fd.ellipse([ox - r, oy - r, ox + r, oy + r], fill=(130, 80, 255, 190), outline=(56, 232, 255, 255), width=6)
                paste_centered(canvas, kael, kx, ky)
            elif t < 2.0:
                # 1-2s: Orb grows + domain rings appear
                p = t - 1.0
                r = int(95 + 85 * p)
                fd.ellipse([ox - r, oy - r, ox + r, oy + r], fill=(110, 60, 255, 160), outline=(180, 120, 255, 255), width=8)
                for k in range(3):
                    rr = int(160 + k * 90 + p * 120)
                    fd.ellipse([ox - rr, oy - rr, ox + rr, oy + rr], outline=(56, 232, 255, 200), width=5)
                paste_centered(canvas, kael, kx, ky)
            elif t < 4.0:
                # 2-4s: Cosmic domain expands across battlefield
                p = (t - 2.0) / 2.0
                fd.rectangle([0, 0, W, H], fill=(42, 14, 96, int(135 * min(1.0, p * 2))))
                cx, cy = W // 2, H // 2
                for k in range(5):
                    rr = int(((p * 900 + k * 220) % 1100))
                    col = (176, 86, 255, 210) if k % 2 == 0 else (56, 232, 255, 210)
                    fd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=col, width=7)
                for _ in range(4):
                    draw_lightning_bolt(fd, (ox, oy), (rng.randint(800, 1850), rng.randint(120, 960)), col=(190, 120, 255), width=5, rng=rng)
                paste_centered(canvas, kael, kx, ky)
            elif t < 5.0:
                # 4-5s: Massive energy wave unleashed forward
                p = t - 4.0
                bx = ox + int(p * 1400)
                fd.rectangle([0, 0, W, H], fill=(50, 18, 110, 110))
                fd.ellipse([bx - 160, 120, bx + 160, H - 120], fill=(120, 180, 255, 175), outline=(255, 255, 255, 255), width=14)
                fd.rectangle([ox, oy - 120, bx, oy + 120], fill=(140, 120, 255, 195))
                paste_centered(canvas, kael, kx - 18, ky)
            else:
                # 5-6s: Light fades cleanly
                p = t - 5.0
                a = int(140 * (1.0 - p))
                fd.rectangle([0, 0, W, H], fill=(80, 60, 180, a))
                paste_centered(canvas, kael, kx, ky)

            fx = fx.filter(ImageFilter.GaussianBlur(3))
            yield Image.alpha_composite(canvas, fx)

    write_video_frames(os.path.join(OUT_DIR, "skill_void_domain.mp4"), gen())
    synth_audio_video2(os.path.join(OUT_DIR, "skill_void_domain.wav"))


def render_video_3():
    kael = load_sprite_rgba("characters/hunter/hunter_idle.png", (380, 420), pixelize=True)
    boss = load_sprite_rgba("bosses/void_emperor/void_emperor_portrait.png", (520, 560), flip_x=True, pixelize=True)
    base_bg = make_pixel_arena_bg(tint=(12, 14, 34), grid_col=(90, 130, 245))
    rng = random.Random(33)
    total_frames = int(6.0 * FPS)
    try:
        font_big = ImageFont.truetype(r"C:\Windows\Fonts\tahomabd.ttf", 76)
        font_sub = ImageFont.truetype(r"C:\Windows\Fonts\tahomabd.ttf", 52)
    except Exception:
        font_big = ImageFont.load_default()
        font_sub = ImageFont.load_default()

    def gen():
        for f in range(total_frames):
            t = f / float(FPS)
            canvas = base_bg.copy()
            fx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            fd = ImageDraw.Draw(fx)
            kx, ky = 420, H // 2 + 60
            bx, by = 1480, H // 2 + 20

            if t < 1.0:
                # 0-1s: Kael left, Boss right
                paste_centered(canvas, kael, kx, ky)
                paste_centered(canvas, boss, bx, by)
            elif t < 2.0:
                # 1-2s: Kael charges intense Plasma energy
                p = t - 1.0
                r = int(35 + 110 * p)
                fd.ellipse([kx + 120 - r, ky - 40 - r, kx + 120 + r, ky - 40 + r], fill=(56, 232, 255, 190), outline=(255, 255, 255, 255), width=8)
                paste_centered(canvas, kael, kx, ky)
                paste_centered(canvas, boss, bx, by)
            elif t < 4.0:
                # 2-4s: Piercing Plasma beam hits Boss
                p = (t - 2.0) / 2.0
                beam_x1 = kx + 140
                beam_x2 = min(bx, beam_x1 + int(p * 2600))
                sx, sy = rng.randint(-12, 12), rng.randint(-12, 12)
                fd.rectangle([beam_x1, ky - 95 + sy, beam_x2, ky + 15 + sy], fill=(56, 210, 255, 230))
                fd.rectangle([beam_x1, ky - 55 + sy, beam_x2, ky - 25 + sy], fill=(255, 255, 255, 255))
                if beam_x2 >= bx - 60:
                    fd.ellipse([bx - 160, by - 160, bx + 160, by + 160], fill=(160, 240, 255, 200))
                paste_centered(canvas, kael, kx + sx // 2, ky + sy // 2)
                paste_centered(canvas, boss, bx + sx, by + sy)
            elif t < 5.0:
                # 4-5s: Boss defeated in cyan-white explosion
                p = t - 4.0
                if p < 0.5:
                    paste_centered(canvas, boss, bx + rng.randint(-18, 18), by, alpha=max(0.0, 1.0 - p * 2))
                paste_centered(canvas, kael, kx, ky)
                er = int(80 + 520 * p)
                ea = int(245 * (1.0 - p * 0.7))
                fd.ellipse([bx - er, by - er, bx + er, by + er], fill=(180, 245, 255, ea), outline=(255, 255, 255, ea), width=16)
                if p < 0.25:
                    fd.rectangle([0, 0, W, H], fill=(230, 250, 255, int(220 * (1.0 - p / 0.25))))
            else:
                # 5-6s: Vietnamese victory banner only (NO English text!)
                paste_centered(canvas, kael, kx, ky)
                fd.rectangle([280, H // 2 - 150, W - 280, H // 2 + 150], fill=(8, 16, 40, 225), outline=(56, 232, 255, 255), width=6)

            fx = fx.filter(ImageFilter.GaussianBlur(2))
            frame = Image.alpha_composite(canvas, fx)
            if t >= 5.0:
                td = ImageDraw.Draw(frame)
                msg1 = "BOSS ĐÃ BỊ ĐÁNH BẠI"
                msg2 = "NHIỆM VỤ HOÀN THÀNH"
                b1 = td.textbbox((0, 0), msg1, font=font_big)
                b2 = td.textbbox((0, 0), msg2, font=font_sub)
                td.text(((W - (b1[2] - b1[0])) // 2, H // 2 - 96), msg1, font=font_big, fill=(255, 220, 72, 255))
                td.text(((W - (b2[2] - b2[0])) // 2, H // 2 + 18), msg2, font=font_sub, fill=(80, 245, 255, 255))
            yield frame

    write_video_frames(os.path.join(OUT_DIR, "boss_finisher.mp4"), gen())
    synth_audio_video3(os.path.join(OUT_DIR, "boss_finisher.wav"))


def main():
    render_video_1()
    render_video_2()
    render_video_3()
    print("ALL_3_CINEMATIC_VIDEOS_AND_AUDIO_OK")


if __name__ == "__main__":
    main()
