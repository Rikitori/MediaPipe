"""
Tao bo 12 Tile & Prop Pixel Art Khoa Hoc Vien Tuong sac net (48x48 & 64x64 RGBA)
cho 3 ban do rieng biet cua ALIEN HUNTER - MEDIAPIPE:
- Map 1 (Research Lab): San thep khang khuan + mach quang hoc Cyan + tuong bulkhead nghien cuu
- Map 2 (Power Control): San luoi cong nghiep + duong dan dien Ho Phach + tuong lo phan ung soc canh bao
- Map 3 (Command Center): San da den huyen + luoi holo Tim/Lam + tuong trung tam chi huy
- Props: Cua khoa, Cua mo, Thung thiet bi, Be xuat phat, Buong giai cuu Cryo, Tram dieu khien Terminal
"""

import os
from PIL import Image, ImageDraw

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_DIR = os.path.join(BASE_DIR, "assets", "station", "env")


def _px_rect(d, x0, y0, x1, y1, fill=None, outline=None):
    d.rectangle((x0, y0, x1, y1), fill=fill, outline=outline)


def _add_rivets(img, coords, hi_col, sh_col):
    for rx, ry in coords:
        if 0 <= rx < img.width - 1 and 0 <= ry < img.height - 1:
            img.putpixel((rx, ry), hi_col)
            img.putpixel((rx + 1, ry + 1), sh_col)


def build_floor_lab():
    S = 48
    img = Image.new("RGBA", (S, S), (15, 24, 40, 255))
    d = ImageDraw.Draw(img)
    # Vien ranh kim loai chim
    _px_rect(d, 0, 0, S - 1, S - 1, outline=(9, 15, 26, 255))
    _px_rect(d, 1, 1, S - 2, S - 2, fill=(20, 32, 52, 255), outline=(34, 56, 86, 255))
    # 4 tam panel thep khang khuan
    panels = [(3, 3, 21, 21), (26, 3, 44, 21), (3, 26, 21, 44), (26, 26, 44, 44)]
    for x0, y0, x1, y1 in panels:
        _px_rect(d, x0, y0, x1, y1, fill=(23, 37, 60, 255), outline=(14, 22, 38, 255))
        d.line((x0 + 1, y0 + 1, x1 - 1, y0 + 1), fill=(40, 66, 100, 255))
        d.line((x0 + 1, y0 + 1, x0 + 1, y1 - 1), fill=(36, 58, 90, 255))
    # Mach dan quang hoc Cyan giua san
    _px_rect(d, 22, 2, 25, S - 3, fill=(12, 20, 34, 255))
    _px_rect(d, 2, 22, S - 3, 25, fill=(12, 20, 34, 255))
    d.line((23, 3, 23, S - 4), fill=(36, 148, 196, 220))
    d.line((3, 23, S - 4, 23), fill=(36, 148, 196, 220))
    _px_rect(d, 22, 22, 25, 25, fill=(64, 236, 255, 255), outline=(16, 68, 96, 255))
    _add_rivets(
        img,
        [(5, 5), (18, 5), (28, 5), (41, 5), (5, 41), (18, 41), (28, 41), (41, 41)],
        (72, 114, 160, 255),
        (10, 16, 28, 255),
    )
    return img


def build_floor_power():
    S = 48
    img = Image.new("RGBA", (S, S), (12, 11, 20, 255))
    d = ImageDraw.Draw(img)
    _px_rect(d, 0, 0, S - 1, S - 1, outline=(8, 8, 14, 255))
    _px_rect(d, 1, 1, S - 2, S - 2, fill=(24, 22, 36, 255), outline=(48, 44, 68, 255))
    # Nan luoi thep cong nghiep (industrial grating)
    _px_rect(d, 5, 5, S - 6, S - 6, fill=(14, 13, 22, 255), outline=(38, 34, 54, 255))
    for gy in range(8, S - 7, 4):
        d.line((6, gy, S - 7, gy), fill=(34, 32, 50, 255))
        d.line((6, gy + 1, S - 7, gy + 1), fill=(22, 20, 34, 255))
    for gx in range(10, S - 8, 8):
        d.line((gx, 6, gx, S - 7), fill=(44, 40, 62, 255))
    # Thanh dan nang luong Ho Phach (Amber energy busbars)
    _px_rect(d, 3, 13, S - 4, 16, fill=(44, 28, 18, 255), outline=(18, 12, 10, 255))
    d.line((4, 14, S - 5, 14), fill=(245, 148, 46, 235))
    d.line((4, 15, S - 5, 15), fill=(168, 88, 24, 235))
    _px_rect(d, 3, 31, S - 4, 34, fill=(44, 28, 18, 255), outline=(18, 12, 10, 255))
    d.line((4, 32, S - 5, 32), fill=(245, 148, 46, 235))
    d.line((4, 33, S - 5, 33), fill=(168, 88, 24, 235))
    _add_rivets(img, [(3, 3), (43, 3), (3, 43), (43, 43)], (110, 98, 136, 255), (10, 8, 16, 255))
    return img


def build_floor_cmd():
    S = 48
    img = Image.new("RGBA", (S, S), (10, 15, 28, 255))
    d = ImageDraw.Draw(img)
    _px_rect(d, 0, 0, S - 1, S - 1, outline=(6, 10, 20, 255))
    _px_rect(d, 1, 1, S - 2, S - 2, fill=(15, 23, 42, 255), outline=(30, 48, 84, 255))
    # Tam obsidian vach cheo tactical
    _px_rect(d, 5, 5, S - 6, S - 6, fill=(18, 28, 50, 255), outline=(42, 68, 116, 255))
    _px_rect(d, 11, 11, S - 12, S - 12, fill=(14, 21, 38, 255), outline=(98, 62, 184, 220))
    # Tam holo diamond chinh giua
    diamond = [(24, 16), (31, 24), (24, 31), (16, 24)]
    d.polygon(diamond, fill=(24, 38, 72, 255), outline=(156, 92, 255, 240))
    _px_rect(d, 23, 23, 25, 25, fill=(76, 228, 255, 255))
    # Cac vach goc neon
    for cx, cy, sx, sy in ((6, 6, 1, 1), (41, 6, -1, 1), (6, 41, 1, -1), (41, 41, -1, -1)):
        d.line((cx, cy, cx + sx * 4, cy), fill=(64, 200, 245, 220))
        d.line((cx, cy, cx, cy + sy * 4), fill=(64, 200, 245, 220))
    return img


def _build_wall_base(top_dark, top_mid, top_hi, face_dark, face_mid, neon_main, neon_hi, hazard=False):
    S = 48
    img = Image.new("RGBA", (S, S), (*top_dark, 255))
    d = ImageDraw.Draw(img)
    # Vien den pixel ngoai cung
    _px_rect(d, 0, 0, S - 1, S - 1, outline=(6, 9, 16, 255))
    # Phan mai tuong top-down (y: 1..30)
    _px_rect(d, 1, 1, S - 2, 30, fill=(*top_mid, 255), outline=(*top_hi, 255))
    _px_rect(d, 4, 4, S - 5, 26, fill=(*top_dark, 255), outline=(*top_hi, 180))
    # Go giap noi giua mai tuong
    _px_rect(d, 8, 8, S - 9, 22, fill=(*top_mid, 255))
    d.line((8, 8, S - 9, 8), fill=(*top_hi, 255))
    d.line((8, 9, 8, 22), fill=(*top_hi, 220))
    # Dai den neon cong nghe (y: 28..31)
    _px_rect(d, 3, 28, S - 4, 31, fill=(10, 14, 24, 255))
    d.line((5, 29, S - 6, 29), fill=(*neon_hi, 255))
    d.line((5, 30, S - 6, 30), fill=(*neon_main, 255))
    # Mat dung truoc tuong 3D (y: 32..46)
    _px_rect(d, 1, 32, S - 2, S - 2, fill=(*face_mid, 255), outline=(*face_dark, 255))
    if hazard:
        # Soc canh bao vang-den Pixel Art cho khu Lo Phan Ung
        for hx in range(-12, S, 8):
            d.polygon(
                [(max(2, hx), 34), (min(S - 3, hx + 4), 34), (min(S - 3, hx + 10), 44), (max(2, hx + 6), 44)],
                fill=(218, 146, 36, 255),
            )
        _px_rect(d, 1, 32, S - 2, 34, fill=(*face_dark, 255))
        _px_rect(d, 1, 44, S - 2, 46, fill=(*face_dark, 255))
    else:
        for px_x in (6, 18, 30):
            _px_rect(d, px_x, 35, px_x + 10, 44, fill=(*face_dark, 255), outline=(*top_hi, 150))
            img.putpixel((px_x + 2, 37), (*neon_hi, 255))
    _add_rivets(img, [(5, 5), (41, 5), (5, 24), (41, 24)], (*top_hi, 255), (8, 10, 18, 255))
    return img


def build_doors():
    S = 48
    # Cua khoa an ninh
    dl = Image.new("RGBA", (S, S), (18, 14, 24, 255))
    d = ImageDraw.Draw(dl)
    _px_rect(d, 0, 0, S - 1, S - 1, fill=(32, 18, 28, 255), outline=(8, 8, 14, 255))
    _px_rect(d, 2, 2, S - 3, S - 3, fill=(48, 22, 36, 255), outline=(255, 64, 88, 255))
    # 2 canh cua thep dong chat
    _px_rect(d, 5, 5, 22, S - 6, fill=(62, 28, 44, 255), outline=(120, 44, 68, 255))
    _px_rect(d, 25, 5, S - 6, S - 6, fill=(62, 28, 44, 255), outline=(120, 44, 68, 255))
    d.line((23, 4, 23, S - 5), fill=(255, 90, 110, 255))
    d.line((24, 4, 24, S - 5), fill=(18, 10, 16, 255))
    # Khoa trung tam phat sang do
    _px_rect(d, 16, 16, 31, 31, fill=(28, 12, 20, 255), outline=(255, 76, 98, 255))
    _px_rect(d, 20, 20, 27, 27, fill=(255, 64, 88, 255), outline=(255, 210, 220, 255))

    # Cua da mo
    do = Image.new("RGBA", (S, S), (14, 28, 42, 235))
    d2 = ImageDraw.Draw(do)
    _px_rect(d2, 0, 0, S - 1, S - 1, outline=(8, 14, 24, 255))
    _px_rect(d2, 1, 1, 8, S - 2, fill=(44, 72, 104, 255), outline=(72, 236, 255, 255))
    _px_rect(d2, S - 9, 1, S - 2, S - 2, fill=(44, 72, 104, 255), outline=(72, 236, 255, 255))
    for gy in (12, 24, 36):
        d2.line((11, gy, S - 12, gy), fill=(64, 238, 158, 190))
    return dl, do


def build_crate():
    S = 48
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    _px_rect(d, 3, 3, S - 4, S - 4, fill=(10, 14, 24, 255))
    _px_rect(d, 4, 4, S - 5, S - 5, fill=(38, 54, 78, 255), outline=(92, 148, 202, 255))
    _px_rect(d, 8, 8, S - 9, S - 9, fill=(26, 38, 58, 255), outline=(58, 92, 134, 255))
    # Nep cheo gia co kim loai
    d.line((9, 9, S - 10, S - 10), fill=(52, 76, 110, 255), width=3)
    d.line((S - 10, 9, 9, S - 10), fill=(52, 76, 110, 255), width=3)
    # Loi nang luong giua thung
    _px_rect(d, 17, 17, 30, 30, fill=(20, 32, 50, 255), outline=(72, 234, 255, 255))
    _px_rect(d, 21, 21, 26, 26, fill=(64, 236, 255, 255))
    _add_rivets(img, [(6, 6), (40, 6), (6, 40), (40, 40)], (170, 216, 255, 255), (12, 18, 30, 255))
    return img


def build_spawn_pad():
    S = 48
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((3, 3, S - 4, S - 4), fill=(12, 42, 46, 220), outline=(10, 16, 26, 255), width=2)
    d.ellipse((5, 5, S - 6, S - 6), fill=(16, 58, 62, 220), outline=(64, 242, 168, 255), width=2)
    d.ellipse((11, 11, S - 12, S - 12), fill=(20, 82, 86, 210), outline=(82, 236, 255, 240), width=1)
    d.polygon([(24, 11), (34, 32), (24, 27), (14, 32)], fill=(96, 255, 184, 255), outline=(14, 48, 42, 255))
    return img


def build_rescue_pod():
    S = 64
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Khung de thep buong Cryo
    d.rounded_rectangle((7, 5, 57, 59), radius=12, fill=(10, 16, 28, 255))
    d.rounded_rectangle((8, 6, 56, 58), radius=11, fill=(30, 50, 82, 255), outline=(96, 178, 232, 255), width=2)
    # Khoang kinh Cryo sang xanh ngoc
    d.rounded_rectangle((14, 12, 50, 48), radius=9, fill=(24, 116, 168, 215), outline=(88, 242, 255, 255), width=2)
    d.rounded_rectangle((18, 16, 28, 38), radius=4, fill=(168, 246, 255, 110))
    # Bang trang thai sinh ton phia duoi
    _px_rect(d, 18, 50, 46, 56, fill=(18, 26, 44, 255), outline=(255, 212, 78, 255))
    _px_rect(d, 21, 52, 31, 54, fill=(64, 242, 156, 255))
    _px_rect(d, 34, 52, 43, 54, fill=(255, 214, 82, 255))
    return img


def build_terminal_console():
    S = 64
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((5, 9, 59, 55), radius=7, fill=(8, 12, 22, 255))
    d.rounded_rectangle((6, 10, 58, 54), radius=6, fill=(34, 44, 74, 255), outline=(176, 94, 255, 255), width=2)
    # Man hinh holo song nang luong
    _px_rect(d, 11, 15, 53, 36, fill=(12, 56, 92, 255), outline=(68, 236, 255, 255))
    for gy in range(18, 35, 4):
        d.line((13, gy, 51, gy), fill=(22, 86, 134, 255))
    d.line((14, 26, 22, 26, 26, 19, 32, 32, 37, 22, 43, 26, 50, 26), fill=(86, 255, 184, 255), width=2)
    # Ban phim dieu khien pixel
    for idx, bx in enumerate((13, 24, 35, 46)):
        col = (255, 196, 72, 255) if idx % 2 == 0 else (72, 232, 255, 255)
        _px_rect(d, bx, 40, bx + 6, 45, fill=col, outline=(14, 20, 36, 255))
    _px_rect(d, 16, 48, 48, 50, fill=(166, 92, 255, 255))
    return img


def generate_all_tiles():
    os.makedirs(ENV_DIR, exist_ok=True)
    build_floor_lab().save(os.path.join(ENV_DIR, "floor_lab.png"))
    build_floor_power().save(os.path.join(ENV_DIR, "floor_power.png"))
    build_floor_cmd().save(os.path.join(ENV_DIR, "floor_cmd.png"))

    _build_wall_base(
        (22, 34, 54), (34, 52, 80), (82, 136, 192),
        (16, 26, 44), (26, 40, 66), (38, 192, 236), (112, 246, 255), hazard=False
    ).save(os.path.join(ENV_DIR, "wall_lab.png"))

    _build_wall_base(
        (30, 26, 44), (46, 38, 66), (110, 92, 152),
        (20, 16, 30), (34, 28, 48), (235, 132, 38), (255, 196, 86), hazard=True
    ).save(os.path.join(ENV_DIR, "wall_power.png"))

    _build_wall_base(
        (16, 26, 48), (26, 42, 74), (76, 122, 204),
        (12, 18, 36), (20, 32, 58), (156, 78, 255), (212, 152, 255), hazard=False
    ).save(os.path.join(ENV_DIR, "wall_cmd.png"))

    dl, do = build_doors()
    dl.save(os.path.join(ENV_DIR, "door_locked.png"))
    do.save(os.path.join(ENV_DIR, "door_open.png"))
    build_crate().save(os.path.join(ENV_DIR, "obstacle_crate.png"))
    build_spawn_pad().save(os.path.join(ENV_DIR, "spawn_pad.png"))
    build_rescue_pod().save(os.path.join(ENV_DIR, "rescue_pod.png"))
    build_terminal_console().save(os.path.join(ENV_DIR, "terminal_console.png"))
    print(f"Generated 12 Sci-Fi Pixel Art tiles in {ENV_DIR}")


if __name__ == "__main__":
    generate_all_tiles()
