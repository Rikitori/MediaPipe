"""Tao 5 file am thanh SFX Sci-Fi khong ban quyen (buoc chan, dash, dan trung, nhan sat thuong, boss chuyen phase)."""

import os
import wave
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOUNDS_DIR = os.path.join(BASE_DIR, "assets", "sounds")
SR = 22050


def _save_wav(fname, samples):
    os.makedirs(SOUNDS_DIR, exist_ok=True)
    clipped = np.clip(samples, -1.0, 1.0)
    pcm = (clipped * 32767.0).astype(np.int16)
    stereo = np.column_stack((pcm, pcm))
    path = os.path.join(SOUNDS_DIR, fname)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(stereo.tobytes())
    print("Generated:", fname)


def main():
    rng = np.random.default_rng(42)

    # 1. Footstep (soft metallic sci-fi boot tap, 80ms)
    t = np.linspace(0, 0.08, int(SR * 0.08), endpoint=False)
    env = np.exp(-t * 48.0)
    step = (np.sin(2 * np.pi * 135 * t * np.exp(-t * 10)) * 0.5 + rng.normal(0, 0.12, t.shape)) * env * 0.45
    _save_wav("sfx_footstep.wav", step)

    # 2. Dash (crisp sci-fi air whoosh + upward freq sweep, 180ms)
    t = np.linspace(0, 0.18, int(SR * 0.18), endpoint=False)
    env = np.sin(np.pi * (t / 0.18)) ** 0.7
    freq = 280.0 + 620.0 * (t / 0.18)
    dash = (np.sin(2 * np.pi * freq * t) * 0.35 + rng.normal(0, 0.25, t.shape)) * env * 0.55
    _save_wav("sfx_dash.wav", dash)

    # 3. Bullet hit (crisp plasma spark pop, 90ms)
    t = np.linspace(0, 0.09, int(SR * 0.09), endpoint=False)
    env = np.exp(-t * 42.0)
    bhit = (np.sin(2 * np.pi * (520.0 - 320.0 * (t / 0.09)) * t) * 0.55 + rng.normal(0, 0.2, t.shape)) * env * 0.5
    _save_wav("sfx_bullet_hit.wav", bhit)

    # 4. Player hurt (low armor impact thud, 190ms)
    t = np.linspace(0, 0.19, int(SR * 0.19), endpoint=False)
    env = np.exp(-t * 18.0)
    hurt = (np.sin(2 * np.pi * (140.0 * np.exp(-t * 6.0)) * t) * 0.75 + rng.normal(0, 0.18, t.shape)) * env * 0.65
    _save_wav("sfx_player_hurt.wav", hurt)

    # 5. Boss phase shift (deep sci-fi power surge + harmonic sweep, 550ms)
    t = np.linspace(0, 0.55, int(SR * 0.55), endpoint=False)
    env = np.sin(np.pi * (t / 0.55)) ** 0.55
    f1 = 110.0 + 260.0 * (t / 0.55) ** 1.4
    bphase = (np.sin(2 * np.pi * f1 * t) * 0.5 + np.sin(2 * np.pi * (f1 * 1.5) * t) * 0.3) * env * 0.65
    _save_wav("sfx_boss_phase.wav", bphase)


if __name__ == "__main__":
    main()
