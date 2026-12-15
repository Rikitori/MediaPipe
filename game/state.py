"""
Trang thai chinh cua game ALIEN HUNTER - ABANDONED SPACE STATION:
- Quan ly 3 ban do tram khong gian (Research Lab, Power Control, Command Center)
- Quan ly chien dau co ban (HP nguoi choi, danh thuong, 3 loai quai vat rieng biet)
- Quan ly 7 vat pham nhiem vu & AI Scanner (xac nhan thu thap, chong cong vo han)
- Quan ly 4 phi hanh doan giai cuu & dong doi ho tro co chuc nang thuc te
- Kiem tra dieu kien hoan thanh nhiem vu nghiem ngat (MISSION COMPLETED)
(DA XOA HOAN TOAN: Ky nang, Buff, EXP, Level, Boss).
"""

import math
import random
import pygame

from game.animation import AnimationController
from game.bullet_manager import BulletManager
from game.dialogue_data import EVENT_DIALOGUES, SECRET_DATA_LOGS
from game.ending_data import resolve_ending_key
from game.video_player import CinematicVideoPlayer
from game.config import (
    CYAN,
    EASY_MODE_CONFIG,
    GOLD,
    GREEN,
    HEIGHT,
    MAX_PARTICLES,
    MAX_PARTICLES_LOW_FX,
    NORMAL_FIRE_DELAY_MS,
    NORMAL_SHOT_DAMAGE,
    ORANGE,
    PLAY_VIEWPORT,
    PLAYER_MAX_HP,
    PLAYER_MOVE_SPEED,
    PURPLE,
    RED,
    WHITE,
    WIDTH,
    WEBCAM_CARD_SIZE,
    WEBCAM_CORNER_ORDER,
    WEBCAM_POSITIONS,
    WEBCAM_SIZE,
    YELLOW,
)
from game.effects_manager import EffectManager
from game.items_data import CREW_ORDER, CREW_SPECS, MISSION_ITEM_ORDER, MISSION_ITEMS, MONSTER_SPECS
from game.obstacle_escape import ObstacleEscapeController
from game.save_system import load_progress, save_progress
from game.station_maps import StationMap, WORLD_H, WORLD_W
from game.story_data import STORY_CHAPTERS


class GameState:
    def __init__(self, load_save=True, audio=None):
        self.audio = audio
        self.effects = EffectManager()
        self.bullet_mgr = BulletManager()
        self.obstacle_escape = ObstacleEscapeController()
        self.sprites_ref = None
        self.player_anim = None

        self.game_state = "home"
        self.play_mode = "player"  # "player" (MediaPipe / Keyboard) hoac "ai" (AI Tu Choi)
        self.map_session_id = 0
        self.ai_auto_next_ms = 0
        self.ai_auto_next_last_tick = 0
        self.story_ai_hold_ms = 0
        self.selected_map = 1
        self.unlocked_map = 6  # Mo khoa tat ca cac man choi (Man 1..5 + Phong Huan Luyen 6)
        self.completed_maps = set()
        self.level_records = {}
        self.low_fx_mode = False

        # Tien trinh lau dai: phi hanh doan da giai cuu & kho vat pham
        self.rescued_crew = set()
        self.inventory = {k: 0 for k in MISSION_ITEM_ORDER}
        self.total_kills = 0
        self.total_scanned_items = 0

        # Ban do hien tai & Camera theo doi nguoi choi
        self.station_map = None
        self.cam_x = 0.0
        self.cam_y = 0.0

        # Nhan vat chinh (CHI HP & danh thuong)
        self.player = pygame.Rect(0, 0, 26, 26)
        self.player_hp = PLAYER_MAX_HP
        self.player_max_hp = PLAYER_MAX_HP
        self.player_facing = (1.0, 0.0)
        self.player_vel_x = 0.0
        self.player_vel_y = 0.0
        self.player_facing_left = False
        self.player_anim_speed_scale = 1.0
        self.smooth_input_x = 0.0
        self.smooth_input_y = 0.0
        self.player_dead_timer_ms = 0
        self.player_invuln_ms = 0
        self.last_fire_time = 0
        self.keyboard_shoot = False
        self.auto_attack_firing = False
        self.pickup_aura_ms = 0
        self.game_fps = 60.0
        self.hand_telemetry = {}

        # Trang thai man choi hien tai
        self.enemies = []
        self.dying_enemies = []
        self.pending_monster_spawns = []  # Quai cho vao dot sau (co thoi gian nghi, tranh ap dao)
        self.last_monster_spawn_ms = 0
        self._map_entry_rescued_crew = set()
        self.bullets = []
        self.enemy_bullets = []
        self.world_items = []
        self.allies = []
        self.particles = []
        self.floating_texts = []
        self.map_kills_by_type = {"alien_grunt": 0, "alien_ranged": 0, "alien_runner": 0, "alien_tank": 0}
        self.map_items_collected = {k: 0 for k in MISSION_ITEM_ORDER}
        self.map_rescued_crew = set()
        self.map_completed_repairs = set()
        self.level_mission_completed = False
        self.map_items_done_notified = False
        self.last_pickup_try_ms = 0
        self.active_rescue_pod = None

        # 5 Ky nang, Boss (Man 1-5), Hinh nom (Man 6) & Hoat anh ket lieu Boss
        self.skill_cooldowns = {i: 0 for i in range(1, 8)}
        self.shield_hp = 0.0
        self.shield_max_hp = 140.0
        self.shield_timer_ms = 0
        self.homing_missiles = []
        self.human_clones = []
        self.void_domain_ms = 0
        self.void_domain_tick_ms = 0
        self.crimson_shrine_ms = 0
        self.crimson_shrine_tick_ms = 0
        self.crimson_slashes = []
        self.orbital_strike = None
        self.void_aftermath_ms = 0
        # Che do chon ky nang & thu nghiem Man 6 (Training Mode)
        self.training_selected_skill = 0  # 0 = Plasma, 1..3 = Normal, 4..7 = Special 1-4
        self.training_cooldown_enabled = False
        self.training_resource_limit = False
        self.training_god_mode = True
        self.training_show_aoe = True
        self.training_target_pos = None
        self.training_spawn_idx = 0
        self.show_sidebars = False
        self.right_panel_tab = "minimap"
        self.right_tab_anim_ms = 0
        self.player_afterimages = []
        self.footstep_dust_ms = 0
        self.shoot_anim_ms = 0
        self.dash_timer_ms = 0
        self.dash_cooldown_ms = 0
        self.dash_finish_ms = 0
        self.dash_dir = (1.0, 0.0)
        self.dodge_timer_ms = 0
        self.dodge_cooldown_ms = 0
        self.dodge_dir = (0.0, -1.0)
        self.mediapipe_grace_ms = 0
        self.last_valid_move_vec = (0.0, 0.0)
        if getattr(self, "obstacle_escape", None) is not None:
            self.obstacle_escape.reset()
        self.camera_zoom = 1.0
        self.camera_zoom_target = 1.0
        self.slow_motion_ms = 0
        self.slow_motion_scale = 1.0
        self.active_skill_exec = None
        self.active_boss = None
        self.boss_spawned = False
        self.stage_phase = "CLEARING_ENEMIES"
        self.boss_intro_dialogue_done = False
        self.boss_death_dialogue_done = False
        self.unlocked_secret_data = None
        self.boss_hazards = []
        self.boss_clones = []
        self.finisher_cutscene = None
        self.screen_shake_ms = 0
        self.no_hand_pause_ms = 0
        self.last_seal_debug = {"clone": 0.0, "void": 0.0}
        self.world_buffs = []
        self.buff_damage_ms = 0
        self.buff_shield_ms = 0
        self.buff_speed_ms = 0
        self.active_dialogue = None
        self.active_ending = "good"
        self.secret_discovery_triggered = False
        self.video_player = CinematicVideoPlayer()
        self.cinematic_frame = None
        self.battle_state = "PLAYING"
        self.boss_dialogue_queue = []
        self.boss_dialogue_active = None
        self.boss_dialogue_on_done = None
        self.boss_focus_pos = None
        self.special_lock_remaining_ms = 0
        self.last_special_skill_used = 0
        self.prev_clone_seal_triggered = False
        self.prev_void_seal_triggered = False
        self.shield_ripples = []
        self.lightning_pillars = []
        self.void_shards = []
        self.shockwaves = []
        self.meteor_craters = []
        self.meteor_debris = []
        self.meteor_dust_clouds = []
        self.lightning_return_bolts = []
        self.shrine_aftermath_ms = 0
        self.dark_moon_shards = []
        self.screen_flash_ms = 0
        self.screen_flash_color = WHITE
        self.crimson_shrine_elapsed_ms = 0
        self.void_domain_total_ms = 6000

        # Trang thai ho tro cua Medical Officer trong man hien tai (theo EASY_MODE_CONFIG)
        self.medic_heals_left = EASY_MODE_CONFIG["medic_ally_max_heals"]
        self.medic_cooldown_ms = 0

        # Trang thai AI Scanner
        self.scanner_open = False
        self.scanner_summary = {}
        self.scanner_feedback = ""
        self.scanner_feedback_color = CYAN
        self.scanner_feedback_timer = 0

        # Trang thai tuong tac & thong bao HUD
        self.nearby_prompt = ""
        self.banner_text = ""
        self.banner_color = CYAN
        self.banner_timer = 0
        self.leftHandState = {}
        self.rightHandState = {}
        self.left_hand_status = "CHƯA THẤY TAY TRÁI (WASD)"
        self.right_hand_status = "NGỪNG BẮN (KHÔNG THẤY TAY PHẢI)"
        self.webcam_corner = "play_bottom_right"
        self.last_play_tick = 0

        # Trang thai cot truyen & ho so huong dan
        self.has_seen_intro_story = False
        self.story_chapter = "prologue"
        self.story_slide_idx = 0
        self.story_char_count = 0.0
        self.story_next_action = ("state", "home")
        self.story_last_tick = 0
        self.story_fade_ms = 0
        self.story_alarm_cooldown_ms = 0
        self.info_scroll_y = 0
        self.info_max_scroll = 0
        self.stars = self._create_stars()

        if load_save:
            load_progress(self)
        self.unlocked_map = 6
        # Luon tu dong hien thi cot truyen mo dau truoc khi vao Trang Chu
        self.open_story("prologue", ("state", "home"))

    def attach_sprites(self, sprites):
        self.sprites_ref = sprites
        self.player_anim = AnimationController(
            sprites.get_player_animation_map(),
            default_state="idle",
            fps_map={
                "idle": 8,
                "walk": 10,
                "walk_up": 10,
                "walk_down": 10,
                "walk_left": 10,
                "walk_right": 10,
                "run": 14,
                "run_up": 14,
                "run_down": 14,
                "run_left": 14,
                "run_right": 14,
                "run_diagonal": 14,
                "move_left": 14,
                "move_right": 14,
                "move_up": 14,
                "move_down": 14,
                "move_diagonal": 14,
                "shoot": 15,
                "attack_idle": 14,
                "attack_move": 15,
                "dash": 18,
                "dodge": 14,
                "cast_skill": 12,
                "skill_attack": 14,
                "skill": 12,
                "hit": 14,
                "victory": 8,
                "death": 8,
            },
            one_shot_states=("hit", "death"),
        )

    def play_sfx(self, name, min_gap_ms=50):
        if self.audio is not None:
            self.audio.play_sfx(name, min_gap_ms=min_gap_ms)

    def sync_bgm(self):
        if self.audio is None:
            return
        if self.game_state in ("playing", "paused") and self.station_map is not None:
            self.audio.play_bgm(self.station_map.bgm_key)
        else:
            self.audio.play_bgm("stage1")

    def save_now(self):
        return save_progress(self)

    def toggle_low_fx(self):
        self.low_fx_mode = not self.low_fx_mode
        self.effects.low_fx_mode = self.low_fx_mode
        self.save_now()
        return self.low_fx_mode

    def cycle_webcam_corner(self):
        idx = WEBCAM_CORNER_ORDER.index(self.webcam_corner)
        self.webcam_corner = WEBCAM_CORNER_ORDER[(idx + 1) % len(WEBCAM_CORNER_ORDER)]

    def get_webcam_rect(self):
        pos = WEBCAM_POSITIONS.get(self.webcam_corner)
        return None if pos is None else pygame.Rect(pos[0], pos[1], WEBCAM_CARD_SIZE[0], WEBCAM_CARD_SIZE[1])

    @staticmethod
    def _create_stars(count=70):
        return [[random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(1, 2)] for _ in range(count)]

    def update_stars(self):
        for s in self.stars:
            s[1] += s[2]
            if s[1] > HEIGHT:
                s[1] = 0
                s[0] = random.randint(0, WIDTH)

    def show_banner(self, text, color=CYAN, frames=105):
        self.banner_text = str(text)
        self.banner_color = color
        self.banner_timer = frames

    def set_scanner_feedback(self, text, color=CYAN, frames=120):
        self.scanner_feedback = str(text)
        self.scanner_feedback_color = color
        self.scanner_feedback_timer = frames

    def add_floating_text(self, wx, wy, text, color=YELLOW):
        if len(self.floating_texts) >= 24:
            self.floating_texts.pop(0)
        self.floating_texts.append({"x": float(wx), "y": float(wy), "text": str(text), "color": color, "life": 50})

    def add_particles(self, wx, wy, color=CYAN, count=6):
        cap = MAX_PARTICLES_LOW_FX if self.low_fx_mode else MAX_PARTICLES
        n = 2 if self.low_fx_mode else count
        for _ in range(n):
            if len(self.particles) >= cap:
                break
            self.particles.append(
                {
                    "x": float(wx),
                    "y": float(wy),
                    "vx": random.uniform(-3.0, 3.0),
                    "vy": random.uniform(-3.0, 3.0),
                    "life": random.randint(12, 24),
                    "color": color,
                    "size": random.randint(2, 4),
                }
            )

    def update_particles(self):
        for p in self.particles[:]:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["life"] -= 1
            if p["life"] <= 0:
                self.particles.remove(p)
        for ft in self.floating_texts[:]:
            ft["y"] -= 0.85
            ft["life"] -= 1
            if ft["life"] <= 0:
                self.floating_texts.remove(ft)
        if self.banner_timer > 0:
            self.banner_timer -= 1
        if self.scanner_feedback_timer > 0:
            self.scanner_feedback_timer -= 1

    # -------------------- KHOI TAO MAN CHOI & BAN DO --------------------
    def begin_map_with_story(self, map_id):
        map_id = max(1, min(6, int(map_id)))
        self.selected_map = map_id
        ch = f"map_{map_id}_intro"
        if ch in STORY_CHAPTERS:
            self.open_story(ch, ("start_map", map_id))
        else:
            self.start_map(map_id)

    def start_map(self, map_id, is_replay=False):
        map_id = max(1, min(6, int(map_id)))
        self.selected_map = map_id
        self.map_session_id += 1
        self.ai_auto_next_ms = 0
        self.ai_auto_next_last_tick = 0
        self.station_map = StationMap(map_id)
        from game.ai_autopilot import reset_ai_navigator
        reset_ai_navigator()

        # 1. Dua nhan vat ve vi tri bat dau man choi & reset trang thai chien dau
        self.player.center = self.station_map.spawn
        self.player_hp = self.player_max_hp
        self.player_facing = (1.0, 0.0)
        self.player_vel_x = 0.0
        self.player_vel_y = 0.0
        self.player_facing_left = False
        self.player_anim_speed_scale = 1.0
        self.smooth_input_x = 0.0
        self.smooth_input_y = 0.0
        self.player_dead_timer_ms = 0
        self.player_invuln_ms = 600
        self.last_fire_time = 0
        self.keyboard_shoot = False
        self.auto_attack_firing = False
        self.pickup_aura_ms = 0
        self.last_pickup_try_ms = 0
        self.active_rescue_pod = None
        self.skill_cooldowns = {i: 0 for i in range(1, 8)}
        self.shield_hp = 0.0
        self.shield_timer_ms = 0
        self.homing_missiles.clear()
        self.human_clones.clear()
        self.void_domain_ms = 0
        self.void_domain_tick_ms = 0
        self.crimson_shrine_ms = 0
        self.crimson_shrine_tick_ms = 0
        self.crimson_slashes.clear()
        self.orbital_strike = None
        self.void_aftermath_ms = 0
        self.training_target_pos = None
        self.lightning_return_bolts.clear()
        self.shrine_aftermath_ms = 0
        self.screen_flash_ms = 0
        self.crimson_shrine_elapsed_ms = 0
        self.shoot_anim_ms = 0
        self.dash_timer_ms = 0
        self.dash_cooldown_ms = 0
        self.dash_finish_ms = 0
        self.dodge_timer_ms = 0
        self.dodge_cooldown_ms = 0
        self.mediapipe_grace_ms = 0
        self.last_valid_move_vec = (0.0, 0.0)
        if getattr(self, "obstacle_escape", None) is not None:
            self.obstacle_escape.reset()
        self.player_afterimages.clear()
        self.footstep_dust_ms = 0
        self.camera_zoom = 1.0
        self.camera_zoom_target = 1.0
        self.slow_motion_ms = 0
        self.slow_motion_scale = 1.0
        self.active_skill_exec = None
        self.battle_state = "PLAYING"
        self.boss_dialogue_queue.clear()
        self.boss_dialogue_active = None
        self.boss_dialogue_on_done = None
        self.boss_focus_pos = None
        self.special_lock_remaining_ms = 0
        self.last_special_skill_used = 0
        self.prev_clone_seal_triggered = False
        self.prev_void_seal_triggered = False
        self.shield_ripples.clear()
        self.lightning_pillars.clear()
        self.void_shards.clear()
        self.shockwaves.clear()
        self.boss_hazards.clear()
        self.boss_clones.clear()
        self.finisher_cutscene = None
        self._pending_finisher_boss = None
        self.screen_shake_ms = 0
        self.no_hand_pause_ms = 0
        self.world_buffs.clear()
        self.buff_damage_ms = 0
        self.buff_shield_ms = 0
        self.buff_speed_ms = 0
        self.active_dialogue = None
        self.secret_discovery_triggered = False
        if hasattr(self, "video_player") and self.video_player is not None:
            self.video_player.stop()
        self.cinematic_frame = None

        if self.player_anim is not None:
            self.player_anim.set_state("idle", force_restart=True)
            self.player_anim.locked_one_shot = False

        self.bullets.clear()
        self.enemy_bullets.clear()
        self.particles.clear()
        self.floating_texts.clear()
        self.effects.clear()

        # 2. Reset tien trinh nhiem vu RIENG cua man choi nay (KHONG anh huong man khac, KHONG khoa lai man da mo)
        self.map_kills_by_type = {"alien_grunt": 0, "alien_ranged": 0, "alien_runner": 0, "alien_tank": 0}
        self.map_items_collected = {k: 0 for k in MISSION_ITEM_ORDER}
        self.map_rescued_crew = set()
        self.map_completed_repairs = set()
        self.level_mission_completed = False
        self.map_items_done_notified = False

        self.medic_heals_left = EASY_MODE_CONFIG["medic_ally_max_heals"]
        self.medic_cooldown_ms = 0
        self.scanner_open = False
        self.scanner_feedback = ""
        self.nearby_prompt = ""
        self._map_entry_rescued_crew = set(self.rescued_crew)

        # 3. Tao lai quai vat cua man choi (gioi han so quai cung luc de FPS luon muot & khoang cach an toan)
        self.enemies.clear()
        self.dying_enemies.clear()
        self.pending_monster_spawns.clear()
        now = pygame.time.get_ticks()
        self.last_monster_spawn_ms = now
        max_active = EASY_MODE_CONFIG["max_active_monsters"].get(map_id, 3)
        min_dist = EASY_MODE_CONFIG["monster_min_spawn_dist"]
        px, py = self.player.center

        ordered = sorted(
            list(enumerate(self.station_map.initial_monsters)),
            key=lambda item: -math.hypot(item[1][1][0] - px, item[1][1][1] - py),
        )
        for idx, (mtype, (mx, my)) in ordered:
            if len(self.enemies) < max_active and math.hypot(mx - px, my - py) >= min_dist:
                self._spawn_enemy_instance(idx, mtype, mx, my, now)
            else:
                self.pending_monster_spawns.append((idx, mtype, mx, my))

        # 4. Tao lai toan bo vat pham nhiem vu cua man tai vi tri ban dau (chong trung lap uid)
        self.world_items.clear()
        seen_uids = set()
        for it in self.station_map.initial_items:
            uid = it["id"]
            if uid in seen_uids:
                continue
            seen_uids.add(uid)
            ix, iy = it["pos"]
            self.world_items.append(
                {
                    "uid": uid,
                    "item_id": it["item_id"],
                    "rect": pygame.Rect(ix - 20, iy - 20, 40, 40),
                    "room": it["room"],
                    "collected": False,
                }
            )

        # 5. Khoi tao cac dong doi da giai cuu tu cac man KHAC (phi hanh doan cua man nay cho giai cuu tai buong)
        self.allies.clear()
        self._sync_active_allies()

        # 6. Khoi tao Boss: Man 6 sinh Hinh nom ngay; Man 1-5 CHI sinh Boss sau khi tieu diet TOAN BO quai thuong!
        from game.skills_and_bosses import spawn_boss_for_map
        self.active_boss = None
        self.boss_spawned = False
        self.boss_intro_dialogue_done = False
        self.boss_death_dialogue_done = False
        self.unlocked_secret_data = None
        if map_id == 6:
            self.stage_phase = "TRAINING"
            boss_id = self.station_map.objectives.get("boss")
            spawn_boss_for_map(self, boss_id, now)
        else:
            self.stage_phase = "CLEARING_ENEMIES"

        self.update_camera(instant=True)
        self.last_play_tick = now
        self.game_state = "playing"
        if is_replay:
            self.show_banner(
                f"CHƠI LẠI {self.station_map.code}: ĐÃ RESET VẬT PHẨM & NHIỆM VỤ MÀN {map_id}!",
                CYAN,
                frames=135,
            )
        else:
            self.show_banner(
                f"{self.station_map.code}: {self.station_map.name} — BẮT ĐẦU NHIỆM VỤ",
                CYAN,
                frames=135,
            )
        dlg = EVENT_DIALOGUES.get("stage_start", {}).get(map_id)
        if dlg:
            self.trigger_dialogue(*dlg, duration_ms=4600)
        self.sync_bgm()

    def _spawn_enemy_instance(self, idx, mtype, mx, my, now):
        spec = MONSTER_SPECS[mtype]
        rw, rh = spec["rect_size"]
        self.enemies.append(
            {
                "id": f"e_{idx}",
                "type": mtype,
                "name": spec["name"],
                "rect": pygame.Rect(mx - rw // 2, my - rh // 2, rw, rh),
                "home": (mx, my),
                "hp": float(spec["hp"]),
                "max_hp": float(spec["hp"]),
                "speed": float(spec["speed"]),
                "damage": int(spec["damage"]),
                "attack_range": float(spec["attack_range"]),
                "aggro_range": float(spec["aggro_range"]),
                "attack_cooldown_ms": int(spec["attack_cooldown_ms"]),
                "last_attack_ms": now,
                "can_shoot": bool(spec.get("can_shoot", False)),
                "shot_interval_ms": int(spec.get("shot_interval_ms", 2200)),
                "last_shot_ms": now + random.randint(600, 1400),
                "bullet_speed": float(spec.get("bullet_speed", 4.5)),
                "bullet_damage": int(spec.get("bullet_damage", 9)),
                "color": spec["color"],
                "anim_ms": random.randint(0, 600),
                "attack_anim_ms": 0,
                "hit_flash_ms": 0,
                "white_flash_ms": 0,
                "dead": False,
                "patrol_angle": random.uniform(0, math.tau),
            }
        )

    def update_monster_spawns(self, now):
        """Sinh dan quai con lai sau khoang nghi, giu gioi han so quai cung luc va tranh sat nguoi choi."""
        if not self.pending_monster_spawns or self.station_map is None:
            return
        if self.boss_spawned or self.stage_phase != "CLEARING_ENEMIES":
            return
        if self.game_state != "playing" or self.player_dead_timer_ms > 0:
            return
        max_active = EASY_MODE_CONFIG["max_active_monsters"].get(self.station_map.id, 3)
        rest_ms = 650 if len(self.pending_monster_spawns) > 12 else EASY_MODE_CONFIG["monster_spawn_rest_ms"]
        min_dist = EASY_MODE_CONFIG["monster_min_spawn_dist"]
        if len(self.enemies) >= max_active or (now - self.last_monster_spawn_ms < rest_ms):
            return
        px, py = self.player.center
        for i, (idx, mtype, mx, my) in enumerate(self.pending_monster_spawns):
            if math.hypot(mx - px, my - py) >= min_dist:
                self.pending_monster_spawns.pop(i)
                self._spawn_enemy_instance(idx, mtype, mx, my, now)
                self.last_monster_spawn_ms = now
                return
        # Neu moi diem con lai deu gan -> chon diem xa nhat de khong bao gio ket nhiem vu
        far_i = max(range(len(self.pending_monster_spawns)), key=lambda i: math.hypot(self.pending_monster_spawns[i][2] - px, self.pending_monster_spawns[i][3] - py))
        idx, mtype, mx, my = self.pending_monster_spawns.pop(far_i)
        self._spawn_enemy_instance(idx, mtype, mx, my, now)
        self.last_monster_spawn_ms = now

    def replay_level(self, map_id=None):
        """
        CHOI LAI MAN (REPLAY LEVEL):
        Reset du lieu rieng cua man duoc choi lai, KHONG khoa man da mo, KHONG xoa thanh tich man khac.
        """
        target_map = self.selected_map if map_id is None else max(1, min(6, int(map_id)))
        prev_unlocked = self.unlocked_map
        other_completed = {m for m in self.completed_maps if m != target_map}
        was_completed_before = target_map in self.completed_maps

        # Khong xoa phi hanh doan cua cac man khac; neu man nay chua hoan thanh truoc do thi khoi phuc snapshot dau man
        if not was_completed_before:
            current_pod_crews = (
                {cp["crew_id"] for cp in self.station_map.crew_pods}
                if (self.station_map is not None and self.station_map.id == target_map)
                else set()
            )
            self.rescued_crew = (set(self._map_entry_rescued_crew) - current_pod_crews)

        self.start_map(target_map, is_replay=True)
        self.unlocked_map = max(prev_unlocked, self.unlocked_map)
        self.completed_maps = other_completed | ({target_map} if was_completed_before else set())

    def retry_current_map(self):
        """Choi lai man hien tai tu trang thai ban dau, KHONG xoa tien trinh cac man khac."""
        self.replay_level(self.selected_map)

    def _sync_active_allies(self, spawn_pos_by_crew=None):
        """
        Dong bo danh sach dong doi thuc te di theo nguoi choi:
        - Phi hanh doan cua cac man KHAC da giai cuu se dong hanh ngay tu dau man.
        - Phi hanh doan dang mac ket tai buong cuu ho cua man HIEN TAI chi di theo SAU KHI duoc giai cuu trong man!
        """
        spawn_pos_by_crew = spawn_pos_by_crew or {}
        existing = {a["crew_id"] for a in self.allies}
        pod_crews_this_map = (
            {cp["crew_id"] for cp in self.station_map.crew_pods}
            if self.station_map is not None
            else set()
        )
        offsets = [(-44, 34), (44, 34), (-44, -34), (44, -34)]
        for i, crew_id in enumerate(CREW_ORDER):
            eligible = (
                (crew_id in self.map_rescued_crew)
                if (crew_id in pod_crews_this_map)
                else (crew_id in self.rescued_crew)
            )
            if eligible and crew_id not in existing:
                ox, oy = offsets[i % len(offsets)]
                if crew_id in spawn_pos_by_crew:
                    ax, ay = spawn_pos_by_crew[crew_id]
                else:
                    ax = max(64, min(WORLD_W - 64, self.player.centerx + ox))
                    ay = max(64, min(WORLD_H - 64, self.player.centery + oy))
                self.allies.append(
                    {
                        "crew_id": crew_id,
                        "rect": pygame.Rect(int(ax) - 13, int(ay) - 13, 26, 26),
                        "last_action_ms": 0,
                        "offset": (ox, oy),
                    }
                )

    def update_camera(self, instant=False):
        view_w = PLAY_VIEWPORT.width
        view_h = PLAY_VIEWPORT.height
        ww = self.station_map.world_w if self.station_map is not None else WORLD_W
        wh = self.station_map.world_h if self.station_map is not None else WORLD_H
        fx, fy = self.boss_focus_pos if self.boss_focus_pos is not None else self.player.center
        target_x = max(0.0, min(float(max(0, ww - view_w)), fx - view_w * 0.5))
        target_y = max(0.0, min(float(max(0, wh - view_h)), fy - view_h * 0.5))
        if instant:
            self.cam_x = target_x
            self.cam_y = target_y
            self.camera_zoom = self.camera_zoom_target
        else:
            lerp = 0.14 if self.boss_focus_pos is not None else 0.22
            self.cam_x += (target_x - self.cam_x) * lerp
            self.cam_y += (target_y - self.cam_y) * lerp
            if getattr(self, "active_skill_exec", None) is None:
                b = getattr(self, "active_boss", None)
                if b is not None and b["hp"] > 0 and b["id"] != "training_dummy":
                    bd = math.hypot(b["rect"].centerx - self.player.centerx, b["rect"].centery - self.player.centery)
                    self.camera_zoom_target = 0.95 if bd <= 720 else 1.0
                else:
                    self.camera_zoom_target = 1.0
            self.camera_zoom += (self.camera_zoom_target - self.camera_zoom) * 0.12

    def is_special_skill_allowed(self, skill_id):
        """Ky nang dac biet (4-7: Special 1-4) hoat dong tai Man 4, Man 5 va Phong Huan Luyen (Man 6)."""
        if int(skill_id) in (4, 5, 6, 7):
            return self.station_map is not None and self.station_map.id in (4, 5, 6)
        return True

    def set_player_move_anim(self, vx, vy, max_speed=420.0):
        if self.player_anim is None:
            return
        spd = math.hypot(vx, vy)
        ratio = spd / max(1.0, float(max_speed))
        if abs(vx) > 10.0:
            self.player_facing_left = vx < 0
        elif abs(self.player_facing[0]) > 0.2:
            self.player_facing_left = self.player_facing[0] < 0

        exec_st = getattr(self, "active_skill_exec", None)
        if exec_st is not None:
            ph = exec_st.get("phase")
            if ph in ("PREPARE", "CHARGE"):
                self.player_anim_speed_scale = 1.0
                self.player_anim.set_state("cast_skill")
                return
            elif ph == "RELEASE":
                self.player_anim_speed_scale = 1.0
                self.player_anim.set_state("skill_attack")
                return

        if getattr(self, "dash_timer_ms", 0) > 0:
            self.player_anim_speed_scale = 1.3
            self.player_anim.set_state("dash")
            return

        if getattr(self, "dodge_timer_ms", 0) > 0:
            self.player_anim_speed_scale = 1.25
            self.player_anim.set_state("dodge")
            return

        firing = getattr(self, "shoot_anim_ms", 0) > 0 or getattr(self, "auto_attack_firing", False)
        if firing:
            if abs(self.player_facing[0]) > 0.15:
                self.player_facing_left = self.player_facing[0] < 0
            if ratio < 0.08:
                self.player_anim_speed_scale = 1.0
                self.player_anim.set_state("attack_idle")
            else:
                self.player_anim_speed_scale = max(0.75, min(1.40, ratio))
                self.player_anim.set_state("attack_move")
            return

        if ratio < 0.08:
            self.player_anim_speed_scale = 1.0
            self.player_anim.set_state("idle")
        else:
            prefix = "walk" if ratio < 0.52 else "run"
            self.player_anim_speed_scale = (
                max(0.65, min(1.15, ratio / 0.42))
                if prefix == "walk"
                else max(0.85, min(1.45, ratio))
            )
            if prefix == "run" and abs(vx) > 25.0 and abs(vy) > 25.0:
                self.player_anim.set_state("run_diagonal")
            elif abs(vx) >= abs(vy):
                suffix = "left" if vx < 0 else "right"
                self.player_anim.set_state(f"{prefix}_{suffix}")
            else:
                suffix = "up" if vy < 0 else "down"
                self.player_anim.set_state(f"{prefix}_{suffix}")

    # -------------------- CHIEN DAU CO BAN & SAT THUONG --------------------
    def damage_player(self, amount):
        if self.player_invuln_ms > 0 or self.player_dead_timer_ms > 0:
            return False
        if self.station_map is not None and self.station_map.id == 6 and getattr(self, "training_god_mode", True):
            return False
        if self.shield_timer_ms > 0 and self.shield_hp > 0:
            absorbed = min(self.shield_hp, float(amount))
            self.shield_hp -= absorbed
            self.shield_ripples.append({"angle": random.uniform(0, 6.28), "elapsed": 0, "duration": 380})
            self.add_particles(self.player.centerx, self.player.centery, CYAN, count=8)
            self.add_floating_text(self.player.centerx, self.player.top - 12, f"KHIÊN -{int(absorbed)}", CYAN)
            if self.shield_hp <= 0:
                self.shield_timer_ms = 0
                self.shockwaves.append({"x": float(self.player.centerx), "y": float(self.player.centery), "r": 12.0, "max_r": 95.0, "color": CYAN, "life": 320, "max_life": 320})
                self.add_particles(self.player.centerx, self.player.centery, CYAN, count=16)
                self.show_banner("KHIÊN NĂNG LƯỢNG ĐÃ VỠ!", ORANGE, frames=60)
            return True
        if self.buff_shield_ms > 0:
            amount = max(1, int(round(amount * 0.5)))
        self.player_hp = max(0, self.player_hp - int(amount))
        self.player_invuln_ms = EASY_MODE_CONFIG["player_invuln_ms"]
        self.effects.spawn("fx_hit", self.player.centerx, self.player.centery, fps=16)
        self.add_floating_text(self.player.centerx, self.player.top - 10, f"-{int(amount)} HP", RED)
        self.play_sfx("player_hurt", min_gap_ms=160)
        if self.player_hp <= 0:
            self.active_ending = "bad"
            if self.player_anim is not None:
                self.player_anim.play_once("death")
            self.player_dead_timer_ms = 750
        else:
            if self.player_anim is not None:
                self.player_anim.play_once("hit")
        return True

    def heal_player(self, amount, label=None):
        if self.player_hp >= self.player_max_hp:
            return False
        before = self.player_hp
        self.player_hp = min(self.player_max_hp, self.player_hp + int(amount))
        healed = self.player_hp - before
        if healed > 0:
            self.effects.spawn("fx_heal", self.player.centerx, self.player.centery, fps=12)
            self.add_floating_text(self.player.centerx, self.player.top - 16, label or f"+{healed} HP", GREEN)
            self.play_sfx("recovery", min_gap_ms=140)
            return True
        return False

    def use_medical_kit(self):
        if self.inventory.get("medical_kit", 0) <= 0:
            self.show_banner("KHÔNG CÓ MEDICAL KIT TRONG KHO ĐỒ!", ORANGE, frames=75)
            return False
        if self.player_hp >= self.player_max_hp:
            self.show_banner(f"MÁU ĐÃ ĐẦY ({self.player_max_hp}/{self.player_max_hp} HP)!", GREEN, frames=60)
            return False
        heal_amt = EASY_MODE_CONFIG["medkit_heal_hp"]
        self.inventory["medical_kit"] -= 1
        self.heal_player(heal_amt, label=f"MEDICAL KIT +{heal_amt} HP!")
        self.show_banner(f"ĐÃ DÙNG MEDICAL KIT (+{heal_amt} HP)!", GREEN, frames=80)
        self.save_now()
        return True

    def destroy_enemy(self, enemy):
        if enemy is None or enemy.get("dead") or enemy not in self.enemies:
            return
        enemy["dead"] = True
        ex, ey = enemy["rect"].center
        mtype = enemy["type"]
        self.dying_enemies.append({
            "type": mtype,
            "x": float(ex),
            "y": float(ey),
            "facing_left": bool(enemy.get("facing_left", False)),
            "color": enemy.get("color", CYAN),
            "elapsed": 0,
            "duration": 480,
        })
        self.enemies.remove(enemy)
        self.effects.spawn(f"st_{mtype}_death", ex, ey, fps=13)
        if not self.low_fx_mode:
            self.effects.spawn("fx_explosion", ex, ey, fps=18)
        self.effects.spawn_energy_dissolve(ex, ey, color=enemy["color"])
        self.add_particles(ex, ey, CYAN, count=10)
        self.play_sfx("alien_death", min_gap_ms=70)
        if self.game_state == "playing" and self.player_dead_timer_ms <= 0:
            self.map_kills_by_type[mtype] = self.map_kills_by_type.get(mtype, 0) + 1
            self.total_kills += 1
        self.last_monster_spawn_ms = pygame.time.get_ticks()

    # -------------------- THU THAP VAT PHAM & GIAI CUU --------------------
    def are_all_map_items_collected(self):
        if self.station_map is None:
            return False
        req_items = self.station_map.objectives.get("items", {})
        if not req_items:
            return True
        return all(self.get_item_progress_count(k) >= req for k, req in req_items.items())

    def add_mission_item(self, item_id, source="station", fx_pos=None):
        if item_id not in MISSION_ITEMS:
            return False
        self.inventory[item_id] = self.inventory.get(item_id, 0) + 1
        self.map_items_collected[item_id] = self.map_items_collected.get(item_id, 0) + 1
        if source == "scanner":
            self.total_scanned_items += 1
        spec = MISSION_ITEMS[item_id]
        self.pickup_aura_ms = 480
        fx_x, fx_y = fx_pos if fx_pos is not None else self.player.center
        self.effects.spawn("fx_pickup_v2", fx_x, fx_y, fps=14)
        self.effects.spawn_pickup_fx(fx_x, fx_y, color=spec["color"])
        if fx_pos is not None:
            self.effects.spawn_pickup_fx(self.player.centerx, self.player.centery, color=spec["color"])
        self.add_particles(fx_x, fx_y, spec["color"], count=10)
        cur_cnt = self.map_items_collected[item_id]
        req_cnt = self.station_map.objectives.get("items", {}).get(item_id, 0) if self.station_map else 0
        prog_suffix = f" ({min(cur_cnt, req_cnt)}/{req_cnt})" if req_cnt > 0 else ""
        self.add_floating_text(self.player.centerx, self.player.top - 18, f"+1 {spec['name']}{prog_suffix}", spec["color"])

        if req_cnt > 0 and self.are_all_map_items_collected() and not self.map_items_done_notified:
            self.map_items_done_notified = True
            self.show_banner(
                f"ĐÃ THU THẬP ĐỦ VẬT PHẨM NHIỆM VỤ MÀN {self.station_map.id}!",
                GREEN,
                frames=125,
            )
            if not self.secret_discovery_triggered:
                self.secret_discovery_triggered = True
                sec_dlg = EVENT_DIALOGUES.get("secret_discovery", {}).get(self.station_map.id)
                if sec_dlg:
                    self.trigger_dialogue(*sec_dlg, duration_ms=4800)
        else:
            self.show_banner(f"THU THẬP: {spec['name']} ({spec['vn_name']}){prog_suffix}", spec["color"], frames=95)
        self.play_sfx("item_pickup", min_gap_ms=80)
        self.save_now()
        return True

    def get_item_progress_count(self, item_id):
        """So luong vat pham da thu thap RIENG trong man choi hien tai (khong dung chung giua cac man)."""
        return int(self.map_items_collected.get(item_id, 0))

    def rescue_crew_member(self, crew_id, pod_pos=None):
        if crew_id not in CREW_SPECS:
            return False
        # Khong cho phep giai cuu trung mot nhan vat trong man choi
        if crew_id in self.map_rescued_crew:
            return False
        self.rescued_crew.add(crew_id)
        self.map_rescued_crew.add(crew_id)
        if self.station_map is not None:
            for pod in self.station_map.crew_pods:
                if pod["crew_id"] == crew_id:
                    pod["rescued"] = True
                    pod["rescuing"] = False
                    pod["progress_ms"] = pod["duration_ms"]
                    if pod_pos is None:
                        pod_pos = pod["pos"]
        spawn_map = {crew_id: pod_pos} if pod_pos is not None else None
        self._sync_active_allies(spawn_pos_by_crew=spawn_map)
        spec = CREW_SPECS[crew_id]
        rx, ry = pod_pos if pod_pos is not None else self.player.center
        if hasattr(self.effects, "spawn_rescue_complete_fx"):
            self.effects.spawn_rescue_complete_fx(rx, ry, color=spec["color"])
        self.add_particles(rx, ry, GOLD, count=14)
        self.add_floating_text(rx, ry - 28, f"GIẢI CỨU THÀNH CÔNG: {spec['name']}!", GOLD)
        self.show_banner(f"GIẢI CỨU THÀNH CÔNG: {spec['name']} ({spec['role']})!", GOLD, frames=140)
        self.play_sfx("recovery", min_gap_ms=100)
        self.save_now()
        return True

    # -------------------- TIEN TRINH NHIEM VU & DIEU KIEN HOAN THANH --------------------
    def get_mission_checklist(self):
        """Tra ve danh sach chi tiet tung muc tieu nhiem vu cua ban do hien tai + ty le tien do (0..1)."""
        if self.station_map is None:
            return [], 0.0
        obj = self.station_map.objectives
        rows = []

        # 1. Tieu diet quai vat (kiem tra ca bo dem va danh sach quai thuc te con song)
        alive_by_type = {}
        for en in self.enemies:
            alive_by_type[en["type"]] = alive_by_type.get(en["type"], 0) + 1
        for _, mtype, _, _ in self.pending_monster_spawns:
            alive_by_type[mtype] = alive_by_type.get(mtype, 0) + 1
        for mtype, req in obj.get("kills", {}).items():
            cur = min(req, self.map_kills_by_type.get(mtype, 0))
            mname = MONSTER_SPECS[mtype]["name"]
            done_k = (cur >= req) and (alive_by_type.get(mtype, 0) == 0)
            rows.append({"label": f"Tiêu diệt {mname}", "cur": cur, "req": req, "done": done_k, "kind": "kill"})

        # 2. Thu thap vat pham
        for item_id, req in obj.get("items", {}).items():
            cur = min(req, self.get_item_progress_count(item_id))
            iname = MISSION_ITEMS[item_id]["name"]
            rows.append({"label": f"Thu thập {iname}", "cur": cur, "req": req, "done": cur >= req, "kind": "item"})

        # 3. Sua chua / Khoi phuc he thong
        for term_id in obj.get("repairs", []):
            done = term_id in self.map_completed_repairs
            tname = "Khôi phục hệ thống điện" if term_id == "power_grid" else "Khôi phục hệ thống liên lạc"
            rows.append({"label": tname, "cur": 1 if done else 0, "req": 1, "done": done, "kind": "repair"})

        # 4. Giai cuu phi hanh doan
        for crew_id in obj.get("rescue", []):
            done = crew_id in self.map_rescued_crew
            cname = CREW_SPECS[crew_id]["name"]
            rows.append({"label": f"Giải cứu {cname}", "cur": 1 if done else 0, "req": 1, "done": done, "kind": "rescue"})

        # 5. Tieu diet Boss man (neu co, tru Man 6 Training Room)
        boss_id = obj.get("boss")
        if boss_id and boss_id != "training_dummy":
            boss_dead = bool(self.boss_spawned) and (self.active_boss is None or self.active_boss["hp"] <= 0) and (self.finisher_cutscene is None)
            from game.skills_and_bosses import BOSS_SPECS
            bname = BOSS_SPECS.get(boss_id, {}).get("name", "BOSS")
            rows.append({"label": f"Hạ {bname}", "cur": 1 if boss_dead else 0, "req": 1, "done": boss_dead, "kind": "boss"})

        total_steps = sum(r["req"] for r in rows)
        done_steps = sum(r["cur"] for r in rows)
        ratio = (done_steps / float(total_steps)) if total_steps > 0 else 1.0
        return rows, ratio

    def check_mission_completed(self):
        if self.station_map is None or self.game_state != "playing":
            return False
        if self.player_dead_timer_ms > 0 or self.player_hp <= 0 or self.level_mission_completed:
            return False
        if self.station_map.id == 6 or self.finisher_cutscene is not None:
            return False
        if getattr(self, "battle_state", "PLAYING") != "PLAYING":
            return False
        rows, _ = self.get_mission_checklist()
        if not rows or not all(r["done"] for r in rows):
            return False

        boss_id = self.station_map.objectives.get("boss")
        boss_defeated = (not boss_id) or (bool(self.boss_spawned) and (self.active_boss is None or self.active_boss["hp"] <= 0))
        all_monsters_dead = (len(self.enemies) == 0 and len(self.pending_monster_spawns) == 0)
        if not (boss_defeated and all_monsters_dead):
            return False

        # Tat ca dieu kien da dat -> Luu thanh tich rieng cua man, mo khoa man tiep theo & chuyen sang MISSION COMPLETED
        mid = self.station_map.id
        self.stage_phase = "VICTORY"
        self.unlocked_secret_data = SECRET_DATA_LOGS.get(mid)
        self.level_mission_completed = True
        self.completed_maps.add(mid)
        if mid < 6:
            self.unlocked_map = max(self.unlocked_map, mid + 1)
        self.level_records[mid] = {
            "completed": True,
            "kills": sum(self.map_kills_by_type.values()),
            "items": {k: v for k, v in self.map_items_collected.items() if v > 0},
            "rescued": sorted(self.map_rescued_crew),
        }
        self.scanner_open = False
        self.active_ending = resolve_ending_key(self, won=True)
        end_dlg = EVENT_DIALOGUES.get("stage_end", {}).get(mid)
        if end_dlg:
            self.trigger_dialogue(*end_dlg, duration_ms=4200)
        if self.play_mode == "ai":
            self.ai_auto_next_ms = 1800
            self.ai_auto_next_last_tick = 0
        self.save_now()
        self.game_state = "mission_completed"
        self.play_sfx("recovery", min_gap_ms=100)
        return True

    def update_ai_mission_transition(self, now):
        """Khi AI hoan thanh man choi: tu dong chuyen sang man tiep theo va duy tri quyen dieu khien AI."""
        if self.play_mode != "ai" or self.game_state != "mission_completed":
            return False
        if self.ai_auto_next_last_tick <= 0:
            self.ai_auto_next_last_tick = now
            return False
        dt_ms = min(100, max(0, now - self.ai_auto_next_last_tick))
        self.ai_auto_next_last_tick = now
        self.ai_auto_next_ms -= dt_ms
        if self.ai_auto_next_ms > 0:
            return False
        mid = self.station_map.id if self.station_map is not None else self.selected_map
        if mid < 5:
            self.begin_map_with_story(mid + 1)
        else:
            self.active_ending = resolve_ending_key(self, won=True)
            self.game_state = "victory"
            self.sync_bgm()
        return True

    def trigger_dialogue(self, speaker, portrait, color, text, duration_ms=4200):
        """Hien thi hop thoai Anime trong tran voi hieu ung go chu (khong che khuat thanh mau)."""
        self.active_dialogue = {
            "speaker": str(speaker),
            "portrait": str(portrait),
            "color": color,
            "text": str(text),
            "chars": 0.0,
            "timer_ms": int(duration_ms),
            "duration_ms": int(duration_ms),
        }

    def shift_cooldowns_on_freeze(self, dt_ms, now):
        """Giu nguyen thoi gian hoi chieu khi tam dung hoac Boss dang thoai."""
        if dt_ms <= 0:
            return
        for sid in range(1, 8):
            if self.skill_cooldowns.get(sid, 0) > now:
                self.skill_cooldowns[sid] += int(dt_ms)

    def start_boss_dialogue(self, battle_state, lines, focus_pos=None, on_done="resume"):
        """Tam dung toan bo tran dau va phat chuoi hoi thoai Boss (Intro / Phase / Final)."""
        if not lines:
            return False
        self.battle_state = battle_state
        self.boss_dialogue_queue = [
            {"speaker": str(sp), "portrait": str(pt), "color": col, "text": str(txt), "chars": 0.0}
            for (sp, pt, col, txt) in lines
        ]
        self.boss_dialogue_active = self.boss_dialogue_queue.pop(0)
        self.boss_dialogue_on_done = on_done
        self.boss_focus_pos = focus_pos
        self.keyboard_shoot = False
        self.auto_attack_firing = False
        self.player_vel_x = 0.0
        self.player_vel_y = 0.0
        self.set_player_move_anim(0.0, 0.0)
        self.play_sfx("boss_appear", min_gap_ms=200)
        return True

    def update_boss_dialogue(self, dt_ms):
        dlg = self.boss_dialogue_active
        if not dlg:
            return
        total = len(dlg["text"])
        if dlg["chars"] < total:
            dlg["chars"] = min(float(total), dlg["chars"] + dt_ms * 0.065)
        elif self.play_mode == "ai":
            dlg["ai_hold_ms"] = dlg.get("ai_hold_ms", 0.0) + dt_ms
            if dlg["ai_hold_ms"] >= 1000.0:
                self.advance_boss_dialogue()

    def advance_boss_dialogue(self):
        dlg = self.boss_dialogue_active
        if not dlg:
            return False
        if dlg["chars"] < len(dlg["text"]):
            dlg["chars"] = float(len(dlg["text"]))
            return True
        if self.boss_dialogue_queue:
            self.boss_dialogue_active = self.boss_dialogue_queue.pop(0)
            self.play_sfx("recovery", min_gap_ms=80)
            return True
        self.boss_dialogue_active = None
        self.boss_focus_pos = None
        cb = self.boss_dialogue_on_done
        self.boss_dialogue_on_done = None
        if cb == "start_finisher":
            self.battle_state = "BOSS_FINISHER"
            from game.skills_and_bosses import begin_boss_finisher_after_dialogue
            begin_boss_finisher_after_dialogue(self)
        elif cb == "start_boss_fight":
            self.stage_phase = "BOSS_FIGHT"
            self.battle_state = "PLAYING"
            self.sync_bgm()
        else:
            self.battle_state = "PLAYING"
        return True

    def play_cinematic(self, key, now_ms=None, on_complete=None):
        """Phat video cinematic ky nang/ket lieu Boss khong chan vong lap Pygame."""
        if not hasattr(self, "video_player") or self.video_player is None:
            return False
        t = pygame.time.get_ticks() if now_ms is None else int(now_ms)
        return self.video_player.start(key, t, audio=self.audio, on_complete=on_complete)

    def finish_cinematic(self, now_ms=None):
        """Ket thuc video cinematic va tra lai quyen dieu khien hoac chuyen man chien thang."""
        if not hasattr(self, "video_player") or self.video_player is None:
            return
        cb = self.video_player.stop()
        self.cinematic_frame = None
        self.last_play_tick = pygame.time.get_ticks() if now_ms is None else int(now_ms)
        if cb == "finish_boss":
            self.active_boss = None
            self.finisher_cutscene = None
            if self.check_mission_completed():
                self.battle_state = "VICTORY"
            else:
                self.battle_state = "PLAYING"

    def update_dialogue(self, dt_ms):
        """Cap nhat hieu ung go chu va thoi gian hien thi hop thoai Anime."""
        dlg = self.active_dialogue
        if not dlg:
            return
        total = len(dlg["text"])
        if dlg["chars"] < total:
            dlg["chars"] = min(float(total), dlg["chars"] + dt_ms * 0.055)
        else:
            dlg["timer_ms"] -= int(dt_ms)
            if dlg["timer_ms"] <= 0:
                self.active_dialogue = None

    # -------------------- COT TRUYEN & HUONG DAN --------------------
    def open_info_screen(self, screen_name):
        self.info_scroll_y = 0
        self.info_max_scroll = 0
        self.game_state = screen_name

    def scroll_info(self, delta_y):
        self.info_scroll_y = max(0, min(self.info_max_scroll, self.info_scroll_y + delta_y))

    def open_story(self, chapter_key, next_action):
        if chapter_key not in STORY_CHAPTERS:
            self._finish_story_action(next_action)
            return
        self.story_chapter = chapter_key
        self.story_slide_idx = 0
        self.story_char_count = 0.0
        self.story_next_action = next_action
        self.story_last_tick = 0
        self.story_fade_ms = 0
        self.story_alarm_cooldown_ms = 0
        self.story_ai_hold_ms = 0
        self.game_state = "story"
        self.sync_bgm()
        self._trigger_story_slide_audio()

    def get_current_story_slide(self):
        ch = STORY_CHAPTERS.get(self.story_chapter)
        if not ch or not ch["slides"]:
            return ("", "alien_hunter", "")
        idx = max(0, min(len(ch["slides"]) - 1, self.story_slide_idx))
        raw = ch["slides"][idx]
        return raw[0], raw[1], raw[2]

    def get_current_story_meta(self):
        ch = STORY_CHAPTERS.get(self.story_chapter)
        if not ch or not ch["slides"]:
            return {}
        idx = max(0, min(len(ch["slides"]) - 1, self.story_slide_idx))
        raw = ch["slides"][idx]
        return raw[3] if len(raw) >= 4 and isinstance(raw[3], dict) else {}

    def _trigger_story_slide_audio(self):
        meta = self.get_current_story_meta()
        if meta.get("alarm"):
            self.play_sfx("boss_appear", min_gap_ms=350)
            self.story_alarm_cooldown_ms = 1800
        elif meta.get("tag") in ("AEGIS", "NOVA", "HƯ VÔ"):
            self.play_sfx("energy_shield", min_gap_ms=250)
            self.story_alarm_cooldown_ms = 0
        elif self.story_slide_idx > 0:
            self.play_sfx("recovery", min_gap_ms=140)
            self.story_alarm_cooldown_ms = 0
        else:
            self.story_alarm_cooldown_ms = 0

    def update_story(self, now):
        if self.story_last_tick <= 0:
            self.story_last_tick = now
            return
        dt_ms = min(100, max(0, now - self.story_last_tick))
        self.story_last_tick = now
        self.story_fade_ms = min(420, self.story_fade_ms + dt_ms)

        _, _, full_text = self.get_current_story_slide()
        meta = self.get_current_story_meta()

        if meta.get("alarm"):
            self.story_alarm_cooldown_ms -= dt_ms
            if self.story_alarm_cooldown_ms <= 0:
                self.play_sfx("alien_attack", min_gap_ms=800)
                self.story_alarm_cooldown_ms = 1900

        if self.story_char_count < len(full_text):
            self.story_char_count = min(float(len(full_text)), self.story_char_count + dt_ms * 0.062)
            self.story_ai_hold_ms = 0
        elif self.play_mode == "ai":
            self.story_ai_hold_ms += dt_ms
            if self.story_ai_hold_ms >= 900:
                self.story_ai_hold_ms = 0
                self.advance_story()

    def advance_story(self):
        ch = STORY_CHAPTERS.get(self.story_chapter)
        if not ch:
            self._finish_story_action(self.story_next_action)
            return
        _, _, full_text = self.get_current_story_slide()
        if int(self.story_char_count) < len(full_text):
            self.story_char_count = float(len(full_text))
            return
        if self.story_slide_idx + 1 < len(ch["slides"]):
            self.story_slide_idx += 1
            self.story_char_count = 0.0
            self.story_fade_ms = 0
            self._trigger_story_slide_audio()
            return
        self._finish_story_action(self.story_next_action)

    def skip_story(self):
        self._finish_story_action(self.story_next_action)

    def _finish_story_action(self, action):
        if self.story_chapter == "prologue" and not self.has_seen_intro_story:
            self.has_seen_intro_story = True
            self.save_now()
        kind, payload = action
        if kind == "start_map":
            self.start_map(payload)
        elif kind == "state":
            self.game_state = payload
        else:
            self.game_state = "home"
        self.sync_bgm()
