"""
Tao bo Sprite Sheet hoat anh khop noi 2D day du cho KAEL (10+ trang thai & 8 huong):
- idle (tho nhe, ao choang & toc chuyen dong)
- walk (buoc chan luan phien, vai nguoc chieu chan)
- run (chu ky chay toan phan, nghieng nguoi, ao bay nguoc, bui/vet toc do)
- run_up / run_down / run_diag (tu the chay len / xuong / cheo rieng biet)
- dash (luot ngang thap trong tam + vet sang)
- dodge (ne don ha thap + ha quang ne)
- attack_idle / attack_move (giat sung + chop nong, than duoi chay khi attack_move)
- skill_cast (chuan bi & ket an thi trien ky nang)
"""

import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HUNTER_DIR = os.path.join(BASE_DIR, "assets", "characters", "hunter")
SRC_PATH = os.path.join(HUNTER_DIR, "hunter_idle.png")
FRAME_SIZE = 128


def _make_soft_mask(h, w, pred_fn, blur_r=1.5):
    yy, xx = np.mgrid[0:h, 0:w]
    m = pred_fn(xx, yy).astype(np.float32) * 255.0
    img_m = Image.fromarray(m.astype(np.uint8), mode="L").filter(ImageFilter.GaussianBlur(blur_r))
    return np.asarray(img_m, dtype=np.float32) / 255.0


def _extract_part(arr, mask):
    out = arr.copy()
    out[:, :, 3] = np.clip(out[:, :, 3].astype(np.float32) * mask, 0, 255).astype(np.uint8)
    return Image.fromarray(out, mode="RGBA")


def _rotate_around(img, angle_deg, pivot_xy, dst_xy, scale_xy=(1.0, 1.0)):
    w, h = img.size
    if scale_xy != (1.0, 1.0):
        nw = max(1, int(round(w * scale_xy[0])))
        nh = max(1, int(round(h * scale_xy[1])))
        img = img.resize((nw, nh), Image.Resampling.BILINEAR)
        px = pivot_xy[0] * scale_xy[0]
        py = pivot_xy[1] * scale_xy[1]
    else:
        px, py = pivot_xy

    pad = max(img.size)
    canvas = Image.new("RGBA", (img.width + pad * 2, img.height + pad * 2), (0, 0, 0, 0))
    canvas.paste(img, (pad, pad), img)
    rot_center = (pad + px, pad + py)
    rotated = canvas.rotate(angle_deg, resample=Image.Resampling.BICUBIC, center=rot_center)
    paste_x = int(round(dst_xy[0] - rot_center[0]))
    paste_y = int(round(dst_xy[1] - rot_center[1]))
    return rotated, (paste_x, paste_y)


def _paste_part(frame, img, angle_deg, pivot_xy, dst_xy, scale_xy=(1.0, 1.0)):
    rot, pos = _rotate_around(img, angle_deg, pivot_xy, dst_xy, scale_xy=scale_xy)
    layer = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    layer.paste(rot, pos, rot)
    return Image.alpha_composite(frame, layer)


def _add_muzzle_flash(frame, x, y, intensity=1.0):
    if intensity <= 0.05:
        return frame
    ov = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    r1 = int(14 * intensity)
    r2 = int(7 * intensity)
    d.ellipse((x - r1, y - r2, x + r1 + 6, y + r2), fill=(40, 210, 255, int(175 * intensity)))
    d.ellipse((x - r2, y - r2 // 2 - 1, x + r2 + 4, y + r2 // 2 + 1), fill=(235, 252, 255, int(240 * intensity)))
    return Image.alpha_composite(frame, ov)


def _add_speed_streak(frame, x, y, alpha=90, color=(70, 225, 255)):
    ov = Image.new("RGBA", frame.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for off_y, ln in ((-14, 30), (0, 38), (14, 26)):
        d.line((x - ln, y + off_y, x, y + off_y), fill=(*color, alpha), width=2)
    return Image.alpha_composite(frame, ov)


def build_all():
    src = Image.open(SRC_PATH).convert("RGBA")
    arr = np.array(src)
    h, w = arr.shape[:2]

    m_head = _make_soft_mask(h, w, lambda x, y: (y < 41) & (x > 46) & (x < 92))
    m_torso = _make_soft_mask(h, w, lambda x, y: ((y >= 37) & (y < 88)) | ((y >= 24) & (y < 44) & (x >= 88)))
    m_pelvis = _make_soft_mask(h, w, lambda x, y: (y >= 72) & (y < 98) & (x >= 56) & (x <= 104))
    m_leg_l = _make_soft_mask(h, w, lambda x, y: (y >= 76) & (x < 79) & ~((x < 46) & (y < 124)))
    m_leg_r = _make_soft_mask(h, w, lambda x, y: (y >= 76) & (x >= 73) & ~((x > 110) & (y < 124)))
    m_coat_l = _make_soft_mask(h, w, lambda x, y: (y >= 78) & (y < 134) & (x < 68))
    m_coat_r = _make_soft_mask(h, w, lambda x, y: (y >= 80) & (y < 132) & (x > 94))

    part_head = _extract_part(arr, m_head)
    part_torso = _extract_part(arr, m_torso)
    part_pelvis = _extract_part(arr, m_pelvis)
    part_leg_l = _extract_part(arr, m_leg_l)
    part_leg_r = _extract_part(arr, m_leg_r)
    part_coat_l = _extract_part(arr, m_coat_l)
    part_coat_r = _extract_part(arr, m_coat_r)

    sc = FRAME_SIZE / 160.0
    cx, cy = 62, 64

    def compose_pose(
        torso_dx=0.0,
        torso_dy=0.0,
        torso_ang=0.0,
        head_ang=0.0,
        leg_l_ang=0.0,
        leg_l_dy=0.0,
        leg_r_ang=0.0,
        leg_r_dy=0.0,
        coat_l_ang=0.0,
        coat_r_ang=0.0,
        recoil_dx=0.0,
        muzzle=0.0,
        streak=0,
        scale_xy=(sc, sc),
        aura_ring=None,
    ):
        frame = Image.new("RGBA", (FRAME_SIZE, FRAME_SIZE), (0, 0, 0, 0))
        hip_x = cx + torso_dx
        hip_y = cy + 8 + torso_dy

        frame = _paste_part(frame, part_coat_l, coat_l_ang, (62, 82), (hip_x - 10, hip_y - 4), scale_xy)
        frame = _paste_part(frame, part_coat_r, coat_r_ang, (96, 84), (hip_x + 16, hip_y - 3), scale_xy)

        if leg_l_ang <= leg_r_ang:
            frame = _paste_part(frame, part_leg_l, leg_l_ang, (66, 82), (hip_x - 6, hip_y - 3 + leg_l_dy), scale_xy)
            frame = _paste_part(frame, part_leg_r, leg_r_ang, (86, 82), (hip_x + 9, hip_y - 3 + leg_r_dy), scale_xy)
        else:
            frame = _paste_part(frame, part_leg_r, leg_r_ang, (86, 82), (hip_x + 9, hip_y - 3 + leg_r_dy), scale_xy)
            frame = _paste_part(frame, part_leg_l, leg_l_ang, (66, 82), (hip_x - 6, hip_y - 3 + leg_l_dy), scale_xy)
        frame = _paste_part(frame, part_pelvis, torso_ang * 0.5, (76, 84), (hip_x, hip_y - 2), scale_xy)

        tx = hip_x + recoil_dx
        ty = hip_y - 24 * (scale_xy[1] / sc)
        frame = _paste_part(frame, part_torso, torso_ang, (74, 58), (tx, ty), scale_xy)

        hx = tx - 2 - math.sin(math.radians(torso_ang)) * 12
        hy = ty - 16 * (scale_xy[1] / sc)
        frame = _paste_part(frame, part_head, head_ang, (72, 38), (hx, hy), scale_xy)

        if muzzle > 0:
            frame = _add_muzzle_flash(frame, int(tx + 54), int(ty - 14), intensity=muzzle)
        if streak > 0:
            frame = _add_speed_streak(frame, int(hip_x - 24), int(hip_y - 10), alpha=streak)
        if aura_ring is not None:
            ov = Image.new("RGBA", frame.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            d.ellipse((14, 18, FRAME_SIZE - 14, FRAME_SIZE - 12), outline=aura_ring, width=2)
            frame = Image.alpha_composite(frame, ov)
        return frame

    def save_sheet(rel_path, frames):
        full = os.path.join(HUNTER_DIR, rel_path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        sheet = Image.new("RGBA", (FRAME_SIZE * len(frames), FRAME_SIZE), (0, 0, 0, 0))
        for i, fr in enumerate(frames):
            sheet.paste(fr, (i * FRAME_SIZE, 0))
        sheet.save(full)
        print("Saved:", rel_path, sheet.size)

    # 1. IDLE (6 frames): calm rhythmic breathing, shoulder/head micro tilt, coat breeze
    idle_frames = []
    for i in range(6):
        ph = i * (2 * math.pi / 6)
        idle_frames.append(compose_pose(
            torso_dy=math.sin(ph) * 2.4,
            torso_ang=math.sin(ph) * 2.0,
            head_ang=math.cos(ph) * 2.5,
            coat_l_ang=-3.0 + math.sin(ph - 0.8) * 5.5,
            coat_r_ang=3.0 + math.sin(ph - 0.5) * 4.5,
        ))
    save_sheet("idle/hunter_idle_sheet.png", idle_frames)

    # 2. WALK (8 frames): clear alternating stride, knee lift, shoulder counter-sway
    walk_frames = []
    for i in range(8):
        ph = i * (2 * math.pi / 8)
        s = math.sin(ph)
        bob = abs(math.cos(ph)) * -3.5
        walk_frames.append(compose_pose(
            torso_dy=bob,
            torso_ang=-4.0 + s * 2.8,
            head_ang=-1.5 - s * 1.5,
            leg_l_ang=s * 23.0,
            leg_l_dy=-max(0.0, -s) * 5.5,
            leg_r_ang=-s * 23.0,
            leg_r_dy=-max(0.0, s) * 5.5,
            coat_l_ang=-7.0 - abs(s) * 6.0,
            coat_r_ang=4.0 + s * 5.0,
        ))
    save_sheet("walk/hunter_walk_sheet.png", walk_frames)

    # 3. RUN (8 frames): full continuous sinusoidal sprint cycle (never frozen!)
    run_frames = []
    for i in range(8):
        ph = i * (2 * math.pi / 8)
        s = math.sin(ph)
        bob = abs(math.cos(ph)) * -5.2
        run_frames.append(compose_pose(
            torso_dx=2.5,
            torso_dy=bob + 2.0,
            torso_ang=-12.0 + s * 3.5,
            head_ang=-5.0 - s * 2.0,
            leg_l_ang=s * 34.0 - 4.0,
            leg_l_dy=-max(0.0, -s) * 8.5,
            leg_r_ang=-s * 34.0 - 4.0,
            leg_r_dy=-max(0.0, s) * 8.5,
            coat_l_ang=-20.0 + math.sin(ph - 1.0) * 7.0,
            coat_r_ang=-10.0 + math.sin(ph - 0.6) * 6.0,
            streak=80 if i % 2 == 0 else 50,
        ))
    save_sheet("run/hunter_run_sheet.png", run_frames)

    # 4. RUN_UP (8 frames): upright advancing stride into arena
    run_up_frames = []
    for i in range(8):
        ph = i * (2 * math.pi / 8)
        s = math.sin(ph)
        bob = abs(math.cos(ph)) * -4.8
        run_up_frames.append(compose_pose(
            torso_dy=bob - 2.0,
            torso_ang=-6.0 + s * 2.5,
            head_ang=-4.0,
            leg_l_ang=s * 26.0,
            leg_l_dy=-max(0.0, -s) * 9.0,
            leg_r_ang=-s * 26.0,
            leg_r_dy=-max(0.0, s) * 9.0,
            coat_l_ang=8.0 + s * 6.0,
            coat_r_ang=-8.0 - s * 6.0,
            scale_xy=(sc * 0.94, sc * 0.97),
        ))
    save_sheet("run/hunter_run_up_sheet.png", run_up_frames)

    # 5. RUN_DOWN (8 frames): forward-charging downward stride
    run_down_frames = []
    for i in range(8):
        ph = i * (2 * math.pi / 8)
        s = math.sin(ph)
        bob = abs(math.cos(ph)) * -5.0
        run_down_frames.append(compose_pose(
            torso_dy=bob + 3.0,
            torso_ang=-10.0 + s * 3.0,
            head_ang=3.0,
            leg_l_ang=s * 28.0,
            leg_l_dy=-max(0.0, -s) * 8.0,
            leg_r_ang=-s * 28.0,
            leg_r_dy=-max(0.0, s) * 8.0,
            coat_l_ang=-18.0 + s * 5.0,
            coat_r_ang=14.0 - s * 5.0,
            scale_xy=(sc * 1.03, sc * 0.98),
        ))
    save_sheet("run/hunter_run_down_sheet.png", run_down_frames)

    # 6. RUN_DIAG (8 frames): angled diagonal sprint
    run_diag_frames = []
    for i in range(8):
        ph = i * (2 * math.pi / 8)
        s = math.sin(ph)
        bob = abs(math.cos(ph)) * -5.0
        run_diag_frames.append(compose_pose(
            torso_dx=3.0,
            torso_dy=bob + 1.5,
            torso_ang=-14.0 + s * 3.0,
            head_ang=-6.0,
            leg_l_ang=s * 32.0 - 3.0,
            leg_l_dy=-max(0.0, -s) * 8.5,
            leg_r_ang=-s * 32.0 - 3.0,
            leg_r_dy=-max(0.0, s) * 8.5,
            coat_l_ang=-22.0 + math.sin(ph - 0.8) * 6.0,
            coat_r_ang=-12.0 + math.sin(ph - 0.4) * 5.0,
            streak=90,
        ))
    save_sheet("run/hunter_run_diag_sheet.png", run_diag_frames)

    # 7. DASH (4 frames): low aerodynamic surge + bright cyan speed streaks
    dash_frames = []
    for i in range(4):
        dash_frames.append(compose_pose(
            torso_dx=5.0,
            torso_dy=5.0,
            torso_ang=-18.0,
            head_ang=-8.0,
            leg_l_ang=-32.0,
            leg_l_dy=-5.0,
            leg_r_ang=28.0,
            leg_r_dy=-3.0,
            coat_l_ang=-26.0,
            coat_r_ang=-18.0,
            streak=160 - i * 20,
        ))
    save_sheet("dodge/hunter_dash_sheet.png", dash_frames)

    # 8. DODGE (4 frames): crouched evasive sidestep with protective cyan aura ring
    dodge_frames = []
    for i in range(4):
        dodge_frames.append(compose_pose(
            torso_dx=-3.0,
            torso_dy=7.0,
            torso_ang=10.0,
            head_ang=6.0,
            leg_l_ang=20.0,
            leg_l_dy=-4.0,
            leg_r_ang=-22.0,
            leg_r_dy=-4.0,
            coat_l_ang=14.0,
            coat_r_ang=18.0,
            scale_xy=(sc * 0.96, sc * 0.90),
            aura_ring=(80, 230, 255, 170 - i * 30),
        ))
    save_sheet("dodge/hunter_dodge_sheet.png", dodge_frames)

    # 9. ATTACK_IDLE (6 frames)
    atk_idle_frames = []
    for i in range(6):
        fire = (i in (1, 4))
        recoil = -3.8 if fire else (-1.2 if i in (2, 5) else 0.0)
        atk_idle_frames.append(compose_pose(
            torso_dx=recoil,
            torso_dy=1.0 if fire else 0.0,
            torso_ang=3.0 if fire else 0.0,
            head_ang=-1.5,
            coat_l_ang=-5.0 if fire else -2.0,
            coat_r_ang=4.0 if fire else 2.0,
            muzzle=1.0 if fire else (0.35 if i in (2, 5) else 0.0),
        ))
    save_sheet("shoot/hunter_attack_idle_sheet.png", atk_idle_frames)

    # 10. ATTACK_MOVE (8 frames): full running stride + steady recoil-aimed rifle
    atk_move_frames = []
    for i in range(8):
        ph = i * (2 * math.pi / 8)
        s = math.sin(ph)
        bob = abs(math.cos(ph)) * -4.2
        fire = (i in (1, 5))
        recoil = -3.2 if fire else 0.0
        atk_move_frames.append(compose_pose(
            torso_dx=2.0,
            torso_dy=bob + 1.5,
            torso_ang=-7.0 + (2.5 if fire else 0.0),
            head_ang=-2.5,
            leg_l_ang=s * 31.0 - 3.0,
            leg_l_dy=-max(0.0, -s) * 7.5,
            leg_r_ang=-s * 31.0 - 3.0,
            leg_r_dy=-max(0.0, s) * 7.5,
            coat_l_ang=-16.0 + math.sin(ph - 1.0) * 6.0,
            coat_r_ang=-8.0 + math.sin(ph - 0.6) * 5.0,
            recoil_dx=recoil,
            muzzle=1.0 if fire else (0.35 if i in (2, 6) else 0.0),
            streak=65,
        ))
    save_sheet("shoot/hunter_attack_move_sheet.png", atk_move_frames)

    # 11. SKILL_CAST (4 frames): upright power-gather stance with glowing ring
    cast_frames = []
    for i in range(4):
        ph = i * (math.pi / 2)
        cast_frames.append(compose_pose(
            torso_dy=-2.5 + math.sin(ph) * 1.8,
            torso_ang=4.0,
            head_ang=3.0,
            coat_l_ang=-12.0 - i * 2.5,
            coat_r_ang=12.0 + i * 2.5,
            aura_ring=(135, 195, 255, 140 + i * 25),
        ))
    save_sheet("skill/hunter_cast_sheet.png", cast_frames)


if __name__ == "__main__":
    build_all()
