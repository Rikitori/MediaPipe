"""
Process high-detail generated Anime 2D / Cinematic Sci-Fi character, alien, and boss
images into clean RGBA transparent PNGs and uniform multi-frame sprite sheets.
"""

import math
import os
import cv2
import numpy as np
from PIL import Image, ImageEnhance

ART_DIR = r"C:\Users\Admin\.gemini\antigravity\brain\e8af4b44-2312-49cd-98f8-609e33b39a17"
ASSETS = r"d:\MediaPipe\assets"


def remove_white_bg_rgba(src_path, white_thresh=238, sat_thresh=32):
    """Flood-fill background removal from image edges + soft edge anti-aliasing."""
    bgr = cv2.imread(src_path, cv2.IMREAD_COLOR)
    if bgr is None:
        raise FileNotFoundError(src_path)
    h, w = bgr.shape[:2]
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    # Candidate background: bright & low saturation
    is_bright = (bgr[:, :, 0] >= white_thresh) & (bgr[:, :, 1] >= white_thresh) & (bgr[:, :, 2] >= white_thresh)
    is_low_sat = hsv[:, :, 1] <= sat_thresh
    bg_cand = (is_bright & is_low_sat).astype(np.uint8) * 255

    # Flood fill from all 4 borders on a 1px 255-padded mask so ONLY exterior white background is filled
    padded = np.full((h + 2, w + 2), 255, np.uint8)
    padded[1:-1, 1:-1] = bg_cand
    ff_mask = np.zeros((h + 4, w + 4), np.uint8)
    cv2.floodFill(padded, ff_mask, (0, 0), 128)

    bg_mask = (padded[1:-1, 1:-1] == 128).astype(np.uint8) * 255
    # Erode foreground 1px slightly to eliminate any white JPG fringe halo, then smooth alpha
    fg_mask = 255 - bg_mask
    fg_eroded = cv2.erode(fg_mask, np.ones((3, 3), np.uint8), iterations=1)
    fg_blur = cv2.GaussianBlur(fg_eroded.astype(np.float32), (3, 3), 0.6)
    alpha = np.clip(fg_blur, 0, 255).astype(np.uint8)
    alpha[bg_mask == 255] = 0

    rgba = cv2.cvtColor(bgr, cv2.COLOR_BGR2BGRA)
    rgba[:, :, 3] = alpha

    # Trim transparent margins
    ys, xs = np.where(alpha > 12)
    if len(xs) > 0 and len(ys) > 0:
        x0, x1 = max(0, int(xs.min()) - 4), min(w, int(xs.max()) + 5)
        y0, y1 = max(0, int(ys.min()) - 4), min(h, int(ys.max()) + 5)
        rgba = rgba[y0:y1, x0:x1]

    # Convert BGRA -> PIL RGBA
    pil_rgba = Image.fromarray(cv2.cvtColor(rgba, cv2.COLOR_BGRA2RGBA), "RGBA")
    return pil_rgba


def remove_dark_bg_rgba(src_path, dark_thresh=26):
    """Flood-fill dark navy background removal for UI crests."""
    bgr = cv2.imread(src_path, cv2.IMREAD_COLOR)
    if bgr is None:
        raise FileNotFoundError(src_path)
    h, w = bgr.shape[:2]
    is_dark = (bgr[:, :, 0] <= dark_thresh + 16) & (bgr[:, :, 1] <= dark_thresh + 10) & (bgr[:, :, 2] <= dark_thresh)
    padded = np.full((h + 2, w + 2), 255, np.uint8)
    padded[1:-1, 1:-1] = is_dark.astype(np.uint8) * 255
    ff_mask = np.zeros((h + 4, w + 4), np.uint8)
    cv2.floodFill(padded, ff_mask, (0, 0), 128)
    bg_mask = (padded[1:-1, 1:-1] == 128).astype(np.uint8) * 255
    fg_mask = 255 - bg_mask
    fg_blur = cv2.GaussianBlur(fg_mask.astype(np.float32), (3, 3), 0.7)
    alpha = np.clip(fg_blur, 0, 255).astype(np.uint8)
    alpha[bg_mask == 255] = 0
    rgba = cv2.cvtColor(bgr, cv2.COLOR_BGR2BGRA)
    rgba[:, :, 3] = alpha
    ys, xs = np.where(alpha > 12)
    if len(xs) > 0 and len(ys) > 0:
        rgba = rgba[max(0, int(ys.min()) - 4):min(h, int(ys.max()) + 5), max(0, int(xs.min()) - 4):min(w, int(xs.max()) + 5)]
    return Image.fromarray(cv2.cvtColor(rgba, cv2.COLOR_BGRA2RGBA), "RGBA")


def fit_in_box(img, size, bottom_align=True):
    tw, th = size
    w, h = img.size
    ratio = min((tw - 8) / max(1, w), (th - 8) / max(1, h))
    nw, nh = max(1, int(round(w * ratio))), max(1, int(round(h * ratio)))
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    x = (tw - nw) // 2
    y = (th - nh - 2) if bottom_align else (th - nh) // 2
    canvas.paste(resized, (x, y), resized)
    return canvas


def tint_image(img, rgb, strength=0.45):
    r, g, b, a = img.split()
    overlay = Image.new("RGBA", img.size, (*rgb, 255))
    blended = Image.blend(img, overlay, strength)
    blended.putalpha(a)
    return blended


def build_sheet(frames, out_path):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    fw, fh = frames[0].size
    sheet = Image.new("RGBA", (fw * len(frames), fh), (0, 0, 0, 0))
    for i, fr in enumerate(frames):
        sheet.paste(fr, (i * fw, 0), fr)
    sheet.save(out_path)


def make_anim_variants(base_img, frame_size, count, mode, glow_rgb=(56, 232, 255)):
    base = fit_in_box(base_img, frame_size, bottom_align=True)
    fw, fh = frame_size
    frames = []
    for i in range(count):
        t = i / max(1, count)
        canvas = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        fr = base.copy()
        dx, dy, ang, sx, sy = 0, 0, 0.0, 1.0, 1.0

        if mode == "idle":
            sy = 1.0 + 0.025 * math.sin(t * math.tau)
            dy = int(round(-2 * math.sin(t * math.tau)))
        elif mode == "move":
            dy = int(round(-abs(math.sin(t * math.tau)) * 6))
            dx = int(round(math.sin(t * math.tau) * 3))
            ang = -4.0 * math.sin(t * math.tau)
        elif mode == "attack":
            ang = -10.0 * math.sin(t * math.pi)
            dx = int(round(8 * math.sin(t * math.pi)))
            fr = ImageEnhance.Brightness(fr).enhance(1.0 + 0.25 * math.sin(t * math.pi))
        elif mode == "dodge":
            ang = -14.0
            dx = int(round(-6 + 12 * t))
            fr = tint_image(fr, glow_rgb, 0.25)
        elif mode == "hurt":
            dx = -5 if i % 2 == 0 else 4
            fr = tint_image(fr, (255, 60, 80), 0.55 if i % 2 == 0 else 0.25)
        elif mode == "phase":
            ang = 5.0 * math.sin(t * math.tau * 2)
            fr = tint_image(fr, glow_rgb, 0.35 + 0.25 * math.sin(t * math.pi))
            fr = ImageEnhance.Brightness(fr).enhance(1.25)
        elif mode == "death":
            prog = i / max(1, count - 1)
            ang = 75.0 * prog
            dy = int(round(prog * fh * 0.28))
            alpha_scale = max(0.08, 1.0 - prog * 0.88)
            fr = tint_image(fr, glow_rgb, 0.4 * prog)
            r, g, b, a = fr.split()
            a = a.point(lambda p: int(p * alpha_scale))
            fr.putalpha(a)
        elif mode == "clone":
            dy = int(round(-4 * math.sin(t * math.tau)))
            fr = tint_image(fr, (56, 232, 255), 0.38 + 0.15 * math.sin(t * math.tau))

        if sx != 1.0 or sy != 1.0:
            nw, nh = max(1, int(fw * sx)), max(1, int(fh * sy))
            fr = fr.resize((nw, nh), Image.Resampling.BILINEAR)
        if ang != 0.0:
            fr = fr.rotate(ang, resample=Image.Resampling.BICUBIC, expand=False)
        px = (fw - fr.width) // 2 + dx
        py = (fh - fr.height) + dy
        canvas.paste(fr, (px, py), fr)
        frames.append(canvas)
    return frames


def main():
    # 1. KAEL
    kael_port = remove_white_bg_rgba(os.path.join(ART_DIR, "kael_portrait_raw_1797066272819.jpg"))
    os.makedirs(os.path.join(ASSETS, "characters", "hunter"), exist_ok=True)
    fit_in_box(kael_port, (256, 256), bottom_align=True).save(os.path.join(ASSETS, "characters", "hunter", "hunter_portrait.png"))

    kael_full = remove_white_bg_rgba(os.path.join(ART_DIR, "kael_full_raw_1797066289795.jpg"))
    fit_in_box(kael_full, (160, 160), bottom_align=True).save(os.path.join(ASSETS, "characters", "hunter", "hunter_idle.png"))

    build_sheet(make_anim_variants(kael_full, (128, 128), 6, "idle"), os.path.join(ASSETS, "characters", "hunter", "idle", "hunter_idle_sheet.png"))
    build_sheet(make_anim_variants(kael_full, (128, 128), 6, "move"), os.path.join(ASSETS, "characters", "hunter", "run", "hunter_run_sheet.png"))
    build_sheet(make_anim_variants(kael_full, (128, 128), 6, "attack"), os.path.join(ASSETS, "characters", "hunter", "shoot", "hunter_shoot_sheet.png"))
    build_sheet(make_anim_variants(kael_full, (128, 128), 4, "dodge"), os.path.join(ASSETS, "characters", "hunter", "dodge", "hunter_dodge_sheet.png"))
    build_sheet(make_anim_variants(kael_full, (128, 128), 4, "hurt"), os.path.join(ASSETS, "characters", "hunter", "hurt", "hunter_hurt_sheet.png"))
    build_sheet(make_anim_variants(kael_full, (128, 128), 8, "death"), os.path.join(ASSETS, "characters", "hunter", "death", "hunter_death_sheet.png"))

    # Clones (humanoid KAEL lightning clones)
    build_sheet(make_anim_variants(kael_full, (112, 112), 6, "clone"), os.path.join(ASSETS, "characters", "clones", "clones_sheet.png"))
    for idx in (1, 2, 3):
        fit_in_box(tint_image(kael_full, (56, 232, 255), 0.35), (112, 112), bottom_align=True).save(
            os.path.join(ASSETS, "characters", "clones", f"clone_{idx}.png")
        )

    # 2. 3 ALIEN SPECIES
    aliens = [
        ("grunt_raw_1797066273217.jpg", "melee", "melee", (112, 112), (186, 86, 255)),
        ("runner_raw_1797066282726.jpg", "fast", "fast", (104, 104), (90, 200, 255)),
        ("tank_raw_1797066301812.jpg", "tank", "tank", (148, 148), (255, 165, 60)),
    ]
    for fname, folder, prefix, box, gcol in aliens:
        img = remove_white_bg_rgba(os.path.join(ART_DIR, fname))
        out_dir = os.path.join(ASSETS, "enemies", folder)
        os.makedirs(out_dir, exist_ok=True)
        fit_in_box(img, box, bottom_align=True).save(os.path.join(out_dir, f"{prefix}.png"))
        build_sheet(make_anim_variants(img, box, 6, "move", gcol), os.path.join(out_dir, f"{prefix}_move_sheet.png"))
        build_sheet(make_anim_variants(img, box, 6, "attack", gcol), os.path.join(out_dir, f"{prefix}_attack_sheet.png"))
        build_sheet(make_anim_variants(img, box, 4, "hurt", gcol), os.path.join(out_dir, f"{prefix}_hurt_sheet.png"))
        build_sheet(make_anim_variants(img, box, 6, "death", gcol), os.path.join(out_dir, f"{prefix}_death_sheet.png"))

    # 3. 2 BOSSES
    bosses = [
        ("shadow_overlord_raw_1797066279253.jpg", "shadow_overlord", (220, 220), (180, 75, 255)),
        ("void_emperor_raw_1797066292490.jpg", "void_emperor", (236, 236), (110, 140, 255)),
    ]
    for fname, bdir, box, gcol in bosses:
        img = remove_white_bg_rgba(os.path.join(ART_DIR, fname))
        broot = os.path.join(ASSETS, "bosses", bdir)
        fit_in_box(img, (256, 256), bottom_align=True).save(os.path.join(broot, f"{bdir}_portrait.png"))
        build_sheet(make_anim_variants(img, box, 6, "idle", gcol), os.path.join(broot, "idle", f"{bdir}_idle_sheet.png"))
        build_sheet(make_anim_variants(img, box, 6, "attack", gcol), os.path.join(broot, "attack", f"{bdir}_attack_sheet.png"))
        build_sheet(make_anim_variants(img, box, 6, "phase", gcol), os.path.join(broot, "phases", f"{bdir}_phases_sheet.png"))
        build_sheet(make_anim_variants(img, box, 8, "death", gcol), os.path.join(broot, "death", f"{bdir}_death_sheet.png"))

    print("PROCESSED_CHARACTERS_ALIENS_BOSSES_OK")


if __name__ == "__main__":
    main()
