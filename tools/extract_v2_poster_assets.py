"""
Tach va chuan hoa toan bo tai nguyen tu anh tham chieu (968x637):
C:/Users/Admin/.gemini/antigravity/brain/e8af4b44-2312-49cd-98f8-609e33b39a17/.user_uploaded/media_1797063186344_04b92187.jpg
- Nhan vat chinh Alien Hunter giap Trang-Xanh + Ba lo nang luong (idle, run, shoot, dodge, up, hit, death)
- 3 loai quai vat: Quai Thuong (alien_grunt), Quai Bay (alien_runner), Quai Manh (alien_tank)
- 8 vat pham nhiem vu & 8 hieu ung / moi truong
"""

import math
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
POSTER_PATH = r"C:\Users\Admin\.gemini\antigravity\brain\e8af4b44-2312-49cd-98f8-609e33b39a17/.user_uploaded/media_1797063186344_04b92187.jpg"


def _ensure(path):
    os.makedirs(path, exist_ok=True)
    return path


def _remove_dark_bg(rgb_crop, margin=4, min_luma_keep=38):
    """Tach nen vu tru toi bang GrabCut + giu vung sang neon, tra ve PIL RGBA da crop sat."""
    h, w = rgb_crop.shape[:2]
    bgr = cv2.cvtColor(rgb_crop, cv2.COLOR_RGB2BGR)
    mask = np.zeros((h, w), dtype=np.uint8)
    m = max(2, min(margin, min(h, w) // 6))
    rect = (m, m, max(4, w - m * 2), max(4, h - m * 2))
    bgd = np.zeros((1, 65), np.float64)
    fgd = np.zeros((1, 65), np.float64)
    try:
        cv2.grabCut(bgr, mask, rect, bgd, fgd, 5, cv2.GC_INIT_WITH_RECT)
    except Exception:
        mask[:, :] = cv2.GC_PR_FGD

    fg = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    # Loai bo cac cham sao nho o nen toi xa tam
    n_fg, lbl, stats, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
    if n_fg > 1:
        areas = stats[1:, cv2.CC_STAT_AREA]
        max_a = int(np.max(areas)) if len(areas) else 0
        keep = np.zeros_like(fg)
        for idx in range(1, n_fg):
            if stats[idx, cv2.CC_STAT_AREA] >= max(40, int(max_a * 0.05)):
                keep[lbl == idx] = 255
        if np.any(keep):
            fg = keep

    # Lam min bien va giu do net
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8), iterations=1)
    # Giam vien toi con sot lai o ria
    luma = 0.299 * rgb_crop[:, :, 0] + 0.587 * rgb_crop[:, :, 1] + 0.114 * rgb_crop[:, :, 2]
    edge_band = cv2.dilate(fg, np.ones((3, 3), np.uint8)) - cv2.erode(fg, np.ones((3, 3), np.uint8))
    fg[(edge_band > 0) & (luma < min_luma_keep)] = 0

    alpha = cv2.GaussianBlur(fg, (3, 3), 0.5)
    alpha = np.where(fg > 0, np.maximum(alpha, 240), np.where(alpha > 125, alpha, 0)).astype(np.uint8)
    rgba = np.dstack([rgb_crop, alpha])
    pil = Image.fromarray(rgba, mode="RGBA")
    bb = pil.getbbox()
    return pil.crop(bb) if bb else pil


def _fit_bottom_center(pil_img, canvas_size, pad_x=8, pad_top=8, pad_bottom=8):
    """Chuan hoa kich thuoc & can thang day chan giua cac frame."""
    cw, ch = canvas_size
    max_w = cw - pad_x * 2
    max_h = ch - pad_top - pad_bottom
    sw, sh = pil_img.size
    if sw <= 0 or sh <= 0:
        return Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    ratio = min(max_w / sw, max_h / sh)
    nw, nh = max(1, int(round(sw * ratio))), max(1, int(round(sh * ratio)))
    rs = pil_img.resize((nw, nh), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    out.paste(rs, ((cw - nw) // 2, ch - pad_bottom - nh), rs)
    return out


def _fit_center(pil_img, canvas_size, pad=6):
    cw, ch = canvas_size
    max_w, max_h = cw - pad * 2, ch - pad * 2
    sw, sh = pil_img.size
    if sw <= 0 or sh <= 0:
        return Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    ratio = min(max_w / sw, max_h / sh)
    nw, nh = max(1, int(round(sw * ratio))), max(1, int(round(sh * ratio)))
    rs = pil_img.resize((nw, nh), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    out.paste(rs, ((cw - nw) // 2, (ch - nh) // 2), rs)
    return out


def _tint(img, rgb, strength=0.45):
    arr = np.array(img, dtype=np.float32)
    a = arr[:, :, 3:4]
    blended = arr[:, :, :3] * (1.0 - strength) + np.array(rgb, dtype=np.float32)[None, None, :] * strength
    return Image.fromarray(np.concatenate([np.clip(blended, 0, 255), a], axis=2).astype(np.uint8), mode="RGBA")


def _save_sheet(frames, path):
    if not frames:
        return
    fw, fh = frames[0].size
    sheet = Image.new("RGBA", (fw * len(frames), fh), (0, 0, 0, 0))
    for i, fr in enumerate(frames):
        sheet.paste(fr, (i * fw, 0), fr)
    _ensure(os.path.dirname(path))
    sheet.save(path)


def _build_anim_from_poses(poses, canvas_size, count=6, mode="cycle", bottom_align=True):
    fit_fn = _fit_bottom_center if bottom_align else _fit_center
    base_list = [fit_fn(p, canvas_size) for p in poses]
    cw, ch = canvas_size
    frames = []
    for i in range(count):
        src = base_list[i % len(base_list)]
        phase = i / max(1, count)
        if mode == "idle":
            dy = int(round(math.sin(phase * math.tau) * 2.0))
            fr = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
            fr.paste(src, (0, dy), src)
        elif mode == "run":
            dy = -int(round(abs(math.sin(phase * math.tau)) * 4.0))
            ang = math.sin(phase * math.tau) * 3.5
            rot = src.rotate(ang, resample=Image.Resampling.BICUBIC, expand=False)
            fr = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
            fr.paste(rot, (0, dy), rot)
        elif mode == "shoot":
            dx = -3 if i % 2 == 1 else 1
            fr = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
            fr.paste(src, (dx, 0), src)
        elif mode == "hit":
            dx = -4 if i < 2 else -1
            t_src = _tint(src, (255, 255, 255) if i == 0 else (255, 72, 92), 0.58 if i < 2 else 0.25)
            fr = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
            fr.paste(t_src, (dx, 0), t_src)
        elif mode == "death":
            prog = i / max(1, count - 1)
            sc = max(0.28, 1.0 - prog * 0.65)
            rs = src.resize((max(1, int(cw * sc)), max(1, int(ch * sc))), Image.Resampling.BILINEAR)
            arr = np.array(rs, dtype=np.float32)
            arr[:, :, 3] *= max(0.05, 1.0 - prog * 0.9)
            rs = Image.fromarray(arr.astype(np.uint8), mode="RGBA")
            fr = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
            fr.paste(rs, ((cw - rs.width) // 2, ch - 8 - rs.height if bottom_align else (ch - rs.height) // 2), rs)
        else:
            fr = src
        frames.append(fr)
    return frames


def extract_all():
    if not os.path.exists(POSTER_PATH):
        raise FileNotFoundError(f"Khong tim thay anh tham chieu: {POSTER_PATH}")

    poster = np.array(Image.open(POSTER_PATH).convert("RGB"))
    ph, pw = poster.shape[:2]
    print(f"Loaded poster: {pw}x{ph}")

    def crop_rgba(x0, y0, x1, y1, min_luma=36):
        return _remove_dark_bg(poster[y0:y1, x0:x1], margin=4, min_luma_keep=min_luma)

    # 1. NHAN VAT CHINH (assets/station/hunter_v2/)
    h_dir = _ensure(os.path.join(ASSETS_DIR, "station", "hunter_v2"))
    h_stand = crop_rgba(20, 48, 195, 328)
    h_run = crop_rgba(195, 62, 345, 165)
    h_dodge = crop_rgba(355, 45, 455, 175)
    h_crouch = crop_rgba(200, 175, 355, 315)
    h_back = crop_rgba(360, 175, 460, 325)

    _fit_bottom_center(h_stand, (128, 128)).save(os.path.join(h_dir, "hunter_portrait.png"))
    _save_sheet(_build_anim_from_poses([h_stand], (128, 128), 6, "idle"), os.path.join(h_dir, "hunter_idle_sheet.png"))
    _save_sheet(_build_anim_from_poses([h_run, h_crouch], (128, 128), 6, "run"), os.path.join(h_dir, "hunter_run_sheet.png"))
    _save_sheet(_build_anim_from_poses([h_run, h_crouch], (128, 128), 6, "shoot"), os.path.join(h_dir, "hunter_shoot_sheet.png"))
    _save_sheet(_build_anim_from_poses([h_dodge], (128, 128), 4, "run"), os.path.join(h_dir, "hunter_dodge_sheet.png"))
    _save_sheet(_build_anim_from_poses([h_back], (128, 128), 6, "run"), os.path.join(h_dir, "hunter_up_sheet.png"))
    _save_sheet(_build_anim_from_poses([h_stand], (128, 128), 4, "hit"), os.path.join(h_dir, "hunter_hit_sheet.png"))
    _save_sheet(_build_anim_from_poses([h_stand], (128, 128), 8, "death"), os.path.join(h_dir, "hunter_death_sheet.png"))
    print("  [HUNTER] Extracted 5 poses -> portrait + 7 sprite sheets")

    # 2. 3 LOAI QUAI VAT (assets/station/monsters/)
    monsters_cfg = {
        "alien_grunt": ((495, 112, 625, 212), (488, 215, 645, 328), (82, 82)),
        "alien_runner": ((645, 112, 770, 195), (638, 198, 775, 290), (86, 86)),
        "alien_tank": ((790, 96, 945, 208), (785, 208, 955, 330), (112, 112)),
    }
    mon_root = _ensure(os.path.join(ASSETS_DIR, "station", "monsters"))
    for mname, (b_idle, b_atk, msize) in monsters_cfg.items():
        m_idle = crop_rgba(*b_idle)
        m_atk = crop_rgba(*b_atk)
        _fit_center(m_idle, (140, 140)).save(os.path.join(mon_root, f"{mname}.png"))
        mdir = _ensure(os.path.join(mon_root, mname))
        is_flyer = mname == "alien_runner"
        move_poses = [m_idle, m_atk] if is_flyer else [m_idle]
        _save_sheet(_build_anim_from_poses(move_poses, msize, 6, "run", bottom_align=not is_flyer), os.path.join(mdir, f"{mname}_move.png"))
        _save_sheet(_build_anim_from_poses([m_idle, m_atk, m_atk], msize, 6, "shoot", bottom_align=not is_flyer), os.path.join(mdir, f"{mname}_attack.png"))
        _save_sheet(_build_anim_from_poses([m_idle], msize, 4, "hit", bottom_align=not is_flyer), os.path.join(mdir, f"{mname}_hit.png"))
        _save_sheet(_build_anim_from_poses([m_idle], msize, 6, "death", bottom_align=not is_flyer), os.path.join(mdir, f"{mname}_death.png"))
        print(f"  [MONSTER] {mname}: extracted -> PNG + 4 sheets")

    # 3. 8 VAT PHAM NHIEM VU (assets/station/items/ & env/)
    item_boxes = {
        "access_card": (26, 392, 112, 462),
        "medical_kit": (132, 392, 222, 462),
        "energy_cell": (240, 392, 332, 462),
        "data_module": (352, 392, 444, 462),
        "crate_supply": (26, 494, 112, 574),
        "repair_component": (132, 494, 222, 574),
        "crystal_item": (240, 494, 332, 574),
        "navigation_chip": (352, 494, 444, 574),
    }
    item_dir = _ensure(os.path.join(ASSETS_DIR, "station", "items"))
    for iname, box in item_boxes.items():
        ic = _fit_center(crop_rgba(*box), (96, 96))
        ic.save(os.path.join(item_dir, f"{iname}.png"))
        if iname == "crate_supply":
            _fit_center(crop_rgba(*box), (48, 48), pad=2).save(os.path.join(ASSETS_DIR, "station", "env", "obstacle_crate.png"))
    print("  [ITEMS] Extracted 8 mission items + obstacle_crate.png")

    # 4. 8 HIEU UNG & MOI TRUONG (assets/effects/ & station/env/)
    fx_dir = _ensure(os.path.join(ASSETS_DIR, "effects"))
    env_dir = _ensure(os.path.join(ASSETS_DIR, "station", "env"))

    b_norm = _fit_center(crop_rgba(502, 392, 608, 462, min_luma=25), (48, 24), pad=2)
    b_eng = _fit_center(crop_rgba(618, 392, 722, 462, min_luma=25), (48, 28), pad=2)
    b_norm.save(os.path.join(fx_dir, "bullet_normal.png"))
    b_eng.save(os.path.join(fx_dir, "bullet_energy.png"))

    muzzle = crop_rgba(732, 392, 838, 462, min_luma=25)
    expl = crop_rgba(846, 392, 950, 462, min_luma=25)
    heal = crop_rgba(502, 494, 608, 574, min_luma=25)
    pickup = crop_rgba(618, 494, 722, 574, min_luma=25)
    portal = crop_rgba(732, 494, 838, 574, min_luma=25)
    door = crop_rgba(846, 494, 950, 574, min_luma=25)

    _save_sheet(_build_anim_from_poses([muzzle], (64, 64), 4, "idle", bottom_align=False), os.path.join(fx_dir, "muzzle_flash_sheet.png"))
    _save_sheet(_build_anim_from_poses([expl], (86, 86), 8, "death", bottom_align=False), os.path.join(fx_dir, "explosion_v2_sheet.png"))
    _save_sheet(_build_anim_from_poses([heal], (72, 72), 6, "idle", bottom_align=False), os.path.join(fx_dir, "heal_fx_sheet.png"))
    _save_sheet(_build_anim_from_poses([pickup], (72, 72), 6, "idle", bottom_align=False), os.path.join(fx_dir, "pickup_fx_sheet.png"))

    _fit_center(portal, (56, 56), pad=2).save(os.path.join(env_dir, "spawn_pad.png"))
    _fit_center(door, (48, 48), pad=2).save(os.path.join(env_dir, "door_open.png"))
    print("  [FX/ENV] Extracted bullets, explosion, heal_fx, pickup_fx, portal_pad, stage_door")


if __name__ == "__main__":
    extract_all()
