"""
Process Victory Crest, synthesize matching Crimson Defeat Crest, and generate
high-detail Anime 2D Sci-Fi icons for the 5 Skills and 6 Buffs matching the reference sheet.
"""

import math
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from process_reference_sprites import fit_in_box, remove_dark_bg_rgba

ART_DIR = r"C:\Users\Admin\.gemini\antigravity\brain\e8af4b44-2312-49cd-98f8-609e33b39a17"
ASSETS = r"d:\MediaPipe\assets"


def make_glow_canvas(size=(128, 128)):
    return Image.new("RGBA", size, (0, 0, 0, 0))


def add_glow(img, radius=6):
    glow = img.filter(ImageFilter.GaussianBlur(radius))
    out = Image.alpha_composite(glow, img)
    return out


def generate_victory_and_defeat_crests():
    ui_dir = os.path.join(ASSETS, "ui")
    os.makedirs(ui_dir, exist_ok=True)
    v_raw = remove_dark_bg_rgba(os.path.join(ART_DIR, "victory_crest_1797066327326.jpg"), dark_thresh=32)
    v_fit = fit_in_box(v_raw, (240, 180), bottom_align=False)
    v_fit.save(os.path.join(ui_dir, "victory_crest.png"))

    # Create matching Crimson Spiked Defeat Crest from victory_crest geometry + jagged crimson palette
    arr = np.array(v_fit).astype(np.float32)
    # Flip vertically slightly / shift gold hues to crimson-red & dark obsidian
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    new_r = np.clip(lum * 1.35 + 25, 0, 255)
    new_g = np.clip(lum * 0.20, 0, 255)
    new_b = np.clip(lum * 0.28 + 10, 0, 255)
    d_arr = np.stack([new_r, new_g, new_b, a], axis=-1).astype(np.uint8)
    d_img = Image.fromarray(d_arr, "RGBA")
    # Add subtle jagged crack lines across the crest
    draw = ImageDraw.Draw(d_img)
    draw.line([(120, 34), (108, 72), (126, 98), (112, 138)], fill=(255, 65, 85, 220), width=3)
    draw.line([(120, 34), (135, 66), (118, 92)], fill=(20, 6, 12, 210), width=2)
    d_img.save(os.path.join(ui_dir, "defeat_crest.png"))


def generate_skill_icons():
    ui_dir = os.path.join(ASSETS, "ui")
    os.makedirs(ui_dir, exist_ok=True)

    for sid in range(1, 6):
        img = make_glow_canvas((128, 128))
        d = ImageDraw.Draw(img)
        # Sleek dark sci-fi rounded badge
        d.rounded_rectangle([8, 8, 120, 120], radius=22, fill=(10, 18, 42, 235), outline=(56, 232, 255, 255) if sid != 5 else (178, 92, 255, 255), width=4)
        d.rounded_rectangle([14, 14, 114, 114], radius=18, outline=(32, 92, 180, 180), width=2)

        fx = make_glow_canvas((128, 128))
        fd = ImageDraw.Draw(fx)
        if sid == 1:  # Bao Dan (3 glowing cyan energy bolts)
            for ox, oy in ((-18, -14), (0, 0), (18, 14)):
                pts = [(36 + ox, 86 + oy), (82 + ox, 34 + oy), (90 + ox, 42 + oy), (44 + ox, 92 + oy)]
                fd.polygon(pts, fill=(56, 232, 255, 255))
                fd.ellipse([76 + ox, 28 + oy, 94 + ox, 46 + oy], fill=(220, 252, 255, 255))
        elif sid == 2:  # Khien Nang Luong (hexagonal energy shield)
            cx, cy, rad = 64, 64, 34
            pts = [(cx + rad * math.cos(math.radians(60 * k - 30)), cy + rad * math.sin(math.radians(60 * k - 30))) for k in range(6)]
            fd.polygon(pts, fill=(28, 120, 230, 130), outline=(56, 232, 255, 255))
            pts2 = [(cx + 22 * math.cos(math.radians(60 * k - 30)), cy + 22 * math.sin(math.radians(60 * k - 30))) for k in range(6)]
            fd.polygon(pts2, outline=(180, 248, 255, 240))
        elif sid == 3:  # Ten Lua Truy Duoi (sleek angled sci-fi missile + orange-cyan trail)
            fd.polygon([(30, 96), (52, 74), (58, 82)], fill=(255, 135, 35, 240))
            fd.polygon([(46, 72), (88, 30), (98, 40), (56, 82)], fill=(210, 235, 255, 255))
            fd.polygon([(82, 36), (98, 30), (92, 46)], fill=(56, 232, 255, 255))
            fd.polygon([(44, 70), (36, 56), (54, 62)], fill=(255, 110, 40, 255))
            fd.polygon([(58, 84), (72, 92), (66, 74)], fill=(255, 110, 40, 255))
        elif sid == 4:  # Phan Than Thien Loi (3 humanoid silhouettes + cyan lightning)
            for ox, oy, sc in ((-26, 8, 0.78), (26, 8, 0.78), (0, -4, 1.0)):
                cx, cy = 64 + ox, 66 + oy
                fd.ellipse([cx - int(8 * sc), cy - int(28 * sc), cx + int(8 * sc), cy - int(12 * sc)], fill=(150, 245, 255, 255))
                fd.polygon([(cx - int(13 * sc), cy - int(10 * sc)), (cx + int(13 * sc), cy - int(10 * sc)), (cx + int(9 * sc), cy + int(22 * sc)), (cx - int(9 * sc), cy + int(22 * sc))], fill=(56, 210, 255, 235))
            fd.line([(28, 30), (46, 52), (38, 56), (56, 80)], fill=(220, 255, 255, 255), width=3)
            fd.line([(100, 30), (82, 52), (90, 56), (72, 80)], fill=(220, 255, 255, 255), width=3)
        elif sid == 5:  # Vo Luong Khong Xu (purple-cyan infinity domain ring)
            fd.ellipse([24, 24, 104, 104], outline=(178, 92, 255, 255), width=5)
            fd.ellipse([34, 34, 94, 94], outline=(56, 232, 255, 230), width=3)
            fd.ellipse([44, 52, 66, 74], outline=(240, 220, 255, 255), width=4)
            fd.ellipse([62, 52, 84, 74], outline=(240, 220, 255, 255), width=4)

        fx = add_glow(fx, radius=4)
        out = Image.alpha_composite(img, fx)
        out.save(os.path.join(ui_dir, f"skill_{sid}_icon.png"))


def generate_buff_icons():
    specs = {
        "health": ((255, 68, 88), "cross"),
        "damage": ((255, 148, 38), "sword"),
        "shield": ((42, 165, 255), "shield"),
        "speed": ((58, 232, 128), "arrow"),
        "cooldown": ((186, 92, 255), "hourglass"),
        "ultimate": ((255, 212, 64), "star"),
    }
    for bkind, (col, shape) in specs.items():
        bdir = os.path.join(ASSETS, "buffs", bkind)
        os.makedirs(bdir, exist_ok=True)
        img = make_glow_canvas((96, 96))
        d = ImageDraw.Draw(img)
        d.ellipse([6, 6, 90, 90], fill=(12, 18, 38, 235), outline=(*col, 255), width=4)
        d.ellipse([13, 13, 83, 83], outline=(255, 255, 255, 90), width=2)

        fx = make_glow_canvas((96, 96))
        fd = ImageDraw.Draw(fx)
        if shape == "cross":
            fd.rounded_rectangle([41, 24, 55, 72], radius=3, fill=(*col, 255))
            fd.rounded_rectangle([24, 41, 72, 55], radius=3, fill=(*col, 255))
        elif shape == "sword":
            fd.polygon([(32, 68), (64, 24), (72, 32), (40, 74)], fill=(*col, 255))
            fd.line([(30, 56), (44, 70)], fill=(255, 240, 200, 255), width=5)
        elif shape == "shield":
            fd.polygon([(48, 24), (70, 32), (66, 56), (48, 74), (30, 56), (26, 32)], fill=(*col, 220), outline=(210, 245, 255, 255))
        elif shape == "arrow":
            fd.polygon([(48, 22), (70, 46), (56, 46), (56, 72), (40, 72), (40, 46), (26, 46)], fill=(*col, 255))
        elif shape == "hourglass":
            fd.polygon([(30, 24), (66, 24), (48, 48)], fill=(*col, 240))
            fd.polygon([(48, 48), (66, 72), (30, 72)], fill=(*col, 240))
        elif shape == "star":
            pts = []
            for k in range(10):
                r = 25 if k % 2 == 0 else 11
                ang = math.radians(k * 36 - 90)
                pts.append((48 + r * math.cos(ang), 48 + r * math.sin(ang)))
            fd.polygon(pts, fill=(*col, 255))

        fx = add_glow(fx, radius=3)
        out = Image.alpha_composite(img, fx)
        out.save(os.path.join(bdir, f"{bkind}_icon.png"))


def main():
    generate_victory_and_defeat_crests()
    generate_skill_icons()
    generate_buff_icons()
    print("CRESTS_SKILLS_BUFFS_OK")


if __name__ == "__main__":
    main()
