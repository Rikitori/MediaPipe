"""
Script tu dong tach toan bo tai nguyen tu Sprite Sheet cho game
CHIEN BINH KHONG GIAN (Pixel Art 2D, Pygame).

- Doc anh nguon: assets/sprite_sheet.jpg (1024x682)
- Tach nen den thanh trong suot that (RGBA) ma van giu nguyen vien phat sang
  va cac chi tiet toi ben trong vat the.
- Luu tung vat the thanh file PNG rieng dung cau truc thu muc assets/
- Tao them cac khung hoat anh rieng va sprite sheet animation ngang cho
  dan, ten lua, lua dong co, vu no va xoay nang luong.
"""

import os
import cv2
import numpy as np


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SHEET = os.path.join(BASE_DIR, "assets", "sprite_sheet.jpg")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")


def remove_black_bg_solid(bgr, bg_thresh=18, glow_ramp=52):
    """
    Tach nen den cho vat the dac (tau, ten lua, buff, nut UI):
    - Flood-fill tu 4 mep ngoai qua cac diem gan den de bao ve 100% chi tiet toi ben trong.
    - Giu lai vien phat sang mem o mep ngoai bang alpha muot (khong de vien den cung).
    """
    h, w = bgr.shape[:2]
    max_ch = bgr.max(axis=2)

    # Vung ung vien nen den (khong tinh chi tiet sang)
    is_dark = (max_ch <= bg_thresh).astype(np.uint8)
    padded = cv2.copyMakeBorder(is_dark, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=1)
    ff_mask = np.zeros((h + 4, w + 4), dtype=np.uint8)
    cv2.floodFill(padded, ff_mask, (0, 0), 2)
    outer_bg = padded[1:-1, 1:-1] == 2

    # Vung vien phat sang lien ke nen ngoai (glow mem quanh tau/icon)
    kernel = np.ones((5, 5), np.uint8)
    near_bg = cv2.dilate(outer_bg.astype(np.uint8), kernel, iterations=1) > 0

    alpha = np.full((h, w), 255, dtype=np.uint8)
    alpha[outer_bg] = 0

    # Lam muot vung glow mong sat nen de giu hieu ung phat sang khong bi cung canh
    glow_zone = near_bg & (~outer_bg) & (max_ch < glow_ramp)
    if np.any(glow_zone):
        floor = max(6, bg_thresh - 8)
        ratio = np.clip((max_ch[glow_zone].astype(np.float32) - floor) / (glow_ramp - floor), 0.0, 1.0)
        alpha[glow_zone] = (ratio * 255).astype(np.uint8)

    out = bgr.copy().astype(np.float32)
    semi = (alpha > 0) & (alpha < 255)
    if np.any(semi):
        a_f = np.maximum(alpha[semi].astype(np.float32) / 255.0, 0.30)[:, None]
        out[semi] = np.clip(out[semi] / a_f, 0, 255)

    rgba = np.dstack([out.astype(np.uint8), alpha])
    return tight_crop(rgba, pad=1)


def remove_black_bg_glow(bgr, bg_floor=10, opaque_level=95):
    """
    Tach nen den cho hieu ung anh sang / dan laser / no / khien / tia set:
    - Do sang cang cao -> cang duc (255), mep phat sang mo dan ve trong suot (0).
    - Giu tron ven hao quang phat sang khong bi cat cut va khong co vien xam/den.
    """
    max_ch = bgr.max(axis=2).astype(np.float32)
    alpha_f = np.clip((max_ch - bg_floor) / float(opaque_level - bg_floor), 0.0, 1.0)
    alpha = (alpha_f * 255).astype(np.uint8)

    # Khu nen den de giu mau sac ruc ro cua vien phat sang tren moi nen
    out = bgr.astype(np.float32)
    semi = alpha_f > 0.0
    if np.any(semi):
        denom = np.maximum(alpha_f[semi], 0.25)[:, None]
        out[semi] = np.clip(out[semi] / denom, 0, 255)
    out[~semi] = 0

    rgba = np.dstack([out.astype(np.uint8), alpha])
    return tight_crop(rgba, pad=1)


def remove_black_bg_smoke(bgr, bg_floor=10, opaque_level=42):
    """Tach nen den cho khoi no xam toi (giu nguyen do day cua khoi)."""
    return remove_black_bg_glow(bgr, bg_floor=bg_floor, opaque_level=opaque_level)


def tight_crop(rgba, pad=1, min_alpha=8):
    """Cat sat vat the theo vung co pixel hien thi, giu them le pad px."""
    h, w = rgba.shape[:2]
    ys, xs = np.where(rgba[:, :, 3] >= min_alpha)
    if len(ys) == 0:
        return rgba
    y0 = max(0, int(ys.min()) - pad)
    y1 = min(h, int(ys.max()) + 1 + pad)
    x0 = max(0, int(xs.min()) - pad)
    x1 = min(w, int(xs.max()) + 1 + pad)
    return rgba[y0:y1, x0:x1]


def save_png(rel_path, rgba):
    full_path = os.path.join(ASSETS_DIR, rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    cv2.imwrite(full_path, rgba)
    return full_path


def build_anim_sheet(frames):
    """Ghep danh sach cac khung RGBA thanh 1 sprite sheet animation ngang deu khung."""
    cell_w = max(f.shape[1] for f in frames)
    cell_h = max(f.shape[0] for f in frames)
    sheet = np.zeros((cell_h, cell_w * len(frames), 4), dtype=np.uint8)
    for idx, frame in enumerate(frames):
        fh, fw = frame.shape[:2]
        ox = idx * cell_w + (cell_w - fw) // 2
        oy = (cell_h - fh) // 2
        sheet[oy : oy + fh, ox : ox + fw] = frame
    return sheet


# Dinh nghia chinh xac toa do (x0, y0, x1, y1) va che do tach nen cho tung vat the
# tren anh sprite_sheet.jpg (1024x682).
SPRITE_REGIONS = {
    # ==================== 1. MAY BAY CHIEN DAU (HANG 1) ====================
    "player/player_ship.png": ((8, 8, 168, 184), "solid"),
    "enemies/scout_enemy.png": ((169, 25, 285, 176), "solid"),
    "enemies/destroyer_enemy.png": ((286, 24, 418, 184), "solid"),
    "enemies/kamikaze_enemy.png": ((419, 24, 540, 184), "solid"),
    "enemies/guardian_enemy.png": ((542, 24, 700, 184), "solid"),
    "boss/dark_emperor_boss.png": ((718, 6, 1024, 201), "solid"),

    # ==================== 2. DAN, LASER & TEN LUA (HANG 2) ====================
    # Cum dan xanh 3 tia (hang tren cua nhom 0) va cum day du
    "bullets/triple_bullet.png": ((10, 192, 80, 244), "glow"),
    "bullets/quad_bullet.png": ((10, 244, 80, 298), "glow"),

    # Laser xanh (3 khung hoat anh)
    "bullets/laser_blue_frame_1.png": ((82, 188, 113, 299), "glow"),
    "bullets/laser_blue_frame_2.png": ((113, 188, 143, 299), "glow"),
    "bullets/laser_blue_frame_3.png": ((143, 188, 174, 299), "glow"),
    "bullets/laser_blue.png": ((82, 188, 113, 299), "glow"),

    # Laser do (2 khung hoat anh)
    "bullets/laser_red_frame_1.png": ((175, 188, 205, 299), "glow"),
    "bullets/laser_red_frame_2.png": ((207, 188, 236, 299), "glow"),
    "bullets/laser_red.png": ((175, 188, 205, 299), "glow"),

    # Laser tim (3 khung hoat anh)
    "bullets/laser_purple_frame_1.png": ((239, 188, 269, 299), "glow"),
    "bullets/laser_purple_frame_2.png": ((270, 188, 300, 299), "glow"),
    "bullets/laser_purple_frame_3.png": ((301, 188, 332, 299), "glow"),
    "bullets/laser_purple.png": ((239, 188, 269, 299), "glow"),

    # Laser xanh la (2 khung hoat anh)
    "bullets/laser_green_frame_1.png": ((335, 188, 364, 299), "glow"),
    "bullets/laser_green_frame_2.png": ((365, 188, 394, 299), "glow"),
    "bullets/laser_green.png": ((335, 188, 364, 299), "glow"),

    # Lua dong co cam vang (2 khung hoat anh)
    "effects/engine_fire_frame_1.png": ((397, 188, 430, 299), "glow"),
    "effects/engine_fire_frame_2.png": ((431, 188, 467, 299), "glow"),
    "effects/engine_fire.png": ((397, 188, 430, 299), "glow"),

    # Tia laser xanh hang nang
    "bullets/laser_blue_heavy.png": ((476, 184, 517, 302), "glow"),

    # Ten lua lon do-trang (3 khung hoat anh)
    "missiles/missile_large_frame_1.png": ((518, 198, 558, 304), "solid"),
    "missiles/missile_large_frame_2.png": ((559, 198, 599, 304), "solid"),
    "missiles/missile_large_frame_3.png": ((600, 198, 641, 304), "solid"),
    "missiles/missile_large.png": ((518, 198, 558, 304), "solid"),

    # Ngu loi nang luong tim
    "bullets/purple_torpedo.png": ((644, 196, 682, 303), "glow"),

    # Ten lua nho tim (3 khung hoat anh)
    "missiles/missile_small_frame_1.png": ((685, 198, 712, 302), "solid"),
    "missiles/missile_small_frame_2.png": ((713, 200, 743, 302), "solid"),
    "missiles/missile_small_frame_3.png": ((744, 202, 777, 302), "solid"),
    "missiles/missile_small.png": ((713, 200, 743, 302), "solid"),

    # Dan plasma va dan Boss dang cau
    "bullets/plasma_bullet.png": ((778, 220, 833, 286), "glow"),
    "bullets/plasma_purple.png": ((833, 218, 891, 288), "glow"),
    "bullets/boss_projectile.png": ((891, 218, 949, 288), "glow"),
    "bullets/plasma_ring.png": ((948, 212, 1020, 292), "glow"),

    # ==================== 3. BIEU TUONG BUFF (HANG 3) ====================
    "buffs/buff_shield.png": ((10, 303, 74, 368), "solid"),
    "buffs/buff_health.png": ((86, 303, 152, 368), "solid"),
    "buffs/buff_triple_shot.png": ((166, 303, 236, 368), "solid"),
    "buffs/buff_speed.png": ((244, 303, 318, 368), "solid"),
    "buffs/buff_heal_plus.png": ((326, 303, 386, 368), "solid"),
    "buffs/buff_coin.png": ((395, 303, 452, 368), "solid"),
    "buffs/buff_missile.png": ((465, 303, 516, 368), "solid"),
    "buffs/buff_magnet.png": ((530, 303, 597, 368), "solid"),
    "buffs/buff_rapid_fire.png": ((605, 303, 668, 368), "solid"),
    "buffs/buff_diamond.png": ((672, 303, 735, 368), "solid"),
    "buffs/buff_exp.png": ((747, 303, 827, 368), "solid"),
    "buffs/buff_damage.png": ((832, 303, 945, 368), "solid"),
    "buffs/buff_crown.png": ((948, 303, 1021, 368), "solid"),

    # ==================== 4. HIEU UNG NO & KHIEN (HANG 4) ====================
    "effects/explosion_frame_1.png": ((4, 372, 91, 470), "glow"),
    "effects/explosion_frame_2.png": ((94, 372, 187, 470), "glow"),
    "effects/explosion_frame_3.png": ((188, 372, 268, 470), "glow"),
    "effects/explosion_frame_4.png": ((269, 372, 386, 470), "glow"),
    "effects/explosion_frame_5.png": ((387, 372, 534, 470), "glow"),
    "effects/explosion_frame_6.png": ((535, 372, 672, 470), "smoke"),

    "effects/explosion_small.png": ((4, 372, 91, 470), "glow"),
    "effects/missile_effect.png": ((94, 372, 187, 470), "glow"),
    "effects/explosion_medium.png": ((188, 372, 268, 470), "glow"),
    "effects/explosion_large.png": ((269, 372, 386, 470), "glow"),
    "effects/boss_explosion.png": ((387, 372, 534, 470), "glow"),
    "effects/explosion_smoke.png": ((535, 372, 672, 470), "smoke"),

    "effects/shield_ring.png": ((690, 374, 786, 470), "glow"),
    "effects/shield_dome.png": ((792, 374, 916, 470), "glow"),
    "effects/shield_effect.png": ((917, 372, 1021, 472), "glow"),

    # ==================== 5. HIEU UNG NANG LUONG & TIA LASER (HANG 5) ====================
    "effects/energy_burst.png": ((2, 472, 143, 608), "glow"),
    "effects/electric_ring.png": ((143, 472, 264, 608), "glow"),
    "effects/vortex_frame_1.png": ((264, 472, 387, 608), "glow"),
    "effects/vortex_frame_2.png": ((388, 472, 514, 608), "glow"),
    "effects/laser_effect.png": ((514, 472, 594, 608), "glow"),
    "bullets/boss_laser.png": ((595, 472, 661, 608), "glow"),
    "effects/laser_beam_green.png": ((663, 472, 741, 608), "glow"),
    "effects/hit_flash_blue.png": ((742, 472, 838, 608), "glow"),
    "effects/hit_flash_purple.png": ((844, 472, 918, 608), "glow"),
    "effects/lightning_effect.png": ((936, 472, 1006, 608), "glow"),

    # ==================== 6. GIAO DIEN HUD & NUT BAM (HANG 6) ====================
    "ui/heart_full.png": ((6, 614, 52, 668), "solid"),
    "ui/hearts_4.png": ((6, 614, 175, 668), "solid"),
    "ui/heart_empty.png": ((174, 614, 212, 668), "solid"),
    "ui/lives_ships.png": ((220, 614, 320, 672), "solid"),
    "ui/score_bar.png": ((328, 610, 471, 672), "solid"),
    "ui/level_badge.png": ((480, 610, 588, 672), "solid"),
    "ui/btn_pause.png": ((598, 610, 666, 672), "solid"),
    "ui/btn_play.png": ((667, 610, 728, 672), "solid"),
    "ui/btn_settings.png": ((728, 610, 788, 672), "solid"),
    "ui/btn_home.png": ((788, 610, 849, 672), "solid"),
    "ui/bar_frame.png": ((849, 610, 1018, 672), "solid"),
}

# Cac nhom khung hoat anh se duoc ghep thanh sprite sheet animation rieng
ANIMATION_GROUPS = {
    "bullets/laser_blue_anim.png": [
        "bullets/laser_blue_frame_1.png",
        "bullets/laser_blue_frame_2.png",
        "bullets/laser_blue_frame_3.png",
    ],
    "bullets/laser_red_anim.png": [
        "bullets/laser_red_frame_1.png",
        "bullets/laser_red_frame_2.png",
    ],
    "bullets/laser_purple_anim.png": [
        "bullets/laser_purple_frame_1.png",
        "bullets/laser_purple_frame_2.png",
        "bullets/laser_purple_frame_3.png",
    ],
    "bullets/laser_green_anim.png": [
        "bullets/laser_green_frame_1.png",
        "bullets/laser_green_frame_2.png",
    ],
    "missiles/missile_large_anim.png": [
        "missiles/missile_large_frame_1.png",
        "missiles/missile_large_frame_2.png",
        "missiles/missile_large_frame_3.png",
    ],
    "missiles/missile_small_anim.png": [
        "missiles/missile_small_frame_1.png",
        "missiles/missile_small_frame_2.png",
        "missiles/missile_small_frame_3.png",
    ],
    "effects/engine_fire_anim.png": [
        "effects/engine_fire_frame_1.png",
        "effects/engine_fire_frame_2.png",
    ],
    "effects/explosion_anim.png": [
        "effects/explosion_frame_1.png",
        "effects/explosion_frame_2.png",
        "effects/explosion_frame_3.png",
        "effects/explosion_frame_4.png",
        "effects/explosion_frame_5.png",
        "effects/explosion_frame_6.png",
    ],
    "effects/vortex_anim.png": [
        "effects/vortex_frame_1.png",
        "effects/vortex_frame_2.png",
    ],
}


def extract_all(sheet_path=DEFAULT_SHEET):
    if not os.path.exists(sheet_path):
        raise FileNotFoundError(f"Khong tim thay file Sprite Sheet: {sheet_path}")

    img = cv2.imread(sheet_path, cv2.IMREAD_COLOR)
    if img is None:
        raise RuntimeError(f"Khong the doc anh: {sheet_path}")

    extracted = {}
    for rel_path, ((x0, y0, x1, y1), mode) in SPRITE_REGIONS.items():
        crop = img[y0:y1, x0:x1]
        if mode == "solid":
            rgba = remove_black_bg_solid(crop)
        elif mode == "smoke":
            rgba = remove_black_bg_smoke(crop)
        else:
            rgba = remove_black_bg_glow(crop)

        save_png(rel_path, rgba)
        extracted[rel_path] = rgba

    for anim_path, frame_keys in ANIMATION_GROUPS.items():
        frames = [extracted[k] for k in frame_keys]
        anim_rgba = build_anim_sheet(frames)
        save_png(anim_path, anim_rgba)
        extracted[anim_path] = anim_rgba

    print(f"Da tach thanh cong {len(extracted)} file PNG RGBA vao thu muc: {ASSETS_DIR}")
    return extracted


if __name__ == "__main__":
    extract_all()
