"""
Nang cap tai nguyen hinh anh 3D Sci-Fi cho ALIEN HUNTER - ABANDONED SPACE STATION:
1. Tao day du 12 tile & bieu tuong moi truong 3D Sci-Fi trong assets/station/env/
2. Lam sach vung nen xanh toi bi sot ben trong sprite 3 quai vat & 4 phi hanh doan,
   them hieu ung mat phat sang & vien rim neon phan biet ro tung loai.
3. Tai tao sprite sheet hoat anh muot cho nguoi choi (sua loi o vuong xam o player_shoot.png,
   them hieu ung phan chieu giap, kinh mu phat sang, nhip di chuyen, giat sung, tan bien)
   va cho 3 loai quai vat (move, attack, hit, death).
"""

import math
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")


def _ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def _clean_dark_teal_pockets(pil_rgba, protect_blue_armor=False):
    """
    Loai bo vung nen xanh-den studio bi ket giua chan/tay khi tach GrabCut,
    dong thoi giu nguyen giap xanh duong dam hoac chi tiet nhan vat.
    """
    arr = np.array(pil_rgba.convert("RGBA"))
    h, w = arr.shape[:2]
    rgb = arr[:, :, :3].astype(np.int16)
    alpha = arr[:, :, 3]

    r = rgb[:, :, 0]
    g = rgb[:, :, 1]
    b = rgb[:, :, 2]

    # Mau nen studio dac trung: toi, xanh lam-ngoc nhat (B > G > R, R rat thap)
    if protect_blue_armor:
        # Bao ve giap xanh cua Security Officer / Scientist: chi lay vung gradient nen toi it bao hoa & gan ria duoi
        is_bg_color = (
            (r <= 48)
            & (g >= 28) & (g <= 92)
            & (b >= 52) & (b <= 132)
            & ((b - r) >= 18) & ((b - r) <= 68)
            & ((g - r) >= 8) & ((g - r) <= 44)
        )
    else:
        is_bg_color = (
            (r <= 62)
            & (g >= 22) & (g <= 112)
            & (b >= 45) & (b <= 150)
            & ((b - r) >= 15)
            & (b >= g)
        )

    # Chi xoa nhung vung nen noi voi ria trong suot (alpha < 64) hoac mep duoi anh
    seed = (alpha < 64)
    seed[-2:, :] = True
    seed[:, :2] = True
    seed[:, -2:] = True

    candidate = (is_bg_color & (alpha > 0)) | (alpha < 64)
    num_lbl, lbl_map = cv2.connectedComponents(candidate.astype(np.uint8), connectivity=8)
    remove_mask = np.zeros((h, w), dtype=bool)
    for lbl in range(1, num_lbl):
        comp = (lbl_map == lbl)
        if np.any(comp & seed):
            # Neu la vung giap xanh bao ve, chi xoa vung kha lon hoac noi truc tiep ria duoi
            if protect_blue_armor and int(np.sum(comp & is_bg_color)) < 24:
                continue
            remove_mask |= (comp & is_bg_color)

    new_alpha = alpha.copy()
    new_alpha[remove_mask] = 0
    # Lam mem vien 1px quanh vung vua xoa
    edge_blur = cv2.GaussianBlur(new_alpha, (3, 3), 0.55)
    new_alpha = np.where(remove_mask, 0, np.where(new_alpha > 200, new_alpha, edge_blur))
    arr[:, :, 3] = new_alpha.astype(np.uint8)
    return Image.fromarray(arr, mode="RGBA")


def _fit_canvas(pil_img, size, pad=6):
    cw, ch = size
    bbox = pil_img.getbbox()
    if bbox:
        pil_img = pil_img.crop(bbox)
    sw, sh = pil_img.size
    if sw <= 0 or sh <= 0:
        return Image.new("RGBA", size, (0, 0, 0, 0))
    ratio = min((cw - pad * 2) / sw, (ch - pad * 2) / sh)
    nw, nh = max(1, int(round(sw * ratio))), max(1, int(round(sh * ratio)))
    resized = pil_img.resize((nw, nh), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    out.paste(resized, ((cw - nw) // 2, (ch - nh) // 2), resized)
    return out


def _tint_rgba(img, color_rgb, strength=0.45):
    arr = np.array(img, dtype=np.float32)
    alpha = arr[:, :, 3:4]
    rgb = arr[:, :, :3]
    tint = np.array(color_rgb, dtype=np.float32)[None, None, :]
    blended = rgb * (1.0 - strength) + tint * strength
    out = np.concatenate([np.clip(blended, 0, 255), alpha], axis=2).astype(np.uint8)
    return Image.fromarray(out, mode="RGBA")


def _add_specular_sweep(img, phase, glow_rgb=(120, 240, 255), intensity=0.35):
    """Tao hieu ung anh sang phan chieu chay cheo qua be mat giap kim loai."""
    arr = np.array(img, dtype=np.float32)
    h, w = arr.shape[:2]
    alpha = arr[:, :, 3] > 25
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    coord = (xx / max(1, w)) * 0.7 + (yy / max(1, h)) * 0.3
    band = np.exp(-((coord - phase) ** 2) / 0.018) * intensity
    band = np.where(alpha, band, 0.0)[:, :, None]
    tint = np.array(glow_rgb, dtype=np.float32)[None, None, :]
    arr[:, :, :3] = np.clip(arr[:, :, :3] + tint * band, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), mode="RGBA")


def _add_eye_or_rim_glow(img, points_norm, glow_rgb, radius=5):
    """Ve quầng phat sang cho mat quai vat / kinh mu giap."""
    out = img.copy()
    w, h = out.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for nx, ny in points_norm:
        cx, cy = int(nx * w), int(ny * h)
        d.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=(*glow_rgb, 115))
        d.ellipse((cx - max(2, radius // 2), cy - max(2, radius // 2), cx + max(2, radius // 2), cy + max(2, radius // 2)), fill=(255, 255, 255, 190))
    overlay = overlay.filter(ImageFilter.GaussianBlur(1.5))
    return Image.alpha_composite(out, overlay)


def build_environment_tiles():
    env_dir = os.path.join(ASSETS_DIR, "station", "env")
    _ensure_dir(env_dir)
    S = 48

    def make_floor(base_rgb, seam_rgb, accent_rgb, style):
        img = Image.new("RGBA", (S, S), (*base_rgb, 255))
        # Tao van kim loai nhe
        arr = np.array(img, dtype=np.int16)
        rng = np.random.default_rng(sum(base_rgb))
        noise = rng.integers(-4, 5, size=(S, S, 1))
        arr[:, :, :3] = np.clip(arr[:, :, :3] + noise, 0, 255)
        img = Image.fromarray(arr.astype(np.uint8), mode="RGBA")
        d = ImageDraw.Draw(img)

        # Khe ghep tam kim loai 3D (vien toi + vien sang bevel)
        d.rectangle((0, 0, S - 1, S - 1), outline=(*seam_rgb, 255), width=1)
        d.line((1, 1, S - 2, 1), fill=(min(255, seam_rgb[0] + 24), min(255, seam_rgb[1] + 26), min(255, seam_rgb[2] + 30), 180), width=1)
        d.line((1, 1, 1, S - 2), fill=(min(255, seam_rgb[0] + 18), min(255, seam_rgb[1] + 20), min(255, seam_rgb[2] + 26), 160), width=1)
        d.rectangle((4, 4, S - 5, S - 5), outline=(*seam_rgb, 130), width=1)

        if style == "lab":
            d.line((S // 2, 5, S // 2, S - 6), fill=(*seam_rgb, 120), width=1)
            d.line((5, S // 2, S - 6, S // 2), fill=(*seam_rgb, 120), width=1)
            # Duong dan du lieu neon cyan nhe o goc
            d.line((6, 6, 14, 6), fill=(*accent_rgb, 165), width=1)
            d.line((S - 15, S - 7, S - 7, S - 7), fill=(*accent_rgb, 165), width=1)
            for rx, ry in ((7, 7), (S - 8, 7), (7, S - 8), (S - 8, S - 8)):
                d.point((rx, ry), fill=(*accent_rgb, 220))
        elif style == "power":
            # Luoi thep cong nghiep & kenh dan nang luong cam/tim
            for gy in range(10, S - 8, 7):
                d.line((6, gy, S - 7, gy), fill=(max(0, base_rgb[0] - 8), max(0, base_rgb[1] - 8), max(0, base_rgb[2] - 8), 210), width=2)
            d.rectangle((15, 15, S - 16, S - 16), fill=(base_rgb[0] + 6, base_rgb[1] + 4, base_rgb[2] + 8, 255), outline=(*accent_rgb, 140), width=1)
            d.line((4, S // 2, 14, S // 2), fill=(*accent_rgb, 160), width=2)
            d.line((S - 15, S // 2, S - 5, S // 2), fill=(*accent_rgb, 160), width=2)
        else:
            # San Command Center: o tactical + vong tron dinh vi
            d.rectangle((8, 8, S - 9, S - 9), outline=(*accent_rgb, 110), width=1)
            d.ellipse((18, 18, 30, 30), outline=(*accent_rgb, 130), width=1)
            d.point((24, 24), fill=(*accent_rgb, 220))
            for cx, cy in ((5, 5), (S - 6, 5), (5, S - 6), (S - 6, S - 6)):
                d.rectangle((cx, cy, cx + 1, cy + 1), fill=(*accent_rgb, 180))
        return img

    def make_wall(top_rgb, face_rgb, edge_rgb, neon_rgb):
        img = Image.new("RGBA", (S, S), (*top_rgb, 255))
        d = ImageDraw.Draw(img)
        # Mat tren khoi 3D
        d.rectangle((0, 0, S - 1, S - 1), fill=(*top_rgb, 255), outline=(*edge_rgb, 255), width=1)
        # Bevel sang phia tren
        d.line((1, 1, S - 2, 1), fill=(min(255, edge_rgb[0] + 45), min(255, edge_rgb[1] + 45), min(255, edge_rgb[2] + 45), 255), width=2)
        # Mat giap trung tam noi khoi
        d.rectangle((4, 4, S - 5, S - 15), fill=(*face_rgb, 255), outline=(*edge_rgb, 220), width=1)
        d.line((8, 11, S - 9, 11), fill=(max(0, top_rgb[0] - 10), max(0, top_rgb[1] - 10), max(0, top_rgb[2] - 10), 255), width=2)
        d.line((8, 18, S - 9, 18), fill=(max(0, top_rgb[0] - 10), max(0, top_rgb[1] - 10), max(0, top_rgb[2] - 10), 255), width=2)
        # Mat dung phia duoi toi hon tao cam giac chieu cao 3D
        d.rectangle((1, S - 13, S - 2, S - 2), fill=(max(0, top_rgb[0] - 14), max(0, top_rgb[1] - 14), max(0, top_rgb[2] - 14), 255))
        # Dai den neon cong nghe phat sang
        d.rectangle((7, S - 17, S - 8, S - 14), fill=(*neon_rgb, 245))
        d.line((9, S - 16, S - 10, S - 16), fill=(255, 255, 255, 210), width=1)
        # Dinh tan 4 goc
        for rx, ry in ((6, 6), (S - 9, 6), (6, S - 22), (S - 9, S - 22)):
            d.rectangle((rx, ry, rx + 2, ry + 2), fill=(*edge_rgb, 235))
        return img

    make_floor((17, 27, 45), (34, 62, 98), (56, 232, 255), "lab").save(os.path.join(env_dir, "floor_lab.png"))
    make_floor((24, 21, 38), (58, 48, 86), (255, 162, 58), "power").save(os.path.join(env_dir, "floor_power.png"))
    make_floor((13, 22, 42), (38, 66, 114), (168, 92, 255), "cmd").save(os.path.join(env_dir, "floor_cmd.png"))

    make_wall((28, 44, 70), (42, 64, 98), (82, 140, 198), (58, 235, 255)).save(os.path.join(env_dir, "wall_lab.png"))
    make_wall((38, 28, 56), (58, 44, 84), (132, 90, 184), (255, 154, 58)).save(os.path.join(env_dir, "wall_power.png"))
    make_wall((22, 34, 60), (36, 56, 94), (94, 144, 224), (182, 98, 255)).save(os.path.join(env_dir, "wall_cmd.png"))

    # Cua khoa an ninh (laser do + vach canh bao)
    door_l = Image.new("RGBA", (S, S), (28, 18, 28, 255))
    d = ImageDraw.Draw(door_l)
    d.rectangle((1, 1, S - 2, S - 2), fill=(46, 24, 38, 255), outline=(255, 68, 96, 255), width=2)
    for k in range(-S, S, 10):
        d.line((k, 3, k + 12, 10), fill=(255, 170, 56, 190), width=3)
        d.line((k, S - 10, k + 12, S - 3), fill=(255, 170, 56, 190), width=3)
    d.line((S // 2, 11, S // 2, S - 12), fill=(255, 86, 110, 255), width=3)
    d.rectangle((14, 15, S - 15, S - 16), fill=(76, 16, 30, 255), outline=(255, 110, 130, 255), width=2)
    d.ellipse((19, 19, 29, 29), fill=(255, 68, 92, 255))
    d.ellipse((22, 22, 26, 26), fill=(255, 235, 240, 255))
    door_l.save(os.path.join(env_dir, "door_locked.png"))

    # Cua da mo (vach dan huong cyan/xanh la)
    door_o = Image.new("RGBA", (S, S), (14, 30, 48, 215))
    d = ImageDraw.Draw(door_o)
    d.rectangle((1, 1, S - 2, S - 2), outline=(64, 238, 255, 230), width=1)
    d.rectangle((2, 2, 9, S - 3), fill=(48, 86, 128, 255), outline=(92, 180, 240, 255))
    d.rectangle((S - 10, 2, S - 3, S - 3), fill=(48, 86, 128, 255), outline=(92, 180, 240, 255))
    d.line((12, S // 2, S - 13, S // 2), fill=(72, 248, 176, 210), width=2)
    d.line((12, S // 2 - 8, S - 13, S // 2 - 8), fill=(56, 220, 255, 120), width=1)
    d.line((12, S // 2 + 8, S - 13, S // 2 + 8), fill=(56, 220, 255, 120), width=1)
    door_o.save(os.path.join(env_dir, "door_open.png"))

    # Thung thiet bi kim loai 3D (vat can)
    crate = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(crate)
    d.rounded_rectangle((4, 6, S - 3, S - 2), radius=6, fill=(8, 12, 22, 140))  # bong do
    d.rounded_rectangle((3, 3, S - 5, S - 5), radius=6, fill=(42, 58, 86, 255), outline=(98, 178, 232, 255), width=2)
    d.line((7, 7, S - 9, S - 9), fill=(24, 34, 52, 255), width=3)
    d.line((S - 9, 7, 7, S - 9), fill=(24, 34, 52, 255), width=3)
    d.rectangle((14, 14, S - 16, S - 16), fill=(30, 44, 68, 255), outline=(68, 238, 255, 235), width=2)
    d.rectangle((20, 20, 26, 26), fill=(72, 248, 176, 255))
    crate.save(os.path.join(env_dir, "obstacle_crate.png"))

    # Diem xuat phat
    spawn = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(spawn)
    d.ellipse((3, 3, S - 4, S - 4), fill=(16, 68, 66, 175), outline=(72, 248, 176, 255), width=2)
    d.ellipse((9, 9, S - 10, S - 10), outline=(56, 232, 255, 190), width=1)
    d.polygon([(S // 2, 9), (S - 12, S - 13), (S // 2, S - 19), (12, S - 13)], fill=(96, 255, 188, 245))
    spawn.save(os.path.join(env_dir, "spawn_pad.png"))

    # Buong giai cuu Cryo Rescue Pod (64x64)
    pod = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(pod)
    d.ellipse((8, 46, 56, 60), fill=(8, 14, 26, 155))
    d.rounded_rectangle((9, 5, 55, 57), radius=14, fill=(26, 48, 82, 250), outline=(76, 240, 255, 255), width=3)
    d.rounded_rectangle((15, 12, 49, 48), radius=10, fill=(38, 148, 224, 185), outline=(180, 248, 255, 255), width=2)
    d.line((21, 16, 21, 44), fill=(220, 252, 255, 180), width=2)
    d.rectangle((20, 50, 44, 56), fill=(255, 210, 78, 255))
    pod.save(os.path.join(env_dir, "rescue_pod.png"))

    # Tram dieu khien sua chua (64x64)
    term = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(term)
    d.rounded_rectangle((6, 12, 58, 56), radius=8, fill=(28, 36, 62, 255), outline=(186, 92, 255, 255), width=3)
    d.rectangle((11, 16, 53, 37), fill=(14, 72, 118, 255), outline=(68, 238, 255, 255), width=2)
    d.line((15, 27, 24, 27, 28, 20, 34, 33, 40, 23, 49, 23), fill=(86, 255, 190, 255), width=2)
    for bx, col in ((15, (255, 190, 68, 255)), (27, (68, 238, 255, 255)), (39, (86, 255, 168, 255))):
        d.rectangle((bx, 42, bx + 9, 49), fill=col)
    term.save(os.path.join(env_dir, "terminal_console.png"))
    print("  [ENV] Built 12 3D-beveled sci-fi tiles.")


def upgrade_crew_sprites():
    """Lam lien cac lo nho ben trong vien giap crew ma khong xoa them chi tiet."""
    crew_dir = os.path.join(ASSETS_DIR, "station", "crew")
    for name in ("security_officer", "medical_officer", "engineer", "scientist"):
        p = os.path.join(crew_dir, f"{name}.png")
        if not os.path.exists(p):
            continue
        im = Image.open(p).convert("RGBA")
        arr = np.array(im)
        alpha = arr[:, :, 3]
        # Lap day cac lo trong nho (< 40px) nam hoan toan ben trong silhouette
        inv = (alpha < 30).astype(np.uint8)
        n_lbl, lbl_map, stats, _ = cv2.connectedComponentsWithStats(inv, connectivity=8)
        filled = arr.copy()
        blur_rgb = cv2.GaussianBlur(arr[:, :, :3], (5, 5), 1.4)
        for lbl in range(1, n_lbl):
            area = int(stats[lbl, cv2.CC_STAT_AREA])
            x0, y0, bw, bh = stats[lbl, 0], stats[lbl, 1], stats[lbl, 2], stats[lbl, 3]
            touches_border = (x0 == 0 or y0 == 0 or x0 + bw >= arr.shape[1] or y0 + bh >= arr.shape[0])
            if not touches_border and area <= 45:
                hole = (lbl_map == lbl)
                filled[:, :, :3][hole] = blur_rgb[hole]
                filled[:, :, 3][hole] = 240
        Image.fromarray(filled, mode="RGBA").save(p)
        print(f"  [CREW] Polished {name}.png")


def upgrade_monster_sprites():
    mon_dir = os.path.join(ASSETS_DIR, "station", "monsters")
    specs = {
        "alien_grunt": {
            "size": (82, 82),
            "glow": (110, 255, 130),
            "eyes": [(0.62, 0.20), (0.68, 0.21)],
        },
        "alien_runner": {
            "size": (86, 86),
            "glow": (220, 96, 255),
            "eyes": [(0.60, 0.24), (0.65, 0.25)],
        },
        "alien_tank": {
            "size": (112, 112),
            "glow": (255, 115, 52),
            "eyes": [(0.59, 0.20), (0.66, 0.20)],
        },
    }

    for name, cfg in specs.items():
        # Uu tien dung sprite goc sach se trong assets/characters/
        char_src = os.path.join(ASSETS_DIR, "characters", f"{name}.png")
        stand_path = os.path.join(mon_dir, f"{name}.png")
        src_path = char_src if os.path.exists(char_src) else stand_path
        if not os.path.exists(src_path):
            continue
        im = Image.open(src_path).convert("RGBA")
        cleaned = ImageEnhance.Contrast(im).enhance(1.10)
        cleaned = ImageEnhance.Sharpness(cleaned).enhance(1.24)
        cleaned = _fit_canvas(cleaned, (140, 140), pad=6)
        cleaned.save(stand_path)

        fw, fh = cfg["size"]
        glow_col = cfg["glow"]
        base = _fit_canvas(cleaned, (fw, fh), pad=7)
        out_dir = os.path.join(mon_dir, name)
        _ensure_dir(out_dir)

        # 1. MOVE (6 frames: buoc nhun + mat phat sang nhip nhang + rim light)
        move_sheet = Image.new("RGBA", (fw * 6, fh), (0, 0, 0, 0))
        for i in range(6):
            ph = i * math.pi / 3.0
            ang = math.sin(ph) * 6.0
            dy = int(round(abs(math.sin(ph)) * -4.5))
            sx = 1.0 + math.sin(ph) * 0.045
            sy = 1.0 - math.sin(ph) * 0.04
            fr = base.resize((max(1, int(fw * sx)), max(1, int(fh * sy))), Image.Resampling.LANCZOS)
            fr = _add_eye_or_rim_glow(fr, cfg["eyes"], glow_col, radius=4 if i % 2 == 0 else 5)
            fr = _add_specular_sweep(fr, (i / 5.0), glow_col, intensity=0.22)
            fr = fr.rotate(ang, resample=Image.Resampling.BICUBIC, expand=False)
            cell = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
            cell.paste(fr, ((fw - fr.width) // 2, (fh - fr.height) // 2 + dy), fr)
            move_sheet.paste(cell, (i * fw, 0), cell)
        move_sheet.save(os.path.join(out_dir, f"{name}_move.png"))

        # 2. ATTACK (6 frames: thu the -> lao toi -> vet cao nang luong cong nghe -> thu ve)
        atk_sheet = Image.new("RGBA", (fw * 6, fh), (0, 0, 0, 0))
        atk_offsets = [
            (-5, 1, -7, 0.95),
            (-7, -1, -10, 0.94),
            (7, -3, 10, 1.10),
            (9, -2, 12, 1.12),
            (4, 0, 5, 1.04),
            (0, 0, 0, 1.0),
        ]
        for i, (dx, dy, ang, sc) in enumerate(atk_offsets):
            fr = base.resize((max(1, int(fw * sc)), max(1, int(fh * sc))), Image.Resampling.LANCZOS)
            fr = _add_eye_or_rim_glow(fr, cfg["eyes"], glow_col, radius=6 if i in (2, 3) else 4)
            if i in (2, 3):
                fr = _tint_rgba(fr, glow_col, 0.24)
            fr = fr.rotate(ang, resample=Image.Resampling.BICUBIC, expand=False)
            cell = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
            cell.paste(fr, ((fw - fr.width) // 2 + dx, (fh - fr.height) // 2 + dy), fr)
            if i in (2, 3):
                # Ve vet chem / song nang luong hinh luoi liem (khong ve vong tron tho)
                ov = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
                d = ImageDraw.Draw(ov)
                box = (fw // 2 - 6, fh // 4, fw - 4, fh * 3 // 4 + 4)
                d.arc(box, start=-55, end=55, fill=(*glow_col, 235), width=4 if i == 2 else 5)
                d.arc((box[0] + 4, box[1] + 4, box[2] - 2, box[3] - 4), start=-45, end=45, fill=(255, 255, 255, 220), width=2)
                ov = ov.filter(ImageFilter.GaussianBlur(0.8))
                cell = Image.alpha_composite(cell, ov)
            atk_sheet.paste(cell, (i * fw, 0), cell)
        atk_sheet.save(os.path.join(out_dir, f"{name}_attack.png"))

        # 3. HIT (4 frames: giat lui + chop trang/cyan)
        hit_sheet = Image.new("RGBA", (fw * 4, fh), (0, 0, 0, 0))
        for i in range(4):
            dx = -5 if i in (0, 1) else -2
            fr = _tint_rgba(base, (255, 255, 255) if i == 0 else (255, 90, 110), 0.58 if i < 2 else 0.25)
            cell = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
            cell.paste(fr, (dx, 0), fr)
            hit_sheet.paste(cell, (i * fw, 0), cell)
        hit_sheet.save(os.path.join(out_dir, f"{name}_hit.png"))

        # 4. DEATH (6 frames: phan ra hat nang luong + song xoa tan)
        death_sheet = Image.new("RGBA", (fw * 6, fh), (0, 0, 0, 0))
        rng = np.random.default_rng(sum(glow_col))
        for i in range(6):
            prog = i / 5.0
            sc = max(0.28, 1.0 - prog * 0.60)
            fr = base.resize((max(1, int(fw * sc)), max(1, int(fh * sc))), Image.Resampling.LANCZOS)
            fr = _tint_rgba(fr, glow_col, min(0.88, 0.22 + prog * 0.65))
            arr = np.array(fr, dtype=np.float32)
            # Phan ra tung hat thay vi mo deu
            dissolve_noise = rng.random(size=arr.shape[:2])
            arr[:, :, 3] = np.where(dissolve_noise < prog * 0.85, 0.0, arr[:, :, 3] * max(0.0, 1.0 - prog * 0.78))
            fr = Image.fromarray(arr.astype(np.uint8), mode="RGBA")
            cell = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
            cell.paste(fr, ((fw - fr.width) // 2, (fh - fr.height) // 2 + int(prog * 8)), fr)
            ov = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            rad = int(10 + prog * (fw * 0.38))
            a_ring = max(0, int(220 * (1.0 - prog)))
            d.ellipse((fw // 2 - rad, fh // 2 - rad, fw // 2 + rad, fh // 2 + rad), outline=(*glow_col, a_ring), width=2)
            cell = Image.alpha_composite(cell, ov)
            death_sheet.paste(cell, (i * fw, 0), cell)
        death_sheet.save(os.path.join(out_dir, f"{name}_death.png"))
        print(f"  [MONSTER] Rebuilt clean sheets for {name}")


def upgrade_player_sprites():
    """
    Nang cap toan bo sprite sheet cua Alien Hunter tu player.png goc sac net:
    - Sua hoan toan loi o vuong xam o player_shoot.png (thay bang tia Plasma & giat nong)
    - Them anh sang phan chieu chay qua giap kim loai, kinh mu phat sang, nhip di chuyen muot
    """
    src_path = os.path.join(ASSETS_DIR, "characters", "player.png")
    if not os.path.exists(src_path):
        return
    base_raw = Image.open(src_path).convert("RGBA")
    base_raw = ImageEnhance.Contrast(base_raw).enhance(1.10)
    base_raw = ImageEnhance.Sharpness(base_raw).enhance(1.25)

    S = 128
    base_r = _fit_canvas(base_raw, (S, S), pad=14)
    base_l = base_r.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    def save_sheet(rel_path, frames):
        out_path = os.path.join(ASSETS_DIR, rel_path)
        _ensure_dir(os.path.dirname(out_path))
        sheet = Image.new("RGBA", (S * len(frames), S), (0, 0, 0, 0))
        for i, fr in enumerate(frames):
            sheet.paste(fr, (i * S, 0), fr)
        sheet.save(out_path)

    # 1. IDLE (6 frames: tho nhe + quet anh sang giap)
    idle_frames = []
    for i in range(6):
        ph = i * math.pi / 3.0
        dy = int(round(math.sin(ph) * 2.0))
        fr = _add_specular_sweep(base_r, 0.15 + (i / 5.0) * 0.7, (110, 240, 255), intensity=0.34)
        fr = _add_eye_or_rim_glow(fr, [(0.55, 0.20)], (90, 245, 255), radius=5 if i % 2 == 0 else 4)
        cell = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        cell.paste(fr, (0, dy), fr)
        idle_frames.append(cell)
    save_sheet("player/idle/player_idle.png", idle_frames)

    # 2. MOVE (left, right, up, down, diagonal - 6 frames nhip buoc + nghieng co the)
    def make_move_frames(sprite_base, lean_sign=1, vertical_bias=0):
        out = []
        for i in range(6):
            ph = i * math.pi / 3.0
            dy = int(round(abs(math.sin(ph)) * -5.0)) + vertical_bias * (1 if i % 2 == 0 else -1)
            dx = int(round(math.cos(ph) * 2.0 * lean_sign))
            ang = lean_sign * (3.5 + math.sin(ph) * 4.0)
            sx = 1.0 + math.sin(ph) * 0.035
            sy = 1.0 - math.sin(ph) * 0.03
            fr = sprite_base.resize((max(1, int(S * sx)), max(1, int(S * sy))), Image.Resampling.LANCZOS)
            fr = _add_specular_sweep(fr, i / 5.0, (120, 245, 255), intensity=0.28)
            fr = fr.rotate(-ang, resample=Image.Resampling.BICUBIC, expand=False)
            cell = Image.new("RGBA", (S, S), (0, 0, 0, 0))
            cell.paste(fr, ((S - fr.width) // 2 + dx, (S - fr.height) // 2 + dy), fr)
            out.append(cell)
        return out

    save_sheet("player/move/player_move_right.png", make_move_frames(base_r, lean_sign=1))
    save_sheet("player/move/player_move_left.png", make_move_frames(base_l, lean_sign=-1))
    save_sheet("player/move/player_move_up.png", make_move_frames(base_r, lean_sign=0, vertical_bias=-2))
    save_sheet("player/move/player_move_down.png", make_move_frames(base_r, lean_sign=0, vertical_bias=2))
    save_sheet("player/move/player_move_diagonal.png", make_move_frames(base_r, lean_sign=1, vertical_bias=-1))

    # 3. SHOOT (8 frames: sach se, khong o vuong xam, giat nhe + loe nang luong Plasma dau nong)
    shoot_frames = []
    for i in range(8):
        recoil = -4 if i in (1, 2, 5, 6) else (-2 if i in (3, 7) else 0)
        fr = _add_specular_sweep(base_r, 0.25 if i % 2 == 1 else 0.7, (100, 245, 255), intensity=0.38 if i in (1, 5) else 0.18)
        cell = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        cell.paste(fr, (recoil, 0), fr)
        if i in (1, 2, 5, 6):
            ov = Image.new("RGBA", (S, S), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            mx, my = 104 + recoil, 62
            r_out = 13 if i in (1, 5) else 9
            d.ellipse((mx - r_out, my - r_out, mx + r_out, my + r_out), fill=(56, 232, 255, 130))
            d.polygon([(mx, my - 5), (mx + r_out + 8, my), (mx, my + 5)], fill=(120, 248, 255, 220))
            d.ellipse((mx - 4, my - 4, mx + 4, my + 4), fill=(255, 255, 255, 245))
            ov = ov.filter(ImageFilter.GaussianBlur(0.8))
            cell = Image.alpha_composite(cell, ov)
        shoot_frames.append(cell)
    save_sheet("player/shoot/player_shoot.png", shoot_frames)

    # 4. HIT (4 frames)
    hit_frames = []
    for i in range(4):
        dx = -4 if i in (0, 1) else -1
        fr = _tint_rgba(base_r, (255, 255, 255) if i == 0 else (255, 95, 115), 0.55 if i < 2 else 0.25)
        cell = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        cell.paste(fr, (dx, 0), fr)
        hit_frames.append(cell)
    save_sheet("player/hit/player_hit.png", hit_frames)

    # 5. DEATH (10 frames: tan bien cong nghe cao)
    death_frames = []
    rng = np.random.default_rng(2158)
    for i in range(10):
        prog = i / 9.0
        fr = _tint_rgba(base_r, (56, 232, 255), min(0.85, prog * 0.9))
        arr = np.array(fr, dtype=np.float32)
        noise = rng.random(size=arr.shape[:2])
        arr[:, :, 3] = np.where(noise < prog * 0.94, 0.0, arr[:, :, 3] * max(0.0, 1.0 - prog * 0.72))
        death_frames.append(Image.fromarray(arr.astype(np.uint8), mode="RGBA"))
    save_sheet("player/death/player_death.png", death_frames)
    print("  [PLAYER] Rebuilt crisp 128x128 player animation sheets (fixed shoot box artifact).")


def main():
    print("Upgrading ALIEN HUNTER visual assets...")
    build_environment_tiles()
    upgrade_crew_sprites()
    upgrade_monster_sprites()
    upgrade_player_sprites()
    print("Asset upgrade completed successfully!")


if __name__ == "__main__":
    main()
