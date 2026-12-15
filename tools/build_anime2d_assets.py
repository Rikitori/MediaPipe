"""
Tao bo tai nguyen ANIME 2D SCI-FI ACTION dong nhat (anti-aliased cel-shaded, KHONG Pixel Art):
- 4 loai Quai vat Alien rieng biet: melee, ranged, fast, tank (idle, move, attack, hurt, death + sprite sheets)
- 6 loai Buff: health, damage, shield, speed, cooldown, ultimate (icon PNG + animation sheet)
- 6 Background Anime 2D co chieu sau (Thanh pho tuong lai, Hanh tinh doc, Phao dai Alien, Khong gian bong toi, Vu tru ho den, Dau truong huan luyen)
- Bo sung thu muc effects/smoke & ui/{main_menu,stage_select,hud,pause,result}
"""

import math
import os
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")


def _ensure(p):
    os.makedirs(p, exist_ok=True)
    return p


def _save_sheet(frames, out_path):
    if not frames:
        return (0, 0, 0, 0)
    fw, fh = frames[0].size
    sheet = Image.new("RGBA", (fw * len(frames), fh), (0, 0, 0, 0))
    for i, fr in enumerate(frames):
        sheet.paste(fr, (i * fw, 0), fr)
    _ensure(os.path.dirname(out_path))
    sheet.save(out_path)
    return (1, len(frames), fw, fh)


def _save_frames(frames, folder, prefix):
    _ensure(folder)
    for i, fr in enumerate(frames, start=1):
        fr.save(os.path.join(folder, f"{prefix}_{i}.png"))


def _aa_canvas(size):
    """Ve tren canvas 2x roi downsample LANCZOS de dat net ve Anime 2D muot ma."""
    return Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))


def _finalize_aa(hi_img, size, tint=None, tint_strength=0.0, alpha_mult=1.0):
    img = hi_img.resize((size, size), Image.Resampling.LANCZOS)
    if tint is not None and tint_strength > 0:
        arr = np.array(img, dtype=np.float32)
        a = arr[:, :, 3:4]
        arr[:, :, :3] = arr[:, :, :3] * (1.0 - tint_strength) + np.array(tint, dtype=np.float32)[None, None, :] * tint_strength
        img = Image.fromarray(np.concatenate([np.clip(arr[:, :, :3], 0, 255), a], axis=2).astype(np.uint8), mode="RGBA")
    if alpha_mult < 1.0:
        arr = np.array(img, dtype=np.float32)
        arr[:, :, 3] *= max(0.0, alpha_mult)
        img = Image.fromarray(arr.astype(np.uint8), mode="RGBA")
    return img


def draw_anime_enemy(kind, size=112, pose="idle", phase=0.0):
    hi = _aa_canvas(size)
    d = ImageDraw.Draw(hi)
    S = size * 2
    cx, cy = S // 2, S // 2
    bob = int(round(math.sin(phase * math.tau) * (6 if pose in ("idle", "move") else 10)))
    lunge = int(math.sin(phase * math.pi) * 18) if pose == "attack" else 0
    if pose == "hurt":
        cx -= 10

    if kind == "melee":
        # Alien Can Chien: Mong vuot sac, toc do nhanh, giap tim-do
        body_c, hi_c, glow_c = (48, 22, 68, 255), (128, 52, 168, 255), (255, 72, 128, 255)
        d.ellipse((cx - 38 + lunge, cy - 32 + bob, cx + 38 + lunge, cy + 44 + bob), fill=body_c, outline=hi_c, width=4)
        # Dau & sung nho
        d.polygon([(cx - 28 + lunge, cy - 26 + bob), (cx + lunge, cy - 58 + bob), (cx + 28 + lunge, cy - 26 + bob), (cx + lunge, cy + 4 + bob)], fill=(68, 30, 96, 255), outline=glow_c)
        d.ellipse((cx + 4 + lunge, cy - 28 + bob, cx + 18 + lunge, cy - 16 + bob), fill=(255, 210, 225, 255))
        # Mong vuot lon phia truoc
        for dy in (-14, 18):
            d.polygon([(cx + 24 + lunge, cy + dy + bob), (cx + 72 + lunge, cy + dy - 16 + bob), (cx + 40 + lunge, cy + dy + 14 + bob)], fill=glow_c, outline=(255, 230, 240, 255))
    elif kind == "ranged":
        # Alien Ban Xa: Loi nang luong phat sang, ban dan plasma xanh-tim
        body_c, hi_c, glow_c = (20, 38, 82, 255), (64, 152, 245, 255), (86, 242, 255, 255)
        for side in (-1, 1):
            d.polygon([(cx + side * 22, cy - 18 + bob), (cx + side * 72, cy - 42 + bob), (cx + side * 56, cy + 28 + bob), (cx + side * 20, cy + 16 + bob)], fill=body_c, outline=hi_c)
        d.ellipse((cx - 38, cy - 40 + bob, cx + 38, cy + 40 + bob), fill=(28, 52, 112, 255), outline=glow_c, width=4)
        cr = 20 if pose != "attack" else 28
        d.ellipse((cx - cr, cy - cr + bob, cx + cr, cy + cr + bob), fill=(86, 235, 255, 220), outline=(255, 255, 255, 255), width=4)
    elif kind == "fast":
        # Alien Toc Do: Co the nho gon, luot nhanh, duoi nang luong cyan-tim
        body_c, hi_c, glow_c = (32, 26, 78, 255), (146, 92, 255, 255), (72, 238, 255, 255)
        d.polygon([(cx - 56, cy + bob), (cx + 46 + lunge, cy - 28 + bob), (cx + 62 + lunge, cy + bob), (cx + 46 + lunge, cy + 28 + bob)], fill=body_c, outline=glow_c)
        d.ellipse((cx + 12 + lunge, cy - 14 + bob, cx + 44 + lunge, cy + 14 + bob), fill=hi_c, outline=(255, 255, 255, 255), width=3)
        d.ellipse((cx + 28 + lunge, cy - 6 + bob, cx + 40 + lunge, cy + 6 + bob), fill=(255, 86, 148, 255))
    else:
        # Alien Giap Nang (tank): Co the lon, giap day, HP cao
        body_c, hi_c, glow_c = (24, 20, 44, 255), (112, 76, 178, 255), (255, 148, 64, 255)
        for side in (-1, 1):
            d.polygon([(cx + side * 30, cy - 48 + bob), (cx + side * 82, cy - 66 + bob), (cx + side * 74, cy + 16 + bob), (cx + side * 28, cy + 18 + bob)], fill=(42, 32, 72, 255), outline=hi_c)
        d.rounded_rectangle((cx - 56, cy - 52 + bob, cx + 56, cy + 56 + bob), radius=26, fill=body_c, outline=hi_c, width=5)
        d.ellipse((cx - 22, cy - 16 + bob, cx + 22, cy + 24 + bob), fill=glow_c, outline=(255, 240, 200, 255), width=4)
        d.ellipse((cx - 18, cy - 42 + bob, cx - 6, cy - 32 + bob), fill=(255, 76, 98, 255))
        d.ellipse((cx + 6, cy - 42 + bob, cx + 18, cy - 32 + bob), fill=(255, 76, 98, 255))

    if pose == "death":
        scale = max(0.28, 1.0 - phase * 0.72)
        hi = hi.resize((max(2, int(S * scale)), max(2, int(S * scale))), Image.Resampling.BILINEAR)
        canvas = _aa_canvas(size)
        canvas.paste(hi, ((S - hi.width) // 2, (S - hi.height) // 2), hi)
        return _finalize_aa(canvas, size, tint=(180, 110, 255), tint_strength=0.5, alpha_mult=max(0.05, 1.0 - phase * 0.9))
    if pose == "hurt":
        return _finalize_aa(hi, size, tint=(255, 95, 110), tint_strength=0.45)
    return _finalize_aa(hi, size)


def draw_anime_buff(kind, size=72, phase=0.0):
    cfg = {
        "health": ((46, 224, 136), (170, 255, 210), "+"),
        "damage": ((255, 78, 98), (255, 200, 140), "ATK"),
        "shield": ((52, 178, 255), (185, 242, 255), "DEF"),
        "speed": ((255, 214, 72), (255, 250, 190), "SPD"),
        "cooldown": ((56, 232, 255), (210, 255, 255), "CD"),
        "ultimate": ((186, 86, 255), (255, 224, 140), "ULT"),
    }
    col, hi_c, sym = cfg[kind]
    hi = _aa_canvas(size)
    d = ImageDraw.Draw(hi)
    S = size * 2
    cx, cy = S // 2, S // 2
    pulse = int(round(math.sin(phase * math.tau) * 6))
    r = 52 + pulse
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(*col, 55), outline=(*col, 235), width=5)
    hex_pts = [(cx + int(math.cos(k * math.pi / 3) * (r - 10)), cy + int(math.sin(k * math.pi / 3) * (r - 10))) for k in range(6)]
    d.polygon(hex_pts, fill=(14, 22, 46, 230), outline=(*hi_c, 255))
    if sym == "+":
        d.rectangle((cx - 8, cy - 24, cx + 8, cy + 24), fill=(*hi_c, 255))
        d.rectangle((cx - 24, cy - 8, cx + 24, cy + 8), fill=(*hi_c, 255))
    else:
        d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=(*col, 220), outline=(*hi_c, 255), width=4)
    return _finalize_aa(hi, size)


def draw_anime_background(stage_key, w=960, h=540):
    themes = {
        "stage_1": ((10, 18, 40), (24, 52, 108), (56, 228, 255)),
        "stage_2": ((14, 28, 26), (34, 78, 66), (96, 248, 152)),
        "stage_3": ((18, 14, 38), (56, 30, 96), (255, 112, 186)),
        "stage_4": ((14, 8, 30), (54, 18, 92), (196, 86, 255)),
        "stage_5": ((6, 8, 24), (24, 22, 74), (112, 168, 255)),
        "training": ((10, 22, 38), (22, 64, 98), (64, 238, 198)),
    }
    c_top, c_bot, neon = themes[stage_key]
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    for y in range(h):
        t = y / float(max(1, h - 1))
        arr[y, :] = [int(c_top[k] * (1 - t) + c_bot[k] * t) for k in range(3)]
    img = Image.fromarray(arr, mode="RGB")
    d = ImageDraw.Draw(img)
    rng = random.Random(hash(stage_key) & 0xFFFF)

    # Ngoi sao & bui vu tru
    for _ in range(95):
        sx, sy = rng.randint(0, w - 1), rng.randint(0, h - 1)
        sr = rng.choice((1, 1, 2))
        d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(210, 235, 255))

    if stage_key == "stage_1":
        # Thanh pho tuong lai bi xam chiem
        for bx in range(0, w, 64):
            bh = rng.randint(120, 280)
            d.rectangle((bx + 4, h - bh, bx + 56, h), fill=(16, 26, 52), outline=neon)
    elif stage_key == "stage_2":
        # Tinh the phat sang tren hanh tinh doc
        for cx_p in range(60, w, 130):
            ch = rng.randint(80, 170)
            d.polygon([(cx_p, h - ch), (cx_p + 28, h), (cx_p - 28, h)], fill=(42, 168, 128), outline=neon)
    elif stage_key == "stage_3":
        # Phao dai Alien
        for fx in range(40, w, 160):
            d.polygon([(fx, h - 240), (fx + 48, h - 180), (fx + 60, h), (fx - 60, h), (fx - 48, h - 180)], fill=(34, 18, 62), outline=neon)
    elif stage_key == "stage_4":
        # Khe nut bong toi tim
        for rx in (240, 520, 760):
            d.line((rx, 40, rx + 30, 190, rx - 20, 360), fill=neon, width=4)
    elif stage_key == "stage_5":
        # Vu tru va Ho den trung tam
        d.ellipse((w // 2 - 140, h // 2 - 140, w // 2 + 140, h // 2 + 140), outline=neon, width=6)
        d.ellipse((w // 2 - 90, h // 2 - 90, w // 2 + 90, h // 2 + 90), fill=(4, 4, 12), outline=(196, 108, 255), width=4)
    else:
        # Dau truong huan luyen cong nghe cao
        for gx in range(0, w, 60):
            d.line((gx, 0, gx, h), fill=(26, 68, 92), width=1)
        for gy in range(0, h, 60):
            d.line((0, gy, w, gy), fill=(26, 68, 92), width=1)

    return img


def build_all():
    # 1. 4 loai Quai vat (assets/enemies/{melee,ranged,fast,tank}/)
    for ekind, esize in (("melee", 92), ("ranged", 96), ("fast", 84), ("tank", 124)):
        edir = _ensure(os.path.join(ASSETS_DIR, "enemies", ekind))
        draw_anime_enemy(ekind, size=140, pose="idle", phase=0.0).save(os.path.join(edir, f"{ekind}.png"))
        for pose, cnt in (("idle", 4), ("move", 6), ("attack", 6), ("hurt", 4), ("death", 6)):
            frs = [draw_anime_enemy(ekind, size=esize, pose=pose, phase=i / max(1, cnt)) for i in range(cnt)]
            _save_frames(frs, os.path.join(edir, pose), f"{ekind}_{pose}")
            _save_sheet(frs, os.path.join(edir, f"{ekind}_{pose}_sheet.png"))

    # 2. 6 loai Buff (assets/buffs/{health,damage,shield,speed,cooldown,ultimate}/)
    for bkind in ("health", "damage", "shield", "speed", "cooldown", "ultimate"):
        bdir = _ensure(os.path.join(ASSETS_DIR, "buffs", bkind))
        draw_anime_buff(bkind, size=72, phase=0.0).save(os.path.join(bdir, f"{bkind}_icon.png"))
        frs = [draw_anime_buff(bkind, size=68, phase=i / 6.0) for i in range(6)]
        _save_frames(frs, bdir, bkind)
        _save_sheet(frs, os.path.join(bdir, f"{bkind}_sheet.png"))

    # 3. 6 Background Anime 2D (assets/backgrounds/{stage_1..5,training}/)
    for skey in ("stage_1", "stage_2", "stage_3", "stage_4", "stage_5", "training"):
        bdir = _ensure(os.path.join(ASSETS_DIR, "backgrounds", skey))
        draw_anime_background(skey, 960, 540).save(os.path.join(bdir, f"{skey}_bg.png"))

    # 4. Smoke & UI subfolders
    smoke_dir = _ensure(os.path.join(ASSETS_DIR, "effects", "smoke"))
    smoke_frs = []
    for i in range(6):
        hi = _aa_canvas(84)
        d = ImageDraw.Draw(hi)
        r = 24 + i * 10
        d.ellipse((84 - r, 84 - r, 84 + r, 84 + r), fill=(150, 175, 210, max(20, 180 - i * 28)))
        smoke_frs.append(_finalize_aa(hi, 84))
    _save_sheet(smoke_frs, os.path.join(smoke_dir, "smoke_sheet.png"))

    for sub in ("main_menu", "stage_select", "hud", "pause", "result"):
        _ensure(os.path.join(ASSETS_DIR, "ui", sub))

    print("Generated Anime 2D assets: 4 enemy types, 6 buffs, 6 parallax backgrounds, smoke & UI folders.")


if __name__ == "__main__":
    build_all()
