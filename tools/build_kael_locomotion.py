"""
Build true articulated Anime 2D locomotion and combat sprite sheets for KAEL:
- IDLE (6 frames): breathing torso + visor/core glow + gentle rifle sway
- WALK (8 frames): alternating left/right leg stride around hip pivot + natural arm/torso bob
- RUN  (8 frames): athletic forward-leaning sprint, wide alternating leg stride, coat billow
- SHOOT (6 frames): combat recoil + cyan muzzle flash at barrel
- DODGE (4 frames): low evasive dash + cyan speed afterimage
- SKILL (6 frames): energy channeling aura + core flare
- HURT (4 frames): knockback + impact flash
- VICTORY (6 frames): heroic stance + cyan aura
- DEATH (8 frames): collapse + energy dissolve
"""

import math
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from process_reference_sprites import build_sheet, fit_in_box, remove_white_bg_rgba, tint_image

ART_DIR = r"C:\Users\Admin\.gemini\antigravity\brain\e8af4b44-2312-49cd-98f8-609e33b39a17"
HUNTER_DIR = r"d:\MediaPipe\assets\characters\hunter"


def rotate_around_pivot(img, angle_deg, pivot):
    """Rotate RGBA image around a given (px, py) pivot without clipping."""
    if abs(angle_deg) < 0.05:
        return img.copy()
    w, h = img.size
    # Pad canvas so rotation never clips
    pad = max(w, h) // 2
    big = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    big.paste(img, (pad, pad), img)
    px, py = pivot[0] + pad, pivot[1] + pad
    rot = big.rotate(angle_deg, resample=Image.Resampling.BICUBIC, center=(px, py))
    return rot.crop((pad, pad, pad + w, pad + h))


def segment_kael(base_256):
    """Segment KAEL 256x256 RGBA into upper body, left leg, and right leg with overlap at belt."""
    w, h = base_256.size
    hip_y = int(h * 0.49)
    mid_x = int(w * 0.48)

    upper = base_256.copy()
    u_arr = np.array(upper)
    # Soft fade out below hip_y + 12
    for y in range(hip_y, h):
        t = min(1.0, (y - hip_y) / 14.0)
        u_arr[y, :, 3] = (u_arr[y, :, 3].astype(np.float32) * (1.0 - t)).astype(np.uint8)
    upper = Image.fromarray(u_arr, "RGBA")

    left_leg = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    l_arr = np.array(base_256)
    l_arr[: hip_y - 6, :, 3] = 0
    l_arr[:, mid_x + 12 :, 3] = 0
    left_leg = Image.fromarray(l_arr, "RGBA")

    right_leg = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    r_arr = np.array(base_256)
    r_arr[: hip_y - 6, :, 3] = 0
    r_arr[:, : mid_x - 12, 3] = 0
    right_leg = Image.fromarray(r_arr, "RGBA")

    return upper, left_leg, right_leg, (mid_x, hip_y)


def compose_locomotion_frames(upper, left_leg, right_leg, hip_pivot, count, stride_deg, bob_px, lean_deg, stride_x, out_size=(128, 128)):
    w, h = upper.size
    hx, hy = hip_pivot
    frames = []
    for i in range(count):
        phase = (i / float(count)) * math.tau
        s = math.sin(phase)
        c = math.cos(phase)

        # Opposite leg angles around hip pivot
        ang_l = s * stride_deg
        ang_r = -s * stride_deg

        # Vertical lift when leg swings forward (keep boots grounded near shadow)
        lift_l = int(round(max(0.0, s) * (bob_px * 0.7)))
        lift_r = int(round(max(0.0, -s) * (bob_px * 0.7)))
        shift_lx = int(round(s * stride_x))
        shift_rx = int(round(-s * stride_x))

        # Torso vertical bob (lowest at passing, highest at contact) + forward lean
        body_bob = int(round(abs(c) * bob_px - bob_px * 0.5))

        leg_l_rot = rotate_around_pivot(left_leg, ang_l - 8.0, (hx - 16, hy))
        leg_r_rot = rotate_around_pivot(right_leg, ang_r + 8.0, (hx + 16, hy))
        upper_rot = rotate_around_pivot(upper, -lean_deg + s * 1.8, (hx, hy))

        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        # Subtle ground contact shadow
        sd = ImageDraw.Draw(canvas)
        sd.ellipse([w // 2 - 48, h - 22, w // 2 + 48, h - 6], fill=(4, 10, 22, 115))

        # Draw back leg, front leg, then upper body
        if s >= 0:
            canvas.paste(leg_r_rot, (shift_rx, -lift_r), leg_r_rot)
            canvas.paste(leg_l_rot, (shift_lx, -lift_l), leg_l_rot)
        else:
            canvas.paste(leg_l_rot, (shift_lx, -lift_l), leg_l_rot)
            canvas.paste(leg_r_rot, (shift_rx, -lift_r), leg_r_rot)

        canvas.paste(upper_rot, (int(round(lean_deg * 0.45)), body_bob), upper_rot)
        frames.append(canvas.resize(out_size, Image.Resampling.LANCZOS))
    return frames


def make_idle_frames(base_256, upper, hip_pivot, out_size=(128, 128)):
    w, h = base_256.size
    frames = []
    for i in range(6):
        t = (i / 6.0) * math.tau
        dy = int(round(math.sin(t) * 2.5))
        sway = math.sin(t) * 1.2
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sd = ImageDraw.Draw(canvas)
        sd.ellipse([w // 2 - 46, h - 22, w // 2 + 46, h - 6], fill=(4, 10, 22, 110))
        canvas.paste(base_256, (0, 0), base_256)
        # Subtle breathing upper torso overlay
        u_rot = rotate_around_pivot(upper, sway, hip_pivot)
        canvas.paste(u_rot, (0, dy), u_rot)
        frames.append(canvas.resize(out_size, Image.Resampling.LANCZOS))
    return frames


def make_shoot_frames(base_256, out_size=(128, 128)):
    w, h = base_256.size
    frames = []
    for i in range(6):
        recoil = -6 if i in (1, 2) else (-2 if i == 3 else 0)
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sd = ImageDraw.Draw(canvas)
        sd.ellipse([w // 2 - 48, h - 22, w // 2 + 48, h - 6], fill=(4, 10, 22, 120))
        canvas.paste(base_256, (recoil, 0), base_256)
        if i in (1, 2):
            fx = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            fd = ImageDraw.Draw(fx)
            mx, my = int(w * 0.90), int(h * 0.30)
            rad = 24 if i == 1 else 15
            fd.ellipse([mx - rad, my - rad, mx + rad, my + rad], fill=(56, 232, 255, 210))
            fd.ellipse([mx - rad // 2, my - rad // 2, mx + rad // 2, my + rad // 2], fill=(240, 255, 255, 255))
            fx = fx.filter(ImageFilter.GaussianBlur(2))
            canvas = Image.alpha_composite(canvas, fx)
        frames.append(canvas.resize(out_size, Image.Resampling.LANCZOS))
    return frames


def make_dodge_frames(base_256, out_size=(128, 128)):
    w, h = base_256.size
    frames = []
    for i in range(4):
        ghost = tint_image(base_256, (56, 232, 255), 0.55)
        r, g, b, a = ghost.split()
        ghost.putalpha(a.point(lambda v: int(v * 0.45)))
        rot = rotate_around_pivot(base_256, -15.0, (w // 2, int(h * 0.55)))
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        canvas.paste(ghost, (-18 + i * 4, 4), ghost)
        canvas.paste(rot, (6 + i * 3, 2), rot)
        frames.append(canvas.resize(out_size, Image.Resampling.LANCZOS))
    return frames


def make_skill_frames(base_256, out_size=(128, 128)):
    w, h = base_256.size
    frames = []
    for i in range(6):
        t = i / 6.0
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        fx = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fx)
        rad = int(55 + 32 * math.sin(t * math.tau))
        fd.ellipse([w // 2 - rad, h // 2 - rad, w // 2 + rad, h // 2 + rad], outline=(56, 232, 255, 200), width=5)
        fd.ellipse([w // 2 - rad // 2, h // 2 - rad // 2, w // 2 + rad // 2, h // 2 + rad // 2], outline=(180, 96, 255, 190), width=4)
        fx = fx.filter(ImageFilter.GaussianBlur(2))
        canvas = Image.alpha_composite(canvas, fx)
        bright = ImageEnhance.Brightness(base_256).enhance(1.15 + 0.15 * math.sin(t * math.pi))
        canvas.paste(bright, (0, int(-3 * math.sin(t * math.pi))), bright)
        frames.append(canvas.resize(out_size, Image.Resampling.LANCZOS))
    return frames


def make_hurt_frames(base_256, out_size=(128, 128)):
    w, h = base_256.size
    frames = []
    for i in range(4):
        dx = -10 if i % 2 == 0 else 6
        fr = tint_image(base_256, (255, 55, 75), 0.55 if i % 2 == 0 else 0.25)
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        canvas.paste(fr, (dx, 0), fr)
        frames.append(canvas.resize(out_size, Image.Resampling.LANCZOS))
    return frames


def make_victory_frames(base_256, out_size=(128, 128)):
    w, h = base_256.size
    frames = []
    for i in range(6):
        t = i / 6.0
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        fx = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fx)
        rad = int(74 + 14 * math.sin(t * math.tau))
        fd.ellipse([w // 2 - rad, h - 38, w // 2 + rad, h - 4], outline=(255, 215, 70, 210), width=4)
        fx = fx.filter(ImageFilter.GaussianBlur(2))
        canvas = Image.alpha_composite(canvas, fx)
        canvas.paste(base_256, (0, int(-3 * math.sin(t * math.tau))), base_256)
        frames.append(canvas.resize(out_size, Image.Resampling.LANCZOS))
    return frames


def make_death_frames(base_256, out_size=(128, 128)):
    w, h = base_256.size
    frames = []
    for i in range(8):
        prog = i / 7.0
        rot = rotate_around_pivot(base_256, 78.0 * prog, (w // 2, int(h * 0.72)))
        fr = tint_image(rot, (56, 232, 255), 0.45 * prog)
        r, g, b, a = fr.split()
        fr.putalpha(a.point(lambda v: int(v * max(0.08, 1.0 - prog * 0.88))))
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        canvas.paste(fr, (0, int(prog * 36)), fr)
        frames.append(canvas.resize(out_size, Image.Resampling.LANCZOS))
    return frames


def main():
    kael_raw = remove_white_bg_rgba(os.path.join(ART_DIR, "kael_full_raw_1797066289795.jpg"))
    base_256 = fit_in_box(kael_raw, (256, 256), bottom_align=True)
    upper, left_leg, right_leg, hip_pivot = segment_kael(base_256)

    idle_f = make_idle_frames(base_256, upper, hip_pivot)
    walk_f = compose_locomotion_frames(upper, left_leg, right_leg, hip_pivot, count=8, stride_deg=12.0, bob_px=2.5, lean_deg=3.5, stride_x=4.0)
    run_f = compose_locomotion_frames(upper, left_leg, right_leg, hip_pivot, count=8, stride_deg=20.0, bob_px=4.5, lean_deg=9.0, stride_x=7.0)
    shoot_f = make_shoot_frames(base_256)
    dodge_f = make_dodge_frames(base_256)
    skill_f = make_skill_frames(base_256)
    hurt_f = make_hurt_frames(base_256)
    victory_f = make_victory_frames(base_256)
    death_f = make_death_frames(base_256)

    build_sheet(idle_f, os.path.join(HUNTER_DIR, "idle", "hunter_idle_sheet.png"))
    build_sheet(walk_f, os.path.join(HUNTER_DIR, "walk", "hunter_walk_sheet.png"))
    build_sheet(run_f, os.path.join(HUNTER_DIR, "run", "hunter_run_sheet.png"))
    build_sheet(shoot_f, os.path.join(HUNTER_DIR, "shoot", "hunter_shoot_sheet.png"))
    build_sheet(dodge_f, os.path.join(HUNTER_DIR, "dodge", "hunter_dodge_sheet.png"))
    build_sheet(skill_f, os.path.join(HUNTER_DIR, "skill", "hunter_skill_sheet.png"))
    build_sheet(hurt_f, os.path.join(HUNTER_DIR, "hurt", "hunter_hurt_sheet.png"))
    build_sheet(victory_f, os.path.join(HUNTER_DIR, "victory", "hunter_victory_sheet.png"))
    build_sheet(death_f, os.path.join(HUNTER_DIR, "death", "hunter_death_sheet.png"))
    print("KAEL_ARTICULATED_LOCOMOTION_OK")


if __name__ == "__main__":
    main()
