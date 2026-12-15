"""
Bo sinh Sprite Sheet Pixel Art 2D RGBA nen trong suot (chuan Concept Board):
- Nhan vat chinh ALIEN HUNTER (12 trang thai hoat anh -> assets/player/)
- 6 loai quai vat (Grunt, Runner, Tank, Shooter, Elite, Mutant) x 5 trang thai -> assets/enemies/
- 4 Boss (Alien Commander, Alien Mutant King, Alien Overlord, The Ultimate Destroyer) x 7 trang thai -> assets/bosses/

Moi khung hinh deu la PNG RGBA nen trong suot tuyet doi (alpha=0), dong nhat kich thuoc frame,
phong to NEAREST sac net, khong dinh nen den/trang, khong chu/watermark.
"""

import math
import os
import cv2
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")


class SpriteFrame:
    """Bang ve Pixel Art RGBA nen trong suot tren luoi nho roi phong to NEAREST."""

    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.buf = np.zeros((h, w, 4), dtype=np.uint8)

    def px(self, x, y, col):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            a = col[3] if len(col) == 4 else 255
            if a == 255:
                self.buf[iy, ix] = (col[0], col[1], col[2], 255)
            elif a > 0:
                dst = self.buf[iy, ix].astype(np.float32)
                fa = a / 255.0
                da = dst[3] / 255.0
                oa = fa + da * (1.0 - fa)
                if oa > 1e-5:
                    rgb = (np.array(col[:3], dtype=np.float32) * fa + dst[:3] * da * (1.0 - fa)) / oa
                    self.buf[iy, ix] = (int(rgb[0]), int(rgb[1]), int(rgb[2]), int(min(255, oa * 255)))

    def rect(self, x, y, w, h, col):
        x0 = max(0, int(x))
        y0 = max(0, int(y))
        x1 = min(self.w, int(x + w))
        y1 = min(self.h, int(y + h))
        if x1 <= x0 or y1 <= y0:
            return
        a = col[3] if len(col) == 4 else 255
        if a == 255:
            self.buf[y0:y1, x0:x1] = (col[0], col[1], col[2], 255)
        elif a > 0:
            for yy in range(y0, y1):
                for xx in range(x0, x1):
                    self.px(xx, yy, col)

    def circle(self, cx, cy, r, col, outline=None):
        icx, icy, ir = int(round(cx)), int(round(cy)), int(round(r))
        if ir <= 0:
            self.px(icx, icy, col)
            return
        if outline is not None:
            cv2.circle(self.buf, (icx, icy), ir + 1, _rgba(outline), -1, lineType=cv2.LINE_8)
        cv2.circle(self.buf, (icx, icy), ir, _rgba(col), -1, lineType=cv2.LINE_8)

    def ring(self, cx, cy, r, col, t=1):
        cv2.circle(self.buf, (int(round(cx)), int(round(cy))), max(1, int(round(r))), _rgba(col), max(1, int(t)), lineType=cv2.LINE_8)

    def ellipse(self, cx, cy, rx, ry, col, outline=None):
        icx, icy = int(round(cx)), int(round(cy))
        irx, iry = max(1, int(round(rx))), max(1, int(round(ry)))
        if outline is not None:
            cv2.ellipse(self.buf, (icx, icy), (irx + 1, iry + 1), 0, 0, 360, _rgba(outline), -1, lineType=cv2.LINE_8)
        cv2.ellipse(self.buf, (icx, icy), (irx, iry), 0, 0, 360, _rgba(col), -1, lineType=cv2.LINE_8)

    def line(self, x0, y0, x1, y1, col, t=1):
        cv2.line(self.buf, (int(round(x0)), int(round(y0))), (int(round(x1)), int(round(y1))), _rgba(col), max(1, int(t)), lineType=cv2.LINE_8)

    def poly(self, pts, col, outline=None):
        arr = np.array([(int(round(px)), int(round(py))) for px, py in pts], dtype=np.int32).reshape((-1, 1, 2))
        cv2.fillPoly(self.buf, [arr], _rgba(col), lineType=cv2.LINE_8)
        if outline is not None:
            cv2.polylines(self.buf, [arr], True, _rgba(outline), 1, lineType=cv2.LINE_8)

    def add_glow(self, cx, cy, r, col, alpha=140):
        r = max(2, int(r))
        x0, y0 = max(0, int(cx - r)), max(0, int(cy - r))
        x1, y1 = min(self.w, int(cx + r + 1)), min(self.h, int(cy + r + 1))
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1]
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / float(r)
        w = np.clip(1.0 - d, 0.0, 1.0) ** 2.0
        a_src = (w * alpha).astype(np.float32) / 255.0
        dst = self.buf[y0:y1, x0:x1].astype(np.float32)
        da = dst[:, :, 3:4] / 255.0
        sa = a_src[:, :, None]
        oa = np.clip(sa + da * (1.0 - sa), 0.0, 1.0)
        src_rgb = np.array(col[:3], dtype=np.float32)[None, None, :]
        # Additive blend where sprite exists, soft glow where transparent
        rgb = np.where(da > 0.05, np.clip(dst[:, :, :3] + src_rgb * sa * 0.85, 0, 255), src_rgb)
        out = np.zeros_like(dst)
        out[:, :, :3] = rgb
        out[:, :, 3:4] = oa * 255.0
        mask = a_src > 0.01
        self.buf[y0:y1, x0:x1][mask] = np.clip(out[mask], 0, 255).astype(np.uint8)

    def apply_hit_flash(self, strength=0.75, tint=(255, 245, 255)):
        mask = self.buf[:, :, 3] > 20
        rgb = self.buf[mask, :3].astype(np.float32)
        t = np.array(tint, dtype=np.float32)
        self.buf[mask, :3] = np.clip(rgb * (1.0 - strength) + t * strength, 0, 255).astype(np.uint8)

    def apply_dissolve(self, progress, color=(120, 240, 255)):
        """Hieu ung tan bien thanh hat nang luong cho frame Death."""
        if progress <= 0.0:
            return
        h, w = self.h, self.w
        yy, xx = np.mgrid[0:h, 0:w]
        noise = ((xx * 37 + yy * 91) % 100) / 100.0
        mask = self.buf[:, :, 3] > 20
        erased = mask & (noise < progress * 0.92)
        edge = mask & (noise >= progress * 0.92) & (noise < progress * 0.92 + 0.14)
        self.buf[erased, 3] = 0
        self.buf[edge, :3] = color
        self.buf[edge, 3] = int(max(30, 255 * (1.0 - progress * 0.85)))

    def upscale(self, scale):
        return cv2.resize(self.buf, (self.w * scale, self.h * scale), interpolation=cv2.INTER_NEAREST)


def _rgba(col):
    if len(col) == 4:
        return (int(col[0]), int(col[1]), int(col[2]), int(col[3]))
    return (int(col[0]), int(col[1]), int(col[2]), 255)


def save_sheet(frames_rgba, path):
    """Ghep danh sach frame RGBA thanh Sprite Sheet ngang (1 hang x N cot) va luu PNG."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sheet = np.concatenate(frames_rgba, axis=1)
    # RGBA -> BGRA cho cv2.imwrite
    bgra = cv2.cvtColor(sheet, cv2.COLOR_RGBA2BGRA)
    cv2.imwrite(path, bgra)
    return sheet.shape[1], sheet.shape[0]


# ==============================================================================
# 1. NHAN VAT CHINH: ALIEN HUNTER (12 TRANG THAI, 48x48 -> 96x96 / frame)
# ==============================================================================
def _draw_player_frame(state_name, idx, total):
    f = SpriteFrame(48, 48)
    t = idx / float(max(1, total))
    OL = (10, 14, 30)
    ARM_W = (224, 238, 255)
    ARM_B = (42, 118, 232)
    ARM_D = (24, 58, 134)
    CYAN = (68, 242, 255)
    CYAN_HI = (205, 254, 255)
    DARK = (24, 30, 54)

    bob = int(round(math.sin(t * math.tau) * 1.4)) if state_name in ("idle", "move", "move_up", "move_down", "move_left", "move_right", "move_diagonal") else 0
    stride = int(round(math.sin(t * math.tau) * 3.0)) if state_name.startswith("move") else 0
    tilt_x = -2 if state_name == "move_left" else (2 if state_name in ("move_right", "move_diagonal") else 0)
    recoil = -2 if (state_name == "shoot" and idx % 2 == 1) else 0
    cx = 23 + tilt_x
    cy = 24 + bob

    if state_name == "death":
        # Nga xuong & tan bien thanh hat nang luong
        if idx < 4:
            drop = idx * 3
            cy += drop
        else:
            # Nam ngang tren san
            f.rect(10, 32, 26, 8, OL)
            f.rect(11, 33, 24, 6, ARM_B)
            f.rect(12, 33, 14, 4, ARM_W)
            f.circle(13, 35, 5, ARM_W, OL)
            f.rect(10, 34, 5, 3, CYAN if idx < 6 else (40, 120, 160))
            f.add_glow(22, 35, 10, (60, 195, 255), alpha=max(20, 120 - idx * 14))
            f.apply_dissolve((idx - 3) / 5.0, CYAN)
            return f.upscale(2)

    # Vong hao quang nang luong quanh co the (subtle neon energy aura)
    aura_col = (60, 220, 255) if state_name != "skill" else (185, 90, 255)
    f.add_glow(cx, cy + 2, 16, aura_col, alpha=58 + int(20 * math.sin(t * math.tau)))

    # Balo nang luong phia sau (Energy Backpack + thruster glow)
    bp_x = cx - 10 if state_name != "move_left" else cx + 5
    f.rect(bp_x, cy - 5, 6, 12, OL)
    f.rect(bp_x + 1, cy - 4, 4, 10, ARM_D)
    f.rect(bp_x + 2, cy - 3, 2, 7, CYAN)
    f.add_glow(bp_x + 3, cy + 7, 5, CYAN, alpha=130)

    # Chan & giap chan (di chuyen dong)
    lx = cx - 4 - stride // 2
    rx = cx + 2 + stride // 2
    f.rect(lx - 1, cy + 8, 5, 10, OL)
    f.rect(lx, cy + 9, 3, 8, ARM_W)
    f.rect(lx, cy + 13, 3, 4, ARM_B)
    f.rect(rx - 1, cy + 8, 5, 10, OL)
    f.rect(rx, cy + 9, 3, 8, ARM_W)
    f.rect(rx, cy + 13, 3, 4, ARM_B)

    # Than giap nguc cong nghe cao (xanh duong, trang & vien neon)
    f.rect(cx - 7, cy - 4, 14, 13, OL)
    f.rect(cx - 6, cy - 3, 12, 11, ARM_B)
    f.rect(cx - 5, cy - 2, 10, 7, ARM_W)
    # Loi nang luong o nguc
    f.rect(cx - 2, cy, 4, 3, CYAN)
    f.px(cx, cy + 1, CYAN_HI)

    # Giap vai chi tiet
    f.ellipse(cx - 7, cy - 2, 3, 3, ARM_B, OL)
    f.px(cx - 7, cy - 3, CYAN)
    f.ellipse(cx + 7, cy - 2, 3, 3, ARM_B, OL)
    f.px(cx + 7, cy - 3, CYAN)

    # Mu bao hiem & kinh phat sang Cyan
    f.ellipse(cx, cy - 10, 7, 6, ARM_W, OL)
    f.rect(cx - 6, cy - 15, 12, 3, ARM_B)
    f.rect(cx - 4, cy - 12, 9, 5, DARK)
    f.rect(cx - 3, cy - 11, 7, 3, CYAN)
    f.rect(cx - 2, cy - 11, 4, 1, CYAN_HI)
    f.add_glow(cx + 1, cy - 10, 6, CYAN, alpha=95)

    # Tay & Vu khi theo tung trang thai hoat anh
    if state_name == "attack":
        # Vu chem nang luong luoi liem (Melee Attack)
        ang = -1.1 + t * 2.2
        hx = cx + int(math.cos(ang) * 10)
        hy = cy + int(math.sin(ang) * 8)
        f.line(cx + 3, cy, hx, hy, ARM_W, 2)
        # Luoi kiem Plasma + vet chem hinh luoi liem xanh sang
        for da in np.linspace(-0.7, 0.7, 14):
            a2 = ang + da
            sx = cx + int(math.cos(a2) * 16)
            sy = cy + int(math.sin(a2) * 14)
            f.circle(sx, sy, 2, CYAN)
            f.px(sx, sy, CYAN_HI)
        f.add_glow(hx + 3, hy, 12, CYAN, alpha=160)
    elif state_name == "shield":
        # Tay dua ra truoc kich hoat khien luc giac
        f.rect(cx + 4, cy - 1, 7, 4, ARM_W)
        f.ring(cx + 13, cy + 1, 9 + (idx % 2), CYAN, 2)
        f.add_glow(cx + 13, cy + 1, 13, (60, 210, 255), alpha=155)
    elif state_name == "skill":
        # Tu the chap 2 tay / tu nang luong ky nang toi thuong
        f.rect(cx - 5, cy, 4, 4, ARM_W)
        f.rect(cx + 1, cy, 4, 4, ARM_W)
        orb_r = 3 + (idx % 3)
        f.circle(cx, cy + 1, orb_r + 1, (195, 85, 255))
        f.circle(cx, cy + 1, max(1, orb_r - 1), CYAN_HI)
        f.ring(cx, cy + 1, 12 + idx, (180, 95, 255), 1)
        f.add_glow(cx, cy + 1, 15, (185, 88, 255), alpha=165)
    else:
        # Cam sung Plasma Rifle hien dai
        gx = cx + 2 + recoil
        gy = cy + 1
        f.rect(gx - 1, gy - 2, 14, 6, OL)
        f.rect(gx, gy - 1, 12, 4, ARM_D)
        f.rect(gx + 1, gy - 1, 8, 2, ARM_W)
        f.rect(gx + 4, gy, 7, 1, CYAN)
        if state_name == "shoot":
            fl_r = 4 + (idx % 2) * 2
            f.circle(gx + 14, gy, fl_r, CYAN)
            f.circle(gx + 14, gy, max(1, fl_r - 2), CYAN_HI)
            f.add_glow(gx + 14, gy, 9, CYAN, alpha=190)

    if state_name == "hit":
        f.apply_hit_flash(0.65 if idx % 2 == 0 else 0.3, (255, 110, 120))
        f.add_glow(cx, cy, 12, (255, 65, 85), alpha=130)

    return f.upscale(2)  # 96x96 / frame


# ==============================================================================
# 2. HE THONG 6 LOAI QUAI VAT ALIEN (36x36 -> 72x72 / frame, Tank/Mutant 48->96)
# ==============================================================================
def _draw_enemy_frame(kind, anim, idx, total):
    base = 44 if kind in ("tank", "mutant") else 36
    f = SpriteFrame(base, base)
    t = idx / float(max(1, total))
    cx, cy = base // 2, base // 2 + int(round(math.sin(t * math.tau) * 1.5))
    OL = (12, 10, 22)
    atk_off = int(round(math.sin(t * math.pi) * 3.0)) if anim == "attack" else 0

    if kind == "grunt":
        # 1. ALIEN GRUNT: xanh la, mat do/cam hung du, 2 tay vuot
        f.ellipse(cx, cy + 2, 9, 8, (46, 178, 68), OL)
        f.ellipse(cx, cy - 3, 8, 7, (78, 224, 92), OL)
        f.circle(cx - 3, cy - 4, 2, (255, 62, 52), OL)
        f.circle(cx + 3, cy - 4, 2, (255, 62, 52), OL)
        f.px(cx - 3, cy - 4, (255, 240, 160))
        f.px(cx + 3, cy - 4, (255, 240, 160))
        # Rang nhon
        for rx in range(cx - 4, cx + 5, 2):
            f.px(rx, cy + 1, (245, 250, 230))
        sw = int(math.sin(t * math.tau) * 2)
        f.line(cx - 8, cy + 2, cx - 12, cy + 7 + sw + atk_off, (46, 178, 68), 2)
        f.line(cx + 8, cy + 2, cx + 12, cy + 7 - sw + atk_off, (46, 178, 68), 2)
        f.line(cx - 4, cy + 9, cx - 6, cy + 14 - sw, (36, 138, 54), 2)
        f.line(cx + 4, cy + 9, cx + 6, cy + 14 + sw, (36, 138, 54), 2)
        if anim == "attack":
            f.add_glow(cx, cy + 9, 8, (110, 255, 95), alpha=150)

    elif kind == "runner":
        # 2. ALIEN RUNNER: nho gon, tim & hong, vuot dai toc do cao
        lean = 2 if anim in ("move", "attack") else 0
        f.ellipse(cx, cy + 1, 7, 5, (148, 42, 198), OL)
        f.ellipse(cx + lean, cy - 3, 6, 5, (198, 66, 238), OL)
        f.line(cx - 5, cy - 6, cx - 10, cy - 10, (255, 86, 210), 2)
        f.line(cx + 5, cy - 6, cx + 10, cy - 10, (255, 86, 210), 2)
        f.px(cx - 2 + lean, cy - 4, (255, 245, 110))
        f.px(cx + 3 + lean, cy - 4, (255, 245, 110))
        sw = int(math.sin(t * math.tau) * 3)
        f.line(cx - 6, cy + 3, cx - 12, cy + 8 + sw, (238, 72, 210), 2)
        f.line(cx + 6, cy + 3, cx + 12, cy + 8 - sw, (238, 72, 210), 2)
        f.add_glow(cx, cy, 9, (220, 72, 255), alpha=85)
        if anim == "attack":
            f.line(cx - 10, cy + 9, cx + 11, cy + 5, (255, 140, 255), 2)

    elif kind == "tank":
        # 3. ALIEN TANK: khong lo, giap day xanh-xam-cam, loi do
        f.ellipse(cx, cy + 2, 15, 12, (48, 128, 64), OL)
        f.ellipse(cx - 11, cy - 3, 6, 6, (186, 78, 44), OL)
        f.ellipse(cx + 11, cy - 3, 6, 6, (186, 78, 44), OL)
        f.ellipse(cx, cy - 6, 9, 7, (72, 178, 86), OL)
        f.rect(cx - 6, cy - 8, 12, 3, OL)
        f.px(cx - 3, cy - 7, (255, 58, 62))
        f.px(cx + 3, cy - 7, (255, 58, 62))
        # Loi nang luong o nguc
        f.circle(cx, cy + 3, 3, (255, 76, 54), OL)
        f.add_glow(cx, cy + 3, 7, (255, 92, 54), alpha=125)
        sw = int(math.sin(t * math.tau) * 2)
        f.rect(cx - 16, cy + 2 + sw, 6, 11, (64, 152, 78))
        f.rect(cx + 10, cy + 2 - sw, 6, 11, (64, 152, 78))
        if anim == "attack":
            f.ring(cx, cy + 12, 8 + idx, (255, 110, 62), 2)

    elif kind == "shooter":
        # 4. ALIEN SHOOTER: tim, xuc tu & 1 mat lon ban dan Plasma
        f.ellipse(cx, cy - 2, 9, 8, (132, 46, 206), OL)
        f.ellipse(cx, cy - 3, 7, 5, (176, 74, 245), None)
        f.circle(cx, cy - 2, 4, (255, 224, 92), OL)
        f.circle(cx, cy - 2, 2, (220, 32, 72))
        f.px(cx - 1, cy - 3, (255, 255, 255))
        for k in range(-3, 4, 2):
            wob = int(math.sin(t * math.tau + k) * 2)
            f.line(cx + k * 2, cy + 5, cx + k * 2 + wob, cy + 13, (124, 42, 198), 2)
        if anim == "attack":
            f.circle(cx, cy + 10, 3 + (idx % 2), (255, 130, 64))
            f.add_glow(cx, cy + 10, 9, (255, 110, 64), alpha=170)

    elif kind == "elite":
        # 5. ALIEN ELITE: giap sinh hoc tim-trang-cyan, sung/vu khi nang luong
        f.poly([(cx - 11, cy - 8), (cx, cy - 14), (cx + 11, cy - 8), (cx + 9, cy + 9), (cx - 9, cy + 9)], (92, 42, 152), OL)
        f.poly([(cx - 8, cy - 6), (cx, cy - 11), (cx + 8, cy - 6), (cx + 6, cy + 6), (cx - 6, cy + 6)], (152, 82, 218), None)
        # Vai gai & kinh xanh cyan
        f.line(cx - 10, cy - 7, cx - 14, cy - 12, (82, 238, 255), 2)
        f.line(cx + 10, cy - 7, cx + 14, cy - 12, (82, 238, 255), 2)
        f.rect(cx - 4, cy - 6, 8, 3, (78, 245, 255))
        f.circle(cx, cy + 2, 3, (235, 86, 255), OL)
        f.add_glow(cx, cy + 2, 8, (180, 92, 255), alpha=120)
        if anim == "attack":
            f.ring(cx, cy + 4, 9 + idx, (90, 238, 255), 2)
            f.add_glow(cx, cy + 4, 12, (90, 238, 255), alpha=150)

    elif kind == "mutant":
        # 6. ALIEN MUTANT: dot bien xanh la + tim, tui doc phat sang tao vung doc AoE
        f.ellipse(cx, cy + 2, 15, 12, (118, 42, 178), OL)
        f.ellipse(cx - 7, cy - 4, 7, 6, (78, 236, 86), OL)
        f.ellipse(cx + 7, cy - 4, 7, 6, (78, 236, 86), OL)
        f.ellipse(cx, cy - 5, 9, 7, (148, 56, 212), OL)
        f.circle(cx - 3, cy - 6, 2, (150, 255, 80))
        f.circle(cx + 3, cy - 6, 2, (150, 255, 80))
        # Mieng rong rang nhon & tui doc
        f.rect(cx - 5, cy - 1, 10, 4, (32, 12, 42))
        for rx in range(cx - 4, cx + 5, 2):
            f.px(rx, cy - 1, (220, 255, 180))
        f.add_glow(cx - 7, cy - 4, 7, (85, 255, 95), alpha=125)
        f.add_glow(cx + 7, cy - 4, 7, (85, 255, 95), alpha=125)
        if anim == "attack":
            f.ring(cx, cy + 12, 10 + idx, (90, 255, 90), 2)
            f.add_glow(cx, cy + 12, 13, (80, 255, 95), alpha=165)

    if anim == "hit":
        f.apply_hit_flash(0.75 if idx % 2 == 0 else 0.35, (255, 255, 255))
    elif anim == "death":
        col = (95, 255, 110) if kind in ("grunt", "tank", "mutant") else (220, 95, 255)
        f.apply_dissolve(t, col)
        f.add_glow(cx, cy, 12, col, alpha=int(180 * (1.0 - t)))

    return f.upscale(2)


# ==============================================================================
# 3. HE THONG 4 BOSS CHINH + FINAL BOSS (72x72 -> 216x216 / frame)
# ==============================================================================
def _draw_boss_frame(boss_id, anim, idx, total):
    f = SpriteFrame(72, 72)
    t = idx / float(max(1, total))
    cx, cy = 36, 36 + int(round(math.sin(t * math.tau) * 2.0))
    OL = (10, 8, 22)
    pulse = 0.5 + 0.5 * math.sin(t * math.tau)

    if boss_id == "commander":
        # BOSS 1: ALIEN COMMANDER (giap xanh duong, den, do + loi Plasma o nguc + ao choang do)
        # Ao choang do phia sau
        f.poly([(cx - 18, cy - 4), (cx + 18, cy - 4), (cx + 26, cy + 24), (cx - 26, cy + 24)], (178, 28, 46), OL)
        # Vai khong lo & than giap xanh-den-do
        f.ellipse(cx - 18, cy - 8, 10, 9, (46, 112, 218), OL)
        f.ellipse(cx + 18, cy - 8, 10, 9, (46, 112, 218), OL)
        f.line(cx - 22, cy - 14, cx - 28, cy - 20, (255, 72, 78), 2)
        f.line(cx + 22, cy - 14, cx + 28, cy - 20, (255, 72, 78), 2)
        f.rect(cx - 15, cy - 12, 30, 26, OL)
        f.rect(cx - 14, cy - 11, 28, 24, (36, 86, 178))
        f.rect(cx - 11, cy - 8, 22, 15, (195, 220, 250))
        # Mu giap xanh-do
        f.ellipse(cx, cy - 17, 10, 9, (42, 104, 208), OL)
        f.rect(cx - 6, cy - 19, 12, 4, (255, 58, 68))
        # Loi Plasma phat sang o nguc
        f.circle(cx, cy - 1, 6, (255, 118, 46), OL)
        f.circle(cx, cy - 1, 3, (255, 242, 185))
        f.add_glow(cx, cy - 1, 15, (255, 110, 48), alpha=150 + int(50 * pulse))
        # 2 sung phao Plasma 2 ben tay
        sw = int(math.sin(t * math.tau) * 2)
        f.rect(cx - 27, cy + sw, 10, 14, (44, 64, 112))
        f.rect(cx + 17, cy - sw, 10, 14, (44, 64, 112))
        if anim in ("attack", "skill"):
            f.circle(cx - 22, cy + 16, 5, (255, 160, 62))
            f.circle(cx + 22, cy + 16, 5, (255, 160, 62))
            f.add_glow(cx - 22, cy + 16, 12, (255, 120, 48), alpha=185)
            f.add_glow(cx + 22, cy + 16, 12, (255, 120, 48), alpha=185)

    elif boss_id == "mutant_king":
        # BOSS 2: ALIEN MUTANT KING (tim & xanh la, nhieu gai va xuc tu, vuot doc)
        # Xuc tu toa ra 2 ben
        for side in (-1, 1):
            for k in range(3):
                wob = int(math.sin(t * math.tau + k * 1.4) * 3)
                f.line(cx + side * 14, cy - 4 + k * 8, cx + side * 31, cy - 12 + k * 12 + wob, (118, 38, 172), 4)
                f.circle(cx + side * 31, cy - 12 + k * 12 + wob, 3, (95, 255, 92), OL)
        # Co the khong lo + gai lung xanh la
        f.ellipse(cx, cy + 3, 21, 18, (112, 34, 168), OL)
        f.ellipse(cx, cy - 9, 14, 11, (146, 52, 208), OL)
        for sx in (-16, -8, 0, 8, 16):
            f.poly([(cx + sx - 3, cy - 14), (cx + sx, cy - 25), (cx + sx + 3, cy - 14)], (86, 245, 96), OL)
        # Mat xanh doc & mieng gam
        f.circle(cx - 5, cy - 11, 3, (145, 255, 78), OL)
        f.circle(cx + 5, cy - 11, 3, (145, 255, 78), OL)
        f.rect(cx - 8, cy - 4, 16, 6, (26, 8, 36))
        for rx in range(cx - 7, cx + 8, 3):
            f.px(rx, cy - 4, (235, 255, 210))
        # Loi doc xanh phat sang
        f.circle(cx, cy + 10, 6, (82, 255, 98), OL)
        f.add_glow(cx, cy + 10, 16, (78, 255, 95), alpha=165)
        if anim in ("attack", "skill"):
            f.ring(cx, cy + 12, 16 + idx * 2, (95, 255, 98), 2)

    elif boss_id == "overlord":
        # BOSS 3: ALIEN OVERLORD (ket hop Alien + may moc, loi nang luong tim, nhieu canh tay & gai nang luong)
        for side in (-1, 1):
            for k in range(3):
                ang = (-0.7 + k * 0.65)
                x1 = cx + side * int(29 * math.cos(ang * 0.5))
                y1 = cy + int(22 * math.sin(ang)) + int(math.sin(t * math.tau + k) * 2)
                f.line(cx + side * 12, cy - 2 + k * 6, x1, y1, (64, 42, 108), 4)
                f.line(cx + side * 12, cy - 2 + k * 6, x1, y1, (195, 78, 255), 1)
                f.circle(x1, y1, 3, (230, 92, 255), OL)
        # Khung giap may moc tim-den-vang
        f.poly([(cx - 18, cy - 16), (cx, cy - 26), (cx + 18, cy - 16), (cx + 16, cy + 16), (cx, cy + 22), (cx - 16, cy + 16)], (56, 32, 98), OL)
        f.poly([(cx - 14, cy - 12), (cx, cy - 20), (cx + 14, cy - 12), (cx + 12, cy + 12), (cx - 12, cy + 12)], (104, 54, 178), None)
        # Loi nang luong tim-do khong lo
        f.circle(cx, cy, 9, (255, 62, 168), OL)
        f.circle(cx, cy, 5, (255, 196, 255))
        f.circle(cx, cy, 2, (255, 255, 255))
        f.add_glow(cx, cy, 20, (215, 68, 255), alpha=175 + int(50 * pulse))
        if anim in ("attack", "skill"):
            f.ring(cx, cy, 18 + idx * 2, (218, 95, 255), 2)

    elif boss_id == "ultimate_destroyer":
        # FINAL BOSS: THE ULTIMATE DESTROYER (cuc lon, vong nang luong vu tru xoay quanh, loi tim hong, nhieu canh tay)
        # Cac vong nang luong vu tru xoay quanh co the
        f.ring(cx, cy, 31, (182, 68, 255, 180), 2)
        f.ring(cx, cy, 26, (78, 224, 255, 165), 1)
        for k in range(6):
            ang = t * math.tau + k * (math.tau / 6.0)
            ox = cx + int(math.cos(ang) * 29)
            oy = cy + int(math.sin(ang) * 25)
            f.circle(ox, oy, 2, (255, 228, 110) if k % 2 == 0 else (90, 245, 255))
        # 8 canh tay sinh hoc + may moc vu tru
        for side in (-1, 1):
            for k in range(4):
                wob = int(math.sin(t * math.tau + k * 1.1) * 3)
                x1 = cx + side * 31
                y1 = cy - 16 + k * 11 + wob
                f.line(cx + side * 12, cy - 8 + k * 6, x1, y1, (72, 26, 128), 4)
                f.line(cx + side * 12, cy - 8 + k * 6, x1, y1, (255, 92, 220), 1)
                f.circle(x1, y1, 3, (255, 78, 152), OL)
        # Co the sinh hoc-co khi vu tru khong lo
        f.poly([(cx - 20, cy - 16), (cx, cy - 28), (cx + 20, cy - 16), (cx + 18, cy + 16), (cx, cy + 24), (cx - 18, cy + 16)], (48, 18, 86), OL)
        f.poly([(cx - 15, cy - 13), (cx, cy - 22), (cx + 15, cy - 13), (cx + 13, cy + 12), (cx - 13, cy + 12)], (118, 42, 198), None)
        # Gai nang luong vang-hong
        for sx in (-12, 0, 12):
            f.poly([(cx + sx - 3, cy - 20), (cx + sx, cy - 31), (cx + sx + 3, cy - 20)], (255, 188, 72), OL)
        # Loi nang luong vu tru mau tim hong ruc sang
        f.circle(cx, cy - 1, 11, (255, 48, 148), OL)
        f.circle(cx, cy - 1, 7, (255, 148, 225))
        f.circle(cx, cy - 1, 4, (255, 252, 255))
        f.line(cx - 16, cy - 1, cx + 16, cy - 1, (255, 230, 255), 1)
        f.line(cx, cy - 17, cx, cy + 15, (255, 230, 255), 1)
        f.add_glow(cx, cy - 1, 25, (255, 62, 185), alpha=190 + int(50 * pulse))
        if anim in ("attack", "skill"):
            f.ring(cx, cy, 20 + idx * 2, (255, 215, 92), 2)

    if anim == "phase_change":
        f.ring(cx, cy, 12 + idx * 3, (255, 228, 92), 2)
        f.add_glow(cx, cy, 28, (255, 90, 185), alpha=185)
    elif anim == "hit":
        f.apply_hit_flash(0.75 if idx % 2 == 0 else 0.35, (255, 255, 255))
    elif anim == "death":
        f.apply_dissolve(t, (255, 110, 190) if boss_id in ("overlord", "ultimate_destroyer") else (255, 165, 68))
        f.add_glow(cx, cy, 28, (255, 150, 82), alpha=int(215 * (1.0 - t)))

    return f.upscale(3)  # 216x216 / frame


def main():
    manifest = []

    # 1. PLAYER (12 trang thai hoat anh rieng biet)
    player_specs = [
        ("idle", "idle/player_idle.png", 6),
        ("move", "move/player_move.png", 8),
        ("move_left", "move/player_move_left.png", 6),
        ("move_right", "move/player_move_right.png", 6),
        ("move_up", "move/player_move_up.png", 6),
        ("move_down", "move/player_move_down.png", 6),
        ("move_diagonal", "move/player_move_diagonal.png", 6),
        ("shoot", "shoot/player_shoot.png", 6),
        ("attack", "attack/player_attack.png", 6),
        ("shield", "shield/player_shield.png", 6),
        ("skill", "shoot/player_skill.png", 6),
        ("hit", "hit/player_hit.png", 4),
        ("death", "death/player_death.png", 8),
    ]
    for st, rel, count in player_specs:
        frames = [_draw_player_frame(st, i, count) for i in range(count)]
        out = os.path.join(ASSETS_DIR, "player", rel)
        sw, sh = save_sheet(frames, out)
        manifest.append((f"player/{rel}", 1, count, sw // count, sh))

    # 2. 6 ENEMIES x 5 states = 30 sheets
    enemy_states = [("idle", 5), ("move", 6), ("attack", 6), ("hit", 4), ("death", 8)]
    for kind in ("grunt", "runner", "tank", "shooter", "elite", "mutant"):
        for anim, count in enemy_states:
            frames = [_draw_enemy_frame(kind, anim, i, count) for i in range(count)]
            out = os.path.join(ASSETS_DIR, "enemies", kind, f"{kind}_{anim}.png")
            sw, sh = save_sheet(frames, out)
            manifest.append((f"enemies/{kind}/{kind}_{anim}.png", 1, count, sw // count, sh))

    # 3. 4 BOSSES x 7 states = 28 sheets
    boss_states = [
        ("idle", 6),
        ("move", 6),
        ("attack", 8),
        ("skill", 8),
        ("hit", 4),
        ("phase_change", 8),
        ("death", 10),
    ]
    for boss_id in ("commander", "mutant_king", "overlord", "ultimate_destroyer"):
        for anim, count in boss_states:
            frames = [_draw_boss_frame(boss_id, anim, i, count) for i in range(count)]
            out = os.path.join(ASSETS_DIR, "bosses", boss_id, f"boss_{anim}.png")
            sw, sh = save_sheet(frames, out)
            manifest.append((f"bosses/{boss_id}/boss_{anim}.png", 1, count, sw // count, sh))

    print(f"BUILT_ENTITIES_OK: {len(manifest)} transparent RGBA spritesheets generated.")


if __name__ == "__main__":
    main()
