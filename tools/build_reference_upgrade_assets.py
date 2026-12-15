"""
Tao & tai tao toan bo tai nguyen 2D Sci-Fi PNG nen trong suot & Sprite Sheet chuan
theo anh tham chieu KẺ SĂN ALIEN (media_1797062542515_2cc24063.jpg):
- Nhan vat chinh Tho San Alien dang nguoi mac giap xanh duong & den, toc trang, kinh/mat phat sang cyan, sung nang luong.
- 3 Phan than dang nguoi (TUYET DOI KHONG DUNG MAY BAY).
- 5 Ky nang nhan vat (Bao Dan, Khien Nang Luong, Ten Lua Truy Duoi, Phan Than Thien Loi, Vo Luong Khong Xu).
- Boss Man 4: Hac Anh Thong Linh (30.000 HP, 3 giai doan, 4 chieu thuc).
- Boss Man 5: Vuong Chu Hu Khong (50.000 HP, 3 giai doan, 4 chieu thuc).
- Hieu ung, Background 6 man, UI icons, am thanh & SPRITE_GUIDE.md.
"""

import math
import os
import shutil
import wave
import numpy as np
from PIL import Image, ImageDraw

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")


def _ensure(path):
    os.makedirs(path, exist_ok=True)
    return path


def _save_sheet(frames, out_path, cols=None):
    """Ghep cac frame dong nhat kich thuoc thanh sprite sheet nen trong suot."""
    if not frames:
        return (0, 0, 0, 0)
    fw, fh = frames[0].size
    n = len(frames)
    cols = cols or n
    rows = math.ceil(n / cols)
    sheet = Image.new("RGBA", (fw * cols, fh * rows), (0, 0, 0, 0))
    for i, fr in enumerate(frames):
        r, c = divmod(i, cols)
        sheet.paste(fr, (c * fw, r * fh), fr)
    _ensure(os.path.dirname(out_path))
    sheet.save(out_path)
    return (rows, cols, fw, fh)


def _save_frames(frames, folder, prefix):
    _ensure(folder)
    for i, fr in enumerate(frames, start=1):
        fr.save(os.path.join(folder, f"{prefix}_{i}.png"))


def _draw_capsule(d, p0, p1, r, fill, outline=None):
    x0, y0 = p0
    x1, y1 = p1
    d.line((x0, y0, x1, y1), fill=fill, width=max(1, int(r * 2)))
    d.ellipse((x0 - r, y0 - r, x0 + r, y0 + r), fill=fill, outline=outline)
    d.ellipse((x1 - r, y1 - r, x1 + r, y1 + r), fill=fill, outline=outline)


def draw_hunter_frame(
    size=128,
    pose="idle",
    phase=0.0,
    facing=1,
    armor_tint=(22, 40, 88),
    neon=(56, 232, 255),
    gun=True,
    alpha_mult=1.0,
    is_clone=False,
):
    """
    Ve nhan vat Tho San Alien dang nguoi 2D theo anh tham chieu:
    - Toc trang bac nhon, kinh/bit mat den phat sang xanh cyan, mu bao ho cong nghe.
    - Giap xanh duong & den voi duong vien neon cyan o vai, nguc, tay va chan.
    - Vi tri chan dong nhat o y ~ 112/128.
    """
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = size // 2
    foot_y = int(size * 0.88)

    # Tinh toan offset theo pose
    bob = int(round(math.sin(phase * math.tau) * (2.5 if pose == "idle" else 4.0)))
    lean = 0
    leg_swing = 0.0
    arm_raise = 0.0
    dodge_dx = 0
    recoil = 0
    if pose == "run":
        leg_swing = math.sin(phase * math.tau) * 14
        lean = 5 * facing
    elif pose == "dodge":
        dodge_dx = int(math.sin(phase * math.pi) * 10 * facing)
        lean = 10 * facing
        bob -= 6
    elif pose == "shoot":
        recoil = int(math.sin(phase * math.pi) * 4)
        lean = -2 * facing
    elif pose == "skill":
        arm_raise = -16
        bob -= 4
    elif pose == "hurt":
        lean = -8 * facing
        bob += 2
    elif pose == "victory":
        arm_raise = -22
        bob -= 3
    elif pose == "death":
        fall = min(1.0, phase * 1.15)
        lean = int(-26 * fall * facing)
        bob += int(24 * fall)

    bx = cx + dodge_dx + lean // 2 - recoil * facing
    hip_y = foot_y - 34 + bob
    chest_y = hip_y - 24
    head_y = chest_y - 20

    dark_armor = (12, 16, 28, 255)
    mid_armor = (*armor_tint, 255)
    hi_armor = (min(255, armor_tint[0] + 38), min(255, armor_tint[1] + 62), min(255, armor_tint[2] + 92), 255)
    neon_c = (*neon, 255)
    hair_c = (232, 242, 255, 255)
    skin_c = (228, 198, 182, 255)

    if is_clone:
        # Phan than co vien hao quang thien loi xanh sang
        d.ellipse((bx - 28, chest_y - 26, bx + 28, foot_y + 4), outline=(80, 235, 255, 110), width=2)

    # 1. Chan (giu vi tri chan nhat quan)
    l_foot_x = bx - 9 + int(leg_swing)
    r_foot_x = bx + 9 - int(leg_swing)
    _draw_capsule(d, (bx - 7, hip_y), (l_foot_x, foot_y - 4), 5, dark_armor, outline=hi_armor)
    _draw_capsule(d, (bx + 7, hip_y), (r_foot_x, foot_y - 4), 5, dark_armor, outline=hi_armor)
    # Giap goi & giay neon
    for fx in (l_foot_x, r_foot_x):
        d.rectangle((fx - 6, foot_y - 8, fx + 6, foot_y), fill=mid_armor, outline=neon_c)
        d.line((fx - 4, foot_y - 14, fx + 4, foot_y - 14), fill=neon_c, width=2)

    # 2. Ao choang / giap than & vai
    torso_poly = [
        (bx - 16, chest_y - 8),
        (bx + 16, chest_y - 8),
        (bx + 12, hip_y + 4),
        (bx - 12, hip_y + 4),
    ]
    d.polygon(torso_poly, fill=dark_armor, outline=hi_armor)
    # Giap nguc & loi nang luong xanh
    d.polygon([(bx - 11, chest_y - 4), (bx + 11, chest_y - 4), (bx + 7, chest_y + 12), (bx - 7, chest_y + 12)], fill=mid_armor, outline=neon_c)
    d.ellipse((bx - 4, chest_y + 1, bx + 4, chest_y + 9), fill=neon_c, outline=(255, 255, 255, 255))
    # Giap vai (Pauldrons)
    d.polygon([(bx - 22, chest_y - 10), (bx - 11, chest_y - 12), (bx - 12, chest_y + 2), (bx - 20, chest_y + 1)], fill=mid_armor, outline=neon_c)
    d.polygon([(bx + 22, chest_y - 10), (bx + 11, chest_y - 12), (bx + 12, chest_y + 2), (bx + 20, chest_y + 1)], fill=mid_armor, outline=neon_c)

    # 3. Tay trai & Tay phai + Sung nang luong
    l_hand = (bx - 20 * facing, chest_y + 10 + int(arm_raise))
    r_hand = (bx + 24 * facing, chest_y + 4 + int(arm_raise * 0.7))
    _draw_capsule(d, (bx - 15, chest_y - 4), l_hand, 4, mid_armor, outline=neon_c)
    _draw_capsule(d, (bx + 15, chest_y - 4), r_hand, 4, mid_armor, outline=neon_c)

    if gun and pose not in ("skill", "death"):
        gx, gy = r_hand
        gun_tip_x = gx + 18 * facing
        d.rectangle((min(gx, gun_tip_x), gy - 4, max(gx, gun_tip_x), gy + 4), fill=(26, 38, 66, 255), outline=neon_c)
        d.line((gx, gy, gun_tip_x, gy), fill=(220, 250, 255, 255), width=2)
        if pose == "shoot":
            d.ellipse((gun_tip_x - 6, gy - 6, gun_tip_x + 6, gy + 6), fill=(120, 245, 255, 230), outline=(255, 255, 255, 255))
    elif pose == "skill":
        # Thu an / nang luong tap trung o tay
        d.ellipse((bx - 8, chest_y - 18, bx + 8, chest_y - 2), fill=(80, 235, 255, 190), outline=(255, 255, 255, 255))

    # 4. Dau, mu bao ho cong nghe, kinh den phat sang cyan & toc trang
    d.ellipse((bx - 12, head_y - 12, bx + 12, head_y + 12), fill=skin_c, outline=(24, 30, 48, 255))
    # Kinh / bit mat den cong nghe (theo phong cach anh tham chieu)
    d.rectangle((bx - 12, head_y - 5, bx + 12, head_y + 3), fill=(12, 16, 28, 255), outline=neon_c)
    # Mat phat sang cyan
    eye_x = bx + 4 * facing
    d.ellipse((eye_x - 3, head_y - 3, eye_x + 3, head_y + 1), fill=neon_c)
    d.ellipse((bx - 4 * facing - 2, head_y - 3, bx - 4 * facing + 2, head_y + 1), fill=neon_c)
    # Mu bao ho & toc trang nhon
    d.arc((bx - 14, head_y - 15, bx + 14, head_y + 5), 190, 350, fill=neon_c, width=3)
    spikes = [
        [(bx - 12, head_y - 6), (bx - 18, head_y - 16), (bx - 5, head_y - 12)],
        [(bx - 6, head_y - 11), (bx - 2, head_y - 24), (bx + 4, head_y - 12)],
        [(bx + 2, head_y - 11), (bx + 11, head_y - 22), (bx + 11, head_y - 9)],
        [(bx + 8, head_y - 8), (bx + 18, head_y - 14), (bx + 12, head_y - 3)],
    ]
    for sp in spikes:
        d.polygon(sp, fill=hair_c, outline=(140, 185, 235, 255))

    if pose == "hurt":
        overlay = Image.new("RGBA", (size, size), (255, 70, 90, 70))
        img = Image.alpha_composite(img, overlay)

    if alpha_mult < 1.0:
        arr = np.array(img, dtype=np.float32)
        arr[:, :, 3] *= max(0.0, alpha_mult)
        img = Image.fromarray(arr.astype(np.uint8), mode="RGBA")
    return img


def draw_boss_frame(
    size=220,
    kind="shadow_overlord",
    pose="idle",
    phase=0.0,
    alpha_mult=1.0,
):
    """
    Ve 2 Boss khong lo hinh nguoi theo dung anh tham chieu:
    - shadow_overlord: Giap den & tim, nhieu gai nhon, mat & loi tim ruc, canh/tua bong toi.
    - void_emperor: Giap xanh den & tim, gai nang luong, loi vu tru o nguc, hao quang vu tru.
    """
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = size // 2, size // 2 + 6
    bob = int(round(math.sin(phase * math.tau) * (4 if pose in ("idle", "hover") else 6)))
    if pose == "move":
        cx += int(math.sin(phase * math.tau) * 5)

    is_void = kind == "void_emperor"
    base_col = (18, 28, 64, 255) if is_void else (22, 14, 34, 255)
    plate_col = (34, 52, 112, 255) if is_void else (44, 22, 68, 255)
    neon_col = (128, 165, 255, 255) if is_void else (196, 86, 255, 255)
    core_col = (220, 160, 255, 255) if is_void else (238, 108, 255, 255)
    if pose == "enrage" or pose == "phase":
        neon_col = (255, 92, 188, 255)
        core_col = (255, 220, 245, 255)

    # Hao quang vu tru / bong toi phia sau
    aura_r = 78 + int(math.sin(phase * math.tau) * 6)
    d.ellipse((cx - aura_r, cy - aura_r + bob, cx + aura_r, cy + aura_r + bob), outline=(*neon_col[:3], 85), width=3)

    # Gai nang luong & tua sau lung (theo anh tham chieu)
    for side in (-1, 1):
        for k in range(4):
            ang = (-0.9 + k * 0.42) * side
            x0, y0 = cx + side * 24, cy - 22 + k * 14 + bob
            x1 = cx + side * (62 + k * 6)
            y1 = y0 - 26 + k * 10
            d.polygon([(x0, y0 - 6), (x1, y1), (x0, y0 + 8)], fill=base_col, outline=neon_col)

    # Chan khong lo
    for sx in (-20, 20):
        _draw_capsule(d, (cx + sx, cy + 22 + bob), (cx + sx * 1.15, size - 22), 11, base_col, outline=neon_col)
        d.rectangle((cx + sx * 1.15 - 12, size - 28, cx + sx * 1.15 + 12, size - 14), fill=plate_col, outline=neon_col)

    # Than giap nguc rong
    d.polygon(
        [(cx - 38, cy - 36 + bob), (cx + 38, cy - 36 + bob), (cx + 24, cy + 28 + bob), (cx - 24, cy + 28 + bob)],
        fill=base_col,
        outline=neon_col,
    )
    # Loi nang luong phat sang o nguc
    cr = 15 if is_void else 12
    d.ellipse((cx - cr, cy - 16 - cr + bob, cx + cr, cy - 16 + cr + bob), fill=(*neon_col[:3], 180), outline=core_col, width=3)
    d.ellipse((cx - 6, cy - 22 + bob, cx + 6, cy - 10 + bob), fill=(255, 240, 255, 255))

    # Vai gai nhon
    for side in (-1, 1):
        d.polygon(
            [(cx + side * 24, cy - 38 + bob), (cx + side * 66, cy - 58 + bob), (cx + side * 52, cy - 12 + bob), (cx + side * 26, cy - 12 + bob)],
            fill=plate_col,
            outline=neon_col,
        )
        # Canh tay tan cong
        arm_dy = -18 if pose == "attack" else 12
        _draw_capsule(d, (cx + side * 42, cy - 22 + bob), (cx + side * 66, cy + arm_dy + bob), 9, base_col, outline=neon_col)

    # Dau co sung & mat phat sang
    hy = cy - 56 + bob
    d.polygon([(cx - 16, hy - 14), (cx + 16, hy - 14), (cx + 12, hy + 16), (cx - 12, hy + 16)], fill=plate_col, outline=neon_col)
    for side in (-1, 1):
        d.polygon([(cx + side * 12, hy - 10), (cx + side * 30, hy - 36), (cx + side * 16, hy + 2)], fill=base_col, outline=neon_col)
        d.ellipse((cx + side * 5 - 3, hy - 2, cx + side * 5 + 3, hy + 3), fill=core_col)

    if pose == "hurt":
        img = Image.alpha_composite(img, Image.new("RGBA", (size, size), (255, 255, 255, 75)))
    elif pose == "death":
        scale = max(0.25, 1.0 - phase * 0.7)
        nw, nh = max(1, int(size * scale)), max(1, int(size * scale))
        shrunk = img.resize((nw, nh), Image.Resampling.BILINEAR)
        out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        out.paste(shrunk, ((size - nw) // 2, (size - nh) // 2), shrunk)
        img = out
        alpha_mult *= max(0.05, 1.0 - phase * 0.9)

    if alpha_mult < 1.0:
        arr = np.array(img, dtype=np.float32)
        arr[:, :, 3] *= max(0.0, alpha_mult)
        img = Image.fromarray(arr.astype(np.uint8), mode="RGBA")
    return img


def build_all_reference_assets():
    guide_lines = [
        "# SPRITE SHEET & RESOURCE GUIDE — KẺ SĂN ALIEN",
        "",
        "| Đường dẫn Sprite Sheet | Hàng (Rows) | Cột (Cols) | Kích thước Frame |",
        "|---|---:|---:|---|",
    ]

    # 1. NHAN VAT CHINH (assets/characters/hunter/)
    hunter_poses = {
        "idle": (6, "idle"),
        "run": (6, "run"),
        "shoot": (6, "shoot"),
        "dodge": (4, "dodge"),
        "skill": (6, "skill"),
        "hurt": (4, "hurt"),
        "death": (8, "death"),
        "victory": (4, "victory"),
    }
    hunter_dir = os.path.join(ASSETS_DIR, "characters", "hunter")
    for folder_name, (n_frames, pose_key) in hunter_poses.items():
        frames = [draw_hunter_frame(128, pose=pose_key, phase=i / max(1, n_frames)) for i in range(n_frames)]
        sub_dir = os.path.join(hunter_dir, folder_name)
        _save_frames(frames, sub_dir, f"hunter_{folder_name}")
        r, c, fw, fh = _save_sheet(frames, os.path.join(sub_dir, f"hunter_{folder_name}_sheet.png"))
        guide_lines.append(f"| `assets/characters/hunter/{folder_name}/hunter_{folder_name}_sheet.png` | {r} | {c} | {fw}x{fh} |")

    # Anh rieng trai / phai & chan dung dai dien
    left_fr = draw_hunter_frame(128, pose="run", phase=0.25, facing=-1)
    right_fr = draw_hunter_frame(128, pose="run", phase=0.25, facing=1)
    _ensure(os.path.join(hunter_dir, "run"))
    left_fr.save(os.path.join(hunter_dir, "run", "hunter_move_left.png"))
    right_fr.save(os.path.join(hunter_dir, "run", "hunter_move_right.png"))
    draw_hunter_frame(160, pose="idle", phase=0.0).save(os.path.join(hunter_dir, "hunter_portrait.png"))

    # 2. PHAN THAN DANG NGUOI (assets/characters/clones/) - TUYET DOI KHONG DUNG MAY BAY
    clones_dir = _ensure(os.path.join(ASSETS_DIR, "characters", "clones"))
    c1 = draw_hunter_frame(128, pose="idle", phase=0.0, armor_tint=(28, 72, 165), neon=(80, 240, 255), is_clone=True)
    c2 = draw_hunter_frame(128, pose="shoot", phase=0.4, armor_tint=(28, 72, 165), neon=(110, 245, 255), is_clone=True)
    c3 = draw_hunter_frame(128, pose="skill", phase=0.5, armor_tint=(36, 86, 185), neon=(140, 250, 255), is_clone=True)
    c1.save(os.path.join(clones_dir, "clone_1.png"))
    c2.save(os.path.join(clones_dir, "clone_2.png"))
    c3.save(os.path.join(clones_dir, "clone_3.png"))
    c2.save(os.path.join(clones_dir, "clone_attack.png"))
    draw_hunter_frame(128, pose="idle", phase=0.2, armor_tint=(28, 72, 165), neon=(140, 250, 255), alpha_mult=0.45, is_clone=True).save(
        os.path.join(clones_dir, "clone_vanish.png")
    )
    clone_frames = [
        draw_hunter_frame(128, pose="shoot" if i % 2 else "idle", phase=i / 6.0, armor_tint=(28, 72, 165), neon=(90, 242, 255), is_clone=True)
        for i in range(6)
    ]
    r, c, fw, fh = _save_sheet(clone_frames, os.path.join(clones_dir, "clones_sheet.png"))
    guide_lines.append(f"| `assets/characters/clones/clones_sheet.png` | {r} | {c} | {fw}x{fh} |")

    # 3. NAM KY NANG NHAN VAT (assets/skills/skill_1..5)
    # Skill 1: Bao Dan
    s1_dir = _ensure(os.path.join(ASSETS_DIR, "skills", "skill_1"))
    b_img = Image.new("RGBA", (48, 24), (0, 0, 0, 0))
    bd = ImageDraw.Draw(b_img)
    bd.polygon([(4, 12), (24, 4), (44, 12), (24, 20)], fill=(56, 232, 255, 255), outline=(255, 255, 255, 255))
    b_img.save(os.path.join(s1_dir, "bullet.png"))
    l_img = Image.new("RGBA", (96, 20), (0, 0, 0, 0))
    ld = ImageDraw.Draw(l_img)
    ld.rectangle((0, 4, 95, 15), fill=(42, 168, 255, 210))
    ld.rectangle((0, 7, 95, 12), fill=(240, 252, 255, 255))
    l_img.save(os.path.join(s1_dir, "laser.png"))
    s1_frames = [draw_hunter_frame(128, pose="shoot", phase=i / 6.0) for i in range(6)]
    _save_frames(s1_frames, s1_dir, "barrage")
    r, c, fw, fh = _save_sheet(s1_frames, os.path.join(s1_dir, "skill_1_sheet.png"))
    guide_lines.append(f"| `assets/skills/skill_1/skill_1_sheet.png` | {r} | {c} | {fw}x{fh} |")

    # Skill 2: Khien Nang Luong (luc giac xanh cyan)
    s2_dir = _ensure(os.path.join(ASSETS_DIR, "skills", "skill_2"))
    s2_frames = []
    for i in range(6):
        sh = Image.new("RGBA", (144, 144), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        rad = 42 + (i * 4 if i < 3 else 12)
        col = (255, 120, 140, 210) if i == 4 else (56, 232, 255, 210)
        sd.ellipse((72 - rad, 72 - rad, 72 + rad, 72 + rad), fill=(32, 140, 235, 55), outline=col, width=3)
        hex_pts = [(72 + int(math.cos(a) * rad * 0.78), 72 + int(math.sin(a) * rad * 0.78)) for a in [k * math.pi / 3 for k in range(6)]]
        sd.polygon(hex_pts, outline=(180, 248, 255, 200))
        s2_frames.append(sh)
    _save_frames(s2_frames, s2_dir, "shield")
    s2_frames[0].save(os.path.join(s2_dir, "shield_start.png"))
    s2_frames[2].save(os.path.join(s2_dir, "shield_full.png"))
    s2_frames[4].save(os.path.join(s2_dir, "shield_hit.png"))
    s2_frames[5].save(os.path.join(s2_dir, "shield_break.png"))
    r, c, fw, fh = _save_sheet(s2_frames, os.path.join(s2_dir, "skill_2_sheet.png"))
    guide_lines.append(f"| `assets/skills/skill_2/skill_2_sheet.png` | {r} | {c} | {fw}x{fh} |")

    # Skill 3: Ten Lua Truy Duoi
    s3_dir = _ensure(os.path.join(ASSETS_DIR, "skills", "skill_3"))
    s3_frames = []
    for i in range(6):
        ms = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
        md = ImageDraw.Draw(ms)
        md.polygon([(4, 16), (20, 10), (20, 22)], fill=(255, 160, 56, 230))
        md.rectangle((18, 10, 48, 22), fill=(36, 54, 96, 255), outline=(56, 232, 255, 255))
        md.polygon([(48, 10), (60, 16), (48, 22)], fill=(255, 76, 98, 255), outline=(255, 230, 180, 255))
        s3_frames.append(ms)
    s3_frames[0].save(os.path.join(s3_dir, "missile.png"))
    s3_frames[1].save(os.path.join(s3_dir, "missile_fly.png"))
    _save_frames(s3_frames, s3_dir, "missile_frame")
    r, c, fw, fh = _save_sheet(s3_frames, os.path.join(s3_dir, "skill_3_sheet.png"))
    guide_lines.append(f"| `assets/skills/skill_3/skill_3_sheet.png` | {r} | {c} | {fw}x{fh} |")

    # Skill 4: Phan Than Thien Loi (Thu an 2 tay + sam set + 3 phan than)
    s4_dir = _ensure(os.path.join(ASSETS_DIR, "skills", "skill_4"))
    s4_frames = []
    for i in range(6):
        fr = Image.new("RGBA", (144, 144), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fr)
        for k in range(5):
            a = i * 0.4 + k * 1.25
            fd.line((72, 72, 72 + int(math.cos(a) * 58), 72 + int(math.sin(a) * 58)), fill=(90, 238, 255, 235), width=3)
        fd.ellipse((52, 52, 92, 92), outline=(255, 255, 255, 220), width=2)
        s4_frames.append(fr)
    draw_hunter_frame(128, pose="skill", phase=0.5).save(os.path.join(s4_dir, "hand_seal_clone.png"))
    s4_frames[2].save(os.path.join(s4_dir, "summon_lightning.png"))
    _save_frames(s4_frames, s4_dir, "thunder_clone")
    r, c, fw, fh = _save_sheet(s4_frames, os.path.join(s4_dir, "skill_4_sheet.png"))
    guide_lines.append(f"| `assets/skills/skill_4/skill_4_sheet.png` | {r} | {c} | {fw}x{fh} |")

    # Skill 5: Vo Luong Khong Xu (Gojo hand seal + Lanh dia xanh tim)
    s5_dir = _ensure(os.path.join(ASSETS_DIR, "skills", "skill_5"))
    s5_frames = []
    for i in range(6):
        dm = Image.new("RGBA", (180, 180), (0, 0, 0, 0))
        dd = ImageDraw.Draw(dm)
        rad = 32 + i * 11
        dd.ellipse((90 - rad, 90 - rad, 90 + rad, 90 + rad), fill=(88, 36, 178, 70), outline=(176, 98, 255, 240), width=4)
        dd.ellipse((90 - rad // 2, 90 - rad // 2, 90 + rad // 2, 90 + rad // 2), outline=(86, 232, 255, 230), width=2)
        s5_frames.append(dm)
    draw_hunter_frame(128, pose="skill", phase=0.8, neon=(196, 108, 255)).save(os.path.join(s5_dir, "hand_seal_void.png"))
    s5_frames[3].save(os.path.join(s5_dir, "domain_ring.png"))
    _save_frames(s5_frames, s5_dir, "void_domain")
    r, c, fw, fh = _save_sheet(s5_frames, os.path.join(s5_dir, "skill_5_sheet.png"))
    guide_lines.append(f"| `assets/skills/skill_5/skill_5_sheet.png` | {r} | {c} | {fw}x{fh} |")

    # 4. HAI BOSS MOI (shadow_overlord & void_emperor)
    for boss_key, skills_list in (
        ("shadow_overlord", ["shadow_clones", "shadow_teleport", "dark_burst", "shadow_annihilation"]),
        ("void_emperor", ["void_beam", "absolute_gravity", "void_meteors", "space_collapse"]),
    ):
        b_dir = os.path.join(ASSETS_DIR, "bosses", boss_key)
        boss_poses = {
            "idle": (6, "idle"),
            "attack": (6, "attack"),
            "phases": (6, "phase"),
            "death": (8, "death"),
        }
        for p_folder, (cnt, p_key) in boss_poses.items():
            frs = [draw_boss_frame(220, kind=boss_key, pose=p_key, phase=i / max(1, cnt)) for i in range(cnt)]
            out_sub = os.path.join(b_dir, p_folder)
            _save_frames(frs, out_sub, f"{boss_key}_{p_folder}")
            r, c, fw, fh = _save_sheet(frs, os.path.join(out_sub, f"{boss_key}_{p_folder}_sheet.png"))
            guide_lines.append(f"| `assets/bosses/{boss_key}/{p_folder}/{boss_key}_{p_folder}_sheet.png` | {r} | {c} | {fw}x{fh} |")
        # Portrait & trang thai rieng (move, hit, enrage)
        draw_boss_frame(220, kind=boss_key, pose="idle", phase=0.0).save(os.path.join(b_dir, f"{boss_key}_portrait.png"))
        draw_boss_frame(220, kind=boss_key, pose="move", phase=0.3).save(os.path.join(b_dir, "idle", f"{boss_key}_move.png"))
        draw_boss_frame(220, kind=boss_key, pose="hurt", phase=0.5).save(os.path.join(b_dir, "phases", f"{boss_key}_hurt.png"))
        draw_boss_frame(220, kind=boss_key, pose="enrage", phase=0.7).save(os.path.join(b_dir, "phases", f"{boss_key}_enrage.png"))

        sk_dir = _ensure(os.path.join(b_dir, "skills"))
        for idx_sk, sk_name in enumerate(skills_list):
            sk_frs = []
            for i in range(6):
                sf = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
                sd = ImageDraw.Draw(sf)
                col = (192, 82, 255, 225) if boss_key == "shadow_overlord" else (112, 148, 255, 225)
                rad = 22 + i * 8
                sd.ellipse((70 - rad, 70 - rad, 70 + rad, 70 + rad), fill=(col[0], col[1], col[2], 65), outline=col, width=3)
                sd.line((70 - rad, 70, 70 + rad, 70), fill=(255, 230, 255, 200), width=2)
                sk_frs.append(sf)
            r, c, fw, fh = _save_sheet(sk_frs, os.path.join(sk_dir, f"{sk_name}_sheet.png"))
            sk_frs[2].save(os.path.join(sk_dir, f"{sk_name}.png"))
            guide_lines.append(f"| `assets/bosses/{boss_key}/skills/{sk_name}_sheet.png` | {r} | {c} | {fw}x{fh} |")

    # 5. BACKGROUNDS (stage_1..5 & training) + EFFECTS + UI
    bg_themes = {
        "stage_1": ((10, 18, 36), (48, 188, 255)),
        "stage_2": ((18, 14, 34), (245, 148, 56)),
        "stage_3": ((12, 16, 38), (156, 86, 255)),
        "stage_4": ((18, 8, 34), (196, 68, 255)),
        "stage_5": ((8, 10, 32), (112, 152, 255)),
        "training": ((10, 24, 38), (64, 238, 178)),
    }
    for bg_name, (base_c, accent_c) in bg_themes.items():
        bg_dir = _ensure(os.path.join(ASSETS_DIR, "backgrounds", bg_name))
        bg_img = Image.new("RGB", (640, 360), base_c)
        bg_d = ImageDraw.Draw(bg_img)
        for gx in range(0, 640, 40):
            bg_d.line((gx, 0, gx, 360), fill=(base_c[0] + 10, base_c[1] + 14, base_c[2] + 22), width=1)
        for gy in range(0, 360, 40):
            bg_d.line((0, gy, 640, gy), fill=(base_c[0] + 10, base_c[1] + 14, base_c[2] + 22), width=1)
        bg_d.ellipse((180, 60, 460, 300), outline=accent_c, width=2)
        bg_img.save(os.path.join(bg_dir, f"{bg_name}_bg.png"))

    for eff_sub in ("explosions", "lightning", "energy", "domain"):
        ed = _ensure(os.path.join(ASSETS_DIR, "effects", eff_sub))
        ef_frs = []
        for i in range(6):
            ei = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
            eid = ImageDraw.Draw(ei)
            col = (255, 165, 62, 225) if eff_sub == "explosions" else ((82, 238, 255, 225) if eff_sub != "domain" else (182, 88, 255, 225))
            r0 = 12 + i * 6
            eid.ellipse((48 - r0, 48 - r0, 48 + r0, 48 + r0), outline=col, width=3)
            ef_frs.append(ei)
        _save_sheet(ef_frs, os.path.join(ed, f"{eff_sub}_sheet.png"))

    ui_dir = _ensure(os.path.join(ASSETS_DIR, "ui"))
    skill_colors = [(56, 232, 255), (42, 168, 255), (255, 148, 56), (96, 245, 255), (186, 86, 255)]
    for i, sc in enumerate(skill_colors, start=1):
        ico = Image.new("RGBA", (64, 64), (12, 20, 42, 255))
        idraw = ImageDraw.Draw(ico)
        idraw.rectangle((2, 2, 61, 61), outline=(*sc, 255), width=3)
        idraw.ellipse((16, 16, 48, 48), fill=(*sc, 165), outline=(255, 255, 255, 255), width=2)
        ico.save(os.path.join(ui_dir, f"skill_{i}_icon.png"))

    # 6. SOUNDS & MUSIC (assets/sounds & assets/music)
    sounds_dir = _ensure(os.path.join(ASSETS_DIR, "sounds"))
    music_dir = _ensure(os.path.join(ASSETS_DIR, "music"))
    old_audio = os.path.join(ASSETS_DIR, "audio")
    if os.path.exists(old_audio):
        for fn in os.listdir(old_audio):
            src = os.path.join(old_audio, fn)
            if fn.startswith("sfx_") and fn.endswith(".wav"):
                shutil.copy2(src, os.path.join(sounds_dir, fn))
            elif fn.startswith("bgm_") and fn.endswith(".wav"):
                shutil.copy2(src, os.path.join(music_dir, fn))

    def _synth_wav(path, freq0, freq1, dur_s=0.45):
        if os.path.exists(path):
            return
        sr = 22050
        t = np.linspace(0, dur_s, int(sr * dur_s), endpoint=False)
        freqs = np.linspace(freq0, freq1, len(t))
        sig = np.sin(2 * np.pi * np.cumsum(freqs) / sr) * np.exp(-3.5 * t)
        pcm = np.clip(sig * 16000, -32767, 32767).astype(np.int16)
        with wave.open(path, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(pcm.tobytes())

    _synth_wav(os.path.join(sounds_dir, "sfx_thunder_clones.wav"), 520, 140, 0.55)
    _synth_wav(os.path.join(sounds_dir, "sfx_void_domain.wav"), 240, 75, 0.85)
    _synth_wav(os.path.join(sounds_dir, "sfx_finisher_explosion.wav"), 180, 42, 0.95)
    _synth_wav(os.path.join(music_dir, "bgm_boss_void.wav"), 110, 95, 1.5)

    with open(os.path.join(ASSETS_DIR, "SPRITE_GUIDE.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(guide_lines) + "\n")
    print(f"Generated all reference assets & SPRITE_GUIDE.md ({len(guide_lines) - 4} sprite sheets).")


if __name__ == "__main__":
    build_all_reference_assets()
