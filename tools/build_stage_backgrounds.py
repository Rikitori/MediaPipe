"""
Tao 3 anh background Pixel Art 2D khoa hoc vien tuong (1000x700) hoan toan rieng biet
cho game KE SAN ALIEN (ALIEN HUNTER):
  1. assets/backgrounds/stage_1_background.png  - TRAM KHONG GIAN BO HOANG (Xanh duong / Cyan / Kim loai)
  2. assets/backgrounds/stage_2_background.png  - PHONG THI NGHIEM ALIEN (Xanh la neon / Ngoc / Be chua Alien)
  3. assets/backgrounds/stage_3_background.png  - KHU VUC TO ALIEN - BOSS ARENA (Tim dam / Do / Hong neon / Xuc tu)

Ky thuat:
- Ve tren luoi Pixel Art 250x175 (ty le dung 10:7 = 1000x700), co Bayer dithering, vien pixel sac net,
  cham noi kim loai, anh sang neon bloom mem va phong to 4x NEAREST khong vo / khong meo hinh.
- Khong co nhan vat choi, khong co quai vat tu do, khong co chu hay giao dien HUD.
"""

import math
import os
import random
import shutil
import cv2
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BG_DIR = os.path.join(BASE_DIR, "assets", "backgrounds")

PW, PH = 250, 175
SCALE = 4
OUT_W, OUT_H = PW * SCALE, PH * SCALE  # 1000 x 700

BAYER4 = np.array(
    [
        [0, 8, 2, 10],
        [12, 4, 14, 6],
        [3, 11, 1, 9],
        [15, 7, 13, 5],
    ],
    dtype=np.float32,
) / 16.0 - 0.5


class PixelCanvas:
    """Bang ve Pixel Art 250x175 kem kenh anh sang Neon Bloom (additive)."""

    def __init__(self, w=PW, h=PH, bg=(8, 12, 24)):
        self.w = w
        self.h = h
        self.img = np.zeros((h, w, 3), dtype=np.uint8)
        self.img[:, :] = bg
        self.glow = np.zeros((h, w, 3), dtype=np.float32)

    def _clip_rect(self, x, y, w, h):
        x0 = max(0, int(x))
        y0 = max(0, int(y))
        x1 = min(self.w, int(x + w))
        y1 = min(self.h, int(y + h))
        return x0, y0, x1, y1

    def px(self, x, y, col):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.img[iy, ix] = col

    def rect(self, x, y, w, h, col):
        x0, y0, x1, y1 = self._clip_rect(x, y, w, h)
        if x1 > x0 and y1 > y0:
            self.img[y0:y1, x0:x1] = col

    def rect_alpha(self, x, y, w, h, col, alpha):
        x0, y0, x1, y1 = self._clip_rect(x, y, w, h)
        if x1 > x0 and y1 > y0:
            dst = self.img[y0:y1, x0:x1].astype(np.float32)
            src = np.array(col, dtype=np.float32)
            out = dst * (1.0 - alpha) + src * alpha
            self.img[y0:y1, x0:x1] = np.clip(out, 0, 255).astype(np.uint8)

    def border(self, x, y, w, h, col, t=1):
        self.rect(x, y, w, t, col)
        self.rect(x, y + h - t, w, t, col)
        self.rect(x, y, t, h, col)
        self.rect(x + w - t, y, t, h, col)

    def bevel_panel(self, x, y, w, h, fill, hi, lo, outline=(6, 10, 20), rivets=False):
        self.rect(x, y, w, h, outline)
        if w > 2 and h > 2:
            self.rect(x + 1, y + 1, w - 2, h - 2, fill)
            self.rect(x + 1, y + 1, w - 2, 1, hi)
            self.rect(x + 1, y + 1, 1, h - 2, hi)
            self.rect(x + 1, y + h - 2, w - 2, 1, lo)
            self.rect(x + w - 2, y + 1, 1, h - 2, lo)
        if rivets and w >= 7 and h >= 7:
            for rx in (x + 2, x + w - 3):
                for ry in (y + 2, y + h - 3):
                    self.px(rx, ry, hi)

    def vgrad(self, x, y, w, h, top_col, bot_col, dither=True):
        x0, y0, x1, y1 = self._clip_rect(x, y, w, h)
        if x1 <= x0 or y1 <= y0:
            return
        yy = np.linspace(0.0, 1.0, max(1, y1 - y0))[:, None]
        if dither:
            by = np.arange(y0, y1) % 4
            bx = np.arange(x0, x1) % 4
            d = BAYER4[np.ix_(by, bx)] * 0.14
            t = np.clip(yy + d, 0.0, 1.0)[:, :, None]
        else:
            t = yy[:, :, None]
        c0 = np.array(top_col, dtype=np.float32)
        c1 = np.array(bot_col, dtype=np.float32)
        arr = c0 * (1.0 - t) + c1 * t
        self.img[y0:y1, x0:x1] = np.clip(arr, 0, 255).astype(np.uint8)

    def line(self, x0, y0, x1, y1, col, thickness=1):
        cv2.line(self.img, (int(x0), int(y0)), (int(x1), int(y1)), tuple(int(c) for c in col), int(thickness), lineType=cv2.LINE_8)

    def circle(self, cx, cy, r, col, thickness=-1):
        cv2.circle(self.img, (int(cx), int(cy)), int(r), tuple(int(c) for c in col), int(thickness), lineType=cv2.LINE_8)

    def poly(self, pts, col, outline=None):
        arr = np.array(pts, dtype=np.int32).reshape((-1, 1, 2))
        cv2.fillPoly(self.img, [arr], tuple(int(c) for c in col), lineType=cv2.LINE_8)
        if outline is not None:
            cv2.polylines(self.img, [arr], True, tuple(int(c) for c in outline), 1, lineType=cv2.LINE_8)

    def hazard_stripe(self, x, y, w, h, c1=(232, 178, 34), c2=(24, 24, 34), step=3):
        x0, y0, x1, y1 = self._clip_rect(x, y, w, h)
        for yy in range(y0, y1):
            for xx in range(x0, x1):
                self.img[yy, xx] = c1 if ((xx + yy) // step) % 2 == 0 else c2

    def pipe_h(self, x, y, w, h, dark, mid, hi):
        self.rect(x, y, w, h, (8, 12, 22))
        if h >= 3:
            self.rect(x, y + 1, w, h - 2, mid)
            self.rect(x, y + 1, w, 1, hi)
            self.rect(x, y + h - 2, w, 1, dark)
        for rx in range(int(x) + 6, int(x + w) - 3, 14):
            self.rect(rx, y, 2, h, dark)
            self.px(rx, y + 1, hi)

    def pipe_v(self, x, y, w, h, dark, mid, hi):
        self.rect(x, y, w, h, (8, 12, 22))
        if w >= 3:
            self.rect(x + 1, y, w - 2, h, mid)
            self.rect(x + 1, y, 1, h, hi)
            self.rect(x + w - 2, y, 1, h, dark)
        for ry in range(int(y) + 6, int(y + h) - 3, 12):
            self.rect(x, ry, w, 2, dark)
            self.px(x + 1, ry, hi)

    def add_glow_circle(self, cx, cy, r, col, intensity=0.55):
        r = max(2, int(r))
        x0 = max(0, int(cx - r))
        y0 = max(0, int(cy - r))
        x1 = min(self.w, int(cx + r + 1))
        y1 = min(self.h, int(cy + r + 1))
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1]
        dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / float(r)
        falloff = np.clip(1.0 - dist, 0.0, 1.0) ** 2.0 * intensity
        c = np.array(col, dtype=np.float32)
        self.glow[y0:y1, x0:x1] += falloff[:, :, None] * c

    def add_glow_rect(self, x, y, w, h, col, radius=6, intensity=0.42):
        pad = radius
        x0 = max(0, int(x - pad))
        y0 = max(0, int(y - pad))
        x1 = min(self.w, int(x + w + pad))
        y1 = min(self.h, int(y + h + pad))
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1]
        dx = np.maximum(0.0, np.maximum(x - xx, xx - (x + w - 1)))
        dy = np.maximum(0.0, np.maximum(y - yy, yy - (y + h - 1)))
        dist = np.sqrt(dx * dx + dy * dy) / float(max(1, radius))
        falloff = np.clip(1.0 - dist, 0.0, 1.0) ** 2.0 * intensity
        c = np.array(col, dtype=np.float32)
        self.glow[y0:y1, x0:x1] += falloff[:, :, None] * c

    def add_glow_line(self, x0, y0, x1, y1, col, radius=4, intensity=0.55):
        tmp = np.zeros((self.h, self.w), dtype=np.float32)
        cv2.line(tmp, (int(x0), int(y0)), (int(x1), int(y1)), 1.0, 1, lineType=cv2.LINE_8)
        k = radius * 2 + 1
        blur = cv2.GaussianBlur(tmp, (k, k), 0)
        mx = blur.max()
        if mx > 1e-6:
            blur = (blur / mx) * intensity
            c = np.array(col, dtype=np.float32)
            self.glow += blur[:, :, None] * c

    def finalize_and_save(self, path, darken_playfield=0.14):
        # Hoa tron neon bloom giu nguyen net pixel art
        base = self.img.astype(np.float32)
        # Giam sang nhe khu vuc chien dau trung tam de nhan vat & quai vat noi bat
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        play_mask = np.clip((yy - 56.0) / 40.0, 0.0, 1.0) * (1.0 - np.abs(xx - self.w * 0.45) / (self.w * 0.72))
        play_mask = np.clip(play_mask, 0.0, 1.0)
        base *= (1.0 - darken_playfield * play_mask[:, :, None])

        out = np.clip(base + self.glow, 0, 255).astype(np.uint8)
        # Phong to 4x NEAREST cho Pixel Art sac net tuyet doi (1000x700)
        up = cv2.resize(out, (OUT_W, OUT_H), interpolation=cv2.INTER_NEAREST)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        # RGB -> BGR cho cv2.imwrite
        cv2.imwrite(path, cv2.cvtColor(up, cv2.COLOR_RGB2BGR))


# ==============================================================================
# MAN 1: TRAM KHONG GIAN BO HOANG (stage_1_background.png)
# ==============================================================================
def build_stage_1():
    rng = random.Random(101)
    c = PixelCanvas(bg=(7, 12, 26))

    # 1. Khong gian vu tru phia sau cua kinh (y: 22..110)
    c.vgrad(44, 22, 168, 92, (4, 8, 26), (12, 34, 78))

    # Dam may tinh van xanh duong & tim sau
    for nx, ny, nr, col in [
        (78, 52, 30, (20, 62, 130)),
        (148, 44, 26, (26, 78, 148)),
        (178, 66, 22, (16, 48, 112)),
        (114, 72, 24, (14, 52, 108)),
    ]:
        c.add_glow_circle(nx, ny, nr, col, intensity=0.35)

    # Cac ngoi sao nhap nhay tren nen vu tru
    for _ in range(95):
        sx = rng.randint(46, 208)
        sy = rng.randint(24, 100)
        bright = rng.choice([(130, 195, 255), (210, 238, 255), (85, 145, 230), (255, 255, 255)])
        c.px(sx, sy, bright)
        if rng.random() < 0.14:
            c.px(sx - 1, sy, (85, 165, 240))
            c.px(sx + 1, sy, (85, 165, 240))
            c.px(sx, sy - 1, (85, 165, 240))
            c.px(sx, sy + 1, (85, 165, 240))

    # Hanh tinh xanh khong lo trong cua so trai
    px_c, py_c, pr = 82, 62, 24
    c.add_glow_circle(px_c, py_c, pr + 11, (40, 155, 255), intensity=0.52)
    for dy in range(-pr, pr + 1):
        for dx in range(-pr, pr + 1):
            d2 = dx * dx + dy * dy
            if d2 <= pr * pr:
                nx = dx / pr
                ny = dy / pr
                # Anh sang mat troi tu goc tren trai
                lit = max(0.0, -0.58 * nx - 0.55 * ny + 0.52)
                # Hoa tiet luc dia va may xoay
                swirl = math.sin(nx * 5.2 + math.cos(ny * 4.0) * 1.4) + math.cos(ny * 6.5 - nx * 2.5)
                cloud = math.sin(nx * 7.5 + ny * 3.2) * math.cos(ny * 5.0 - 1.2)
                if cloud > 0.52 and lit > 0.25:
                    col = (210, 244, 255)
                elif swirl > 0.65:
                    col = (38, 175, 152) if lit > 0.35 else (16, 72, 82)
                else:
                    col = (26, 126, 224) if lit > 0.35 else (10, 42, 108)
                # Toi dan phia bong dem
                shade = 0.25 + 0.85 * min(1.0, lit)
                if d2 > (pr - 2) ** 2 and lit > 0.35:
                    col = (120, 225, 255)
                    shade = 1.0
                c.px(px_c + dx, py_c + dy, tuple(int(min(255, v * shade)) for v in col))

    # Mat trang nho & tieu hanh tinh
    for mx, my, mr in [(112, 42, 5), (150, 38, 6)]:
        for dy in range(-mr, mr + 1):
            for dx in range(-mr, mr + 1):
                if dx * dx + dy * dy <= mr * mr:
                    lit = 0.35 + 0.65 * max(0.0, (-dx - dy) / (mr * 1.7) + 0.5)
                    crater = ((dx * 3 + dy * 5) % 7 == 0)
                    base_v = (92, 122, 172) if not crater else (52, 74, 118)
                    c.px(mx + dx, my + dy, tuple(int(v * lit) for v in base_v))

    # Tau vu tru bo hoang phia xa trong cua so phai
    sx, sy = 166, 56
    c.poly([(sx - 15, sy + 2), (sx - 8, sy - 4), (sx + 8, sy - 4), (sx + 16, sy + 2), (sx + 9, sy + 6), (sx - 9, sy + 6)], (48, 76, 124), (10, 18, 36))
    c.rect(sx - 6, sy - 7, 12, 4, (66, 102, 158))
    c.rect(sx - 12, sy + 1, 24, 2, (98, 172, 240))
    for wx in range(sx - 8, sx + 9, 4):
        c.px(wx, sy + 1, (190, 245, 255))
    c.add_glow_circle(sx, sy + 2, 12, (60, 165, 255), intensity=0.35)

    # 2. Khung cua so kinh thep bat goc (2 khung lon)
    STEEL_DK = (22, 34, 62)
    STEEL_MD = (42, 62, 102)
    STEEL_HI = (84, 118, 168)
    STEEL_OL = (8, 12, 24)

    # Tuong kim loai 2 ben & tru giua
    c.bevel_panel(0, 16, 48, 96, STEEL_DK, STEEL_HI, (14, 22, 44), STEEL_OL, rivets=True)
    c.bevel_panel(118, 16, 22, 96, STEEL_MD, STEEL_HI, STEEL_DK, STEEL_OL, rivets=True)
    c.bevel_panel(194, 16, 56, 96, STEEL_DK, STEEL_HI, (14, 22, 44), STEEL_OL, rivets=True)

    # Bat goc tren/duoi cho 2 cua kinh
    for wx0, wx1 in [(48, 118), (140, 194)]:
        c.poly([(wx0, 22), (wx0 + 10, 22), (wx0, 32)], STEEL_MD, STEEL_OL)
        c.poly([(wx1, 22), (wx1 - 10, 22), (wx1, 32)], STEEL_MD, STEEL_OL)
        c.poly([(wx0, 102), (wx0 + 8, 102), (wx0, 94)], STEEL_MD, STEEL_OL)
        c.poly([(wx1, 102), (wx1 - 8, 102), (wx1, 94)], STEEL_MD, STEEL_OL)
        c.border(wx0, 22, wx1 - wx0, 80, STEEL_HI, 1)
        # Vet anh sang phan chieu cheo tren kinh
        c.line(wx0 + 12, 26, wx0 + 26, 40, (66, 130, 200), 1)
        c.line(wx0 + 16, 26, wx0 + 30, 40, (44, 92, 158), 1)

    # Den neon xanh duong doc theo tru giua
    c.rect(126, 28, 6, 44, (14, 26, 52))
    for ly in range(31, 68, 6):
        c.rect(127, ly, 4, 3, (56, 210, 255))
        c.add_glow_rect(127, ly, 4, 3, (40, 195, 255), radius=6, intensity=0.35)

    # 3. Tran kim loai, ong dan nang luong & den neon xanh
    c.bevel_panel(0, 0, PW, 22, (20, 30, 56), STEEL_HI, (12, 18, 36), STEEL_OL)
    c.pipe_h(0, 3, PW, 5, (20, 32, 58), (48, 72, 114), (102, 146, 204))
    c.pipe_h(0, 10, 94, 4, (24, 38, 68), (58, 86, 132), (118, 168, 224))
    c.pipe_h(146, 10, 104, 4, (24, 38, 68), (58, 86, 132), (118, 168, 224))
    for lx in (18, 68, 120, 168, 216):
        c.rect(lx, 17, 22, 3, (120, 238, 255))
        c.rect(lx + 2, 18, 18, 1, (220, 252, 255))
        c.add_glow_rect(lx, 17, 22, 3, (40, 185, 255), radius=10, intensity=0.55)

    # 4. Cua thep nang ben trai (Steel Blast Door)
    c.bevel_panel(7, 40, 32, 62, (28, 42, 74), STEEL_HI, (14, 22, 44), STEEL_OL, rivets=True)
    # 2 canh cua thep
    c.bevel_panel(11, 45, 12, 53, (46, 68, 110), (96, 134, 186), (22, 34, 62), STEEL_OL)
    c.bevel_panel(23, 45, 12, 53, (46, 68, 110), (96, 134, 186), (22, 34, 62), STEEL_OL)
    # Den cua xanh & do
    c.rect(8, 52, 2, 12, (64, 228, 255))
    c.add_glow_rect(8, 52, 2, 12, (50, 210, 255), radius=6, intensity=0.5)
    c.rect(36, 52, 2, 12, (255, 62, 86))
    c.add_glow_rect(36, 52, 2, 12, (255, 45, 70), radius=6, intensity=0.5)
    c.hazard_stripe(7, 96, 32, 5)

    # Ban dieu khien man hinh xanh duoi cua so trai
    c.bevel_panel(50, 84, 22, 18, (30, 46, 82), STEEL_HI, (14, 24, 48), STEEL_OL)
    c.rect(53, 87, 16, 8, (22, 145, 225))
    c.rect(55, 89, 10, 1, (175, 245, 255))
    c.rect(55, 91, 6, 1, (125, 228, 255))
    c.add_glow_rect(53, 87, 16, 8, (45, 195, 255), radius=7, intensity=0.45)

    # 5. Cot nang luong xanh, Rada & May moc bi hong phat tia dien ben phai
    c.pipe_v(200, 16, 12, 88, (18, 54, 112), (40, 138, 225), (145, 240, 255))
    c.add_glow_rect(202, 22, 8, 76, (38, 178, 255), radius=10, intensity=0.48)

    # Thung hang & may moc cong nghiep
    c.bevel_panel(92, 86, 16, 16, (44, 66, 106), STEEL_HI, (18, 28, 54), STEEL_OL, rivets=True)
    c.hazard_stripe(94, 96, 12, 4)
    c.bevel_panel(144, 84, 20, 18, (36, 54, 92), STEEL_HI, (16, 26, 50), STEEL_OL, rivets=True)
    c.rect(148, 88, 4, 4, (56, 220, 255))
    c.rect(155, 88, 5, 2, (255, 78, 92))

    # May moc bi hong ben phai (vo nut + day dien dut + tia dien xanh cyan) & an-ten rada tren noc
    c.bevel_panel(216, 62, 28, 40, (32, 48, 82), STEEL_HI, (14, 22, 44), STEEL_OL, rivets=True)
    # Dia rada nho phia tren ben phai
    c.line(230, 62, 230, 52, STEEL_HI, 1)
    c.poly([(222, 44), (236, 54), (225, 56)], (52, 82, 134), STEEL_OL)
    c.line(229, 49, 235, 43, (120, 220, 255), 1)
    c.px(235, 43, (220, 252, 255))
    c.add_glow_circle(235, 43, 5, (70, 210, 255), intensity=0.45)
    c.hazard_stripe(218, 64, 24, 4)
    # Lo hong den ben trong may
    c.poly([(221, 74), (235, 72), (239, 86), (225, 90), (219, 82)], (8, 12, 24), (16, 26, 48))
    # Tia dien zic-zac xanh trang phat sang
    spark_pts = [(224, 77), (229, 80), (226, 84), (234, 87), (231, 93), (238, 96)]
    for i in range(len(spark_pts) - 1):
        c.line(spark_pts[i][0], spark_pts[i][1], spark_pts[i + 1][0], spark_pts[i + 1][1], (185, 248, 255), 1)
        c.add_glow_line(spark_pts[i][0], spark_pts[i][1], spark_pts[i + 1][0], spark_pts[i + 1][1], (60, 220, 255), radius=4, intensity=0.55)
    for sx, sy in [(228, 75), (237, 82), (221, 91), (241, 94)]:
        c.px(sx, sy, (230, 254, 255))
        c.add_glow_circle(sx, sy, 4, (70, 220, 255), intensity=0.45)

    # 6. San hanh lang kim loai rong (y: 102..175) co luoi phoi canh & dai den neon xanh
    c.rect(0, 102, PW, 4, (14, 22, 44))
    c.rect(0, 103, PW, 2, (62, 104, 162))
    # Lan can kim loai ngan tuong va san
    for rx in range(44, 198, 12):
        c.rect(rx, 95, 2, 8, STEEL_HI)
    c.rect(44, 96, 154, 1, STEEL_HI)

    # Nen san kim loai toi dan tao do sau va khong gian chien dau rong
    c.vgrad(0, 106, PW, PH - 106, (24, 38, 70), (9, 15, 32))
    # Cac duong ke tam kim loai phoi canh
    for gy in (114, 124, 136, 150, 166):
        c.rect(0, gy, PW, 1, (14, 24, 48))
        c.rect(0, gy + 1, PW, 1, (38, 60, 100))
    cx_vp = PW // 2
    for base_x in range(-80, PW + 100, 26):
        top_x = int(cx_vp + (base_x - cx_vp) * 0.52)
        c.line(top_x, 106, base_x, PH - 1, (18, 30, 56), 1)

    # Dai den neon xanh doc mep san & 2 canh
    for nx in range(12, PW - 16, 36):
        c.rect(nx, 108, 16, 2, (72, 225, 255))
        c.add_glow_rect(nx, 108, 16, 2, (35, 175, 255), radius=7, intensity=0.42)
    for ny in (128, 148, 164):
        c.rect(4, ny, 8, 2, (56, 210, 255))
        c.rect(PW - 12, ny, 8, 2, (56, 210, 255))
        c.add_glow_rect(4, ny, 8, 2, (35, 170, 255), radius=6, intensity=0.35)
        c.add_glow_rect(PW - 12, ny, 8, 2, (35, 170, 255), radius=6, intensity=0.35)

    out_path = os.path.join(BG_DIR, "stage_1_background.png")
    c.finalize_and_save(out_path, darken_playfield=0.14)
    return out_path


# ==============================================================================
# MAN 2: PHONG THI NGHIEM ALIEN (stage_2_background.png)
# ==============================================================================
def _draw_containment_tank(c, x, y, w, h, rng, specimen_kind=0):
    """Ve be kinh chua chat long xanh la phat sang va bong sinh vat Alien ben trong."""
    ol = (6, 14, 18)
    cap_h = 7
    base_h = 8
    # Than kinh & chat long xanh neon
    gx, gy, gw, gh = x + 2, y + cap_h, w - 4, h - cap_h - base_h
    c.rect(gx - 1, gy, gw + 2, gh, ol)
    c.vgrad(gx, gy, gw, gh, (26, 175, 96), (78, 250, 128), dither=True)
    # Tam sang o giua be
    c.rect_alpha(gx + 2, gy + 1, max(2, gw - 4), gh - 2, (148, 255, 175), 0.35)

    # Bong sinh vat Alien bi ngam ben trong kinh (khong phai quai vat tu do)
    cx = gx + gw // 2
    cy = gy + int(gh * 0.44)
    sil = (14, 58, 38)
    sil_dk = (8, 38, 26)
    head_r = max(3, min(6, gw // 4))
    c.circle(cx, cy - 3, head_r, sil)
    c.circle(cx, cy - 3, max(2, head_r - 1), sil_dk)
    # Mat phat sang nhe ben trong bong
    c.px(cx - 1, cy - 3, (165, 255, 190))
    c.px(cx + 1, cy - 3, (165, 255, 190))
    # Xuc tu sinh vat ben trong be
    num_t = 4 if specimen_kind == 0 else 5
    for i in range(num_t):
        ang = -0.8 + i * (1.6 / max(1, num_t - 1))
        px0, py0 = cx + int(ang * (head_r * 0.7)), cy + head_r - 3
        px1 = cx + int(ang * (gw * 0.42))
        py1 = min(gy + gh - 3, cy + head_r + 8 + (i % 2) * 3)
        c.line(px0, py0, px1, py1, sil_dk, 1)
        c.px(px1, py1, sil)

    # Bot khi noi len & vet bong kinh doc
    for _ in range(max(4, gh // 6)):
        bx = rng.randint(gx + 1, gx + gw - 2)
        by = rng.randint(gy + 2, gy + gh - 3)
        c.px(bx, by, (215, 255, 225))
    c.rect_alpha(gx + 1, gy + 1, 2, gh - 2, (220, 255, 235), 0.42)
    c.rect_alpha(gx + gw - 2, gy + 2, 1, gh - 4, (190, 255, 215), 0.25)

    # Nap tren & chan de kim loai
    c.bevel_panel(x, y, w, cap_h, (34, 62, 74), (88, 152, 168), (16, 32, 42), ol, rivets=True)
    c.rect(x + 3, y + cap_h - 2, w - 6, 1, (110, 255, 170))
    c.bevel_panel(x, y + h - base_h, w, base_h, (30, 56, 68), (82, 144, 160), (14, 28, 38), ol, rivets=True)
    c.rect(x + 4, y + h - base_h + 2, w - 8, 2, (56, 220, 195))

    # Anh sang xanh la toa ra tu be chua
    c.add_glow_rect(gx, gy, gw, gh, (46, 235, 118), radius=12, intensity=0.58)


def build_stage_2():
    rng = random.Random(202)
    c = PixelCanvas(bg=(7, 18, 22))

    METAL_DK = (18, 36, 44)
    METAL_MD = (32, 60, 72)
    METAL_HI = (78, 134, 148)
    OL = (6, 12, 18)

    # 1. Nen tuong phong thi nghiem sau (xanh ngoc toi & luoi khung thep)
    c.vgrad(0, 18, PW, 88, (8, 24, 30), (16, 48, 52))
    for vx in range(10, PW, 22):
        c.rect(vx, 18, 3, 86, (12, 30, 38))
        c.rect(vx + 1, 18, 1, 86, (26, 54, 66))
    for hy in (36, 58, 80):
        c.rect(0, hy, PW, 2, (12, 28, 36))

    # Cua thong gio phat sang xanh la trong nen sau
    for gx in (92, 148):
        c.bevel_panel(gx, 32, 10, 18, (14, 38, 42), METAL_HI, METAL_DK, OL)
        for gy in range(35, 48, 3):
            c.rect(gx + 2, gy, 6, 2, (64, 245, 145))
            c.add_glow_rect(gx + 2, gy, 6, 2, (40, 220, 130), radius=5, intensity=0.32)

    # 2. Tran phong thi nghiem, he thong ong dan hoa chat & den canh bao do
    c.bevel_panel(0, 0, PW, 20, METAL_DK, METAL_HI, (10, 22, 28), OL)
    c.pipe_h(0, 3, PW, 5, (16, 44, 48), (38, 106, 98), (112, 236, 178))
    c.pipe_h(0, 11, 88, 4, (14, 38, 44), (36, 86, 92), (92, 192, 188))
    c.pipe_h(162, 11, 88, 4, (14, 38, 44), (36, 86, 92), (92, 192, 188))

    # Den canh bao do (Red warning beacons) 2 goc tren
    for wx in (14, 226):
        c.bevel_panel(wx - 2, 12, 14, 7, METAL_MD, METAL_HI, METAL_DK, OL)
        c.rect(wx, 14, 10, 3, (255, 58, 72))
        c.rect(wx + 2, 15, 6, 1, (255, 185, 190))
        c.add_glow_rect(wx, 14, 10, 3, (255, 42, 60), radius=10, intensity=0.65)

    # 3. 6 Be kinh chua sinh vat Alien hai ben (3 trai, 3 phai) + ong hoa chat noi len tran
    for tx, ty, tw, th, sk in [
        (6, 46, 20, 56, 0),
        (30, 32, 24, 70, 1),
        (58, 24, 26, 78, 0),
        (166, 24, 26, 78, 1),
        (196, 42, 20, 60, 0),
        (220, 30, 24, 72, 1),
    ]:
        c.pipe_v(tx + tw // 2 - 2, 15, 4, max(4, ty - 14), (14, 44, 42), (38, 128, 102), (112, 245, 178))
        _draw_containment_tank(c, tx, ty, tw, th, rng, sk)

    # 4. Trung tam phong thi nghiem: Loi nang luong xanh cyan-ngoc & 2 ban may tinh nghien cuu
    cx = PW // 2
    # Vong phat tia tren tran
    c.bevel_panel(cx - 28, 18, 56, 12, METAL_MD, METAL_HI, METAL_DK, OL, rivets=True)
    c.bevel_panel(cx - 18, 28, 36, 8, METAL_DK, METAL_HI, (10, 22, 28), OL)
    c.rect(cx - 12, 32, 24, 2, (92, 255, 192))
    c.add_glow_rect(cx - 12, 32, 24, 2, (56, 245, 175), radius=8, intensity=0.5)

    # Cot sang giua tu tren xuong bệ lo
    c.rect_alpha(cx - 12, 35, 24, 52, (48, 228, 210), 0.16)

    # Loi nang luong xanh ngoc-cyan trung tam
    core_y = 60
    c.add_glow_circle(cx, core_y, 26, (38, 225, 245), intensity=0.72)
    c.add_glow_circle(cx, core_y, 18, (88, 255, 195), intensity=0.55)
    c.circle(cx, core_y, 11, (32, 168, 228))
    c.circle(cx, core_y, 9, (78, 225, 255))
    c.circle(cx, core_y, 6, (175, 252, 255))
    c.circle(cx, core_y, 3, (240, 255, 255))
    # Vong quy dao nang luong
    c.circle(cx, core_y, 13, (96, 255, 210), 1)

    # Be lo phan ung trung tam
    c.bevel_panel(cx - 24, 86, 48, 8, METAL_MD, METAL_HI, METAL_DK, OL)
    c.bevel_panel(cx - 32, 93, 64, 10, METAL_DK, METAL_HI, (10, 20, 26), OL, rivets=True)
    c.rect(cx - 18, 88, 36, 2, (88, 255, 165))
    c.rect(cx - 24, 96, 48, 2, (62, 225, 255))
    c.add_glow_rect(cx - 24, 92, 48, 6, (50, 240, 180), radius=10, intensity=0.48)

    # 2 Ban may tinh & bang dieu khien hai ben loi trung tam
    for tx in (86, 146):
        c.bevel_panel(tx, 76, 18, 26, METAL_MD, METAL_HI, METAL_DK, OL, rivets=True)
        # Man hinh xanh cyan
        c.rect(tx + 2, 79, 14, 10, (16, 112, 168))
        c.rect(tx + 3, 80, 12, 8, (42, 198, 245))
        c.rect(tx + 4, 82, 8, 1, (205, 252, 255))
        c.rect(tx + 4, 84, 5, 1, (165, 248, 255))
        c.rect(tx + 4, 86, 9, 1, (110, 255, 195))
        # Den phim bam
        c.px(tx + 4, 93, (78, 255, 145))
        c.px(tx + 7, 93, (255, 72, 82))
        c.px(tx + 10, 93, (78, 225, 255))
        c.add_glow_rect(tx + 2, 79, 14, 10, (46, 210, 255), radius=7, intensity=0.45)

    # 5. Hoi doc xanh (Green toxic mist) bay la la duoi chan cac be chua
    for mx, my, mr in [
        (18, 100, 18), (48, 102, 20), (74, 100, 16),
        (176, 100, 18), (206, 102, 20), (234, 100, 18),
    ]:
        c.add_glow_circle(mx, my, mr, (42, 230, 122), intensity=0.38)

    # 6. San kim loai rong de chien dau (y: 103..175)
    c.rect(0, 102, PW, 4, (10, 24, 28))
    c.rect(0, 103, PW, 2, (62, 168, 152))
    c.vgrad(0, 106, PW, PH - 106, (18, 42, 46), (8, 18, 24))

    for gy in (114, 125, 138, 153, 168):
        c.rect(0, gy, PW, 1, (10, 24, 28))
        c.rect(0, gy + 1, PW, 1, (32, 72, 74))
    for base_x in range(-80, PW + 100, 28):
        top_x = int(cx + (base_x - cx) * 0.50)
        c.line(top_x, 106, base_x, PH - 1, (14, 34, 38), 1)

    # Duong ong hoa chat phat sang duoi san & hat nang luong
    for nx in range(14, PW - 16, 40):
        c.rect(nx, 108, 18, 2, (74, 255, 168))
        c.add_glow_rect(nx, 108, 18, 2, (42, 235, 145), radius=7, intensity=0.42)
    for _ in range(36):
        px = rng.randint(8, PW - 8)
        py = rng.randint(24, PH - 12)
        col = (128, 255, 185) if rng.random() < 0.7 else (92, 238, 255)
        c.px(px, py, col)
        c.add_glow_circle(px, py, 3, col, intensity=0.32)

    out_path = os.path.join(BG_DIR, "stage_2_background.png")
    c.finalize_and_save(out_path, darken_playfield=0.14)
    return out_path


# ==============================================================================
# MAN 3: KHU VUC TO ALIEN - BOSS ARENA (stage_3_background.png)
# ==============================================================================
def _draw_crystal_cluster(c, x, y, scale=1.0, flip=1):
    """Ve cum tinh the nang luong tim / hong neon sac net."""
    crystals = [
        (0, 0, int(6 * scale), int(22 * scale), -0.25 * flip, (205, 68, 255), (255, 180, 255)),
        (int(6 * scale * flip), 2, int(5 * scale), int(16 * scale), 0.18 * flip, (240, 62, 188), (255, 200, 240)),
        (int(-5 * scale * flip), 3, int(4 * scale), int(12 * scale), -0.45 * flip, (162, 52, 238), (235, 155, 255)),
    ]
    for ox, oy, w, h, tilt, col_mid, col_hi in crystals:
        bx, by = x + ox, y + oy
        tx = int(bx + tilt * h)
        ty = by - h
        pts = [
            (bx - w // 2, by),
            (bx - w // 2 - 1, by - h // 2),
            (tx, ty),
            (bx + w // 2 + 1, by - h // 2),
            (bx + w // 2, by),
        ]
        c.poly(pts, col_mid, (26, 8, 42))
        # Mat phan sang ben sang
        hi_pts = [(bx - w // 2, by - 1), (bx - w // 2, by - h // 2), (tx, ty), (bx, by - 2)]
        c.poly(hi_pts, col_hi)
        c.add_glow_circle(tx, ty + h // 3, int(12 * scale), col_mid, intensity=0.52)


def _draw_alien_egg(c, cx, cy, rx, ry):
    """Ve trung Alien tim dam co gan do-cam phat sang."""
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            nx = dx / float(rx)
            ny = dy / float(ry)
            # Hinh trung thuon nhon phia tren
            taper = 1.0 - 0.22 * max(0.0, -ny)
            if (nx / taper) ** 2 + ny * ny <= 1.0:
                if (nx / taper) ** 2 + ny * ny >= 0.82:
                    c.px(cx + dx, cy + dy, (18, 6, 32))
                else:
                    lit = max(0.0, -0.45 * nx - 0.5 * ny + 0.5)
                    vein = abs(math.sin(nx * 6.5 + math.cos(ny * 5.0))) < 0.14
                    if vein and ny > -0.65:
                        c.px(cx + dx, cy + dy, (255, 108, 48) if lit > 0.35 else (215, 42, 68))
                    else:
                        col = (108, 44, 152) if lit > 0.55 else ((64, 22, 102) if lit > 0.28 else (36, 12, 62))
                        c.px(cx + dx, cy + dy, col)
    c.add_glow_circle(cx, cy, max(rx, ry) + 6, (235, 58, 92), intensity=0.35)


def _draw_tentacle(c, pts, base_r=6, end_r=2):
    """Ve xuc tu Alien phan dot 3 lop (vien den -> than tim -> dot phan quang hong) khong bi de vien."""
    samples = []
    total = len(pts) - 1
    for i in range(total):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(4, int(math.hypot(x1 - x0, y1 - y0)))
        for s in range(steps + 1):
            t_seg = s / float(steps)
            t_all = (i + t_seg) / float(max(1, total))
            x = int(x0 + (x1 - x0) * t_seg)
            y = int(y0 + (y1 - y0) * t_seg)
            r = max(1, int(round(base_r * (1.0 - t_all) + end_r * t_all)))
            samples.append((x, y, r))
    # Lop 1: Vien den day
    for x, y, r in samples:
        c.circle(x, y, r + 1, (18, 5, 32))
    # Lop 2: Than xuc tu tim dam
    for x, y, r in samples:
        c.circle(x, y, r, (88, 26, 132))
    # Lop 3: Phan dot noi hong-tim & giac hut
    for idx, (x, y, r) in enumerate(samples):
        if idx % 5 == 0:
            c.circle(x - 1, y - 1, max(1, r - 1), (168, 52, 198))
            c.px(x - 1, y - 1, (238, 128, 248))
        elif idx % 5 == 2:
            c.circle(x, y, max(1, r - 2), (56, 16, 92))
        if idx % 7 == 0 and r >= 3:
            c.px(x + r - 1, y + 1, (245, 72, 138))


def build_stage_3():
    rng = random.Random(303)
    c = PixelCanvas(bg=(16, 6, 28))

    # 1. Nen hang o Alien nhieu tang sau (tim dam -> hong tim huyen ao)
    c.vgrad(0, 0, PW, 112, (22, 8, 44), (58, 18, 86))

    # Cac vach da hang o xa (silhouette 2 lop)
    far_poly = [(0, 112)]
    for x in range(0, PW + 10, 10):
        y = int(62 + 16 * math.sin(x * 0.055) + rng.randint(-6, 6))
        far_poly.append((x, y))
    far_poly.append((PW, 112))
    c.poly(far_poly, (36, 12, 64))

    # Khoi tim & anh sang do lan toa sau nen
    c.add_glow_circle(PW // 2, 58, 72, (195, 26, 86), intensity=0.45)
    c.add_glow_circle(48, 88, 46, (158, 36, 224), intensity=0.35)
    c.add_glow_circle(202, 88, 46, (158, 36, 224), intensity=0.35)

    # 2. Nhu da sinh hoc & vom tran hang o Alien (nhu da nhon tu nhien co phan sang)
    ceil_pts = []
    for x in range(0, PW + 1, 6):
        drop = 12 + int(14 * abs(math.sin(x * 0.082 + 0.4))) + (9 if (x // 6) % 4 == 0 else (4 if (x // 6) % 2 == 0 else 0))
        ceil_pts.append((x, drop))
    ceil_poly = [(0, 0), (PW, 0)] + list(reversed(ceil_pts))
    c.poly(ceil_poly, (32, 10, 56), (14, 4, 24))
    # Cac khoi nhu da phan sang 3D ben trong tran hang
    for i in range(0, len(ceil_pts) - 2, 2):
        x0, y0 = ceil_pts[i]
        x1, y1 = ceil_pts[i + 1]
        x2, y2 = ceil_pts[i + 2]
        if y1 >= y0 and y1 >= y2:
            c.poly([(x0, 0), (x1, y1 - 1), ((x0 + x1) // 2, 0)], (64, 24, 104))
            c.poly([(x1, y1 - 1), (x2, 0), ((x1 + x2) // 2, 0)], (22, 7, 40))

    # 3. Cac xuc tu khong lo bam tren tuong vay quanh loi nang luong trung tam
    cx, cy = PW // 2, 54
    tentacles = [
        [(cx - 10, cy + 4), (cx - 28, cy - 12), (cx - 48, cy + 4), (cx - 66, cy + 36), (cx - 78, 104)],
        [(cx + 10, cy + 4), (cx + 28, cy - 12), (cx + 48, cy + 4), (cx + 66, cy + 36), (cx + 78, 104)],
        [(cx - 12, cy + 12), (cx - 32, cy + 16), (cx - 44, cy + 38), (cx - 52, 106)],
        [(cx + 12, cy + 12), (cx + 32, cy + 16), (cx + 44, cy + 38), (cx + 52, 106)],
        [(cx - 14, cy - 8), (cx - 36, cy - 26), (cx - 68, cy - 22), (cx - 98, 22)],
        [(cx + 14, cy - 8), (cx + 36, cy - 26), (cx + 68, cy - 22), (cx + 98, 22)],
        [(0, 42), (18, 56), (24, 78), (12, 104)],
        [(PW - 1, 44), (PW - 18, 58), (PW - 22, 82), (PW - 10, 104)],
    ]
    for pts in tentacles:
        _draw_tentacle(c, pts, base_r=6, end_r=2)

    # 4. Loi nang luong DO khong lo o phia sau trung tam (nhip tim do ruc)
    # Vong khung sinh hoc bao quanh loi
    c.circle(cx, cy, 22, (24, 6, 36))
    c.circle(cx, cy, 20, (92, 20, 68))
    c.circle(cx, cy, 17, (148, 22, 62))
    c.circle(cx, cy, 14, (220, 32, 66))
    c.circle(cx, cy, 10, (255, 68, 92))
    c.circle(cx, cy, 6, (255, 165, 175))
    c.circle(cx, cy, 3, (255, 240, 245))
    # Tia chu thap sang choi tu tam loi do
    c.line(cx - 15, cy, cx + 15, cy, (255, 210, 220), 1)
    c.line(cx, cy - 15, cx, cy + 15, (255, 210, 220), 1)
    c.add_glow_circle(cx, cy, 42, (255, 36, 76), intensity=0.82)
    c.add_glow_circle(cx, cy, 22, (255, 118, 148), intensity=0.62)

    # Cong to sinh hoc (Hive Bio-Arch) ben phai
    c.circle(224, 84, 18, (24, 8, 40))
    c.circle(224, 84, 15, (72, 24, 108))
    c.bevel_panel(214, 82, 20, 24, (42, 18, 68), (108, 48, 156), (22, 8, 38), (14, 4, 24))
    c.circle(224, 72, 5, (255, 48, 86))
    c.circle(224, 72, 2, (255, 210, 220))
    c.add_glow_circle(224, 72, 12, (255, 38, 82), intensity=0.58)

    # 5. Trung Alien & cum tinh the tim phat sang o hai ben
    _draw_alien_egg(c, 32, 92, 9, 13)
    _draw_alien_egg(c, 50, 96, 7, 10)
    _draw_alien_egg(c, 194, 94, 8, 12)
    _draw_alien_egg(c, 174, 98, 6, 9)

    _draw_crystal_cluster(c, 14, 104, scale=1.15, flip=1)
    _draw_crystal_cluster(c, 74, 105, scale=0.85, flip=1)
    _draw_crystal_cluster(c, 162, 105, scale=0.85, flip=-1)
    _draw_crystal_cluster(c, 238, 104, scale=1.1, flip=-1)

    # 6. San dau Boss rong voi cac khe nut phat sang DO (y: 105..175)
    c.rect(0, 104, PW, 3, (124, 42, 178))
    c.vgrad(0, 107, PW, PH - 107, (38, 16, 62), (16, 6, 28))

    # Gach da sinh hoc tren san dau
    for gy in (116, 128, 142, 158):
        c.rect(0, gy, PW, 1, (16, 6, 30))
        c.rect(0, gy + 1, PW, 1, (64, 28, 102))
    for base_x in range(-60, PW + 80, 28):
        top_x = int(cx + (base_x - cx) * 0.56)
        c.line(top_x, 107, base_x, PH - 1, (24, 10, 44), 1)

    # Cac khe nut phat sang DO duoi mat dat (Glowing crimson fissures co nhanh nho sac net)
    fissures = [
        [(26, 114), (40, 123), (34, 136), (52, 149), (46, 166)],
        [(40, 123), (54, 129), (62, 138)],
        [(116, 112), (124, 124), (118, 136), (130, 149), (125, 166)],
        [(118, 136), (104, 146), (94, 158)],
        [(214, 114), (200, 125), (208, 138), (190, 152), (196, 167)],
        [(200, 125), (184, 132), (176, 142)],
    ]
    for fpts in fissures:
        for i in range(len(fpts) - 1):
            x0, y0 = fpts[i]
            x1, y1 = fpts[i + 1]
            c.line(x0, y0, x1, y1, (220, 32, 68), 2)
            c.line(x0, y0, x1, y1, (255, 155, 120), 1)
            c.add_glow_line(x0, y0, x1, y1, (255, 36, 72), radius=4, intensity=0.45)

    # Anh sang hong-do bốc len ngay duoi loi trung tam
    c.add_glow_circle(cx, 108, 30, (255, 58, 155), intensity=0.55)

    # Hat nang luong tim & do bay khap hang o
    for _ in range(48):
        px = rng.randint(6, PW - 6)
        py = rng.randint(16, PH - 8)
        col = (255, 92, 135) if rng.random() < 0.55 else (218, 110, 255)
        c.px(px, py, col)
        c.add_glow_circle(px, py, 3, col, intensity=0.35)

    out_path = os.path.join(BG_DIR, "stage_3_background.png")
    c.finalize_and_save(out_path, darken_playfield=0.12)
    return out_path


def main():
    os.makedirs(BG_DIR, exist_ok=True)
    p1 = build_stage_1()
    p2 = build_stage_2()
    p3 = build_stage_3()

    # Dong bo them vao thu muc con cu (stage_1/2/3) de khong con anh cu trung lap
    legacy_pairs = [
        (p1, os.path.join(BG_DIR, "stage_1", "bg_stage_1.png")),
        (p2, os.path.join(BG_DIR, "stage_2", "bg_stage_2.png")),
        (p3, os.path.join(BG_DIR, "stage_3", "bg_stage_3.png")),
    ]
    for src, dst in legacy_pairs:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)

    print("GENERATED_3_STAGE_BACKGROUNDS_OK:")
    for p in (p1, p2, p3):
        img = cv2.imread(p)
        print(f"  - {p} -> {img.shape[1]}x{img.shape[0]}")


if __name__ == "__main__":
    main()
