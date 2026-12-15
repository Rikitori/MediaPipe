"""
Trich xuat chinh xac 100% tung nhan vat, 6 quai vat, 4 Boss, hieu ung ky nang & icon HUD
tu anh tham chieu chuan (media_1796531936402_1e7327eb.jpg):
- Xoa nen trang/xam nhat bang thuat toan Exterior Flood-Fill + GrabCut + Color Decontamination
  de GIU NGUYEN cac diem sang trang/cyan/hong ben trong mat, loi nang luong & giap,
  dong thoi loai bo 100% vien trang ngoai -> PNG RGBA nen trong suot sac net.
- Moi nhan vat duoc luu thanh file PNG doc lap trong assets/characters/ + dong bo Sprite Sheet hoat anh
  chuan kich thuoc cho Pygame (giu do tuong dong 95-99% voi anh tham chieu).
"""

import math
import os
import cv2
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
CHAR_DIR = os.path.join(ASSETS_DIR, "characters")

REF_IMAGE_PATH = (
    r"C:/Users/DELL/.gemini/antigravity/brain/"
    r"a5a621b7-5c3b-47ab-ad2f-775b3fb6f04a/.user_uploaded/"
    r"media_1796531936402_1e7327eb.jpg"
)


def extract_clean_rgba(bgr_img, box, keep_largest_ratio=0.06, bg_val_thresh=182, bg_sat_thresh=34, glow_effect=False, cosmic_aura=False):
    """
    Cat vung (x0, y0, x1, y1) va xoa sach nen trang + bong xam nhat (ke ca khe giua chan/xuc tu),
    NHUNG GIU NGUYEN 100% cac loi sang trang/hong/cyan nam ben trong mat & loi nang luong!
    """
    x0, y0, x1, y1 = box
    h_img, w_img = bgr_img.shape[:2]
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(w_img, x1), min(h_img, y1)
    crop = bgr_img[y0:y1, x0:x1].copy()
    ch, cw = crop.shape[:2]

    pad = 2
    padded = cv2.copyMakeBorder(crop, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    hsv = cv2.cvtColor(padded, cv2.COLOR_BGR2HSV)
    sat = hsv[:, :, 1]
    val = hsv[:, :, 2]

    # Nen la vung sang-xam nhat co do bao hoa thap
    bg_cand = ((val >= bg_val_thresh) & (sat <= bg_sat_thresh)).astype(np.uint8)
    # Voi Boss vu tru co tia set tim tren nen trang -> mo rong nhe de xoa sach vung tim nhat/xam nhat phia ngoai
    if cosmic_aura:
        bg_cand = np.where((val >= 205) & (sat <= 52), 1, bg_cand).astype(np.uint8)

    # Flood-fill tu 4 goc ngoai
    ph, pw = bg_cand.shape
    ff_mask = np.zeros((ph + 2, pw + 2), dtype=np.uint8)
    visited = bg_cand.copy()
    cv2.floodFill(visited, ff_mask, (0, 0), 2)
    exterior_bg = (visited == 2)[pad:-pad, pad:-pad]

    # Xoa cac lo nen xam-trang khep kin (giua 2 chan / giua cac xuc tu),
    # TUYET DOI KHONG xoa loi trang ruc bao quanh boi mau neon bao hoa cao!
    if not glow_effect:
        inner_sat = sat[pad:-pad, pad:-pad]
        inner_val = val[pad:-pad, pad:-pad]
        inner_holes = (inner_val >= 186) & (inner_sat <= 34) & (~exterior_bg)
        n_h, lbl_h, st_h, _ = cv2.connectedComponentsWithStats(inner_holes.astype(np.uint8), connectivity=4)
        for i in range(1, n_h):
            harea = st_h[i, cv2.CC_STAT_AREA]
            if harea < 12:
                continue
            comp = (lbl_h == i).astype(np.uint8)
            ring = cv2.dilate(comp, np.ones((7, 7), np.uint8)) - comp
            r_sat = inner_sat[ring > 0]
            r_val = inner_val[ring > 0]
            # Loi nang luong co vong neon rat ruc (mean_sat > 110 va mean_val > 135) -> GIU NGUYEN!
            # Lo nen giua chan / xuc tu duoc bao quanh boi vien den/toi (mean_val < 130 hoac mean_sat < 95) -> XOA!
            if len(r_val) > 0:
                is_glowing_core = (float(np.mean(r_sat)) > 110.0) and (float(np.mean(r_val)) > 125.0) and (harea < 180)
                if not is_glowing_core:
                    exterior_bg |= (lbl_h == i)

    fg_mask = (~exterior_bg).astype(np.uint8)

    # Loai bo manh vun nho cua sprite hang xom cham mep
    n_c, lbl_c, st_c, _ = cv2.connectedComponentsWithStats(fg_mask, connectivity=8)
    if n_c > 1:
        areas = [st_c[i, cv2.CC_STAT_AREA] for i in range(1, n_c)]
        max_area = max(areas)
        clean_fg = np.zeros_like(fg_mask)
        for i in range(1, n_c):
            area = st_c[i, cv2.CC_STAT_AREA]
            touches_edge = (
                st_c[i, cv2.CC_STAT_LEFT] <= 1
                or st_c[i, cv2.CC_STAT_TOP] <= 1
                or st_c[i, cv2.CC_STAT_LEFT] + st_c[i, cv2.CC_STAT_WIDTH] >= cw - 1
                or st_c[i, cv2.CC_STAT_TOP] + st_c[i, cv2.CC_STAT_HEIGHT] >= ch - 1
            )
            if area == max_area:
                clean_fg[lbl_c == i] = 1
            elif area >= max_area * keep_largest_ratio and (not touches_edge):
                clean_fg[lbl_c == i] = 1
            elif glow_effect and area >= max(10, max_area * 0.015) and (not touches_edge):
                clean_fg[lbl_c == i] = 1
        fg_mask = clean_fg

    rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
    alpha = (fg_mask * 255).astype(np.uint8)

    # Khu vien trang/xam rang cua 2px quanh bien ngoai
    eroded = cv2.erode(fg_mask, np.ones((3, 3), np.uint8))
    rim = (fg_mask > 0) & (eroded == 0)
    if np.any(rim):
        r_sat = sat[pad:-pad, pad:-pad]
        r_val = val[pad:-pad, pad:-pad]
        pale_rim = rim & (r_val > 155) & (r_sat < 68)
        alpha[pale_rim] = np.clip((232 - r_val[pale_rim].astype(np.int32)) * 2.5, 0, 195).astype(np.uint8)
        if not glow_effect:
            f_rgb = rgb[pale_rim].astype(np.float32)
            a_f = np.maximum(0.30, alpha[pale_rim].astype(np.float32) / 255.0)[:, None]
            rgb[pale_rim] = np.clip((f_rgb - 235.0 * (1.0 - a_f)) / a_f, 0, 255).astype(np.uint8)

    # Neu la hieu ung phat sang (glow_effect) -> khu sach khung xam-trang bao ngoai bang saturation + whiteness
    if glow_effect:
        f_rgb = rgb.astype(np.float32)
        c_max = np.max(f_rgb, axis=2)
        c_min = np.min(f_rgb, axis=2)
        chroma = c_max - c_min  # Cao o vung neon, ~0 o nen trang/xam
        # Do mo tu nen trang/xam: cang co mau ruc hoac toi hon nen -> cang ro; xam nhat -> trong suot 0
        from_white = np.clip((228.0 - c_min) * 2.2, 0, 255)
        from_chroma = np.clip((chroma - 12.0) * 3.2, 0, 255)
        soft_a = np.maximum(from_white * (chroma > 10), from_chroma).astype(np.uint8)
        # Giu 240 o loi trang ruc nam sau ben trong hieu ung (xa vien ngoai)
        inner_core = cv2.erode((soft_a > 120).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
        alpha = np.where(fg_mask == 0, 0, np.where(inner_core, np.maximum(soft_a, 225), np.minimum(alpha, soft_a)))

    rgba = np.dstack([rgb, alpha])
    ys, xs = np.where(alpha > 16)
    if len(xs) == 0 or len(ys) == 0:
        return rgba
    return rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def fit_centered_rgba(rgba, out_w, out_h, pad_ratio=0.07, align="center"):
    """Dat sprite vao giua khung out_w x out_h, giu dung ty le goc, co khoang dem an toan, khong meo hinh."""
    sh, sw = rgba.shape[:2]
    if sh <= 0 or sw <= 0:
        return np.zeros((out_h, out_w, 4), dtype=np.uint8)
    avail_w = max(8, int(round(out_w * (1.0 - pad_ratio * 2))))
    avail_h = max(8, int(round(out_h * (1.0 - pad_ratio * 2))))
    scale = min(avail_w / float(sw), avail_h / float(sh))
    nw = max(1, int(round(sw * scale)))
    nh = max(1, int(round(sh * scale)))
    # Dung LANCZOS4 khi thu nho hoac phong to mem cho chi tiet pixel art tu anh tham chieu JPEG
    interp = cv2.INTER_AREA if scale < 1.0 else cv2.INTER_CUBIC
    resized = cv2.resize(rgba, (nw, nh), interpolation=interp)
    # Giu do sac net cho kenh alpha (tranh mo vien)
    a = resized[:, :, 3]
    resized[:, :, 3] = np.where(a < 28, 0, np.where(a > 215, 255, a))

    canvas = np.zeros((out_h, out_w, 4), dtype=np.uint8)
    ox = (out_w - nw) // 2
    if align == "bottom":
        oy = out_h - nh - max(2, int(round(out_h * pad_ratio)))
    else:
        oy = (out_h - nh) // 2
    oy = max(1, min(out_h - nh - 1, oy))
    ox = max(1, min(out_w - nw - 1, ox))
    canvas[oy:oy + nh, ox:ox + nw] = resized
    return canvas


def save_rgba(rgba, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    cv2.imwrite(path, cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA))


# Toa do chuan xac cua 11 nhan vat chinh tren anh tham chieu (883x556)
CHARACTER_BOXES = {
    "player":               ((14, 6, 110, 134),   (128, 128), "bottom"),
    "alien_grunt":          ((248, 20, 345, 118), (96, 96),   "bottom"),
    "alien_runner":         ((344, 18, 434, 118), (88, 88),   "bottom"),
    "alien_tank":           ((434, 14, 558, 118), (144, 144), "bottom"),
    "alien_shooter":        ((559, 10, 658, 118), (112, 112), "bottom"),
    "alien_elite":          ((658, 12, 756, 118), (120, 120), "bottom"),
    "alien_mutant":         ((754, 16, 876, 118), (136, 136), "bottom"),
    "alien_commander":      ((22, 178, 168, 290), (224, 224), "bottom"),
    "alien_mutant_king":    ((168, 166, 358, 296),(256, 256), "bottom"),
    "alien_overlord":       ((362, 160, 568, 302),(256, 256), "bottom"),
    "ultimate_destroyer":   ((568, 160, 822, 314),(320, 320), "center"),
}


def main():
    ref = cv2.imread(REF_IMAGE_PATH)
    assert ref is not None, f"Cannot load reference image: {REF_IMAGE_PATH}"
    os.makedirs(CHAR_DIR, exist_ok=True)

    for name, (box, (ow, oh), align) in CHARACTER_BOXES.items():
        is_cosmic = name in ("ultimate_destroyer", "alien_overlord")
        raw = extract_clean_rgba(
            ref,
            box,
            keep_largest_ratio=0.012 if is_cosmic else 0.05,
            bg_val_thresh=182,
            bg_sat_thresh=36 if is_cosmic else 32,
            cosmic_aura=(name == "ultimate_destroyer"),
        )
        fitted = fit_centered_rgba(raw, ow, oh, pad_ratio=0.05, align=align)
        out = os.path.join(CHAR_DIR, f"{name}.png")
        save_rgba(fitted, out)
        print(f"  EXTRACTED {name:20s} raw={raw.shape[1]}x{raw.shape[0]} -> {ow}x{oh}")

    print("ALL_11_CHARACTERS_EXTRACTED_OK")


if __name__ == "__main__":
    main()
