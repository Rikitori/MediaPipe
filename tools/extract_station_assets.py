"""
Trich xuat & tao bo tai nguyen 3D Sci-Fi PNG nen trong suot cho
ALIEN HUNTER - ABANDONED SPACE STATION tu anh tham chieu:
- 3 Quai vat rieng biet: alien_grunt, alien_runner, alien_tank (+ animation move/attack/hit/death)
- 4 Phi hanh doan rieng biet: security_officer, medical_officer, engineer, scientist
- 7 Vat pham nhiem vu rieng biet: access_card, energy_cell, repair_component, data_module,
  medical_kit, communication_device, navigation_chip
- Bo tile moi truong & bieu tuong tram khong gian cho 3 ban do (floor, wall, door, spawn, rescue, terminal, crate)
"""

import math
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets", "station")
REF_SHEET = r"C:\Users\DELL\.gemini\antigravity\brain\a5a621b7-5c3b-47ab-ad2f-775b3fb6f04a\.user_uploaded\media_1796539364177_d7ff729d.jpg"


def _ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def _remove_sci_fi_dark_bg(rgb_crop, bg_samples_margin=4, color_thresh=32.0, keep_center_box=None):
    """
    Tach nen 3D Sci-Fi bang OpenCV GrabCut (GC_INIT_WITH_RECT) tu vien 3px ngoai cung.
    Bao toan tron ven dau, chan, giap toi mau va chi tiet 3D goc cua nhan vat / vat pham.
    """
    h, w = rgb_crop.shape[:2]
    bgr = cv2.cvtColor(rgb_crop, cv2.COLOR_RGB2BGR)
    mask = np.zeros((h, w), dtype=np.uint8)
    m = max(2, int(bg_samples_margin))
    rect = (m, m, max(4, w - m * 2), max(4, h - m * 2))

    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)
    try:
        cv2.grabCut(bgr, mask, rect, bgd_model, fgd_model, 6, cv2.GC_INIT_WITH_RECT)
    except Exception:
        mask[:, :] = cv2.GC_PR_FGD

    fg_mask = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)

    # Giu thanh phan lien thong chinh lon nhat (loai bo vach nhieu vien khung)
    n_fg, fg_lbl, stats, _ = cv2.connectedComponentsWithStats(fg_mask, connectivity=8)
    if n_fg > 1:
        areas = stats[1:, cv2.CC_STAT_AREA]
        max_area = int(np.max(areas)) if len(areas) else 0
        keep_fg = np.zeros_like(fg_mask)
        for idx in range(1, n_fg):
            if stats[idx, cv2.CC_STAT_AREA] >= max(120, int(max_area * 0.06)):
                keep_fg[fg_lbl == idx] = 255
        if np.any(keep_fg):
            fg_mask = keep_fg

    kernel = np.ones((3, 3), np.uint8)
    fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_CLOSE, kernel, iterations=1)
    alpha = cv2.GaussianBlur(fg_mask, (3, 3), 0.6)
    alpha = np.where(fg_mask > 0, np.maximum(alpha, 235), np.where(alpha > 110, alpha, 0)).astype(np.uint8)

    rgba = np.dstack([rgb_crop, alpha])
    pil_img = Image.fromarray(rgba, mode="RGBA")
    bbox = pil_img.getbbox()
    if bbox:
        pil_img = pil_img.crop(bbox)
    return pil_img


def _fit_to_canvas(pil_img, canvas_size, pad=6):
    cw, ch = canvas_size
    max_w, max_h = cw - pad * 2, ch - pad * 2
    sw, sh = pil_img.size
    if sw <= 0 or sh <= 0:
        return Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    ratio = min(max_w / sw, max_h / sh)
    nw, nh = max(1, int(round(sw * ratio))), max(1, int(round(sh * ratio)))
    resized = pil_img.resize((nw, nh), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    out.paste(resized, ((cw - nw) // 2, (ch - nh) // 2), resized)
    return out


def _tint_rgba(img, color_rgb, strength=0.55):
    arr = np.array(img, dtype=np.float32)
    alpha = arr[:, :, 3:4]
    rgb = arr[:, :, :3]
    tint = np.array(color_rgb, dtype=np.float32)[None, None, :]
    blended = rgb * (1.0 - strength) + tint * strength
    out = np.concatenate([np.clip(blended, 0, 255), alpha], axis=2).astype(np.uint8)
    return Image.fromarray(out, mode="RGBA")


def _build_monster_sheets(base_img, out_dir, name, frame_size):
    """Tao 4 sprite sheet hoat anh rieng cho tung quai vat: move (6f), attack (6f), hit (4f), death (6f)."""
    _ensure_dir(out_dir)
    fw, fh = frame_size
    base = _fit_to_canvas(base_img, (fw, fh), pad=8)

    # 1. MOVE (6 frames: nhip buoc + nghieng nhe)
    move_sheet = Image.new("RGBA", (fw * 6, fh), (0, 0, 0, 0))
    for i in range(6):
        ang = math.sin(i * math.pi / 3.0) * 5.0
        dy = int(round(abs(math.sin(i * math.pi / 3.0)) * -4.0))
        sx = 1.0 + math.sin(i * math.pi / 3.0) * 0.03
        sy = 1.0 - math.sin(i * math.pi / 3.0) * 0.03
        fr = base.resize((max(1, int(fw * sx)), max(1, int(fh * sy))), Image.Resampling.LANCZOS)
        fr = fr.rotate(ang, resample=Image.Resampling.BICUBIC, expand=False)
        cell = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        cell.paste(fr, ((fw - fr.width) // 2, (fh - fr.height) // 2 + dy), fr)
        move_sheet.paste(cell, (i * fw, 0), cell)
    move_sheet.save(os.path.join(out_dir, f"{name}_move.png"))

    # 2. ATTACK (6 frames: guong lui -> lao toi -> tia nang luong -> thu ve)
    atk_sheet = Image.new("RGBA", (fw * 6, fh), (0, 0, 0, 0))
    atk_offsets = [(-4, 0, -6, 0.96), (-6, -2, -9, 0.95), (6, -3, 8, 1.08), (8, -2, 10, 1.10), (3, 0, 4, 1.03), (0, 0, 0, 1.0)]
    glow_col = (110, 255, 130) if "grunt" in name else ((210, 95, 255) if "runner" in name else (255, 115, 52))
    for i, (dx, dy, ang, sc) in enumerate(atk_offsets):
        fr = base.resize((max(1, int(fw * sc)), max(1, int(fh * sc))), Image.Resampling.LANCZOS)
        if i in (2, 3):
            fr = _tint_rgba(fr, glow_col, 0.25)
        fr = fr.rotate(ang, resample=Image.Resampling.BICUBIC, expand=False)
        cell = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        cell.paste(fr, ((fw - fr.width) // 2 + dx, (fh - fr.height) // 2 + dy), fr)
        if i in (2, 3):
            draw = ImageDraw.Draw(cell)
            r = 12 if i == 2 else 18
            draw.ellipse((fw - 26 - r, fh // 2 - r, fw - 26 + r, fh // 2 + r), outline=(*glow_col, 220), width=3)
        atk_sheet.paste(cell, (i * fw, 0), cell)
    atk_sheet.save(os.path.join(out_dir, f"{name}_attack.png"))

    # 3. HIT (4 frames: giat lui + chop trang do)
    hit_sheet = Image.new("RGBA", (fw * 4, fh), (0, 0, 0, 0))
    for i in range(4):
        dx = -5 if i in (0, 1) else -2
        fr = _tint_rgba(base, (255, 255, 255) if i == 0 else (255, 80, 95), 0.62 if i < 2 else 0.28)
        cell = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        cell.paste(fr, (dx, 0), fr)
        hit_sheet.paste(cell, (i * fw, 0), cell)
    hit_sheet.save(os.path.join(out_dir, f"{name}_hit.png"))

    # 4. DEATH (6 frames: phan ra & tan bien voi tia neon)
    death_sheet = Image.new("RGBA", (fw * 6, fh), (0, 0, 0, 0))
    for i in range(6):
        prog = i / 5.0
        sc = max(0.25, 1.0 - prog * 0.65)
        fr = base.resize((max(1, int(fw * sc)), max(1, int(fh * sc))), Image.Resampling.LANCZOS)
        fr = _tint_rgba(fr, glow_col, min(0.85, 0.25 + prog * 0.6))
        arr = np.array(fr, dtype=np.float32)
        arr[:, :, 3] *= max(0.0, 1.0 - prog * 0.92)
        fr = Image.fromarray(arr.astype(np.uint8), mode="RGBA")
        cell = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        cell.paste(fr, ((fw - fr.width) // 2, (fh - fr.height) // 2 + int(prog * 10)), fr)
        draw = ImageDraw.Draw(cell)
        rad = int(10 + prog * (fw * 0.38))
        alpha_ring = max(0, int(230 * (1.0 - prog)))
        draw.ellipse((fw // 2 - rad, fh // 2 - rad, fw // 2 + rad, fh // 2 + rad), outline=(*glow_col, alpha_ring), width=2)
        death_sheet.paste(cell, (i * fw, 0), cell)
    death_sheet.save(os.path.join(out_dir, f"{name}_death.png"))


def _build_environment_tiles(env_dir):
    """Tao bo tile 3D Sci-Fi cho 3 ban do (floor, wall, door, spawn, rescue, terminal, crate)."""
    _ensure_dir(env_dir)
    S = 48

    def make_floor(base_col, grid_col, accent_col, style):
        img = Image.new("RGBA", (S, S), (*base_col, 255))
        d = ImageDraw.Draw(img)
        d.rectangle((0, 0, S - 1, S - 1), outline=(*grid_col, 255), width=1)
        d.rectangle((3, 3, S - 4, S - 4), outline=(*grid_col, 140), width=1)
        if style == "lab":
            d.line((S // 2, 4, S // 2, S - 5), fill=(*grid_col, 110), width=1)
            d.line((4, S // 2, S - 5, S // 2), fill=(*grid_col, 110), width=1)
            d.point((6, 6), fill=(*accent_col, 210))
            d.point((S - 7, S - 7), fill=(*accent_col, 210))
        elif style == "power":
            # Van kim loai & duong dan dien cam/tim
            d.line((4, 14, S - 5, 14), fill=(*accent_col, 95), width=2)
            d.line((4, S - 15, S - 5, S - 15), fill=(*accent_col, 95), width=2)
            d.rectangle((18, 18, 30, 30), outline=(*grid_col, 160), width=1)
        else:
            # San chi huy ke o tactical cyan
            d.rectangle((8, 8, S - 9, S - 9), outline=(*accent_col, 85), width=1)
            d.ellipse((20, 20, 28, 28), outline=(*accent_col, 120), width=1)
        return img

    def make_wall(top_col, face_col, edge_col, neon_col):
        img = Image.new("RGBA", (S, S), (*top_col, 255))
        d = ImageDraw.Draw(img)
        # Mat tuong 3D gia lap goc nhin top-down
        d.rectangle((0, 0, S - 1, S - 1), fill=(*top_col, 255), outline=(*edge_col, 255), width=2)
        d.rectangle((4, 4, S - 5, S - 13), fill=(*face_col, 255), outline=(*edge_col, 220), width=1)
        d.rectangle((2, S - 11, S - 3, S - 3), fill=(max(0, top_col[0] - 8), max(0, top_col[1] - 8), max(0, top_col[2] - 8), 255))
        # Dai den neon cong nghe
        d.rectangle((8, S - 16, S - 9, S - 13), fill=(*neon_col, 235))
        # Dinh tan 4 goc
        for rx, ry in ((7, 7), (S - 9, 7), (7, S - 20), (S - 9, S - 20)):
            d.rectangle((rx, ry, rx + 2, ry + 2), fill=(*edge_col, 220))
        return img

    make_floor((18, 28, 46), (34, 62, 96), (52, 224, 255), "lab").save(os.path.join(env_dir, "floor_lab.png"))
    make_floor((24, 22, 38), (58, 48, 86), (255, 162, 58), "power").save(os.path.join(env_dir, "floor_power.png"))
    make_floor((14, 24, 42), (38, 66, 108), (150, 92, 255), "cmd").save(os.path.join(env_dir, "floor_cmd.png"))

    make_wall((28, 42, 66), (40, 58, 90), (76, 128, 178), (58, 230, 255)).save(os.path.join(env_dir, "wall_lab.png"))
    make_wall((38, 30, 56), (54, 42, 78), (118, 82, 168), (255, 152, 58)).save(os.path.join(env_dir, "wall_power.png"))
    make_wall((22, 34, 58), (34, 52, 86), (86, 132, 206), (176, 94, 255)).save(os.path.join(env_dir, "wall_cmd.png"))

    # Cua khoa an ninh (do / cam canh bao)
    door_l = Image.new("RGBA", (S, S), (28, 22, 34, 255))
    d = ImageDraw.Draw(door_l)
    d.rectangle((1, 1, S - 2, S - 2), fill=(44, 26, 40, 255), outline=(255, 68, 92, 255), width=2)
    d.line((S // 2, 3, S // 2, S - 4), fill=(255, 110, 125, 255), width=3)
    d.rectangle((14, 14, S - 15, S - 15), fill=(72, 18, 32, 255), outline=(255, 86, 98, 255), width=2)
    d.ellipse((20, 19, 28, 27), fill=(255, 76, 96, 255))
    door_l.save(os.path.join(env_dir, "door_locked.png"))

    # Cua da mo (xanh cyan cho di qua)
    door_o = Image.new("RGBA", (S, S), (16, 36, 52, 220))
    d = ImageDraw.Draw(door_o)
    d.rectangle((1, 1, S - 2, S - 2), outline=(64, 238, 255, 230), width=2)
    d.rectangle((3, 3, 9, S - 4), fill=(48, 86, 122, 255))
    d.rectangle((S - 10, 3, S - 4, S - 4), fill=(48, 86, 122, 255))
    d.line((12, S // 2, S - 13, S // 2), fill=(68, 242, 170, 200), width=2)
    door_o.save(os.path.join(env_dir, "door_open.png"))

    # Vat can / Thung thiet bi kim loai (khong the di xuyen)
    crate = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(crate)
    d.rounded_rectangle((4, 4, S - 5, S - 5), radius=6, fill=(44, 58, 82, 255), outline=(92, 168, 218, 255), width=2)
    d.line((8, 8, S - 9, S - 9), fill=(28, 40, 58, 255), width=3)
    d.line((S - 9, 8, 8, S - 9), fill=(28, 40, 58, 255), width=3)
    d.rectangle((15, 15, S - 16, S - 16), fill=(32, 46, 68, 255), outline=(68, 238, 255, 220), width=1)
    crate.save(os.path.join(env_dir, "obstacle_crate.png"))

    # Diem xuat phat (mui ten neon xanh la / cyan)
    spawn = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(spawn)
    d.ellipse((4, 4, S - 5, S - 5), fill=(18, 72, 68, 175), outline=(68, 245, 168, 255), width=2)
    d.polygon([(S // 2, 10), (S - 12, S - 13), (S // 2, S - 20), (12, S - 13)], fill=(86, 255, 178, 255))
    spawn.save(os.path.join(env_dir, "spawn_pad.png"))

    # Buong giai cuu phi hanh doan (Cryo Rescue Pod phat sang xanh cyan)
    pod = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(pod)
    d.rounded_rectangle((8, 6, 56, 58), radius=14, fill=(24, 46, 78, 245), outline=(72, 238, 255, 255), width=3)
    d.rounded_rectangle((15, 13, 49, 49), radius=10, fill=(44, 155, 220, 185), outline=(170, 245, 255, 255), width=2)
    d.rectangle((22, 52, 42, 57), fill=(255, 212, 82, 255))
    pod.save(os.path.join(env_dir, "rescue_pod.png"))

    # Tram dieu khien sua chua / khoi phuc dien & lien lac
    term = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(term)
    d.rounded_rectangle((6, 10, 58, 54), radius=8, fill=(32, 40, 68, 255), outline=(182, 88, 255, 255), width=3)
    d.rectangle((12, 16, 52, 36), fill=(18, 86, 132, 255), outline=(68, 238, 255, 255), width=2)
    d.line((16, 26, 26, 26, 30, 20, 36, 32, 42, 24, 48, 24), fill=(82, 255, 188, 255), width=2)
    for bx in (16, 28, 40):
        d.rectangle((bx, 41, bx + 8, 48), fill=(255, 188, 68, 255))
    term.save(os.path.join(env_dir, "terminal_console.png"))


def extract_all():
    if not os.path.exists(REF_SHEET):
        raise FileNotFoundError(f"Khong tim thay anh tham chieu: {REF_SHEET}")

    img = Image.open(REF_SHEET).convert("RGB")
    arr = np.array(img)
    h, w = arr.shape[:2]
    print(f"Loaded reference image: {w}x{h}")

    # 1. 3 QUAI VAT RIENG BIET (Tren trai cua anh 1010x691)
    monsters_boxes = {
        "alien_grunt": (20, 62, 214, 282),
        "alien_runner": (222, 60, 434, 282),
        "alien_tank": (438, 36, 684, 282),
    }
    monster_sizes = {
        "alien_grunt": (78, 78),
        "alien_runner": (82, 82),
        "alien_tank": (106, 106),
    }
    mon_dir = os.path.join(ASSETS_DIR, "monsters")
    _ensure_dir(mon_dir)
    for name, (x0, y0, x1, y1) in monsters_boxes.items():
        crop = arr[y0:y1, x0:x1]
        cut = _remove_sci_fi_dark_bg(crop, bg_samples_margin=5, color_thresh=32.0)
        stand = _fit_to_canvas(cut, (140, 140), pad=6)
        stand.save(os.path.join(mon_dir, f"{name}.png"))
        _build_monster_sheets(cut, os.path.join(mon_dir, name), name, monster_sizes[name])
        print(f"  [MONSTER] {name}: extracted {cut.size} -> PNG + 4 animation sheets")

    # 2. 4 NHAN VAT PHI HANH DOAN (Duoi trai cua anh 1010x691)
    crew_boxes = {
        "security_officer": (32, 370, 198, 616),
        "medical_officer": (208, 370, 358, 616),
        "engineer": (368, 370, 508, 616),
        "scientist": (522, 370, 676, 616),
    }
    crew_dir = os.path.join(ASSETS_DIR, "crew")
    _ensure_dir(crew_dir)
    for name, (x0, y0, x1, y1) in crew_boxes.items():
        crop = arr[y0:y1, x0:x1]
        cut = _remove_sci_fi_dark_bg(crop, bg_samples_margin=5, color_thresh=34.0)
        portrait = _fit_to_canvas(cut, (128, 128), pad=6)
        portrait.save(os.path.join(crew_dir, f"{name}.png"))
        print(f"  [CREW]    {name}: extracted {cut.size} -> 128x128 RGBA")

    # 3. 7 VAT PHAM NHIEM VU (Cot phai 2 cot x 4 hang cua anh 1010x691, bo chu ben duoi)
    item_boxes = {
        "access_card": (726, 74, 834, 174),
        "energy_cell": (866, 74, 974, 174),
        "repair_component": (726, 234, 834, 330),
        "data_module": (860, 234, 978, 330),
        "medical_kit": (726, 384, 834, 480),
        "communication_device": (866, 378, 974, 480),
        "navigation_chip": (726, 536, 834, 604),
    }
    item_dir = os.path.join(ASSETS_DIR, "items")
    _ensure_dir(item_dir)
    for name, (x0, y0, x1, y1) in item_boxes.items():
        crop = arr[y0:y1, x0:x1]
        cut = _remove_sci_fi_dark_bg(crop, bg_samples_margin=4, color_thresh=32.0)
        icon = _fit_to_canvas(cut, (96, 96), pad=6)
        icon.save(os.path.join(item_dir, f"{name}.png"))
        print(f"  [ITEM]    {name}: extracted {cut.size} -> 96x96 RGBA")

    # 4. TAI NGUYEN MOI TRUONG & PHONG BAN DO
    env_dir = os.path.join(ASSETS_DIR, "env")
    _build_environment_tiles(env_dir)
    print(f"  [ENV]     Created 12 Sci-Fi tile & icon PNGs in {env_dir}")

    # Tao contact sheet de kiem tra truc quan toan bo 14 sprite vua tach
    sheet = Image.new("RGBA", (980, 420), (14, 18, 32, 255))
    # Checkerboard nen de thay ro alpha trong suot
    d = ImageDraw.Draw(sheet)
    for gy in range(0, 420, 16):
        for gx in range(0, 980, 16):
            if ((gx // 16) + (gy // 16)) % 2 == 0:
                d.rectangle((gx, gy, gx + 15, gy + 15), fill=(26, 32, 52, 255))
    x_cur = 18
    for name in ("alien_grunt", "alien_runner", "alien_tank"):
        im = Image.open(os.path.join(mon_dir, f"{name}.png"))
        sheet.paste(im, (x_cur, 14), im)
        x_cur += 155
    x_cur = 500
    for name in ("security_officer", "medical_officer", "engineer", "scientist"):
        im = Image.open(os.path.join(crew_dir, f"{name}.png")).resize((112, 112), Image.Resampling.LANCZOS)
        sheet.paste(im, (x_cur, 24), im)
        x_cur += 116
    x_cur = 22
    for name in item_boxes.keys():
        im = Image.open(os.path.join(item_dir, f"{name}.png"))
        sheet.paste(im, (x_cur, 182), im)
        x_cur += 134
    x_cur = 22
    for env_name in ("floor_lab", "wall_lab", "floor_power", "wall_power", "floor_cmd", "wall_cmd", "door_locked", "door_open", "obstacle_crate", "spawn_pad", "rescue_pod", "terminal_console"):
        im = Image.open(os.path.join(env_dir, f"{env_name}.png")).resize((58, 58), Image.Resampling.LANCZOS)
        sheet.paste(im, (x_cur, 315), im)
        x_cur += 78
    qa_path = r"C:\Users\DELL\.gemini\antigravity\brain\a5a621b7-5c3b-47ab-ad2f-775b3fb6f04a\scratch\qa_extracted_station_assets.png"
    sheet.save(qa_path)
    print(f"Saved visual QA sheet: {qa_path}")


if __name__ == "__main__":
    extract_all()
