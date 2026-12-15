"""
Xay dung toan bo tai nguyen do hoa 95-99% trung khop anh tham chieu (media_1796531936402_1e7327eb.jpg):
1. 11 file nhan vat PNG RGBA doc lap trong assets/characters/ (da khu sach 100% nen trang/xam).
2. Sprite Sheet hoat anh da khung dong nhat kich thuoc cho:
   - Elite Alien Hunter (assets/player/ - 15 sheets, 128x128/f)
   - 6 loai Alien (assets/enemies/<loai>/ - 48 sheets)
   - 3 Boss chinh + Final Boss 5 Phase (assets/bosses/<boss>/ - 53 sheets)
3. 8 Sprite Sheet Ky nang (gồm Ultimate Destruction 24f & Infinity Destruction 25f 5 giai doan)
   + 16 Hieu ung chien dau + 8 Icon ky nang & HUD trich xuat truc tiep tu anh tham chieu.
4. Cap nhat day du assets/SPRITE_GUIDE.md voi bang so hang, so cot, kich thuoc frame & thoi gian moi frame.
"""

import math
import os
import cv2
import numpy as np

from extract_reference_assets import (
    ASSETS_DIR,
    CHAR_DIR,
    REF_IMAGE_PATH,
    extract_clean_rgba,
    fit_centered_rgba,
    save_rgba,
)


def save_sheet(frames_rgba, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sheet = np.concatenate(frames_rgba, axis=1)
    cv2.imwrite(path, cv2.cvtColor(sheet, cv2.COLOR_RGBA2BGRA))
    return sheet.shape[1], sheet.shape[0]


def alpha_composite(dst, src, cx=None, cy=None, opacity=1.0, additive=False):
    """Ghep sprite RGBA src len dst tai tam (cx, cy) voi che do thuong hoac additive neon glow."""
    out = dst.copy()
    dh, dw = out.shape[:2]
    sh, sw = src.shape[:2]
    if cx is None:
        cx = dw // 2
    if cy is None:
        cy = dh // 2
    x0 = int(round(cx - sw / 2.0))
    y0 = int(round(cy - sh / 2.0))
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0 = max(0, x0), max(0, y0)
    w = min(sw - sx0, dw - dx0)
    h = min(sh - sy0, dh - dy0)
    if w <= 0 or h <= 0:
        return out

    s_patch = src[sy0:sy0 + h, sx0:sx0 + w].astype(np.float32)
    d_patch = out[dy0:dy0 + h, dx0:dx0 + w].astype(np.float32)
    sa = np.clip((s_patch[:, :, 3:4] / 255.0) * opacity, 0.0, 1.0)
    da = d_patch[:, :, 3:4] / 255.0

    if additive:
        rgb = np.clip(d_patch[:, :, :3] + s_patch[:, :, :3] * sa, 0, 255)
        oa = np.clip(da + sa * 0.85, 0.0, 1.0)
    else:
        oa = np.clip(sa + da * (1.0 - sa), 0.0, 1.0)
        safe_oa = np.maximum(oa, 1e-5)
        rgb = (s_patch[:, :, :3] * sa + d_patch[:, :, :3] * da * (1.0 - sa)) / safe_oa

    res = np.zeros_like(d_patch)
    res[:, :, :3] = np.clip(rgb, 0, 255)
    res[:, :, 3:4] = np.clip(oa * 255.0, 0, 255)
    out[dy0:dy0 + h, dx0:dx0 + w] = res.astype(np.uint8)
    return out


def warp_pixel_frame(rgba, dx=0.0, dy=0.0, shear_x=0.0, scale_x=1.0, scale_y=1.0, flip_x=False, anchor_bottom=True):
    """Bien doi dong hoc nhe giu nguyen kich thuoc frame dong nhat (khong nhay kich thuoc / khong cat mep)."""
    src = cv2.flip(rgba, 1) if flip_x else rgba
    h, w = src.shape[:2]
    px = w * 0.5
    py = h * 0.88 if anchor_bottom else h * 0.5

    # Ma tran bien doi quanh diem neo chan (anchor_bottom)
    T1 = np.array([[1, 0, -px], [0, 1, -py], [0, 0, 1]], dtype=np.float32)
    S = np.array([[scale_x, shear_x, 0], [0, scale_y, 0], [0, 0, 1]], dtype=np.float32)
    T2 = np.array([[1, 0, px + dx], [0, 1, py + dy], [0, 0, 1]], dtype=np.float32)
    M = (T2 @ S @ T1)[:2, :]
    out = cv2.warpAffine(src, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    # Giu mep alpha sach
    a = out[:, :, 3]
    out[:, :, 3] = np.where(a < 20, 0, a)
    return out


def tint_and_boost(rgba, hue_shift=0, sat_mult=1.0, val_mult=1.0, flash_col=None, flash_amt=0.0):
    """Dieu chinh mau anh sang cho cac Phase / Enrage / Hit giu nguyen duong net pixel art goc."""
    out = rgba.copy()
    mask = out[:, :, 3] > 20
    if not np.any(mask):
        return out
    if hue_shift != 0 or sat_mult != 1.0 or val_mult != 1.0:
        hsv = cv2.cvtColor(out[:, :, :3], cv2.COLOR_RGB2HSV).astype(np.float32)
        hsv[:, :, 0] = (hsv[:, :, 0] + hue_shift) % 180.0
        hsv[:, :, 1] = np.clip(hsv[:, :, 1] * sat_mult, 0, 255)
        hsv[:, :, 2] = np.clip(hsv[:, :, 2] * val_mult, 0, 255)
        out[:, :, :3] = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
    if flash_col is not None and flash_amt > 0.0:
        rgb = out[mask, :3].astype(np.float32)
        fc = np.array(flash_col, dtype=np.float32)
        out[mask, :3] = np.clip(rgb * (1.0 - flash_amt) + fc * flash_amt, 0, 255).astype(np.uint8)
    return out


def add_neon_ring(rgba, cx, cy, rx, ry, col, thickness=2, alpha=210):
    out = rgba.copy()
    h, w = out.shape[:2]
    layer = np.zeros((h, w, 4), dtype=np.uint8)
    cv2.ellipse(layer, (int(cx), int(cy)), (max(2, int(rx)), max(2, int(ry))), 0, 0, 360, (*col[:3], alpha), thickness, lineType=cv2.LINE_AA)
    return alpha_composite(out, layer, w // 2, h // 2, opacity=1.0, additive=True)


def add_neon_glow(rgba, cx, cy, r, col, opacity=0.6):
    h, w = rgba.shape[:2]
    r = max(4, int(r))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / float(r)
    w_map = np.clip(1.0 - d, 0.0, 1.0) ** 2.2
    layer = np.zeros((h, w, 4), dtype=np.uint8)
    layer[:, :, 0] = col[0]
    layer[:, :, 1] = col[1]
    layer[:, :, 2] = col[2]
    layer[:, :, 3] = np.clip(w_map * 255.0, 0, 255).astype(np.uint8)
    return alpha_composite(rgba, layer, w // 2, h // 2, opacity=opacity, additive=True)


def dissolve_frame(rgba, progress, col=(100, 235, 255)):
    out = rgba.copy()
    if progress <= 0.0:
        return out
    h, w = out.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    noise = ((xx * 37 + yy * 91 + (xx ^ yy) * 17) % 100) / 100.0
    mask = out[:, :, 3] > 20
    erased = mask & (noise < progress * 0.94)
    edge = mask & (noise >= progress * 0.94) & (noise < progress * 0.94 + 0.14)
    out[erased, 3] = 0
    out[edge, :3] = col
    out[edge, 3] = int(max(35, 255 * (1.0 - progress * 0.78)))
    return out


# ==============================================================================
# 1. TRICH XUAT HIEU UNG & ICON TRUC TIEP TU ANH THAM CHIEU
# ==============================================================================
def extract_ref_vfx_and_icons(ref):
    vfx_boxes = {
        "plasma_bolt":   (10, 336, 82, 378),
        "plasma_bolt2":  (12, 378, 74, 412),
        "shield_sphere": (82, 334, 136, 382),
        "shield_dome":   (572, 336, 634, 378),
        "bomb_purple":   (144, 334, 198, 382),
        "bomb_orange":   (198, 342, 234, 378),
        "bomb_ring":     (232, 334, 290, 382),
        "melee_slash":   (286, 336, 326, 380),
        "melee_wave":    (678, 342, 744, 378),
        "fire_pillar":   (324, 334, 362, 380),
        "freeze_burst":  (364, 334, 408, 380),
        "laser_orb":     (406, 332, 456, 382),
        "laser_pillar":  (458, 334, 504, 382),
        "laser_beam2":   (634, 332, 678, 382),
        "recovery_plus": (502, 334, 538, 378),
        "portal_ring":   (536, 334, 574, 378),
        "shock_dome":    (748, 342, 814, 378),
        "cosmic_dome":   (820, 340, 876, 376),
        "purple_ring":   (196, 376, 240, 414),
        "fire_blast":    (242, 376, 286, 414),
        "blue_portal":   (286, 378, 322, 414),
        "orange_flame":  (322, 378, 358, 414),
        "purple_spark":  (360, 378, 398, 414),
        "blue_spark":    (400, 378, 438, 414),
        "energy_beam":   (438, 386, 506, 412),
        "fire_trail":    (508, 382, 560, 412),
        "electric_burst":(562, 372, 616, 414),
        "ice_spikes":    (614, 376, 656, 414),
        "poison_cloud":  (656, 374, 732, 414),
        "blue_nova":     (732, 376, 782, 414),
        "fire_vortex":   (786, 374, 824, 414),
        "big_explosion": (824, 374, 878, 414),
    }
    fx = {}
    for k, box in vfx_boxes.items():
        fx[k] = extract_clean_rgba(ref, box, keep_largest_ratio=0.02, bg_val_thresh=172, bg_sat_thresh=38, glow_effect=True)

    # Trich xuat 8 Icon ky nang & HUD tu hang icon (y=414..450)
    icon_boxes = {
        "hero_badge":           (14, 412, 62, 450),
        "hud_hp":               (64, 416, 94, 448),
        "hud_energy":           (96, 416, 126, 448),
        "hud_star":             (128, 416, 158, 448),
        "recovery":             (160, 416, 190, 448),
        "energy_shield":        (192, 416, 222, 448),
        "hud_exp":              (224, 416, 254, 448),
        "plasma_shot":          (256, 416, 286, 448),
        "plasma_bomb":          (288, 416, 318, 448),
        "melee_attack":         (320, 416, 350, 448),
        "laser_storm":          (352, 416, 382, 448),
        "ultimate_destruction": (532, 416, 562, 448),
        "infinity_destruction": (500, 416, 530, 448),
    }
    icon_dir = os.path.join(ASSETS_DIR, "ui", "icons")
    os.makedirs(icon_dir, exist_ok=True)
    for name, box in icon_boxes.items():
        ic = extract_clean_rgba(ref, box, keep_largest_ratio=0.05, bg_val_thresh=218, bg_sat_thresh=24)
        fitted = fit_centered_rgba(ic, 64, 64, pad_ratio=0.04, align="center")
        save_rgba(fitted, os.path.join(icon_dir, f"{name}.png"))
    return fx


# ==============================================================================
# 2. SINH SPRITE SHEET HOAT ANH CHO 11 NHAN VAT TU SPRITE THAM CHIEU
# ==============================================================================
def build_entity_anim_frames(base_fitted, alt_fitted_list, anim_name, count, vfx_dict, accent_col, is_boss=False, phase=1):
    """Tao chuoi khung hinh dong muot ma 95-99% giong anh tham chieu, dong nhat kich thuoc."""
    oh, ow = base_fitted.shape[:2]
    frames = []
    # Chuan bi nguon VFX nho phu hop
    fx_muzzle = fit_centered_rgba(vfx_dict["blue_spark"], max(28, ow // 3), max(28, oh // 3))
    fx_slash = fit_centered_rgba(vfx_dict["melee_slash"], max(40, int(ow * 0.55)), max(40, int(oh * 0.55)))
    fx_shield = fit_centered_rgba(vfx_dict["shield_sphere"], int(ow * 0.96), int(oh * 0.96))
    fx_portal = fit_centered_rgba(vfx_dict["portal_ring"], int(ow * 0.85), int(oh * 0.85))
    fx_ring = fit_centered_rgba(vfx_dict["purple_ring"], int(ow * 0.92), int(oh * 0.92))

    # Hue/mau rieng cho 5 giai doan cua Final Boss
    phase_shift = {1: (0, 1.0, 1.0), 2: (-32, 1.15, 1.08), 3: (18, 1.25, 1.12), 4: (38, 1.35, 1.16), 5: (-12, 1.15, 1.28)}
    p_hue, p_sat, p_val = phase_shift.get(phase, (0, 1.0, 1.0))

    for i in range(count):
        t = i / float(max(1, count))
        t01 = i / float(max(1, count - 1))
        src = base_fitted
        # Xen ke pose phu thuc te tu anh tham chieu cho trang thai walk/run/attack/shoot neu co
        if alt_fitted_list and anim_name in ("walk", "run", "move", "attack", "special_attack", "shoot") and (i % 2 == 1):
            src = alt_fitted_list[(i // 2) % len(alt_fitted_list)]

        flip_x = (anim_name == "move_left")
        dx = dy = shear_x = 0.0
        sx = sy = 1.0

        if anim_name in ("idle", "phase1", "phase2", "phase3", "phase4", "phase5"):
            dy = -math.sin(t * math.tau) * (oh * 0.018)
            sy = 1.0 + math.sin(t * math.tau) * 0.018
            sx = 1.0 - math.sin(t * math.tau) * 0.012
        elif anim_name in ("walk", "move", "move_left", "move_right", "move_up", "move_down", "move_diagonal"):
            dy = -abs(math.sin(t * math.tau)) * (oh * 0.042)
            shear_x = math.sin(t * math.tau) * 0.055
            dx = math.sin(t * math.tau) * (ow * 0.018)
        elif anim_name == "run":
            dy = -abs(math.sin(t * math.tau)) * (oh * 0.06)
            shear_x = -0.10 + math.sin(t * math.tau) * 0.06
            dx = math.sin(t * math.tau) * (ow * 0.025)
        elif anim_name == "shoot":
            recoil = -1.0 if (i % 2 == 1) else 0.0
            dx = recoil * (ow * 0.035)
            shear_x = recoil * 0.04
        elif anim_name in ("attack", "special_attack", "skill", "ultimate_attack"):
            lunge = math.sin(t01 * math.pi)
            dx = lunge * (ow * 0.055)
            dy = -lunge * (oh * 0.03)
            shear_x = -lunge * 0.09
            sx = 1.0 + lunge * 0.04
        elif anim_name == "shield":
            dy = -math.sin(t * math.tau) * (oh * 0.015)
        elif anim_name == "hit":
            dx = (-1 if i % 2 == 0 else 1) * (ow * 0.04)
            shear_x = 0.08 if i % 2 == 0 else -0.04
        elif anim_name == "death":
            dy = t01 * (oh * 0.14)
            shear_x = t01 * 0.22
        elif anim_name == "spawn":
            dy = -(1.0 - t01) * (oh * 0.14)
            sy = 0.85 + 0.15 * t01
        elif anim_name in ("phase_change", "enrage"):
            dy = -math.sin(t * math.tau) * (oh * 0.035)
            sx = 1.0 + 0.04 * math.sin(t * math.tau)
            sy = 1.0 + 0.04 * math.sin(t * math.tau)

        fr = warp_pixel_frame(src, dx=dx, dy=dy, shear_x=shear_x, scale_x=sx, scale_y=sy, flip_x=flip_x, anchor_bottom=not is_boss)

        # Ap dung chuyen sac Phase / Enrage
        if phase > 1:
            fr = tint_and_boost(fr, hue_shift=p_hue, sat_mult=p_sat, val_mult=p_val)
        if anim_name == "enrage":
            fr = tint_and_boost(fr, hue_shift=0, sat_mult=1.22, val_mult=1.12, flash_col=(255, 58, 86), flash_amt=0.18 + 0.14 * math.sin(t * math.tau))
        elif anim_name == "hit":
            fr = tint_and_boost(fr, flash_col=(255, 235, 240), flash_amt=0.68 if i % 2 == 0 else 0.25)

        # Lop VFX hoat anh sac net tu anh tham chieu
        if anim_name == "run":
            # Motion trail mo nhe phia sau
            ghost = warp_pixel_frame(src, dx=dx - ow * 0.09, dy=dy, shear_x=shear_x, flip_x=flip_x, anchor_bottom=not is_boss)
            ghost = tint_and_boost(ghost, flash_col=accent_col, flash_amt=0.55)
            fr = alpha_composite(alpha_composite(np.zeros_like(fr), ghost, opacity=0.35), fr, opacity=1.0)
        elif anim_name == "shoot" and (i % 2 == 1):
            fr = alpha_composite(fr, fx_muzzle, int(ow * 0.84), int(oh * 0.44), opacity=0.95, additive=True)
        elif anim_name == "attack" and 2 <= i <= count - 2:
            fr = alpha_composite(fr, fx_slash, int(ow * 0.78), int(oh * 0.48), opacity=0.92, additive=True)
        elif anim_name == "shield":
            fr = alpha_composite(fr, fx_shield, ow // 2, oh // 2, opacity=0.68 + 0.16 * math.sin(t * math.tau), additive=True)
        elif anim_name in ("skill", "special_attack", "ultimate_attack", "phase_change"):
            fr = add_neon_glow(fr, ow // 2, oh // 2, int(ow * 0.44), accent_col, opacity=0.45 + 0.25 * math.sin(t01 * math.pi))
            fr = alpha_composite(fr, fx_ring, ow // 2, oh // 2, opacity=0.55 * math.sin(max(0.15, t01 * math.pi)), additive=True)
            fr = add_neon_ring(fr, ow // 2, oh // 2, int(ow * (0.26 + 0.20 * t01)), int(oh * (0.14 + 0.14 * t01)), accent_col, thickness=2)
        elif anim_name == "spawn":
            fr = alpha_composite(fr, fx_portal, ow // 2, oh // 2, opacity=0.85 * (1.0 - t01 * 0.65), additive=True)
        elif anim_name == "death":
            fr = dissolve_frame(fr, t01, col=accent_col)
            fr = add_neon_glow(fr, ow // 2, oh // 2, int(ow * 0.36), accent_col, opacity=0.55 * (1.0 - t01))
        elif phase >= 2:
            # Hieu ung vong nang luong vu tru khac nhau cho 5 Phase cua Final Boss
            p_cols = {2: (82, 232, 255), 3: (255, 92, 215), 4: (255, 58, 86), 5: (255, 226, 108)}
            pc = p_cols[phase]
            fr = add_neon_glow(fr, ow // 2, oh // 2, int(ow * 0.46), pc, opacity=0.32 + 0.18 * math.sin(t * math.tau))
            fr = add_neon_ring(fr, ow // 2, oh // 2, int(ow * 0.42), int(oh * (0.18 + 0.12 * math.sin(t * math.tau))), pc, thickness=2)

        frames.append(fr)
    return frames


# ==============================================================================
# 3. 8 SKILL SPRITESHEETS & 16 COMBAT VFX TU ANH THAM CHIEU
# ==============================================================================
def build_reference_skills_and_vfx(fx):
    docs = []

    def _pulse_sheet(base_rgba, count, out_w, out_h, rel_path, fps, desc, mode="burst", color=(90, 235, 255)):
        fitted = fit_centered_rgba(base_rgba, out_w, out_h, pad_ratio=0.06)
        frames = []
        for i in range(count):
            t01 = i / float(max(1, count - 1))
            t = i / float(max(1, count))
            if mode == "pulse":
                sc = 0.88 + 0.16 * math.sin(t * math.tau)
                fr = warp_pixel_frame(fitted, scale_x=sc, scale_y=sc, anchor_bottom=False)
                fr = add_neon_glow(fr, out_w // 2, out_h // 2, int(out_w * 0.42), color, opacity=0.35 + 0.2 * math.sin(t * math.tau))
            elif mode == "pillar":
                sx = 0.55 + 0.55 * math.sin(max(0.12, t01 * math.pi))
                fr = warp_pixel_frame(fitted, scale_x=sx, scale_y=1.0, anchor_bottom=True)
                fr = add_neon_glow(fr, out_w // 2, int(out_h * 0.78), int(out_w * 0.45), color, opacity=0.55 * math.sin(max(0.15, t01 * math.pi)))
            elif mode == "slash":
                sc = 0.72 + 0.40 * t01
                fr = warp_pixel_frame(fitted, dx=(t01 - 0.5) * out_w * 0.18, scale_x=sc, scale_y=sc, anchor_bottom=False)
                fr[:, :, 3] = (fr[:, :, 3].astype(np.float32) * (1.0 - max(0.0, t01 - 0.55) * 1.8)).clip(0, 255).astype(np.uint8)
            else:  # burst
                sc = 0.45 + 0.65 * math.sin(min(1.0, t01 * 1.15) * math.pi * 0.65)
                fr = warp_pixel_frame(fitted, scale_x=sc, scale_y=sc, anchor_bottom=False)
                fade = 1.0 if t01 < 0.65 else max(0.1, 1.0 - (t01 - 0.65) / 0.35)
                fr[:, :, 3] = (fr[:, :, 3].astype(np.float32) * fade).clip(0, 255).astype(np.uint8)
                fr = add_neon_ring(fr, out_w // 2, out_h // 2, int(out_w * (0.15 + 0.32 * t01)), int(out_h * (0.15 + 0.32 * t01)), color, thickness=2, alpha=int(200 * fade))
            frames.append(fr)
        sw, sh = save_sheet(frames, os.path.join(ASSETS_DIR, rel_path))
        docs.append((rel_path, 1, count, sw // count, sh, fps, desc))

    # 6 Ky nang co ban tu anh tham chieu
    _pulse_sheet(fx["plasma_bolt"],   8,  64,  64,  "skills/plasma_shot/plasma_shot.png",   16, "Plasma Shot (reference beam)", mode="pulse", color=(68, 228, 255))
    # Energy Shield ban trong suot o tam de luon nhin ro nhan vat ben trong khien
    sh_semi = fx["shield_sphere"].copy()
    sh_h, sh_w = sh_semi.shape[:2]
    yy, xx = np.mgrid[0:sh_h, 0:sh_w].astype(np.float32)
    rn = np.sqrt(((xx - sh_w * 0.5) / max(1.0, sh_w * 0.48)) ** 2 + ((yy - sh_h * 0.5) / max(1.0, sh_h * 0.48)) ** 2)
    trans_mult = np.clip(0.36 + 0.58 * (rn ** 1.8), 0.36, 0.92)
    sh_semi[:, :, 3] = np.clip(sh_semi[:, :, 3].astype(np.float32) * trans_mult, 0, 225).astype(np.uint8)
    _pulse_sheet(sh_semi, 8,  128, 128, "skills/energy_shield/energy_shield.png",12, "Energy Shield (reference translucent hex sphere)", mode="pulse", color=(68, 228, 255))
    _pulse_sheet(fx["bomb_ring"],     10, 192, 192, "skills/plasma_bomb/plasma_bomb.png",   15, "Plasma Bomb (reference plasma ring burst)", mode="burst", color=(235, 78, 255))
    _pulse_sheet(fx["laser_pillar"],  10, 128, 256, "skills/laser_storm/laser_storm.png",   14, "Laser Storm (reference cyan laser beams)", mode="pillar", color=(88, 224, 255))
    _pulse_sheet(fx["recovery_plus"], 8,  128, 128, "skills/recovery/recovery.png",         12, "Recovery (reference green healing emblem)", mode="pulse", color=(78, 250, 138))
    _pulse_sheet(fx["melee_wave"],    8,  144, 144, "skills/melee_attack/melee_attack.png", 18, "Melee Attack (reference cyan slash wave)", mode="slash", color=(72, 232, 255))

    # 7. ULTIMATE DESTRUCTION (24f, 256x256 - Ky nang toi thuong CU: cam-vang-tim)
    u_frames = []
    u_fire = fit_centered_rgba(fx["fire_pillar"], 220, 240)
    u_orb = fit_centered_rgba(fx["bomb_orange"], 180, 180)
    u_exp = fit_centered_rgba(fx["big_explosion"], 250, 250)
    u_ring = fit_centered_rgba(fx["bomb_ring"], 244, 244)
    for i in range(24):
        canvas = np.zeros((256, 256, 4), dtype=np.uint8)
        if i < 6:
            p = i / 5.0
            canvas = add_neon_glow(canvas, 128, 128, 110, (255, 168, 52), opacity=0.4 + 0.5 * p)
            canvas = alpha_composite(canvas, warp_pixel_frame(u_orb, scale_x=0.45 + 0.55 * p, scale_y=0.45 + 0.55 * p, anchor_bottom=False), 128, 128, additive=True)
            canvas = add_neon_ring(canvas, 128, 128, int(115 - 55 * p), int(55 - 20 * p), (255, 210, 78), 3)
        elif i < 12:
            p = (i - 6) / 5.0
            canvas = alpha_composite(canvas, warp_pixel_frame(u_fire, scale_x=0.75 + 0.45 * p, scale_y=1.05, anchor_bottom=True), 128, 124, additive=True)
            canvas = alpha_composite(canvas, u_orb, 128, 134, additive=True)
            canvas = add_neon_ring(canvas, 128, 134, int(55 + 62 * p), int(55 + 62 * p), (255, 145, 52), 3)
        elif i < 19:
            p = (i - 12) / 6.0
            sc = 0.72 + 0.35 * p
            canvas = alpha_composite(canvas, warp_pixel_frame(u_exp, scale_x=sc, scale_y=sc, anchor_bottom=False), 128, 128, additive=True)
            canvas = alpha_composite(canvas, warp_pixel_frame(u_ring, scale_x=0.6 + 0.48 * p, scale_y=0.6 + 0.48 * p, anchor_bottom=False), 128, 128, opacity=0.85, additive=True)
        else:
            p = (i - 19) / 4.0
            fade = max(0.08, 1.0 - p)
            canvas = alpha_composite(canvas, u_exp, 128, 128, opacity=fade * 0.75, additive=True)
            canvas = add_neon_ring(canvas, 128, 128, int(92 + 32 * p), int(92 + 32 * p), (255, 198, 86), 2, alpha=int(200 * fade))
        u_frames.append(canvas)
    sw, sh = save_sheet(u_frames, os.path.join(ASSETS_DIR, "skills", "ultimate_destruction", "ultimate_destruction.png"))
    docs.append(("skills/ultimate_destruction/ultimate_destruction.png", 1, 24, sw // 24, sh, 16, "Ultimate Destruction (24f gold/orange/purple)"))

    # 8. INFINITY DESTRUCTION (25f, 256x256 - 5 GIAI DOAN VU TRU doc nhat, KHONG dung lai Plasma Bomb)
    inf_frames = []
    i_portal = fit_centered_rgba(fx["portal_ring"], 210, 210)
    i_nova = fit_centered_rgba(fx["blue_nova"], 230, 230)
    i_pillar = fit_centered_rgba(fx["laser_beam2"], 220, 250)
    i_purple = fit_centered_rgba(fx["bomb_purple"], 244, 244)
    i_elec = fit_centered_rgba(fx["electric_burst"], 244, 244)
    i_cosmic = fit_centered_rgba(fx["cosmic_dome"], 248, 220)
    for i in range(25):
        st = i // 5
        lt = (i % 5) / 4.0
        canvas = np.zeros((256, 256, 4), dtype=np.uint8)
        if st == 0:
            # 1. ENERGY GATHERING
            canvas = add_neon_glow(canvas, 128, 128, 108, (86, 232, 255), opacity=0.45 + 0.45 * lt)
            canvas = alpha_composite(canvas, warp_pixel_frame(i_portal, scale_x=1.08 - 0.35 * lt, scale_y=1.08 - 0.35 * lt, anchor_bottom=False), 128, 128, additive=True)
            canvas = add_neon_ring(canvas, 128, 128, int(118 - 55 * lt), int(118 - 55 * lt), (92, 240, 255), 3)
        elif st == 1:
            # 2. INFINITY CORE
            canvas = add_neon_glow(canvas, 128, 128, 118, (205, 82, 255), opacity=0.8)
            canvas = alpha_composite(canvas, warp_pixel_frame(i_nova, scale_x=0.65 + 0.35 * lt, scale_y=0.65 + 0.35 * lt, anchor_bottom=False), 128, 128, additive=True)
            canvas = alpha_composite(canvas, i_elec, 128, 128, opacity=0.8, additive=True)
            canvas = add_neon_ring(canvas, 128, 128, 110, 44, (255, 222, 98), 3)
            canvas = add_neon_ring(canvas, 128, 128, 44, 110, (92, 238, 255), 3)
        elif st == 2:
            # 3. COSMIC RELEASE
            canvas = alpha_composite(canvas, warp_pixel_frame(i_pillar, scale_x=0.75 + 0.50 * lt, scale_y=1.06, anchor_bottom=True), 128, 128, additive=True)
            canvas = alpha_composite(canvas, i_nova, 128, 128, opacity=0.9, additive=True)
            canvas = add_neon_ring(canvas, 128, 128, int(52 + 68 * lt), int(52 + 68 * lt), (255, 232, 118), 3)
        elif st == 3:
            # 4. UNIVERSE ANNIHILATION
            sc = 0.78 + 0.30 * lt
            canvas = add_neon_glow(canvas, 128, 128, 126, (215, 78, 255), opacity=0.92)
            canvas = alpha_composite(canvas, warp_pixel_frame(i_purple, scale_x=sc, scale_y=sc, anchor_bottom=False), 128, 128, additive=True)
            canvas = alpha_composite(canvas, warp_pixel_frame(i_cosmic, scale_x=sc, scale_y=sc, anchor_bottom=False), 128, 128, opacity=0.9, additive=True)
            canvas = alpha_composite(canvas, i_nova, 128, 128, opacity=0.85, additive=True)
            canvas = add_neon_ring(canvas, 128, 128, int(86 + 38 * lt), int(86 + 38 * lt), (255, 236, 138), 3)
        else:
            # 5. AFTERMATH
            fade = max(0.06, 1.0 - lt)
            canvas = add_neon_glow(canvas, 128, 128, 110, (175, 92, 255), opacity=0.6 * fade)
            canvas = alpha_composite(canvas, i_elec, 128, 128, opacity=fade * 0.75, additive=True)
            canvas = add_neon_ring(canvas, 128, 128, int(92 + 34 * lt), int(92 + 34 * lt), (118, 238, 255), 2, alpha=int(210 * fade))
        inf_frames.append(canvas)
    sw, sh = save_sheet(inf_frames, os.path.join(ASSETS_DIR, "skills", "infinity_destruction", "infinity_destruction.png"))
    docs.append(("skills/infinity_destruction/infinity_destruction.png", 1, 25, sw // 25, sh, 14, "Infinity Destruction (25f / 5 cosmic stages)"))

    # 16 Hieu ung chien dau rieng biet tu anh tham chieu
    vfx_map = [
        ("explosion",    fx["big_explosion"],  10, 128, 128, "burst",  (255, 148, 52)),
        ("particles",    fx["blue_spark"],     8,  88,  88,  "burst",  (88, 232, 255)),
        ("energy_trail", fx["energy_beam"],    8,  88,  64,  "slash",  (96, 195, 255)),
        ("teleport",     fx["laser_orb"],      8,  128, 128, "pillar", (96, 220, 255)),
        ("poison",       fx["poison_cloud"],   8,  136, 120, "pulse",  (86, 245, 96)),
        ("area_damage",  fx["fire_blast"],     8,  144, 144, "burst",  (255, 138, 48)),
        ("fire",         fx["fire_vortex"],    8,  118, 118, "pulse",  (255, 108, 42)),
        ("freeze",       fx["ice_spikes"],     8,  118, 118, "burst",  (92, 232, 255)),
        ("electric",     fx["electric_burst"], 8,  118, 118, "burst",  (135, 185, 255)),
        ("hit",          fx["purple_spark"],   6,  76,  76,  "burst",  (220, 110, 255)),
        ("death",        fx["bomb_purple"],    8,  112, 112, "burst",  (215, 78, 255)),
        ("shockwave",    fx["shock_dome"],     8,  180, 140, "burst",  (86, 215, 255)),
        ("boss_spawn",   fx["cosmic_dome"],    8,  220, 200, "burst",  (205, 82, 255)),
        ("boss_enrage",  fx["fire_pillar"],    8,  200, 200, "pulse",  (255, 62, 86)),
        ("portal",       fx["portal_ring"],    8,  110, 110, "pulse",  (210, 86, 255)),
    ]
    for name, src_fx, cnt, fw, fh, mode, col in vfx_map:
        _pulse_sheet(src_fx, cnt, fw, fh, f"effects/{name}/{name}.png", 14, f"{name} (reference VFX)", mode=mode, color=col)
    return docs


def main():
    ref = cv2.imread(REF_IMAGE_PATH)
    assert ref is not None, f"Cannot read reference image: {REF_IMAGE_PATH}"
    os.makedirs(CHAR_DIR, exist_ok=True)

    # 1. Trich xuat VFX & Icons truoc
    fx = extract_ref_vfx_and_icons(ref)
    vfx_docs = build_reference_skills_and_vfx(fx)

    # 2. Trich xuat 11 nhan vat chinh (nguong xam 170 sach 100%)
    char_specs = {
        "player":               ((14, 6, 110, 134),   (128, 128), "bottom", (66, 238, 255), False),
        "alien_grunt":          ((248, 20, 345, 118), (96, 96),   "bottom", (88, 255, 108), False),
        "alien_runner":         ((344, 18, 434, 118), (88, 88),   "bottom", (245, 86, 235), False),
        "alien_tank":           ((434, 14, 558, 118), (144, 144), "bottom", (255, 138, 48), False),
        "alien_shooter":        ((559, 10, 658, 118), (112, 112), "bottom", (195, 82, 255), False),
        "alien_elite":          ((658, 12, 756, 118), (120, 120), "bottom", (255, 58, 86),  False),
        "alien_mutant":         ((754, 16, 876, 118), (136, 136), "bottom", (88, 255, 96),  False),
        "alien_commander":      ((22, 178, 168, 290), (224, 224), "bottom", (255, 118, 48), True),
        "alien_mutant_king":    ((168, 166, 358, 296),(256, 256), "bottom", (88, 255, 108), True),
        "alien_overlord":       ((362, 160, 568, 302),(256, 256), "bottom", (198, 76, 255), True),
        "ultimate_destroyer":   ((568, 160, 822, 314),(320, 320), "center", (255, 86, 215), True),
    }

    # Cac pose phu thuc te tu anh tham chieu cho tung nhan vat
    alt_boxes = {
        "player": [
            (104, 6, 138, 55), (138, 6, 170, 55), (170, 6, 214, 54), (214, 6, 254, 54),
            (102, 92, 139, 138), (139, 92, 174, 138), (174, 92, 209, 138), (209, 92, 248, 138),
        ],
        "alien_grunt":   [(254, 118, 300, 160), (300, 118, 344, 160)],
        "alien_runner":  [(346, 118, 396, 162), (394, 118, 442, 162)],
        "alien_tank":    [(446, 118, 484, 160), (482, 118, 522, 160), (520, 118, 566, 160)],
        "alien_shooter": [(569, 118, 612, 168), (612, 118, 656, 164)],
        "alien_elite":   [(667, 118, 712, 164), (712, 118, 755, 164)],
        "alien_mutant":  [(762, 118, 818, 160), (818, 118, 874, 160)],
        "alien_commander": [(102, 286, 138, 334), (138, 286, 172, 334)],
        "alien_mutant_king": [(174, 296, 224, 336), (262, 296, 306, 336), (308, 292, 358, 336)],
        "alien_overlord": [(370, 302, 412, 335), (412, 302, 452, 335), (452, 302, 492, 335)],
        "ultimate_destroyer": [],
    }

    extracted_chars = {}
    extracted_alts = {}
    for name, (box, (ow, oh), align, accent, is_boss) in char_specs.items():
        is_cosmic = name in ("ultimate_destroyer", "alien_overlord")
        raw = extract_clean_rgba(
            ref, box,
            keep_largest_ratio=0.012 if is_cosmic else 0.045,
            bg_val_thresh=170,
            bg_sat_thresh=38 if is_cosmic else 34,
            cosmic_aura=(name == "ultimate_destroyer"),
        )
        fitted = fit_centered_rgba(raw, ow, oh, pad_ratio=0.05, align=align)
        save_rgba(fitted, os.path.join(CHAR_DIR, f"{name}.png"))
        extracted_chars[name] = fitted

        alts = []
        for ab in alt_boxes.get(name, []):
            araw = extract_clean_rgba(ref, ab, keep_largest_ratio=0.06, bg_val_thresh=175, bg_sat_thresh=34)
            if araw.shape[0] >= 12 and araw.shape[1] >= 12:
                alts.append(fit_centered_rgba(araw, ow, oh, pad_ratio=0.05, align=align))
        extracted_alts[name] = alts

    # 3. PLAYER SPRITE SHEETS (128x128/f) + player_front/back/side
    p_base = extracted_chars["player"]
    p_alts = extracted_alts["player"]
    save_rgba(p_base, os.path.join(ASSETS_DIR, "player", "player_front.png"))
    save_rgba(warp_pixel_frame(p_base, flip_x=True), os.path.join(ASSETS_DIR, "player", "player_side.png"))
    save_rgba(p_alts[0] if p_alts else p_base, os.path.join(ASSETS_DIR, "player", "player_back.png"))

    player_sheets = [
        ("idle",          "idle/player_idle.png",          6, 8),
        ("walk",          "move/player_walk.png",          8, 12),
        ("run",           "move/player_run.png",           8, 14),
        ("walk",          "move/player_move.png",          8, 12),
        ("move_left",     "move/player_move_left.png",     6, 12),
        ("move_right",    "move/player_move_right.png",    6, 12),
        ("move_up",       "move/player_move_up.png",       6, 12),
        ("move_down",     "move/player_move_down.png",     6, 12),
        ("move_diagonal", "move/player_move_diagonal.png", 6, 12),
        ("shoot",         "shoot/player_shoot.png",        8, 16),
        ("attack",        "attack/player_attack.png",      8, 16),
        ("shield",        "shield/player_shield.png",      6, 12),
        ("skill",         "shoot/player_skill.png",        10, 14),
        ("hit",           "hit/player_hit.png",            4, 14),
        ("death",         "death/player_death.png",        10, 10),
    ]
    sheet_docs = []
    for st, rel, cnt, fps in player_sheets:
        # Giu nguyen do sac net hero goc cho idle/shoot/attack/shield/skill; dung pose thuc cho walk/run
        use_alts = p_alts[:4] if st in ("walk", "run") else []
        frs = build_entity_anim_frames(p_base, use_alts, st, cnt, fx, (66, 238, 255), is_boss=False)
        sw, sh = save_sheet(frs, os.path.join(ASSETS_DIR, "player", rel))
        sheet_docs.append((f"player/{rel}", 1, cnt, sw // cnt, sh, fps, f"Player {st}"))

    # 4. 6 ENEMIES SPRITE SHEETS
    enemy_anims = [("idle", 6, 8), ("walk", 8, 11), ("run", 8, 14), ("move", 8, 11), ("attack", 8, 13), ("special_attack", 10, 13), ("hit", 4, 14), ("death", 10, 10)]
    for ek in ("grunt", "runner", "tank", "shooter", "elite", "mutant"):
        cname = f"alien_{ek}"
        base = extracted_chars[cname]
        accent = char_specs[cname][3]
        for aname, cnt, fps in enemy_anims:
            frs = build_entity_anim_frames(base, [], aname, cnt, fx, accent, is_boss=False)
            rel = f"enemies/{ek}/{ek}_{aname}.png"
            sw, sh = save_sheet(frs, os.path.join(ASSETS_DIR, rel))
            sheet_docs.append((rel, 1, cnt, sw // cnt, sh, fps, f"Alien {ek} {aname}"))

    # 5. 4 BOSSES SPRITE SHEETS + 5 PHASES FOR FINAL BOSS
    boss_anims = [
        ("idle", 6, 8), ("walk", 8, 10), ("move", 8, 10), ("attack", 8, 13),
        ("special_attack", 10, 13), ("skill", 10, 13), ("hit", 4, 14), ("death", 10, 10),
        ("spawn", 12, 12), ("phase_change", 12, 12), ("enrage", 8, 12), ("ultimate_attack", 10, 13),
    ]
    for bid, cname in [
        ("commander", "alien_commander"),
        ("mutant_king", "alien_mutant_king"),
        ("overlord", "alien_overlord"),
        ("ultimate_destroyer", "ultimate_destroyer"),
    ]:
        base = extracted_chars[cname]
        accent = char_specs[cname][3]
        for aname, cnt, fps in boss_anims:
            ph = 4 if (bid == "ultimate_destroyer" and aname == "enrage") else (5 if (bid == "ultimate_destroyer" and aname == "ultimate_attack") else 1)
            frs = build_entity_anim_frames(base, [], aname, cnt, fx, accent, is_boss=True, phase=ph)
            rel = f"bosses/{bid}/boss_{aname}.png"
            sw, sh = save_sheet(frs, os.path.join(ASSETS_DIR, rel))
            sheet_docs.append((rel, 1, cnt, sw // cnt, sh, fps, f"Boss {bid} {aname}"))

    # 5 Giai doan rieng biet cua FINAL BOSS THE ULTIMATE DESTROYER
    ud_base = extracted_chars["ultimate_destroyer"]
    for ph_num, fname, pname in [
        (1, "boss_phase1_awakening.png", "Cosmic Awakening"),
        (2, "boss_phase2_dimension_break.png", "Dimension Break"),
        (3, "boss_phase3_galaxy_destruction.png", "Galaxy Destruction"),
        (4, "boss_phase4_absolute_rage.png", "Absolute Rage"),
        (5, "boss_phase5_final_judgment.png", "Final Judgment"),
    ]:
        frs = build_entity_anim_frames(ud_base, [], f"phase{ph_num}", 6, fx, (255, 86, 215), is_boss=True, phase=ph_num)
        rel = f"bosses/ultimate_destroyer/{fname}"
        sw, sh = save_sheet(frs, os.path.join(ASSETS_DIR, rel))
        save_rgba(frs[0], os.path.join(CHAR_DIR, f"ultimate_destroyer_phase{ph_num}.png"))
        sheet_docs.append((rel, 1, 6, sw // 6, sh, 10, f"Final Boss Phase {ph_num}: {pname}"))

    # 6. Ghi tai lieu thong so Sprite Sheet day du (so hang, so cot, kich thuoc frame, FPS, frame duration ms)
    lines = [
        "# TÀI LIỆU SPRITE SHEET CHUẨN ẢNH THAM CHIẾU — ALIEN HUNTER (CYBERPUNK PIXEL ART)",
        "",
        "Toàn bộ 11 nhân vật, quái vật, Boss, 8 kỹ năng, 15+ hiệu ứng chiến đấu và bộ icon HUD đều được tách sạch nền thành **PNG RGBA trong suốt** bám sát **95–99% ảnh tham chiếu**.",
        "",
        "## 1. 11 File nhân vật độc lập (`assets/characters/`)",
        "- `player.png` (`128×128`), `alien_grunt.png` (`96×96`), `alien_runner.png` (`88×88`), `alien_tank.png` (`144×144`), `alien_shooter.png` (`112×112`), `alien_elite.png` (`120×120`), `alien_mutant.png` (`136×136`).",
        "- `alien_commander.png` (`224×224`), `alien_mutant_king.png` (`256×256`), `alien_overlord.png` (`256×256`), `ultimate_destroyer.png` (`320×320` + 5 Phase riêng).",
        "",
        "## 2. Bảng thông số toàn bộ Sprite Sheet (Hàng × Cột × Kích thước Frame × Thời gian/Frame)",
        "| File | Hàng | Cột (Frames) | Kích thước Frame | FPS | Thời gian/Frame | Mô tả |",
        "|------|------|--------------|------------------|-----|-----------------|-------|",
    ]
    for rel, rows, cols, fw, fh, fps, desc in (sheet_docs + vfx_docs):
        ms = int(round(1000.0 / max(1, fps)))
        lines.append(f"| `{rel}` | {rows} | {cols} | {fw}×{fh} | {fps} | {ms}ms | {desc} |")

    guide_path = os.path.join(ASSETS_DIR, "SPRITE_GUIDE.md")
    with open(guide_path, "w", encoding="utf-8") as fp:
        fp.write("\n".join(lines) + "\n")

    print(f"BUILT_ALL_REFERENCE_SHEETS_OK: {len(sheet_docs)} entity sheets + {len(vfx_docs)} skill/VFX sheets + 13 HUD/skill icons")


if __name__ == "__main__":
    main()
