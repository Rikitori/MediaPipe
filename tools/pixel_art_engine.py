"""
Articulated 2D Sci-Fi Pixel Art Sculpting Engine (RGBA transparent, directional shading,
4-tone metallic/organic ramps, automatic crisp pixel outlines, glowing neon cores).

Khong ve hinh tron/vuong/chu nhat phang: moi bo phan co the (dau, co, nguc, vai, canh tay,
ban tay, dui, goi, ong chan, giay, vuot, xuc tu, vu khi) duoc dieu khac theo khop xuong
co do bong 4 cap do sang-toi theo nguon sang tren-trai, vien pixel sac net va hao quang neon.
"""

import math
import os
import cv2
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")


def ramp(base, dark=None, mid=None, hi=None, rim=None):
    """Tao thang mau 4 cap cho vat lieu kim loai/sinh hoc (dark, mid, hi, rim)."""
    b = np.array(base, dtype=np.float32)
    d = tuple(int(v) for v in (dark if dark is not None else np.clip(b * 0.48, 8, 255)))
    m = tuple(int(v) for v in (mid if mid is not None else b))
    h = tuple(int(v) for v in (hi if hi is not None else np.clip(b * 1.32 + 24, 0, 255)))
    r = tuple(int(v) for v in (rim if rim is not None else np.clip(b * 1.55 + 62, 0, 255)))
    return (d, m, h, r)


# Cac bang mau chuan Sci-Fi Dark Fantasy & Cybernetic Armor
RAMP_SILVER = ((64, 78, 108), (156, 178, 206), (222, 236, 250), (248, 252, 255))
RAMP_NAVY = ((16, 30, 68), (34, 72, 148), (62, 128, 224), (132, 205, 255))
RAMP_DARK_STEEL = ((18, 22, 38), (44, 54, 82), (82, 98, 134), (146, 168, 206))
RAMP_GUNMETAL = ((20, 26, 44), (54, 68, 98), (104, 124, 162), (178, 202, 236))

RAMP_GRUNT_SKIN = ((18, 56, 28), (44, 128, 54), (86, 194, 76), (166, 244, 128))
RAMP_RUNNER_SKIN = ((42, 12, 68), (106, 30, 158), (176, 54, 224), (255, 118, 232))
RAMP_TANK_HIDE = ((24, 26, 34), (52, 58, 70), (88, 96, 112), (134, 144, 164))
RAMP_TANK_CHITIN = ((12, 38, 42), (28, 86, 84), (54, 146, 132), (118, 212, 192))
RAMP_SHOOTER_SKIN = ((26, 14, 48), (64, 34, 118), (118, 66, 188), (186, 134, 248))
RAMP_ELITE_ARMOR = ((22, 14, 34), (58, 28, 84), (114, 46, 146), (220, 74, 142))
RAMP_MUTANT_PURPLE = ((36, 14, 58), (92, 34, 138), (148, 58, 196), (210, 128, 246))
RAMP_MUTANT_TOXIC = ((22, 78, 30), (62, 184, 62), (118, 245, 92), (210, 255, 165))

RAMP_CMD_ARMOR = ((14, 26, 56), (32, 62, 122), (68, 112, 186), (174, 206, 245))
RAMP_CRIMSON = ((74, 12, 26), (168, 28, 52), (238, 62, 82), (255, 158, 158))
RAMP_OVERLORD = ((20, 12, 40), (54, 28, 96), (108, 52, 178), (192, 128, 252))
RAMP_COSMIC = ((14, 8, 32), (44, 18, 86), (104, 36, 178), (242, 108, 238))
RAMP_GOLD = ((98, 58, 14), (196, 132, 32), (252, 204, 74), (255, 246, 188))


class SculptCanvas:
    """Bang dieu khac Pixel Art co chieu sau (color RGBA + glow buffer + shading 4 cap)."""

    def __init__(self, w, h):
        self.w = int(w)
        self.h = int(h)
        self.rgba = np.zeros((self.h, self.w, 4), dtype=np.uint8)
        self.glow = np.zeros((self.h, self.w, 3), dtype=np.float32)

    def px(self, x, y, col):
        ix, iy = int(round(x)), int(round(y))
        if 0 <= ix < self.w and 0 <= iy < self.h:
            a = col[3] if len(col) == 4 else 255
            if a >= 250:
                self.rgba[iy, ix] = (int(col[0]), int(col[1]), int(col[2]), 255)
            elif a > 0:
                fa = a / 255.0
                dst = self.rgba[iy, ix].astype(np.float32)
                da = dst[3] / 255.0
                oa = fa + da * (1.0 - fa)
                if oa > 1e-5:
                    rgb = (np.array(col[:3], dtype=np.float32) * fa + dst[:3] * da * (1.0 - fa)) / oa
                    self.rgba[iy, ix] = (int(rgb[0]), int(rgb[1]), int(rgb[2]), int(min(255, oa * 255)))

    def line(self, x0, y0, x1, y1, col, t=1):
        c = (int(col[0]), int(col[1]), int(col[2]), int(col[3]) if len(col) == 4 else 255)
        cv2.line(self.rgba, (int(round(x0)), int(round(y0))), (int(round(x1)), int(round(y1))), c, max(1, int(t)), lineType=cv2.LINE_8)

    def capsule(self, x0, y0, x1, y1, r0, r1, color_ramp, specular=True):
        """
        Dieu khac 1 khop co the / tay / chan / xuc tu thuon dan (tapered capsule)
        voi 4 cap do bong sang-toi theo goc chieu sang tren-trai (-0.65, -0.75).
        """
        dx, dy = x1 - x0, y1 - y0
        rmax = max(r0, r1) + 1.5
        bx0 = max(0, int(math.floor(min(x0, x1) - rmax)))
        by0 = max(0, int(math.floor(min(y0, y1) - rmax)))
        bx1 = min(self.w, int(math.ceil(max(x0, x1) + rmax)) + 1)
        by1 = min(self.h, int(math.ceil(max(y0, y1) + rmax)) + 1)
        if bx1 <= bx0 or by1 <= by0:
            return

        yy, xx = np.mgrid[by0:by1, bx0:bx1].astype(np.float32)
        seg_l2 = dx * dx + dy * dy
        if seg_l2 < 1e-5:
            t = np.zeros_like(xx)
        else:
            t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / seg_l2, 0.0, 1.0)

        px = x0 + t * dx
        py = y0 + t * dy
        rad = r0 + t * (r1 - r0)
        vx = xx - px
        vy = yy - py
        dist = np.sqrt(vx * vx + vy * vy)
        inside = dist <= rad
        if not np.any(inside):
            return

        safe_r = np.maximum(rad, 0.75)
        nx = vx / safe_r
        ny = vy / safe_r
        nz = np.sqrt(np.clip(1.0 - np.minimum(1.0, (dist / safe_r) ** 2), 0.0, 1.0))
        # Anh sang chieu tu goc tren-trai-truoc
        lit = -0.58 * nx - 0.62 * ny + 0.52 * nz

        d_col, m_col, h_col, r_col = color_ramp
        patch = self.rgba[by0:by1, bx0:bx1]
        # Quantize 4 cap pixel art (khong bi mo gradient)
        c_arr = np.zeros((by1 - by0, bx1 - bx0, 4), dtype=np.uint8)
        c_arr[:, :, 3] = 255
        c_arr[lit < 0.08, :3] = d_col
        c_arr[(lit >= 0.08) & (lit < 0.52), :3] = m_col
        c_arr[(lit >= 0.52) & (lit < 0.84), :3] = h_col
        c_arr[lit >= 0.84, :3] = r_col if specular else h_col

        patch[inside] = c_arr[inside]

    def armor_poly(self, pts, color_ramp, seam=True, outline_col=(10, 12, 24)):
        """Dieu khac tam giap da giac nhieu lop co shading theo do cao & vien kim loai."""
        arr = np.array([(int(round(px)), int(round(py))) for px, py in pts], dtype=np.int32)
        if len(arr) < 3:
            return
        bx0 = max(0, int(arr[:, 0].min()) - 1)
        by0 = max(0, int(arr[:, 1].min()) - 1)
        bx1 = min(self.w, int(arr[:, 0].max()) + 2)
        by1 = min(self.h, int(arr[:, 1].max()) + 2)
        if bx1 <= bx0 or by1 <= by0:
            return

        mask = np.zeros((by1 - by0, bx1 - bx0), dtype=np.uint8)
        shifted = (arr - np.array([bx0, by0])).reshape((-1, 1, 2))
        cv2.fillPoly(mask, [shifted], 255, lineType=cv2.LINE_8)
        inside = mask > 0
        if not np.any(inside):
            return

        yy, xx = np.mgrid[0:(by1 - by0), 0:(bx1 - bx0)].astype(np.float32)
        nx = (xx / max(1.0, bx1 - bx0 - 1)) * 2.0 - 1.0
        ny = (yy / max(1.0, by1 - by0 - 1)) * 2.0 - 1.0
        lit = -0.45 * nx - 0.65 * ny + 0.35

        d_col, m_col, h_col, r_col = color_ramp
        c_arr = np.zeros((by1 - by0, bx1 - bx0, 4), dtype=np.uint8)
        c_arr[:, :, 3] = 255
        c_arr[lit < 0.05, :3] = d_col
        c_arr[(lit >= 0.05) & (lit < 0.48), :3] = m_col
        c_arr[(lit >= 0.48) & (lit < 0.85), :3] = h_col
        c_arr[lit >= 0.85, :3] = r_col

        patch = self.rgba[by0:by1, bx0:bx1]
        patch[inside] = c_arr[inside]

        if seam:
            # Vien sang mep tren-trai cua tam giap (bevel highlight)
            cv2.polylines(self.rgba, [arr.reshape((-1, 1, 2))], True, (*outline_col, 255), 1, lineType=cv2.LINE_8)
            # Highlight 2 canh dau (top edge)
            cv2.line(self.rgba, tuple(arr[0]), tuple(arr[1]), (*r_col, 255), 1, lineType=cv2.LINE_8)

    def spine(self, x0, y0, x1, y1, base_w, color_ramp):
        """Ve gai sinh hoc / sung / mong vuot nhon sac net."""
        dx, dy = x1 - x0, y1 - y0
        l = max(1e-4, math.hypot(dx, dy))
        px, py = -dy / l * base_w, dx / l * base_w
        pts = [(x0 - px, y0 - py), (x1, y1), (x0 + px, y0 + py)]
        self.armor_poly(pts, color_ramp, seam=False)
        self.line(x0, y0, x1, y1, color_ramp[3], 1)

    def energy_core(self, cx, cy, r, outer_col, inner_col=(245, 254, 255), glow_r=None, intensity=0.9):
        """Ve loi nang luong phat sang da lop + neon bloom."""
        icx, icy = int(round(cx)), int(round(cy))
        ir = max(1, int(round(r)))
        cv2.circle(self.rgba, (icx, icy), ir + 1, (14, 16, 32, 255), -1, lineType=cv2.LINE_8)
        cv2.circle(self.rgba, (icx, icy), ir, (*outer_col[:3], 255), -1, lineType=cv2.LINE_8)
        if ir >= 2:
            cv2.circle(self.rgba, (icx, icy), max(1, ir // 2), (*inner_col[:3], 255), -1, lineType=cv2.LINE_8)
        self.px(icx - max(0, ir // 3), icy - max(0, ir // 3), (255, 255, 255))
        self.add_glow(cx, cy, glow_r if glow_r is not None else int(r * 3.2 + 4), outer_col, intensity=intensity)

    def add_glow(self, cx, cy, r, col, intensity=0.65):
        r = max(2, int(round(r)))
        x0, y0 = max(0, int(cx - r)), max(0, int(cy - r))
        x1, y1 = min(self.w, int(cx + r + 1)), min(self.h, int(cy + r + 1))
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1]
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / float(r)
        w = (np.clip(1.0 - d, 0.0, 1.0) ** 2.2) * intensity
        c = np.array(col[:3], dtype=np.float32)
        self.glow[y0:y1, x0:x1] += w[:, :, None] * c

    def add_ring_glow(self, cx, cy, rx, ry, col, t=1, rot_deg=0.0, glow_intensity=0.45):
        icx, icy = int(round(cx)), int(round(cy))
        irx, iry = max(2, int(round(rx))), max(2, int(round(ry)))
        cv2.ellipse(self.rgba, (icx, icy), (irx, iry), rot_deg, 0, 360, (*col[:3], 235), max(1, int(t)), lineType=cv2.LINE_8)
        tmp = np.zeros((self.h, self.w), dtype=np.float32)
        cv2.ellipse(tmp, (icx, icy), (irx, iry), rot_deg, 0, 360, 1.0, max(1, int(t)), lineType=cv2.LINE_8)
        blur = cv2.GaussianBlur(tmp, (7, 7), 0)
        mx = blur.max()
        if mx > 1e-5:
            self.glow += (blur / mx)[:, :, None] * np.array(col[:3], dtype=np.float32) * glow_intensity

    def add_ground_shadow(self, cx, cy, rx, ry):
        icx, icy = int(round(cx)), int(round(cy))
        irx, iry = max(2, int(round(rx))), max(1, int(round(ry)))
        mask = np.zeros((self.h, self.w), dtype=np.uint8)
        cv2.ellipse(mask, (icx, icy), (irx, iry), 0, 0, 360, 255, -1, lineType=cv2.LINE_8)
        empty = (mask > 0) & (self.rgba[:, :, 3] == 0)
        self.rgba[empty] = (6, 8, 18, 105)

    def add_pixel_outline(self, outline_col=(10, 12, 24)):
        """Tu dong ve vien pixel art sac net 1px bao quanh ngoai cung nhan vat."""
        alpha = (self.rgba[:, :, 3] >= 180).astype(np.uint8)
        kernel = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], dtype=np.uint8)
        dil = cv2.dilate(alpha, kernel, iterations=1)
        border = (dil > 0) & (alpha == 0)
        self.rgba[border] = (outline_col[0], outline_col[1], outline_col[2], 255)

    def apply_hit_flash(self, strength=0.72, tint=(255, 245, 255)):
        mask = self.rgba[:, :, 3] > 60
        rgb = self.rgba[mask, :3].astype(np.float32)
        t = np.array(tint, dtype=np.float32)
        self.rgba[mask, :3] = np.clip(rgb * (1.0 - strength) + t * strength, 0, 255).astype(np.uint8)

    def apply_dissolve(self, progress, color=(100, 235, 255)):
        if progress <= 0.0:
            return
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        noise = ((xx * 43 + yy * 97 + (xx ^ yy) * 19) % 100) / 100.0
        mask = self.rgba[:, :, 3] > 20
        erased = mask & (noise < progress * 0.94)
        edge = mask & (noise >= progress * 0.94) & (noise < progress * 0.94 + 0.14)
        self.rgba[erased, 3] = 0
        self.rgba[edge, :3] = color
        self.rgba[edge, 3] = int(max(40, 255 * (1.0 - progress * 0.8)))

    def finalize(self, scale=2, outline_col=(10, 12, 24), apply_outline=True):
        """Gop vien pixel art + anh sang neon bloom giu nen RGBA trong suot tuyet doi."""
        if apply_outline:
            self.add_pixel_outline(outline_col)
        out = self.rgba.astype(np.float32)
        # Cong bloom vao ca vung co pixel lan vung hao quang nhe xung quanh
        g_lum = np.max(self.glow, axis=2)
        has_glow = g_lum > 14.0
        # Noi da co sprite -> additive bloom
        solid = out[:, :, 3] > 10
        out[solid, :3] = np.clip(out[solid, :3] + self.glow[solid] * 0.85, 0, 255)
        # Vung trong suot co hao quang mem -> alpha mem khong vuot vien anh
        halo = (~solid) & has_glow
        if np.any(halo):
            out[halo, :3] = np.clip(self.glow[halo], 0, 255)
            out[halo, 3] = np.clip(g_lum[halo] * 0.72, 0, 175)

        img = np.clip(out, 0, 255).astype(np.uint8)
        # Dam bao mep ngoai cung 1px luon trong suot (khong cham sat mep)
        img[0, :, 3] = 0
        img[-1, :, 3] = 0
        img[:, 0, 3] = 0
        img[:, -1, 3] = 0
        if scale > 1:
            img = cv2.resize(img, (self.w * scale, self.h * scale), interpolation=cv2.INTER_NEAREST)
        return img


def save_png(rgba, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    cv2.imwrite(path, cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA))


def save_sheet(frames_rgba, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sheet = np.concatenate(frames_rgba, axis=1)
    cv2.imwrite(path, cv2.cvtColor(sheet, cv2.COLOR_RGBA2BGRA))
    return sheet.shape[1], sheet.shape[0]
