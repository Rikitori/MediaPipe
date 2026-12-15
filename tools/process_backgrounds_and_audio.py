"""
Convert generated Stage 1-5 backgrounds to PNG, synthesize matching Stage 6
AEGIS Holographic Training Arena background, generate Midground/Foreground
parallax layers for all 6 stages, and synthesize missing per-stage BGM & monster/buff SFX.
"""

import math
import os
import struct
import wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ART_DIR = r"C:\Users\Admin\.gemini\antigravity\brain\e8af4b44-2312-49cd-98f8-609e33b39a17"
ASSETS = r"d:\MediaPipe\assets"

STAGE_SOURCES = {
    1: ("stage_1", "stage_1_bg_1797066288822.jpg", (56, 232, 255)),
    2: ("stage_2", "stage_2_bg_1797066301009.jpg", (58, 232, 132)),
    3: ("stage_3", "stage_3_bg_1797066312164.jpg", (150, 100, 255)),
    4: ("stage_4", "stage_4_bg_1797066323105.jpg", (186, 72, 255)),
    5: ("stage_5", "stage_5_bg_1797066334728.jpg", (120, 160, 255)),
}


def build_training_bg(out_path, w=1360, h=760):
    img = Image.new("RGBA", (w, h), (7, 13, 28, 255))
    d = ImageDraw.Draw(img)
    # Gradient sky/dome
    for y in range(h):
        t = y / float(h)
        r = int(8 + 14 * (1 - abs(t - 0.5) * 2))
        g = int(16 + 34 * (1 - abs(t - 0.5) * 2))
        b = int(36 + 58 * (1 - abs(t - 0.4) * 2))
        d.line([(0, y), (w, y)], fill=(r, g, b, 255))
    # Architectural pillars
    for px in (120, 380, 980, 1240):
        d.rectangle([px - 26, 40, px + 26, h - 180], fill=(14, 24, 48, 230), outline=(42, 152, 255, 160), width=2)
        d.line([(px, 60), (px, h - 200)], fill=(56, 232, 255, 190), width=3)
    # Holographic arena floor perspective grid
    horizon = int(h * 0.62)
    d.rectangle([0, horizon, w, h], fill=(8, 18, 38, 245))
    for i in range(-12, 13):
        x_bot = w // 2 + i * 115
        x_top = w // 2 + i * 32
        d.line([(x_top, horizon), (x_bot, h)], fill=(42, 180, 255, 110), width=2)
    for k in range(1, 9):
        y = horizon + int(((k / 8.0) ** 1.6) * (h - horizon))
        d.line([(0, y), (w, y)], fill=(56, 232, 255, 120), width=2)
    # Central AEGIS holo ring
    d.ellipse([w // 2 - 220, horizon + 34, w // 2 + 220, h - 32], outline=(56, 232, 255, 200), width=4)
    d.ellipse([w // 2 - 140, horizon + 58, w // 2 + 140, h - 56], outline=(170, 96, 255, 180), width=3)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.convert("RGB").save(out_path)


def build_parallax_layers(stage_dir, prefix, accent, w=1360, h=760):
    # Midground: translucent sci-fi silhouettes / energy spires
    mid = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dm = ImageDraw.Draw(mid)
    for i in range(9):
        x = 70 + i * 160
        sh = 110 + (i % 3) * 65
        dm.rectangle([x, h - sh - 60, x + 46, h], fill=(10, 16, 32, 95), outline=(*accent, 55), width=2)
        dm.line([(x + 23, h - sh - 52), (x + 23, h - 20)], fill=(*accent, 85), width=2)
    mid.save(os.path.join(stage_dir, f"{prefix}_mid.png"))

    # Foreground: soft atmospheric glow beams + floating motes
    fg = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    df = ImageDraw.Draw(fg)
    for bx in (180, 620, 1080):
        df.polygon([(bx, 0), (bx + 120, 0), (bx + 260, h), (bx + 90, h)], fill=(*accent, 14))
    fg = fg.filter(ImageFilter.GaussianBlur(8))
    fg.save(os.path.join(stage_dir, f"{prefix}_fg.png"))


def save_wav(path, samples, sr=22050):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pcm = np.clip(samples * 32767.0, -32767, 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def synth_bgm(path, freqs, tempo_hz=2.2, dur_s=8.0, sr=22050):
    t = np.linspace(0, dur_s, int(sr * dur_s), endpoint=False)
    sig = np.zeros_like(t)
    beat = (t * tempo_hz).astype(int) % len(freqs)
    f_arr = np.array([freqs[i] for i in beat], dtype=np.float32)
    phase = np.cumsum(2.0 * math.pi * f_arr / sr)
    sig += 0.24 * np.sin(phase) + 0.10 * np.sin(phase * 0.5)
    # Subtle pulse envelope
    env = 0.65 + 0.35 * np.sin(2.0 * math.pi * tempo_hz * t)
    sig *= env
    # Fade edges for seamless looping
    fade = int(sr * 0.08)
    sig[:fade] *= np.linspace(0, 1, fade)
    sig[-fade:] *= np.linspace(1, 0, fade)
    save_wav(path, sig, sr)


def synth_sfx():
    sr = 22050
    # Grunt claw swipe
    t = np.linspace(0, 0.22, int(sr * 0.22), endpoint=False)
    save_wav(os.path.join(ASSETS, "sounds", "sfx_grunt_attack.wav"), 0.45 * np.sin(2 * math.pi * (420 - 1100 * t) * t) * np.exp(-10 * t), sr)
    # Runner screech/dash
    t = np.linspace(0, 0.18, int(sr * 0.18), endpoint=False)
    save_wav(os.path.join(ASSETS, "sounds", "sfx_runner_attack.wav"), 0.42 * np.sin(2 * math.pi * (880 - 1900 * t) * t) * np.exp(-12 * t), sr)
    # Tank heavy slam
    t = np.linspace(0, 0.34, int(sr * 0.34), endpoint=False)
    save_wav(os.path.join(ASSETS, "sounds", "sfx_tank_attack.wav"), 0.58 * np.sin(2 * math.pi * (140 - 180 * t) * t) * np.exp(-6 * t), sr)
    # Buff pickup chime
    t = np.linspace(0, 0.30, int(sr * 0.30), endpoint=False)
    save_wav(os.path.join(ASSETS, "sounds", "sfx_buff_pickup.wav"), 0.40 * (np.sin(2 * math.pi * (520 + 900 * t) * t)) * np.exp(-5 * t), sr)


def main():
    for sid, (folder, jpg_name, accent) in STAGE_SOURCES.items():
        src = os.path.join(ART_DIR, jpg_name)
        out_dir = os.path.join(ASSETS, "backgrounds", folder)
        os.makedirs(out_dir, exist_ok=True)
        img = Image.open(src).convert("RGB").resize((1360, 760), Image.Resampling.LANCZOS)
        img.save(os.path.join(out_dir, f"{folder}_bg.png"))
        build_parallax_layers(out_dir, folder, accent)

    t_dir = os.path.join(ASSETS, "backgrounds", "training")
    build_training_bg(os.path.join(t_dir, "training_bg.png"))
    build_parallax_layers(t_dir, "training", (56, 232, 255))

    synth_bgm(os.path.join(ASSETS, "music", "bgm_stage4.wav"), [146.8, 174.6, 164.8, 130.8], tempo_hz=2.6)
    synth_bgm(os.path.join(ASSETS, "music", "bgm_stage5.wav"), [110.0, 130.8, 164.8, 123.5], tempo_hz=3.1)
    synth_bgm(os.path.join(ASSETS, "music", "bgm_training.wav"), [220.0, 261.6, 329.6, 293.7], tempo_hz=1.8)
    synth_sfx()
    print("BACKGROUNDS_AND_AUDIO_OK")


if __name__ == "__main__":
    main()
