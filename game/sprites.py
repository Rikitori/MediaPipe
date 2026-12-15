"""
Quan ly nap & cache toan bo Sprite PNG RGBA 1 lan duy nhat khi khoi dong cho
ALIEN HUNTER - ABANDONED SPACE STATION:
- Nhan vat chinh Alien Hunter (cac trang thai di chuyen, ban thuong, trung don, chet)
- 3 Quai vat 3D Sci-Fi rieng biet: Alien Grunt, Alien Runner, Alien Tank (+ 4 animation moi loai)
- 4 Nhan vat Phi hanh doan: Security Officer, Medical Officer, Engineer, Scientist
- 7 Vat pham nhiem vu: Access Card, Energy Cell, Repair Component, Data Module,
  Medical Kit, Communication Device, Navigation Chip
- 12 Tile & bieu tuong ban do tram khong gian (floor, wall, door, crate, spawn, rescue, terminal)
- Hieu ung chien dau co ban (dan plasma, no, trung don)
"""

import os
import pygame

from game.config import HEIGHT, WIDTH

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")


def resize_background_cover(surface, target_w=WIDTH, target_h=HEIGHT):
    sw, sh = surface.get_size()
    if sw <= 0 or sh <= 0 or (sw == target_w and sh == target_h):
        return surface
    scale = max(target_w / sw, target_h / sh)
    nw = max(target_w, int(round(sw * scale)))
    nh = max(target_h, int(round(sh * scale)))
    scaled = pygame.transform.scale(surface, (nw, nh))
    cx = (nw - target_w) // 2
    cy = (nh - target_h) // 2
    return scaled.subsurface(pygame.Rect(cx, cy, target_w, target_h)).copy()


def scale_keep_aspect(surface, max_w, max_h, pixel_crisp=False):
    w, h = surface.get_size()
    if w <= 0 or h <= 0 or (w == max_w and h == max_h):
        return surface
    ratio = min(max_w / w, max_h / h)
    new_w = max(1, int(round(w * ratio)))
    new_h = max(1, int(round(h * ratio)))
    if pixel_crisp:
        return pygame.transform.scale(surface, (new_w, new_h))
    return pygame.transform.smoothscale(surface, (new_w, new_h))


def add_pixel_outline(surface, outline_col=(6, 10, 20, 235)):
    """Them vien pixel 1px sac net bao quanh sprite RGBA mot lan duy nhat khi khoi dong."""
    w, h = surface.get_size()
    if w <= 2 or h <= 2:
        return surface
    try:
        mask = pygame.mask.from_surface(surface, 115)
        sil = mask.to_surface(setcolor=outline_col, unsetcolor=(0, 0, 0, 0))
        out = pygame.Surface((w + 2, h + 2), pygame.SRCALPHA)
        for ox, oy in ((0, 1), (2, 1), (1, 0), (1, 2)):
            out.blit(sil, (ox, oy))
        out.blit(surface, (1, 1))
        return out
    except Exception:
        return surface


STATIC_SPRITES = {
    # Nhan vat chinh KAEL (Anime 2D Sci-Fi Action - Giap xanh den + Kinh xanh phat sang)
    "alien_hunter": ("characters/hunter/hunter_portrait.png", (150, 150)),
    "alien_hunter_full": ("characters/hunter/hunter_idle.png", (280, 320)),
    "victory_crest": ("ui/victory_crest.png", (210, 156)),
    "defeat_crest": ("ui/defeat_crest.png", (210, 156)),
    "hud_hp": ("ui/icons/hud_hp.png", (18, 18)),
    "bullet_normal": ("effects/bullet_normal.png", (32, 16)),
    "bullet_energy": ("effects/bullet_energy.png", (34, 20)),
    "item_crate_supply": ("station/items/crate_supply.png", (64, 64)),
    "item_crystal": ("station/items/crystal_item.png", (64, 64)),
    "clone_1": ("characters/clones/clone_1.png", (68, 68)),
    "clone_2": ("characters/clones/clone_2.png", (68, 68)),
    "clone_3": ("characters/clones/clone_3.png", (68, 68)),
    "boss_shadow_overlord": ("bosses/shadow_overlord/shadow_overlord_portrait.png", (164, 164)),
    "boss_void_emperor": ("bosses/void_emperor/void_emperor_portrait.png", (172, 172)),
    "boss_old_commander": ("characters/alien_commander.png", (128, 128)),
    "boss_old_mutant_king": ("characters/alien_mutant_king.png", (136, 136)),
    "boss_old_overlord": ("characters/alien_overlord.png", (144, 144)),
    "skill_icon_1": ("ui/skill_1_icon.png", (44, 44)),
    "skill_icon_2": ("ui/skill_2_icon.png", (44, 44)),
    "skill_icon_3": ("ui/skill_3_icon.png", (44, 44)),
    "skill_icon_4": ("ui/skill_4_icon.png", (44, 44)),
    "skill_icon_5": ("ui/skill_5_icon.png", (44, 44)),
    "skill_icon_6": ("ui/skill_6_icon.png", (44, 44)),
    "skill_icon_7": ("ui/skill_5_icon.png", (44, 44)),
    "skill_icon_8": ("ui/skill_3_icon.png", (44, 44)),
    "missile_sprite": ("skills/skill_3/missile_fly.png", (42, 22)),
    "seal_clone": ("skills/skill_4/hand_seal_clone.png", (76, 76)),
    "seal_void": ("skills/skill_5/hand_seal_void.png", (76, 76)),

    # 4 loai Quai vat Anime 2D Sci-Fi rieng biet (melee, ranged, fast, tank)
    "st_alien_grunt": ("enemies/melee/melee.png", (92, 92)),
    "st_alien_ranged": ("enemies/ranged/ranged.png", (96, 96)),
    "st_alien_runner": ("enemies/fast/fast.png", (86, 86)),
    "st_alien_tank": ("enemies/tank/tank.png", (118, 118)),

    # 6 loai Buff Boss
    "buff_health": ("buffs/health/health_icon.png", (48, 48)),
    "buff_damage": ("buffs/damage/damage_icon.png", (48, 48)),
    "buff_shield": ("buffs/shield/shield_icon.png", (48, 48)),
    "buff_speed": ("buffs/speed/speed_icon.png", (48, 48)),
    "buff_cooldown": ("buffs/cooldown/cooldown_icon.png", (48, 48)),
    "buff_ultimate": ("buffs/ultimate/ultimate_icon.png", (48, 48)),

    # 4 Nhan vat Phi hanh doan 3D Sci-Fi rieng biet
    "crew_security_officer": ("station/crew/security_officer.png", (92, 92)),
    "crew_medical_officer": ("station/crew/medical_officer.png", (92, 92)),
    "crew_engineer": ("station/crew/engineer.png", (92, 92)),
    "crew_scientist": ("station/crew/scientist.png", (92, 92)),

    # 7 Vat pham nhiem vu 3D Sci-Fi rieng biet
    "item_access_card": ("station/items/access_card.png", (64, 64)),
    "item_energy_cell": ("station/items/energy_cell.png", (64, 64)),
    "item_repair_component": ("station/items/repair_component.png", (64, 64)),
    "item_data_module": ("station/items/data_module.png", (64, 64)),
    "item_medical_kit": ("station/items/medical_kit.png", (64, 64)),
    "item_communication_device": ("station/items/communication_device.png", (64, 64)),
    "item_navigation_chip": ("station/items/navigation_chip.png", (64, 64)),

    # 12 Tile & bieu tuong moi truong ban do
    "env_floor_lab": ("station/env/floor_lab.png", (48, 48)),
    "env_wall_lab": ("station/env/wall_lab.png", (48, 48)),
    "env_floor_power": ("station/env/floor_power.png", (48, 48)),
    "env_wall_power": ("station/env/wall_power.png", (48, 48)),
    "env_floor_cmd": ("station/env/floor_cmd.png", (48, 48)),
    "env_wall_cmd": ("station/env/wall_cmd.png", (48, 48)),
    "env_door_locked": ("station/env/door_locked.png", (48, 48)),
    "env_door_open": ("station/env/door_open.png", (48, 48)),
    "env_obstacle_crate": ("station/env/obstacle_crate.png", (48, 48)),
    "env_spawn_pad": ("station/env/spawn_pad.png", (48, 48)),
    "env_rescue_pod": ("station/env/rescue_pod.png", (58, 58)),
    "env_terminal_console": ("station/env/terminal_console.png", (56, 56)),
}

SHEET_SEQUENCES = {
    # Nhan vat chinh KAEL Anime 2D (Idle, Walk, Run, Shoot, Dodge, Skill, Hurt, Victory, Death)
    "player_idle": ("characters/hunter/idle/hunter_idle_sheet.png", 6, (62, 62)),
    "player_walk": ("characters/hunter/walk/hunter_walk_sheet.png", 8, (62, 62)),
    "player_run": ("characters/hunter/run/hunter_run_sheet.png", 8, (62, 62)),
    "player_move_left": ("characters/hunter/run/hunter_run_sheet.png", 8, (62, 62)),
    "player_move_right": ("characters/hunter/run/hunter_run_sheet.png", 8, (62, 62)),
    "player_move_up": ("characters/hunter/run/hunter_run_up_sheet.png", 8, (62, 62)),
    "player_move_down": ("characters/hunter/run/hunter_run_down_sheet.png", 8, (62, 62)),
    "player_move_diagonal": ("characters/hunter/run/hunter_run_diag_sheet.png", 8, (62, 62)),
    "player_shoot": ("characters/hunter/shoot/hunter_shoot_sheet.png", 6, (62, 62)),
    "player_attack_idle": ("characters/hunter/shoot/hunter_attack_idle_sheet.png", 6, (62, 62)),
    "player_attack_move": ("characters/hunter/shoot/hunter_attack_move_sheet.png", 8, (62, 62)),
    "player_dash": ("characters/hunter/dodge/hunter_dash_sheet.png", 4, (62, 62)),
    "player_dodge": ("characters/hunter/dodge/hunter_dodge_sheet.png", 4, (62, 62)),
    "player_skill": ("characters/hunter/skill/hunter_skill_sheet.png", 6, (62, 62)),
    "player_cast_skill": ("characters/hunter/skill/hunter_cast_sheet.png", 4, (62, 62)),
    "player_hit": ("characters/hunter/hurt/hunter_hurt_sheet.png", 4, (62, 62)),
    "player_victory": ("characters/hunter/victory/hunter_victory_sheet.png", 6, (62, 62)),
    "player_death": ("characters/hunter/death/hunter_death_sheet.png", 8, (62, 62)),

    # Phan than dang nguoi & Ky nang 2, 4, 5 + 5 Spritesheet PNG ky nang toi thuong
    "hunter_clones": ("characters/clones/clones_sheet.png", 6, (68, 68)),
    "skill_2_shield": ("skills/skill_2/skill_2_sheet.png", 6, (112, 112)),
    "skill_4_fx": ("skills/skill_4/skill_4_sheet.png", 6, (116, 116)),
    "skill_5_domain": ("skills/skill_5/skill_5_sheet.png", 6, (150, 150)),
    "ult_vfx_phan_than": ("skills/skill_01_phan_than_thien_loi/spritesheet.png", 24, (220, 220)),
    "ult_vfx_vo_luong": ("skills/skill_02_vo_luong_khong_xu/spritesheet.png", 24, (260, 260)),
    "ult_vfx_ma_dien": ("skills/skill_03_ma_dien_huyet_nguc/spritesheet.png", 24, (260, 260)),
    "ult_vfx_hac_nguyet": ("skills/skill_04_hac_nguyet_chung_cuc/spritesheet.png", 24, (280, 280)),
    "ult_vfx_thien_thach": ("skills/skill_05_thien_thach_diet_gioi/spritesheet.png", 24, (280, 280)),

    # Boss Man 4 (Hac Anh Thong Linh) & Boss Man 5 (Vuong Chu Hu Khong)
    "boss_shadow_overlord_idle": ("bosses/shadow_overlord/idle/shadow_overlord_idle_sheet.png", 6, (164, 164)),
    "boss_shadow_overlord_attack": ("bosses/shadow_overlord/attack/shadow_overlord_attack_sheet.png", 6, (164, 164)),
    "boss_shadow_overlord_phase": ("bosses/shadow_overlord/phases/shadow_overlord_phases_sheet.png", 6, (164, 164)),
    "boss_shadow_overlord_death": ("bosses/shadow_overlord/death/shadow_overlord_death_sheet.png", 8, (164, 164)),

    "boss_void_emperor_idle": ("bosses/void_emperor/idle/void_emperor_idle_sheet.png", 6, (172, 172)),
    "boss_void_emperor_attack": ("bosses/void_emperor/attack/void_emperor_attack_sheet.png", 6, (172, 172)),
    "boss_void_emperor_phase": ("bosses/void_emperor/phases/void_emperor_phases_sheet.png", 6, (172, 172)),
    "boss_void_emperor_death": ("bosses/void_emperor/death/void_emperor_death_sheet.png", 8, (172, 172)),

    # 4 loai Quai vat Anime 2D x 4 hoat anh rieng biet (move, attack, hit, death)
    "st_alien_grunt_move": ("enemies/melee/melee_move_sheet.png", 6, (66, 66)),
    "st_alien_grunt_attack": ("enemies/melee/melee_attack_sheet.png", 6, (66, 66)),
    "st_alien_grunt_hit": ("enemies/melee/melee_hurt_sheet.png", 4, (66, 66)),
    "st_alien_grunt_death": ("enemies/melee/melee_death_sheet.png", 6, (66, 66)),

    "st_alien_ranged_move": ("enemies/ranged/ranged_move_sheet.png", 6, (68, 68)),
    "st_alien_ranged_attack": ("enemies/ranged/ranged_attack_sheet.png", 6, (68, 68)),
    "st_alien_ranged_hit": ("enemies/ranged/ranged_hurt_sheet.png", 4, (68, 68)),
    "st_alien_ranged_death": ("enemies/ranged/ranged_death_sheet.png", 6, (68, 68)),

    "st_alien_runner_move": ("enemies/fast/fast_move_sheet.png", 6, (62, 62)),
    "st_alien_runner_attack": ("enemies/fast/fast_attack_sheet.png", 6, (62, 62)),
    "st_alien_runner_hit": ("enemies/fast/fast_hurt_sheet.png", 4, (62, 62)),
    "st_alien_runner_death": ("enemies/fast/fast_death_sheet.png", 6, (62, 62)),

    "st_alien_tank_move": ("enemies/tank/tank_move_sheet.png", 6, (90, 90)),
    "st_alien_tank_attack": ("enemies/tank/tank_attack_sheet.png", 6, (90, 90)),
    "st_alien_tank_hit": ("enemies/tank/tank_hurt_sheet.png", 4, (90, 90)),
    "st_alien_tank_death": ("enemies/tank/tank_death_sheet.png", 6, (90, 90)),

    # Hoat anh 6 loai Buff & Khoi
    "buff_health_anim": ("buffs/health/health_sheet.png", 6, (48, 48)),
    "buff_damage_anim": ("buffs/damage/damage_sheet.png", 6, (48, 48)),
    "buff_shield_anim": ("buffs/shield/shield_sheet.png", 6, (48, 48)),
    "buff_speed_anim": ("buffs/speed/speed_sheet.png", 6, (48, 48)),
    "buff_cooldown_anim": ("buffs/cooldown/cooldown_sheet.png", 6, (48, 48)),
    "buff_ultimate_anim": ("buffs/ultimate/ultimate_sheet.png", 6, (48, 48)),
    "fx_smoke": ("effects/smoke/smoke_sheet.png", 6, (64, 64)),

    # Hieu ung ban thuong, hoi mau, nhat vat pham & chien dau
    "plasma_shot_fx": ("skills/plasma_shot/plasma_shot.png", 8, (34, 34)),
    "fx_hit": ("effects/hit/hit.png", 6, (56, 56)),
    "fx_explosion": ("effects/explosion_v2_sheet.png", 8, (86, 86)),
    "fx_muzzle_v2": ("effects/muzzle_flash_sheet.png", 4, (52, 52)),
    "fx_heal": ("effects/heal_fx_sheet.png", 6, (64, 64)),
    "fx_pickup_v2": ("effects/pickup_fx_sheet.png", 6, (64, 64)),
}


class SpriteManager:
    """Nap & cache 1 lan toan bo anh PNG RGBA, khong bao gio load anh trong vong lap game."""

    def __init__(self):
        self.images = {}
        self.anim_frames = {}
        self.icon_cache = {}
        self.backgrounds = {}
        self.missing_assets = []
        self._load_all()

    def _safe_load(self, rel_path):
        full = os.path.join(ASSETS_DIR, rel_path)
        if not os.path.exists(full):
            self.missing_assets.append(rel_path)
            return None
        try:
            return pygame.image.load(full).convert_alpha()
        except Exception:
            self.missing_assets.append(rel_path)
            return None

    def _slice_sheet(self, sheet, count, target_box, pixel_crisp=False, outline=False):
        sw, sh = sheet.get_size()
        fw = max(1, sw // max(1, count))
        frames = []
        for i in range(count):
            rect = pygame.Rect(i * fw, 0, min(fw, sw - i * fw), sh)
            if rect.width <= 0:
                break
            sub = sheet.subsurface(rect).copy()
            fr = scale_keep_aspect(sub, target_box[0], target_box[1], pixel_crisp=pixel_crisp)
            if outline:
                fr = add_pixel_outline(fr)
            frames.append(fr)
        return frames

    def _load_all(self):
        for key, (rel_path, size) in STATIC_SPRITES.items():
            surf = self._safe_load(rel_path)
            if surf is not None:
                if key.startswith("env_floor_") or key.startswith("env_wall_") or key in ("env_door_locked", "env_door_open", "env_obstacle_crate", "env_spawn_pad"):
                    self.images[key] = pygame.transform.scale(surf, size)
                elif key in ("env_rescue_pod", "env_terminal_console"):
                    self.images[key] = scale_keep_aspect(surf, size[0], size[1], pixel_crisp=True)
                else:
                    scaled = scale_keep_aspect(surf, size[0], size[1], pixel_crisp=False)
                    if key.startswith(("crew_", "item_")):
                        scaled = add_pixel_outline(scaled)
                    self.images[key] = scaled

        for key, (rel_path, count, box) in SHEET_SEQUENCES.items():
            sheet = self._safe_load(rel_path)
            if sheet is not None:
                self.anim_frames[key] = self._slice_sheet(
                    sheet,
                    count,
                    box,
                    pixel_crisp=False,
                    outline=False,
                )

        # Anh nen, Midground & Foreground Parallax Anime 2D cho 6 man choi
        for bg_key, rel in (
            ("bg_home", "backgrounds/stage_1/stage_1_bg.png"),
            ("bg_map1", "backgrounds/stage_1/stage_1_bg.png"),
            ("bg_map2", "backgrounds/stage_2/stage_2_bg.png"),
            ("bg_map3", "backgrounds/stage_3/stage_3_bg.png"),
            ("bg_map4", "backgrounds/stage_4/stage_4_bg.png"),
            ("bg_map5", "backgrounds/stage_5/stage_5_bg.png"),
            ("bg_map6", "backgrounds/training/training_bg.png"),
            ("mid_map1", "backgrounds/stage_1/stage_1_mid.png"),
            ("mid_map2", "backgrounds/stage_2/stage_2_mid.png"),
            ("mid_map3", "backgrounds/stage_3/stage_3_mid.png"),
            ("mid_map4", "backgrounds/stage_4/stage_4_mid.png"),
            ("mid_map5", "backgrounds/stage_5/stage_5_mid.png"),
            ("mid_map6", "backgrounds/training/training_mid.png"),
            ("fg_map1", "backgrounds/stage_1/stage_1_fg.png"),
            ("fg_map2", "backgrounds/stage_2/stage_2_fg.png"),
            ("fg_map3", "backgrounds/stage_3/stage_3_fg.png"),
            ("fg_map4", "backgrounds/stage_4/stage_4_fg.png"),
            ("fg_map5", "backgrounds/stage_5/stage_5_fg.png"),
            ("fg_map6", "backgrounds/training/training_fg.png"),
        ):
            surf = self._safe_load(rel)
            if surf is not None:
                self.backgrounds[bg_key] = resize_background_cover(surf, WIDTH, HEIGHT)

    def get(self, key):
        return self.images.get(key)

    def get_icon(self, key, max_size=36):
        ck = (key, max_size)
        if ck in self.icon_cache:
            return self.icon_cache[ck]
        src = self.images.get(key)
        if src is None:
            return None
        scaled = scale_keep_aspect(src, max_size, max_size)
        self.icon_cache[ck] = scaled
        return scaled

    def get_anim_frames(self, key):
        return self.anim_frames.get(key, [])

    def get_background(self, key):
        return self.backgrounds.get(key) or self.backgrounds.get("bg_home")

    def get_player_animation_map(self):
        idle = self.anim_frames.get("player_idle", [])
        walk = self.anim_frames.get("player_walk", idle)
        run = self.anim_frames.get("player_run", walk)
        run_up = self.anim_frames.get("player_move_up") or run
        run_down = self.anim_frames.get("player_move_down") or run
        run_diag = self.anim_frames.get("player_move_diagonal") or run
        return {
            "idle": idle,
            "walk": walk,
            "walk_up": walk,
            "walk_down": walk,
            "walk_left": walk,
            "walk_right": walk,
            "run": run,
            "run_up": run_up,
            "run_down": run_down,
            "run_left": run,
            "run_right": run,
            "run_diagonal": run_diag,
            "move_left": run,
            "move_right": run,
            "move_up": run_up,
            "move_down": run_down,
            "move_diagonal": run_diag,
            "shoot": self.anim_frames.get("player_attack_idle") or self.anim_frames.get("player_shoot", idle),
            "attack_idle": self.anim_frames.get("player_attack_idle") or self.anim_frames.get("player_shoot", idle),
            "attack_move": self.anim_frames.get("player_attack_move") or run,
            "dash": self.anim_frames.get("player_dash") or self.anim_frames.get("player_dodge", run),
            "dodge": self.anim_frames.get("player_dodge", run),
            "cast_skill": self.anim_frames.get("player_cast_skill") or self.anim_frames.get("player_skill", idle),
            "skill_attack": self.anim_frames.get("player_skill", idle),
            "skill": self.anim_frames.get("player_skill", idle),
            "hit": self.anim_frames.get("player_hit", idle),
            "victory": self.anim_frames.get("player_victory", idle),
            "death": self.anim_frames.get("player_death", idle),
        }
