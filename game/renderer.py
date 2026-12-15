"""
He thong ve giao dien Sci-Fi 3 khu vuc can doi (1360x760) cho
ALIEN HUNTER - ABANDONED SPACE STATION:
- BEN TRAI (276px) : Minimap thoi gian thuc (toan bo ban do + chu thich) + Trang thai MediaPipe + Nut Scanner/Medkit
- O GIUA (808px)   : Khu vuc gameplay thuc te (khong bi bang nhiem vu che), thanh HP gon, Webcam goc duoi phai gameplay
- BEN PHAI (276px) : Bang nhiem vu, tien do hoan thanh man, kho 7 vat pham & danh sach 4 phi hanh doan
"""

import math
import random
import pygame

from game.config import (
    AUDIO_MUTE_BUTTON,
    AUDIO_VOL_DOWN_BUTTON,
    AUDIO_VOL_UP_BUTTON,
    BACK_BUTTON,
    BLACK,
    BLUE,
    CYAN,
    EASY_MODE_CONFIG,
    GAME_OVER_MENU_BUTTON,
    GAME_OVER_RETRY_BUTTON,
    GOLD,
    GREEN,
    HEIGHT,
    HOME_ACHIEVEMENTS_BUTTON,
    HOME_CREW_BUTTON,
    HOME_EXIT_BUTTON,
    HOME_INTRO_BUTTON,
    HOME_MODE_AI_BTN,
    HOME_MODE_PLAYER_BTN,
    HOME_PLAY_BUTTON,
    HOME_SETTINGS_BUTTON,
    HOME_STAGE_BUTTON,
    HUD_MEDKIT_BUTTON,
    HUD_SCANNER_BUTTON,
    LEFT_PANEL_RECT,
    LOW_FX_BUTTON,
    MAP_BUTTONS,
    METAL_DARK,
    MISSION_CONTINUE_BUTTON,
    MISSION_HOME_BUTTON,
    MISSION_REPLAY_BUTTON,
    MUTED,
    ORANGE,
    PANEL,
    PAUSE_HOME_BUTTON,
    PAUSE_REPLAY_BUTTON,
    PAUSE_RESUME_BUTTON,
    PAUSE_STAGE_SELECT_BUTTON,
    PLAY_VIEWPORT,
    PURPLE,
    RED,
    RIGHT_PANEL_RECT,
    RIGHT_TAB_RECTS,
    SCANNER_CLOSE_BUTTON,
    SCANNER_CONFIRM_BUTTON,
    SCANNER_RETRY_BUTTON,
    SKILL_CONFIG,
    TRAIN_CLEAR_TARGETS_BUTTON,
    TRAIN_RESET_CD_BUTTON,
    TRAIN_RESET_HP_BUTTON,
    TRAIN_RESET_ROOM_BUTTON,
    TRAIN_RESPAWN_BUTTON,
    TRAIN_SKILL_RECTS,
    TRAIN_SPAWN_ALIEN_BUTTON,
    TRAIN_SPAWN_BOSS_BUTTON,
    TRAIN_TOGGLE_AOE_BUTTON,
    TRAIN_TOGGLE_CD_BUTTON,
    TRAIN_TOGGLE_GOD_BUTTON,
    TRAIN_TOGGLE_RES_BUTTON,
    TRAIN_USE_SKILL_BUTTON,
    TRAINING_SKILL_META,
    VICTORY_HOME_BUTTON,
    VICTORY_REPLAY_BUTTON,
    VICTORY_STAGE_BUTTON,
    WEBCAM_CARD_SIZE,
    WEBCAM_SIZE,
    WHITE,
    WIDTH,
    YELLOW,
)
from game.ending_data import ENDINGS, resolve_ending_key
from game.intro_views import (
    draw_enemies_and_crew_info,
    draw_how_to_play,
    draw_intro_menu,
    draw_items_info,
    draw_story,
)
from game.items_data import BUFF_SPECS, CREW_ORDER, CREW_SPECS, MISSION_ITEM_ORDER, MISSION_ITEMS, MONSTER_SPECS
from game.sprites import SpriteManager
from game.station_maps import MAP_COLS, MAP_META, MAP_ROWS, TILE_SIZE, WORLD_H, WORLD_W


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.sprites = SpriteManager()
        font_name = "Tahoma"
        self.font = pygame.font.SysFont(font_name, 19, bold=True)
        self.small_font = pygame.font.SysFont(font_name, 14)
        self.small_bold = pygame.font.SysFont(font_name, 14, bold=True)
        self.tiny_font = pygame.font.SysFont(font_name, 12)
        self.tiny_bold = pygame.font.SysFont(font_name, 12, bold=True)
        self.hud_tiny = pygame.font.SysFont(font_name, 11)
        self.hud_tiny_bold = pygame.font.SysFont(font_name, 11, bold=True)
        self.big_font = pygame.font.SysFont(font_name, 38, bold=True)
        self.title_font = pygame.font.SysFont(font_name, 48, bold=True)

        # Thanh HP gon tren cung khu vuc gameplay (ban trong suot)
        self._top_combat_bar = pygame.Surface((PLAY_VIEWPORT.width - 20, 42), pygame.SRCALPHA)
        pygame.draw.rect(self._top_combat_bar, (8, 14, 28, 212), (0, 0, PLAY_VIEWPORT.width - 20, 42), border_radius=9)
        pygame.draw.rect(self._top_combat_bar, (56, 232, 255, 175), (0, 0, PLAY_VIEWPORT.width - 20, 42), 1, border_radius=9)

        # Cache surface tinh & hieu ung de dat 60 FPS on dinh (tranh cap phat moi frame)
        self._cached_map_uid = None
        self._baked_world = None
        self._baked_walls = None
        self._baked_minimap = None
        self._ambient_nodes = []
        self._ambient_sparks = []
        self._smoke_puffs = []
        self._smooth_hp = 100.0

        self._dim_full = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self._dim_full.fill((6, 10, 22, 205))
        self._dim_menu = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self._dim_menu.fill((6, 12, 26, 158))
        self._vp_overlay = pygame.Surface((PLAY_VIEWPORT.width, PLAY_VIEWPORT.height), pygame.SRCALPHA)
        self._cd_overlay = pygame.Surface((76, 46), pygame.SRCALPHA)

        self._shadows = {
            "sm": self._make_shadow(40, 15, 130),
            "md": self._make_shadow(54, 19, 140),
            "lg": self._make_shadow(72, 24, 150),
        }
        self._aura_cache = {}
        self._low_hp_vignette = self._build_low_hp_vignette(PLAY_VIEWPORT.width, PLAY_VIEWPORT.height)
        self._webcam_glow_cache = {}
        self._void_galaxy_surf, self._crimson_shrine_surf, self._meteor_vortex_surf, self._hex_shield_surf, self._crimson_sigil_surf, self._void_ring_surf, self._cinematic_vignette = self._build_vfx_caches()

    @staticmethod
    def _build_vfx_caches():
        # 1. Ngan ha xoay Vo Luong Khong Xu (440x440)
        vg = pygame.Surface((440, 440), pygame.SRCALPHA)
        cx, cy = 220, 220
        for r, col in ((210, (55, 25, 130, 55)), (165, (90, 45, 195, 75)), (115, (55, 175, 255, 85)), (65, (185, 145, 255, 110))):
            pygame.draw.circle(vg, col, (cx, cy), r)
        for arm in range(4):
            base_a = arm * (math.pi * 0.5)
            pts = []
            for s in range(18):
                u = s / 17.0
                a = base_a + u * 2.3
                rr = 18 + u * 190
                pts.append((cx + int(math.cos(a) * rr), cy + int(math.sin(a) * rr)))
            pygame.draw.lines(vg, (140, 210, 255, 145), False, pts, 4)
            pygame.draw.lines(vg, (240, 248, 255, 190), False, pts, 1)
        rng_v = random.Random(77)
        for _ in range(48):
            ang = rng_v.uniform(0, math.tau)
            rr = rng_v.randint(25, 200)
            pygame.draw.circle(vg, (235, 245, 255, rng_v.randint(120, 240)), (cx + int(math.cos(ang) * rr), cy + int(math.sin(ang) * rr)), rng_v.randint(1, 3))

        # 2. Kien truc Ma Dien Huyet Nguc (240x220)
        cs = pygame.Surface((240, 220), pygame.SRCALPHA)
        pygame.draw.circle(cs, (140, 14, 28, 70), (120, 128), 96)
        pygame.draw.circle(cs, (220, 32, 48, 120), (120, 128), 76, 3)
        # Hai cot da quy do den
        pygame.draw.rect(cs, (28, 8, 14, 240), (54, 52, 22, 144), border_radius=3)
        pygame.draw.rect(cs, (185, 24, 42, 220), (54, 52, 22, 144), 2, border_radius=3)
        pygame.draw.rect(cs, (28, 8, 14, 240), (164, 52, 22, 144), border_radius=3)
        pygame.draw.rect(cs, (185, 24, 42, 220), (164, 52, 22, 144), 2, border_radius=3)
        # Mai cong Torii Ma Dien
        roof_pts = [(16, 46), (48, 60), (192, 60), (224, 46), (206, 36), (120, 46), (34, 36)]
        pygame.draw.polygon(cs, (115, 12, 24, 245), roof_pts)
        pygame.draw.polygon(cs, (255, 70, 85, 240), roof_pts, 2)
        pygame.draw.rect(cs, (165, 20, 34, 240), (44, 74, 152, 12), border_radius=3)
        pygame.draw.circle(cs, (255, 60, 75, 220), (120, 80), 12)
        pygame.draw.circle(cs, (255, 220, 175, 245), (120, 80), 5)

        # 3. May xoay Thien Thach Diet Gioi (340x160)
        mv = pygame.Surface((340, 160), pygame.SRCALPHA)
        for rx, ry, col in ((160, 72, (70, 20, 95, 75)), (120, 54, (135, 45, 165, 95)), (76, 34, (220, 95, 65, 115))):
            pygame.draw.ellipse(mv, col, (170 - rx, 80 - ry, rx * 2, ry * 2))
        for k in range(3):
            rrx, rry = 70 + k * 42, 26 + k * 16
            pygame.draw.ellipse(mv, (215, 115, 255, 140), (170 - rrx, 80 - rry, rrx * 2, rry * 2), 2)

        # 4. Khien luc giac Sci-Fi (72x72)
        hs = pygame.Surface((72, 72), pygame.SRCALPHA)
        pygame.draw.circle(hs, (35, 175, 255, 55), (36, 36), 34)
        pygame.draw.circle(hs, (110, 238, 255, 195), (36, 36), 33, 2)
        for hx_o, hy_o in ((36, 36), (26, 28), (46, 28), (26, 44), (46, 44)):
            hpts = [(hx_o + int(math.cos(a) * 9), hy_o + int(math.sin(a) * 9)) for a in (i * (math.pi / 3.0) for i in range(6))]
            pygame.draw.polygon(hs, (135, 240, 255, 145), hpts, 1)

        # 5. Vong an Ma Dien Huyet Nguc (280x280)
        csig = pygame.Surface((280, 280), pygame.SRCALPHA)
        pygame.draw.circle(csig, (215, 28, 46, 125), (140, 140), 132, 3)
        pygame.draw.circle(csig, (255, 85, 95, 110), (140, 140), 106, 2)
        for p_i in range(6):
            a1 = p_i * (math.pi / 3.0)
            a2 = a1 + math.pi * 2.0 / 3.0
            pygame.draw.line(csig, (240, 48, 64, 130),
                             (140 + int(math.cos(a1) * 128), 140 + int(math.sin(a1) * 128)),
                             (140 + int(math.cos(a2) * 128), 140 + int(math.sin(a2) * 128)), 2)

        # 6. Vong ngoai Vo Luong Khong Xu (480x480)
        vr = pygame.Surface((480, 480), pygame.SRCALPHA)
        pygame.draw.circle(vr, (165, 95, 255, 145), (240, 240), 230, 3)
        pygame.draw.circle(vr, (90, 220, 255, 120), (240, 240), 205, 2)
        for k in range(12):
            a = k * (math.tau / 12.0)
            pygame.draw.line(vr, (215, 235, 255, 155),
                             (240 + int(math.cos(a) * 205), 240 + int(math.sin(a) * 205)),
                             (240 + int(math.cos(a) * 230), 240 + int(math.sin(a) * 230)), 2)

        # 7. Vignette dien anh PLAY_VIEWPORT
        vig = pygame.Surface((PLAY_VIEWPORT.width, PLAY_VIEWPORT.height), pygame.SRCALPHA)
        vw, vh = PLAY_VIEWPORT.width, PLAY_VIEWPORT.height
        for pad, a in ((0, 75), (16, 45), (34, 22)):
            pygame.draw.rect(vig, (4, 6, 16, a), (pad, pad, vw - pad * 2, vh - pad * 2), 18, border_radius=12)

        return vg, cs, mv, hs, csig, vr, vig

    @staticmethod
    def _draw_tapered_slash(screen, x, y, angle, length, width, outer_col, core_col):
        ca, sa = math.cos(angle), math.sin(angle)
        nx, ny = -sa, ca
        hl = length * 0.5
        hw = width * 0.5
        p_tip1 = (int(x - ca * hl), int(y - sa * hl))
        p_tip2 = (int(x + ca * hl), int(y + sa * hl))
        pts_out = [p_tip1, (int(x + nx * hw), int(y + ny * hw)), p_tip2, (int(x - nx * hw), int(y - ny * hw))]
        pygame.draw.polygon(screen, outer_col, pts_out)
        chw = max(1.5, hw * 0.38)
        pts_core = [
            (int(x - ca * hl * 0.8), int(y - sa * hl * 0.8)),
            (int(x + nx * chw), int(y + ny * chw)),
            (int(x + ca * hl * 0.8), int(y + sa * hl * 0.8)),
            (int(x - nx * chw), int(y - ny * chw)),
        ]
        pygame.draw.polygon(screen, core_col, pts_core)

    @staticmethod
    def _make_shadow(w, h, alpha):
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.ellipse(s, (3, 6, 14, alpha), (0, 0, w, h))
        pygame.draw.ellipse(s, (2, 4, 10, min(255, alpha + 35)), (w // 6, h // 5, w * 2 // 3, h * 3 // 5))
        return s

    @staticmethod
    def _build_low_hp_vignette(w, h):
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        for i in range(18):
            a = int(110 * ((18 - i) / 18.0) ** 1.6)
            pygame.draw.rect(s, (255, 32, 56, a), (i * 2, i * 2, w - i * 4, h - i * 4), 2)
        return s

    def _get_aura(self, radius, color, alpha):
        key = (int(radius), color, int(alpha) // 16 * 16)
        surf = self._aura_cache.get(key)
        if surf is not None:
            return surf
        r = max(4, int(radius))
        s = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
        c = (r + 2, r + 2)
        pygame.draw.circle(s, (*color, max(0, min(255, int(alpha * 0.35)))), c, r)
        pygame.draw.circle(s, (*color, max(0, min(255, int(alpha * 0.72)))), c, max(2, int(r * 0.58)))
        if len(self._aura_cache) > 64:
            self._aura_cache.clear()
        self._aura_cache[key] = s
        return s

    def _ensure_map_cache(self, state):
        smap = state.station_map
        if smap is None:
            return
        uid = id(smap)
        if self._cached_map_uid == uid and self._baked_world is not None:
            return
        self._cached_map_uid = uid

        # 1. Pre-bake ban do Anime 2D Sci-Fi rieng biet cho tung man (KHONG dung tile Pixel Art lap lai)
        stage_palettes = {
            1: ((12, 20, 40), (24, 38, 72), (56, 232, 255), (140, 82, 255)),   # Thanh pho sup do (Xanh duong / Cyan / Tim)
            2: ((10, 26, 20), (20, 48, 34), (58, 232, 132), (168, 76, 255)),   # Hanh tinh nhiem doc (Xanh doc / Luc / Tim)
            3: ((24, 10, 26), (44, 18, 42), (255, 72, 110), (170, 86, 255)),   # Phao dai Alien (Do sam / Tim / Den)
            4: ((10, 8, 22), (24, 14, 46), (186, 76, 255), (90, 40, 180)),     # Lanh dia Hac Anh (Den tim / Set tim)
            5: ((8, 12, 30), (18, 26, 62), (96, 165, 255), (186, 92, 255)),    # Vuong quoc Hu Khong (Vu tru xanh tim)
            6: ((10, 22, 38), (22, 46, 76), (56, 232, 255), (120, 210, 255)),  # Phong huan luyen AEGIS (Kim loai Cyan)
        }
        floor_c, wall_c, accent_c, sec_c = stage_palettes.get(smap.id, stage_palettes[1])

        base_world = pygame.Surface((WORLD_W, WORLD_H)).convert()
        base_world.fill(floor_c)
        base_walls = pygame.Surface((WORLD_W, WORLD_H), pygame.SRCALPHA)
        rng_map = random.Random(404 + smap.id * 73)

        shadow_tile_v = pygame.Surface((TILE_SIZE, 14), pygame.SRCALPHA)
        shadow_tile_v.fill((2, 4, 12, 165))
        shadow_tile_h = pygame.Surface((12, TILE_SIZE), pygame.SRCALPHA)
        shadow_tile_h.fill((2, 4, 12, 120))

        for r in range(MAP_ROWS):
            wy = r * TILE_SIZE
            row_data = smap.grid[r]
            for c in range(MAP_COLS):
                wx = c * TILE_SIZE
                ch = row_data[c]
                if ch == "#":
                    # Tuong 3D dam net, dac khoi, vien toi & highlight ro rang
                    pygame.draw.rect(base_walls, (*wall_c, 255), (wx, wy, TILE_SIZE, TILE_SIZE))
                    front_c = (max(4, wall_c[0] - 14), max(4, wall_c[1] - 16), max(8, wall_c[2] - 20))
                    pygame.draw.rect(base_walls, (*front_c, 255), (wx, wy + TILE_SIZE - 16, TILE_SIZE, 16))
                    trim_c = accent_c if (r + c) % 4 == 0 else sec_c
                    pygame.draw.rect(base_walls, (*trim_c, 255), (wx + 2, wy + 2, TILE_SIZE - 4, 4))
                    pygame.draw.rect(base_walls, (6, 10, 18, 255), (wx, wy, TILE_SIZE, TILE_SIZE), 2)
                    pygame.draw.line(base_walls, (4, 8, 16, 255), (wx, wy + TILE_SIZE - 16), (wx + TILE_SIZE, wy + TILE_SIZE - 16), 2)
                else:
                    if r > 0 and smap.grid[r - 1][c] == "#":
                        base_world.blit(shadow_tile_v, (wx, wy))
                    if c > 0 and smap.grid[r][c - 1] == "#":
                        base_world.blit(shadow_tile_h, (wx, wy))

        if (smap.world_w, smap.world_h) != (WORLD_W, WORLD_H):
            world = pygame.transform.scale(base_world, (smap.world_w, smap.world_h)).convert()
            self._baked_walls = pygame.transform.scale(base_walls, (smap.world_w, smap.world_h)).convert_alpha()
        else:
            world = base_world
            self._baked_walls = base_walls.convert_alpha()

        # Hoa tiet san do phan giai goc (khong bi vo net khi scale map lon)
        detail_layer = pygame.Surface((smap.world_w, smap.world_h), pygame.SRCALPHA)
        motif_count = min(240, max(95, int((smap.world_w * smap.world_h) / 68000)))
        for _ in range(motif_count):
            px = rng_map.randint(60, max(120, smap.world_w - 220))
            py = rng_map.randint(60, max(120, smap.world_h - 220))
            pw = rng_map.randint(70, 220)
            ph = rng_map.randint(50, 160)
            if smap.id == 1:
                pygame.draw.aaline(detail_layer, (34, 58, 96, 120), (px, py), (px + pw, py + ph // 2))
                pygame.draw.rect(detail_layer, (24, 42, 74, 95), (px, py, pw // 2, 10), border_radius=4)
            elif smap.id == 2:
                pygame.draw.ellipse(detail_layer, (18, 72, 46, 110), (px, py, pw, ph // 2))
                pygame.draw.ellipse(detail_layer, (*accent_c, 90), (px + 12, py + 8, max(14, pw - 24), max(10, ph // 2 - 16)), 1)
            elif smap.id == 3:
                pygame.draw.aaline(detail_layer, (110, 34, 82, 125), (px, py), (px + pw, py))
                pygame.draw.circle(detail_layer, (*accent_c, 110), (px + pw // 2, py), 6, 1)
            elif smap.id == 4:
                # Shadow Realm: tinh van mem va khe nut nang luong tim min (khong ve duong ziczac tho)
                pygame.draw.ellipse(detail_layer, (42, 18, 78, 38), (px - 20, py - 15, pw + 40, ph))
                mid_x, mid_y = px + pw // 2, py + rng_map.randint(-24, 24)
                pygame.draw.aaline(detail_layer, (124, 68, 210, 95), (px, py), (mid_x, mid_y))
                pygame.draw.aaline(detail_layer, (*accent_c, 75), (mid_x, mid_y), (px + pw, py + rng_map.randint(-18, 28)))
                pygame.draw.circle(detail_layer, (168, 110, 255, 85), (mid_x, mid_y), 3)
            elif smap.id == 5:
                rad_c = rng_map.randint(18, 52)
                pygame.draw.circle(detail_layer, (32, 48, 108, 90), (px, py), rad_c, 1)
                pygame.draw.circle(detail_layer, (*accent_c, 115), (px, py), 3)
            else:
                pygame.draw.rect(detail_layer, (26, 62, 104, 85), (px, py, 112, 112), 1)
        world.blit(detail_layer, (0, 0))

        # Anh sang neon theo tung khu vuc phong
        light_layer = pygame.Surface((smap.world_w, smap.world_h), pygame.SRCALPHA)
        for rm in smap.rooms:
            rx, ry = rm["center"]
            rcol = rm["color"]
            rad = 150
            glow = pygame.Surface((rad * 2, rad * 2), pygame.SRCALPHA)
            pygame.draw.circle(glow, (*rcol, 24), (rad, rad), rad)
            pygame.draw.circle(glow, (*rcol, 32), (rad, rad), int(rad * 0.62))
            pygame.draw.circle(glow, (*rcol, 18), (rad, rad), int(rad * 0.34))
            light_layer.blit(glow, (rx - rad, ry - rad + 24))
        world.blit(light_layer, (0, 0))
        self._baked_world = world

        # 2. Pre-bake Minimap nen tinh (236x162)
        mm_w, mm_h = 248 - 12, 174 - 12
        mm_surf = pygame.Surface((mm_w, mm_h)).convert()
        mm_surf.fill((7, 11, 22))
        sx = mm_w / float(MAP_COLS)
        sy = mm_h / float(MAP_ROWS)
        for r in range(MAP_ROWS):
            for c in range(MAP_COLS):
                ch = smap.grid[r][c]
                if ch != "#":
                    col = (26, 56, 92) if ch == "." else (76, 98, 126)
                    pygame.draw.rect(
                        mm_surf,
                        col,
                        (int(c * sx), int(r * sy), max(2, int(math.ceil(sx))), max(2, int(math.ceil(sy)))),
                    )
        self._baked_minimap = mm_surf

        # 3. Sinh cac diem khi / tia dien moi truong tram bo hoang (co dinh theo map)
        rng = random.Random(2158 + smap.id * 97)
        self._ambient_nodes = []
        floor_pts = []
        for r in range(2, MAP_ROWS - 2):
            for c in range(2, MAP_COLS - 2):
                if smap.grid[r][c] == "." and (smap.grid[r - 1][c] == "#" or smap.grid[r][c - 1] == "#"):
                    floor_pts.append((c * TILE_SIZE + TILE_SIZE // 2, r * TILE_SIZE + TILE_SIZE // 2))
        rng.shuffle(floor_pts)
        for pt in floor_pts[:10]:
            self._ambient_nodes.append({
                "x": pt[0],
                "y": pt[1],
                "kind": "spark" if rng.random() < 0.45 else "smoke",
                "phase": rng.uniform(0, math.tau),
            })
        self._ambient_sparks = []
        self._smoke_puffs = []
        self._smooth_hp = 100.0

    def draw_text(self, text, x, y, color=WHITE, use_font=None):
        f = use_font or self.font
        img = f.render(str(text), True, color)
        self.screen.blit(img, (x, y))

    def draw_text_fit(self, text, x, y, max_w, color=WHITE, use_font=None):
        f = use_font or self.tiny_font
        s = str(text)
        if f.size(s)[0] > max_w:
            while len(s) > 4 and f.size(s + "...")[0] > max_w:
                s = s[:-1]
            s += "..."
        self.screen.blit(f.render(s, True, color), (x, y))

    def draw_center(self, text, y, color=WHITE, use_font=None, center_x=None):
        f = use_font or self.big_font
        cx = WIDTH // 2 if center_x is None else center_x
        img = f.render(str(text), True, color)
        self.screen.blit(img, img.get_rect(center=(cx, y)))

    def draw_button(self, rect, text, active=True, hovered=False, accent=CYAN):
        if not active:
            fill, border = (24, 28, 42), MUTED
        elif hovered:
            fill, border = (28, 60, 112), YELLOW
        else:
            fill, border = (16, 30, 58), accent
        pygame.draw.rect(self.screen, fill, rect, border_radius=10)
        pygame.draw.rect(self.screen, border, rect, 2, border_radius=10)
        btn_font = self.font
        if btn_font.size(text)[0] > rect.width - 18:
            btn_font = self.small_bold
        if btn_font.size(text)[0] > rect.width - 12:
            btn_font = self.tiny_bold
        img = btn_font.render(text, True, WHITE if active else MUTED)
        self.screen.blit(img, img.get_rect(center=rect.center))

    def draw_bar(self, x, y, width, height, value, maximum, color, bg_color=(18, 24, 42)):
        pygame.draw.rect(self.screen, bg_color, (x, y, width, height), border_radius=5)
        if maximum > 0:
            ratio = max(0.0, min(1.0, float(value) / float(maximum)))
            fw = int(width * ratio)
            if fw > 0:
                pygame.draw.rect(self.screen, color, (x, y, fw, height), border_radius=5)
        pygame.draw.rect(self.screen, CYAN, (x, y, width, height), 1, border_radius=5)

    def draw_icon(self, key, center, max_size=36, fallback_color=CYAN):
        ico = self.sprites.get_icon(key, max_size)
        if ico is not None:
            self.screen.blit(ico, ico.get_rect(center=center))
        else:
            pygame.draw.circle(self.screen, fallback_color, center, max_size // 2)
            pygame.draw.circle(self.screen, WHITE, center, max_size // 2, 1)

    def draw_menu_bg(self, state):
        bg = self.sprites.get_background("bg_home")
        if bg is not None:
            self.screen.blit(bg, (0, 0))
            self.screen.blit(self._dim_menu, (0, 0))
        else:
            self.screen.fill(BLACK)
        for sx, sy, sz in state.stars:
            pygame.draw.rect(self.screen, (75, 195, 245), (sx % WIDTH, sy % HEIGHT, sz, sz))

    # ====================================================================
    # 1. KHU VUC GIUA: VE BAN DO TRAM KHONG GIAN THUC TE TRONG PLAY_VIEWPORT
    # ====================================================================
    def _draw_extruded_obstacle(self, prop, ox, oy, ticks, smap_id):
        """Ve vat can khoi 3D day dan voi bong do, mat truoc, mat tren va chi tiet dac trung tung man."""
        r = prop["rect"]
        kind = prop["kind"]
        top_h = prop["top_h"]
        sx = int(r.x + ox)
        sy = int(r.y + oy)
        w, h = r.width, r.height

        pal = {
            1: ((34, 52, 92), (62, 92, 152), CYAN),
            2: ((26, 68, 48), (48, 114, 78), GREEN),
            3: ((64, 26, 66), (108, 44, 110), PURPLE),
            4: ((36, 22, 68), (68, 40, 122), PURPLE),
            5: ((28, 40, 88), (54, 76, 156), BLUE),
            6: ((32, 64, 104), (58, 112, 174), CYAN),
        }.get(smap_id, ((34, 52, 92), (62, 92, 152), CYAN))
        front_col, top_col, glow_col = pal

        # 1. Bong do xuong mat dat + vung toi chan vat the (khong cap phat Surface moi)
        pygame.draw.ellipse(self.screen, (4, 8, 16), (sx - 4, sy + 6, w + 8, h + 6))

        # 2. Than mat truoc (chieu cao top_h) & mat tren noi khoi dam net 100% dac
        body_rect = pygame.Rect(sx, sy - top_h, w, h + top_h)
        front_rect = pygame.Rect(sx, sy + h - top_h, w, top_h)
        top_rect = pygame.Rect(sx, sy - top_h, w, h)

        pygame.draw.rect(self.screen, front_col, body_rect, border_radius=6)
        pygame.draw.rect(self.screen, (8, 12, 22), (sx, sy + h - 6, w, 6), border_radius=2)
        pygame.draw.rect(self.screen, top_col, top_rect, border_radius=6)
        pygame.draw.rect(self.screen, glow_col, top_rect, 2, border_radius=6)
        pygame.draw.rect(self.screen, (6, 10, 18), body_rect, 2, border_radius=6)

        # 3. Chi tiet be mat theo loai vat can
        cx, cy = top_rect.center
        if kind in ("toxic_crystal", "void_core", "cosmic_monolith"):
            pts = [(cx, top_rect.y + 4), (top_rect.right - 6, cy), (cx, top_rect.bottom - 4), (top_rect.x + 6, cy)]
            pygame.draw.polygon(self.screen, glow_col, pts)
            pygame.draw.polygon(self.screen, WHITE, pts, 1)
        elif kind in ("nova_cabinet", "holo_console", "energy_conduit"):
            pygame.draw.rect(self.screen, (12, 18, 34), (sx + 6, top_rect.y + 6, w - 12, h - 12), border_radius=3)
            pygame.draw.line(self.screen, glow_col, (sx + 9, cy), (sx + w - 9, cy), 3)
            pygame.draw.circle(self.screen, GOLD if ticks % 800 < 400 else glow_col, (sx + 10, front_rect.y + top_h // 2), 3)
        elif kind in ("military_crate", "tech_barrier", "energy_fence"):
            pygame.draw.line(self.screen, (16, 24, 42), (sx + 4, top_rect.y + 4), (top_rect.right - 4, top_rect.bottom - 4), 2)
            pygame.draw.line(self.screen, (16, 24, 42), (top_rect.right - 4, top_rect.y + 4), (sx + 4, top_rect.bottom - 4), 2)
            pygame.draw.rect(self.screen, glow_col, (sx + 6, front_rect.y + 4, w - 12, 4), border_radius=2)
        else:
            pygame.draw.circle(self.screen, glow_col, (cx, cy), max(4, min(w, h) // 5), 2)
            pygame.draw.rect(self.screen, (18, 26, 44), (sx + 5, front_rect.y + 4, w - 10, max(4, top_h - 8)), 1)

    def _blit_parallax_tiled(self, img, cam_x_i, cam_y_i, factor, alpha=None):
        if img is None:
            return
        if alpha is not None:
            img.set_alpha(alpha)
        iw, ih = img.get_size()
        if iw <= 0 or ih <= 0:
            return
        ox_p = -int((cam_x_i * factor) % iw)
        oy_p = -int((cam_y_i * factor) % ih)
        for tx in (ox_p, ox_p + iw):
            if tx >= PLAY_VIEWPORT.width:
                continue
            for ty in (oy_p, oy_p + ih):
                if ty >= PLAY_VIEWPORT.height:
                    continue
                self.screen.blit(img, (PLAY_VIEWPORT.x + tx, PLAY_VIEWPORT.y + ty))

    def _draw_ambient_station_fx(self, state, ox, oy, ticks):
        if state.low_fx_mode:
            return
        smap = state.station_map
        sid = smap.id if smap is not None else 1

        # Hieu ung moi truong dac trung cho tung man (1..6) trong PLAY_VIEWPORT
        vp = PLAY_VIEWPORT
        for i in range(14):
            seed = i * 197 + sid * 53
            px = vp.x + ((seed * 37 + int(ticks * (0.018 + (i % 4) * 0.006))) % vp.width)
            py = vp.y + ((seed * 59 + int(ticks * (0.012 if sid != 2 else -0.022))) % vp.height)
            if sid == 1:
                # Alien Frontier: bui vu tru + manh da lo lung + tinh the cyan lap lanh
                col = CYAN if i % 3 == 0 else (150, 175, 255)
                pygame.draw.circle(self.screen, col, (px, py), 2 if i % 2 == 0 else 1)
                if i % 5 == 0:
                    pygame.draw.polygon(self.screen, (64, 88, 140), [(px, py - 5), (px + 4, py), (px, py + 5), (px - 4, py)])
            elif sid == 2:
                # Toxic Wasteland: bong bong doc bay len + khoi doc xanh luc
                rad_b = 3 + (i % 4)
                pygame.draw.circle(self.screen, (110, 255, 115), (px, py), rad_b, 1)
                if i % 4 == 0:
                    aura = self._get_aura(18, (60, 220, 95), 34)
                    self.screen.blit(aura, aura.get_rect(center=(px, py)))
            elif sid == 3:
                # Abyssal Ruins: ky hieu co dai phat sang vang tim
                col = GOLD if i % 2 == 0 else PURPLE
                r_r = 4 + (i % 3)
                pygame.draw.polygon(self.screen, col, [(px, py - r_r), (px + r_r, py), (px, py + r_r), (px - r_r, py)], 1)
            elif sid == 4:
                # Shadow Realm: set tim + manh da bong toi
                if i % 6 == 0 and ((ticks + i * 211) % 1900) < 130:
                    j1 = (px + int(math.sin(ticks * 0.15 + i) * 18), py + 14)
                    j2 = (px + int(math.cos(ticks * 0.22 + i) * 24), py + 28)
                    pygame.draw.lines(self.screen, (188, 120, 255), False, [(px, py), j1, j2], 2)
                else:
                    pygame.draw.circle(self.screen, (155, 88, 240), (px, py), 2)
            elif sid == 5:
                # Void Throne: da vu tru bi hut len + hat nang luong trang tim
                py_up = vp.y + ((seed * 59 - int(ticks * 0.028)) % vp.height)
                pygame.draw.circle(self.screen, WHITE if i % 4 == 0 else PURPLE, (px, py_up), 2)
                if i % 5 == 0:
                    pygame.draw.rect(self.screen, (90, 82, 145), (px - 3, py_up - 3, 6, 6))
            else:
                # Training Room: luoi hologram & duong quet cyan nhe
                if i == 0:
                    scan_y = vp.y + int((ticks * 0.09) % vp.height)
                    pygame.draw.line(self.screen, (40, 175, 225), (vp.x, scan_y), (vp.right, scan_y), 1)

        # Hieu ung Boss Man 4 & Man 5 xuat hien (tinh tuong phan + hoi tu nang luong + bong den khong lo)
        boss = getattr(state, "active_boss", None)
        if boss is not None and boss["hp"] > 0 and sid in (4, 5):
            bx_s, by_s = int(boss["rect"].centerx + ox), int(boss["rect"].centery + oy)
            is_intro = getattr(state, "battle_state", "PLAYING") == "BOSS_INTRO_DIALOGUE"
            if is_intro:
                self._vp_overlay.fill((6, 4, 16, 115))
                self.screen.blit(self._vp_overlay, vp.topleft)
                sil_aura = self._get_aura(115, (140, 50, 255) if sid == 4 else (90, 140, 255), 85)
                self.screen.blit(sil_aura, sil_aura.get_rect(center=(bx_s, by_s)))
                for k in range(6):
                    ang = ticks * 0.004 + k * (math.pi / 3.0)
                    r_in = 36 + int((ticks * 0.12 + k * 20) % 70)
                    r_out = r_in + 38
                    pygame.draw.line(
                        self.screen,
                        PURPLE if sid == 4 else CYAN,
                        (bx_s + int(math.cos(ang) * r_out), by_s + int(math.sin(ang) * r_out)),
                        (bx_s + int(math.cos(ang) * r_in), by_s + int(math.sin(ang) * r_in)),
                        2,
                    )

        for node in self._ambient_nodes:
            nx, ny = node["x"] + ox, node["y"] + oy
            if not (PLAY_VIEWPORT.left - 60 <= nx <= PLAY_VIEWPORT.right + 60 and -60 <= ny <= HEIGHT + 60):
                continue
            if node["kind"] == "smoke":
                # Khoi nhe bay len tu khe ong hoi
                for k in range(2):
                    prog = ((ticks * 0.00055 + node["phase"] + k * 0.5) % 1.0)
                    sy = ny - int(prog * 28)
                    sx = nx + int(math.sin(prog * 5.0 + k) * 5)
                    rad = int(6 + prog * 10)
                    aura = self._get_aura(rad, (150, 200, 235), int(42 * (1.0 - prog)))
                    self.screen.blit(aura, aura.get_rect(center=(sx, sy)))
            else:
                # Tia lua dien chop nhe tai thiet bi hong
                cycle = (ticks + int(node["phase"] * 1000)) % 2400
                if cycle < 150:
                    j1 = (nx + int(math.sin(ticks * 0.2) * 8), ny - 5)
                    j2 = (nx + int(math.cos(ticks * 0.35) * 14), ny + int(math.sin(ticks * 0.25) * 9))
                    pygame.draw.lines(self.screen, CYAN, False, [(nx, ny), j1, j2], 2)
                    pygame.draw.circle(self.screen, WHITE, (nx, ny), 3)

    def _draw_world_in_viewport(self, state):
        smap = state.station_map
        pygame.draw.rect(self.screen, BLACK, PLAY_VIEWPORT)
        if smap is None:
            return

        self._ensure_map_cache(state)

        prev_clip = self.screen.get_clip()
        self.screen.set_clip(PLAY_VIEWPORT)
        ticks = pygame.time.get_ticks()

        cam_x_i = int(state.cam_x)
        cam_y_i = int(state.cam_y)
        if getattr(state, "screen_shake_ms", 0) > 0:
            cam_x_i += random.randint(-7, 7)
            cam_y_i += random.randint(-7, 7)
        ox = PLAY_VIEWPORT.x - cam_x_i
        oy = PLAY_VIEWPORT.y - cam_y_i
        cam_eff_x = cam_x_i - PLAY_VIEWPORT.x
        cam_eff_y = cam_y_i - PLAY_VIEWPORT.y

        # 1 blit duy nhat cho toan bo san/tuong/bong do/neon phong da pre-bake!
        if self._baked_world is not None:
            cam_rect = pygame.Rect(
                max(0, min(smap.world_w - PLAY_VIEWPORT.width, cam_x_i)),
                max(0, min(smap.world_h - PLAY_VIEWPORT.height, cam_y_i)),
                PLAY_VIEWPORT.width,
                PLAY_VIEWPORT.height,
            )
            self.screen.blit(self._baked_world, PLAY_VIEWPORT.topleft, area=cam_rect)

        # Lop nen Anime 2D Parallax 3 tang (Background -> Midground -> Foreground) cuon muot theo camera X/Y
        bg_key = "bg_map6" if smap.id == 6 else f"bg_map{smap.id}"
        mid_key = "mid_map6" if smap.id == 6 else f"mid_map{smap.id}"
        fg_key = "fg_map6" if smap.id == 6 else f"fg_map{smap.id}"
        self._blit_parallax_tiled(self.sprites.get_background(bg_key), cam_x_i, cam_y_i, 0.14, alpha=105)
        self._blit_parallax_tiled(self.sprites.get_background(mid_key), cam_x_i, cam_y_i, 0.30, alpha=None)
        if not state.low_fx_mode:
            self._blit_parallax_tiled(self.sprites.get_background(fg_key), cam_x_i, cam_y_i, 0.52, alpha=None)
        if self._baked_walls is not None:
            self.screen.blit(self._baked_walls, PLAY_VIEWPORT.topleft, area=cam_rect)

        # Hieu ung Lanh Dia Vo Luong Khong Xu (Khong gian vu tru xoay chuyen da lop, khong dung vong tron tinh don gian)
        if getattr(state, "void_domain_ms", 0) > 0:
            dom = pygame.Surface((PLAY_VIEWPORT.width, PLAY_VIEWPORT.height), pygame.SRCALPHA)
        # 2.5. Hieu ung 6 pha 5.0 giay quanh nhan vat cho 4 Ky nang Dac biet (PREPARATION -> CHARGING -> CASTING -> RELEASE -> AFTERMATH -> FINISH)
        ex_st = getattr(state, "active_skill_exec", None)
        if ex_st is not None and ex_st.get("skill_id") in (4, 5, 6, 7):
            px_e, py_e = state.player.centerx + ox, state.player.centery + oy
            sid_e = ex_st.get("skill_id")
            el_e = float(ex_st.get("elapsed_ms", 0))
            ph_e = ex_st.get("phase", "PREPARATION")
            # Cuong do tang dan (0..1.8s), dinh cao (1.8..3.6s), tan dan (3.6..5.0s)
            if el_e < 1800.0:
                inten = max(0.15, el_e / 1800.0)
            elif el_e < 3600.0:
                inten = 1.0
            else:
                inten = max(0.0, 1.0 - (el_e - 3600.0) / 1400.0)

            if inten > 0.04:
                c_col = {4: CYAN, 5: PURPLE, 6: RED, 7: CYAN}.get(sid_e, CYAN)
                floor_g = self._get_aura(int(36 + inten * 46), c_col, int(115 * inten))
                self.screen.blit(floor_g, floor_g.get_rect(center=(px_e, py_e + 10)), special_flags=pygame.BLEND_RGB_ADD)

                if sid_e == 4:
                    # Special 1 (Phan Than Thien Loi): vong sang dien & tia set quanh KAEL
                    pygame.draw.circle(self.screen, CYAN, (px_e, py_e + 8), int(22 + inten * 34), 2)
                    if ph_e in ("CHARGING", "CASTING", "RELEASE"):
                        pygame.draw.circle(self.screen, WHITE, (px_e, py_e + 8), int(14 + inten * 22), 1)
                        for k in range(8):
                            a = ticks * 0.02 + k * (math.pi / 4.0)
                            r1 = 18 + int(inten * 12)
                            r2 = 34 + int(inten * 36)
                            p1 = (px_e + int(math.cos(a) * r1), py_e + int(math.sin(a) * r1))
                            p2 = (px_e + int(math.cos(a + 0.35) * r2), py_e + int(math.sin(a + 0.35) * r2 * 0.72))
                            pygame.draw.lines(self.screen, WHITE if k % 2 == 0 else CYAN, False, [(px_e, py_e), p1, p2], 2)
                elif sid_e == 5:
                    # Special 2 (Vo Luong Khong Xu): vong sang vu tru da lop + duong nang luong chay quanh KAEL
                    for r_m, w_m, col_m in ((1.0, 2, PURPLE), (0.68, 2, CYAN), (1.35, 1, WHITE)):
                        rw = max(14, int((28 + inten * 42) * r_m * 2))
                        rh = max(10, int((16 + inten * 22) * r_m * 2))
                        pygame.draw.ellipse(self.screen, col_m, (px_e - rw // 2, py_e + 8 - rh // 2, rw, rh), w_m)
                    if ph_e in ("CHARGING", "CASTING"):
                        for k in range(6):
                            a = ticks * 0.014 + k * (math.tau / 6.0)
                            r_in = int(84 * (1.0 - min(1.0, el_e / 2200.0) * 0.65))
                            pygame.draw.line(self.screen, CYAN if k % 2 == 0 else PURPLE, (px_e + int(math.cos(a) * r_in), py_e + int(math.sin(a) * r_in)), (px_e, py_e), 2)
                elif sid_e == 6:
                    # Special 3 (Ma Dien Huyet Nguc): vet nut do den + tia dien huyet nguc tang dan
                    pygame.draw.circle(self.screen, RED, (px_e, py_e + 8), int(24 + inten * 38), 2)
                    for k in range(6):
                        a = k * (math.tau / 6.0) + ticks * 0.008
                        r_c = int(26 + inten * 50)
                        pygame.draw.line(self.screen, RED if k % 2 == 0 else ORANGE, (px_e, py_e + 8), (px_e + int(math.cos(a) * r_c), py_e + 8 + int(math.sin(a) * r_c * 0.55)), 2)
                elif sid_e == 7:
                    # Special 4 (Orbital Annihilation): vong lien ket ve tinh quanh KAEL
                    pygame.draw.circle(self.screen, CYAN, (px_e, py_e + 8), int(20 + inten * 28), 2)
                    if ph_e in ("PREPARATION", "CHARGING", "CASTING"):
                        pygame.draw.line(self.screen, WHITE, (px_e, py_e - 8), (px_e, PLAY_VIEWPORT.y), 1)

        # Hieu ung Lanh Dia Vo Luong Khong Xu (ngan ha xoay + anh sang vu tru additive + co rut ket thuc)
        if getattr(state, "void_domain_ms", 0) > 0:
            v_tot = float(getattr(state, "void_domain_total_ms", 6000) or 6000)
            v_rem = float(state.void_domain_ms)
            v_el = max(0.0, v_tot - v_rem)
            dom_scale = min(1.0, v_el / 450.0) * (min(1.0, v_rem / 450.0) if v_rem < 450.0 else 1.0)
            self._vp_overlay.fill((10, 4, 34, int(155 * dom_scale)))
            self.screen.blit(self._vp_overlay, PLAY_VIEWPORT.topleft)
            cx_v, cy_v = PLAY_VIEWPORT.center
            if dom_scale > 0.08:
                rot_vg = pygame.transform.rotozoom(self._void_galaxy_surf, (ticks * 0.045) % 360, max(0.15, dom_scale * 1.15))
                self.screen.blit(rot_vg, rot_vg.get_rect(center=(cx_v, cy_v)), special_flags=pygame.BLEND_RGB_ADD)
                rot_vr = pygame.transform.rotozoom(self._void_ring_surf, (-ticks * 0.032) % 360, max(0.15, dom_scale * 1.05))
                self.screen.blit(rot_vr, rot_vr.get_rect(center=(cx_v, cy_v)), special_flags=pygame.BLEND_RGB_ADD)
            t_v = ticks * 0.0024
            for sh in getattr(state, "void_shards", []):
                sr_d = sh["dist"] * dom_scale
                sx_sh = int(state.player.centerx + ox + math.cos(sh["angle"]) * sr_d)
                sy_sh = int(state.player.centery + oy + math.sin(sh["angle"]) * sr_d * 0.8)
                sz = sh["size"]
                pygame.draw.polygon(self.screen, CYAN, [(sx_sh, sy_sh - sz), (sx_sh + sz, sy_sh), (sx_sh, sy_sh + sz), (sx_sh - sz, sy_sh)])
            d_frames = self.sprites.get_anim_frames("ult_vfx_vo_luong") or self.sprites.get_anim_frames("skill_5_domain")
            if d_frames:
                df = d_frames[(ticks // 75) % len(d_frames)]
                self.screen.blit(df, df.get_rect(center=(state.player.centerx + ox, state.player.centery + oy)), special_flags=pygame.BLEND_RGB_ADD)

        # 6.5. Du chan ket thuc rieng cua Ky nang 4, 5, 6 (khong gay sat thuong)
        for lb in getattr(state, "lightning_return_bolts", []):
            lx_s, ly_s = int(lb["x"] + ox), int(lb["y"] + oy)
            px_k, py_k = state.player.centerx + ox, state.player.centery + oy
            pygame.draw.line(self.screen, CYAN, (lx_s, ly_s), (px_k, py_k), 3)
            pygame.draw.circle(self.screen, WHITE, (lx_s, ly_s), 3)
        if getattr(state, "void_aftermath_ms", 0) > 0:
            vf_p = state.void_aftermath_ms / 650.0
            px_k, py_k = state.player.centerx + ox, state.player.centery + oy
            pygame.draw.circle(self.screen, (int(145 * vf_p), int(90 * vf_p), int(255 * vf_p)), (px_k, py_k), max(6, int(140 * vf_p)), 2)
        if getattr(state, "shrine_aftermath_ms", 0) > 0:
            af_p = state.shrine_aftermath_ms / 650.0
            px_k, py_k = state.player.centerx + ox, state.player.centery + oy
            for k in range(10):
                ang_a = k * (math.tau / 10.0)
                dist_a = (1.0 - af_p) * 110 + 20
                ax_s = int(px_k + math.cos(ang_a) * dist_a)
                ay_s = int(py_k + math.sin(ang_a) * dist_a - (1.0 - af_p) * 48)
                pygame.draw.circle(self.screen, (int(220 * af_p), int(40 * af_p), int(55 * af_p)), (ax_s, ay_s), 3)

        # Hieu ung mat dat cho Special Skill 4: ORBITAL ANNIHILATION (0.0-5.0s)
        orb = getattr(state, "orbital_strike", None)
        if orb is not None:
            el8 = orb["elapsed"]
            dur8 = max(1.0, float(orb["duration"]))
            ox_s, oy_s = int(orb["x"] + ox), int(orb["y"] + oy)

            # 0.0-4.4s: Vong khoa muc tieu DO + CYAN quanh Alien + 4 goc khoa xoay (tan dan sau 3.6s)
            if el8 < 4400:
                ret_fade = 1.0 if el8 < 3600 else max(0.0, 1.0 - (el8 - 3600.0) / 800.0)
                pulse8 = 8 * math.sin(ticks * 0.025)
                ret_r = max(14, int((88 + pulse8) * (0.85 + 0.15 * ret_fade)))
                c_red = (int(255 * ret_fade), int(65 * ret_fade), int(75 * ret_fade))
                c_cyn = (int(60 * ret_fade), int(235 * ret_fade), int(255 * ret_fade))
                pygame.draw.circle(self.screen, c_red, (ox_s, oy_s), ret_r, 3)
                pygame.draw.circle(self.screen, c_cyn, (ox_s, oy_s), max(12, ret_r - 14), 2)
                brk_off = int(ret_r + 6 + 4 * math.sin(ticks * 0.02))
                for sx_g, sy_g in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                    gx = ox_s + sx_g * brk_off
                    gy = oy_s + sy_g * brk_off
                    pygame.draw.line(self.screen, c_red, (gx, gy), (gx - sx_g * 16, gy), 3)
                    pygame.draw.line(self.screen, c_cyn, (gx, gy), (gx, gy - sy_g * 16), 3)
                sweep_a = ticks * 0.015
                pygame.draw.line(self.screen, c_cyn, (ox_s, oy_s), (ox_s + int(math.cos(sweep_a) * ret_r), oy_s + int(math.sin(sweep_a) * ret_r)), 2)

            # 2.85-5.0s: Vet chay nang luong & tia dien du chan tren mat dat
            if el8 >= 2850:
                af8 = max(0.0, 1.0 - (el8 - 2850.0) / max(1.0, dur8 - 2850.0))
                scorch_r = int(124 * (0.78 + 0.22 * af8))
                pygame.draw.ellipse(self.screen, (16, 26, 40), (ox_s - scorch_r, oy_s - scorch_r // 2, scorch_r * 2, scorch_r))
                pygame.draw.ellipse(self.screen, (int(90 * af8), int(235 * af8), int(255 * af8)), (ox_s - scorch_r, oy_s - scorch_r // 2, scorch_r * 2, scorch_r), 3)
                if el8 < 4700:
                    for ang_b, dist_b in orb.get("bolts", []):
                        bx_e = ox_s + int(math.cos(ang_b) * dist_b * (1.1 - af8 * 0.2))
                        by_e = oy_s + int(math.sin(ang_b) * dist_b * 0.55 * (1.1 - af8 * 0.2))
                        mx_b = (ox_s + bx_e) // 2 + int(math.sin(ticks * 0.045 + ang_b) * 18)
                        my_b = (oy_s + by_e) // 2 + int(math.cos(ticks * 0.045 + ang_b) * 12)
                        pygame.draw.lines(self.screen, (int(150 * af8), int(245 * af8), 255), False, [(ox_s, oy_s), (mx_b, my_b), (bx_e, by_e)], 2)

        # Hieu ung Lanh Dia Ma Dien Huyet Nguc (Ky nang 6: Ma Dien Torii pre-baked + luoi chem thuon nhon additive)
        if getattr(state, "crimson_shrine_ms", 0) > 0:
            self._vp_overlay.fill((48, 4, 12, 110))
            self.screen.blit(self._vp_overlay, PLAY_VIEWPORT.topleft)
            px_k, py_k = state.player.centerx + ox, state.player.centery + oy
            el6 = getattr(state, "crimson_shrine_elapsed_ms", 0)
            build_p = min(1.0, el6 / 550.0)
            c_frames = self.sprites.get_anim_frames("ult_vfx_ma_dien")
            if c_frames:
                cf = c_frames[(ticks // 75) % len(c_frames)]
                self.screen.blit(cf, cf.get_rect(center=(px_k, py_k)), special_flags=pygame.BLEND_RGB_ADD)
            rot_sig = pygame.transform.rotate(self._crimson_sigil_surf, (ticks * 0.03) % 360)
            self.screen.blit(rot_sig, rot_sig.get_rect(center=(px_k, py_k)), special_flags=pygame.BLEND_RGB_ADD)
            sh_h = max(8, int(220 * build_p))
            area_sh = pygame.Rect(0, 220 - sh_h, 240, sh_h)
            self.screen.blit(self._crimson_shrine_surf, (px_k - 120, py_k - 150 + (220 - sh_h)), area=area_sh)
            for sl in getattr(state, "crimson_slashes", []):
                sx_s, sy_s = int(sl["x"] + ox), int(sl["y"] + oy)
                w_out = 16 if sl.get("large") else 10
                self._draw_tapered_slash(self.screen, sx_s, sy_s, sl["angle"], sl["len"], w_out, (220, 28, 46), (255, 235, 195))

        door_locked_tile = self.sprites.get("env_door_locked")
        door_open_tile = self.sprites.get("env_door_open")
        spawn_tile = self.sprites.get("env_spawn_pad")
        pod_tile = self.sprites.get("env_rescue_pod")
        term_tile = self.sprites.get("env_terminal_console")

        ticks = pygame.time.get_ticks()
        pulse = int(4 * math.sin(ticks * 0.008))
        warn_alpha = int(95 + 75 * math.sin(ticks * 0.009))

        # Ten cac phong trong tram khong gian
        for rm in smap.rooms:
            sx, sy = rm["center"][0] + ox, rm["center"][1] + oy
            if PLAY_VIEWPORT.left - 120 <= sx <= PLAY_VIEWPORT.right + 120 and -40 <= sy <= HEIGHT + 40:
                self.draw_center(rm["name"], sy, rm["color"], self.tiny_bold, center_x=sx)

        # Diem xuat phat
        if spawn_tile is not None:
            sp_x, sp_y = smap.spawn[0] + ox, smap.spawn[1] + oy
            self.screen.blit(spawn_tile, spawn_tile.get_rect(center=(sp_x, sp_y)))

        # Cua thuong & cua khoa an ninh (kem den canh bao do nhap nhay)
        for door in smap.doors:
            tile_img = door_locked_tile if door["locked"] else door_open_tile
            for c, r in door["tiles"]:
                dx, dy = c * TILE_SIZE + ox, r * TILE_SIZE + oy
                if tile_img is not None:
                    self.screen.blit(tile_img, (dx, dy))
            dcx, dcy = smap.get_door_center(door)
            dcx_s, dcy_s = dcx + ox, dcy + oy
            if door["locked"] and not state.low_fx_mode:
                warn_glow = self._get_aura(34, RED, warn_alpha)
                self.screen.blit(warn_glow, warn_glow.get_rect(center=(dcx_s, dcy_s)))
            lbl = "CỬA KHÓA" if door["locked"] else "CỬA MỞ"
            self.draw_center(lbl, dcy_s - 26, RED if door["locked"] else GREEN, self.tiny_bold, center_x=dcx_s)

        # Tram sua chua / Khoi phuc dien & lien lac
        for term in smap.terminals:
            tx, ty = term["pos"][0] + ox, term["pos"][1] + oy
            col = GREEN if term["completed"] else PURPLE
            self.screen.blit(self._shadows["lg"], self._shadows["lg"].get_rect(center=(tx, ty + 22)))
            if not state.low_fx_mode:
                t_aura = self._get_aura(36 + pulse // 2, col, 95)
                self.screen.blit(t_aura, t_aura.get_rect(center=(tx, ty)))
            pygame.draw.circle(self.screen, col, (tx, ty), 32 + pulse, 2)
            if term_tile is not None:
                self.screen.blit(term_tile, term_tile.get_rect(center=(tx, ty)))
            lbl = f"{term['name']} [XONG]" if term["completed"] else term["name"]
            self.draw_center(lbl, ty - 38, col, self.tiny_bold, center_x=tx)
            if not term["completed"] and term["progress_ms"] > 0:
                self.draw_bar(tx - 46, ty + 32, 92, 10, term["progress_ms"], term["duration_ms"], GOLD)

        # Vat pham nhiem vu tai toa do phong (bong do + nhip nhap nho + quang sang)
        bob = int(round(math.sin(ticks * 0.006) * 3.0))
        for wi in state.world_items:
            if wi["collected"]:
                continue
            spec = MISSION_ITEMS[wi["item_id"]]
            ix, iy = wi["rect"].centerx + ox, wi["rect"].centery + oy
            if PLAY_VIEWPORT.left - 60 <= ix <= PLAY_VIEWPORT.right + 60 and -60 <= iy <= HEIGHT + 60:
                self.screen.blit(self._shadows["sm"], self._shadows["sm"].get_rect(center=(ix, iy + 18)))
                if not state.low_fx_mode:
                    i_aura = self._get_aura(28 + pulse // 2, spec["color"], 115)
                    self.screen.blit(i_aura, i_aura.get_rect(center=(ix, iy + bob)))
                pygame.draw.circle(self.screen, WHITE, (ix, iy + bob), 28 + pulse // 2, 1)
                pygame.draw.circle(self.screen, spec["color"], (ix, iy + bob), 24 + pulse // 2, 2)
                self.draw_icon(spec["icon_key"], (ix, iy + bob), max_size=44, fallback_color=spec["color"])
                self.draw_center(spec["name"], iy - 34 + bob, spec["color"], self.tiny_bold, center_x=ix)

        # Buong giai cuu phi hanh doan + Tia nang luong giai cuu + Thanh tien trinh giai cuu
        px_scr, py_scr = state.player.centerx + ox, state.player.centery + oy
        for pod in smap.crew_pods:
            cid = pod["crew_id"]
            if pod.get("rescued") or cid in state.map_rescued_crew:
                continue
            spec = CREW_SPECS[cid]
            cx, cy = pod["pos"][0] + ox, pod["pos"][1] + oy
            is_rescuing = bool(pod.get("rescuing", False))
            prog_ms = float(pod.get("progress_ms", 0.0))
            dur_ms = max(1.0, float(pod.get("duration_ms", 1500.0)))
            pct = int(round((prog_ms / dur_ms) * 100))

            self.screen.blit(self._shadows["lg"], self._shadows["lg"].get_rect(center=(cx, cy + 24)))
            if not state.low_fx_mode:
                aura_col = GREEN if is_rescuing else CYAN
                p_aura = self._get_aura(42 + pulse // 2 if is_rescuing else 38 + pulse // 2, aura_col, 130 if is_rescuing else 105)
                self.screen.blit(p_aura, p_aura.get_rect(center=(cx, cy)))

            # Tia nang luong holo ket noi giua nhan vat va buong giai cuu khi giu 2 ngon tay trai
            if is_rescuing:
                pygame.draw.line(self.screen, (36, 178, 138), (px_scr, py_scr), (cx, cy), 4)
                pygame.draw.line(self.screen, GREEN, (px_scr, py_scr), (cx, cy), 2)
                beam_t = (ticks % 420) / 420.0
                bx_p = int(px_scr + (cx - px_scr) * beam_t)
                by_p = int(py_scr + (cy - py_scr) * beam_t)
                pygame.draw.rect(self.screen, WHITE, (bx_p - 3, by_p - 3, 6, 6))
                d_r = 40 + pulse
                pygame.draw.polygon(self.screen, GREEN, [(cx, cy - d_r), (cx + d_r, cy), (cx, cy + d_r), (cx - d_r, cy)], 2)

            pygame.draw.circle(self.screen, GREEN if is_rescuing else GOLD, (cx, cy), 34 + pulse, 2)
            if pod_tile is not None:
                self.screen.blit(pod_tile, pod_tile.get_rect(center=(cx, cy)))
            self.draw_icon(spec["icon_key"], (cx, cy), max_size=44, fallback_color=spec["color"])

            if is_rescuing:
                self.draw_center(f"ĐANG GIẢI CỨU: {pct}%", cy - 42, GREEN, self.tiny_bold, center_x=cx)
            elif prog_ms > 0:
                self.draw_center(f"TẠM DỪNG: {pct}% — {spec['name']}", cy - 42, ORANGE, self.tiny_bold, center_x=cx)
            else:
                self.draw_center(f"[2 NGÓN TRÁI] CỨU: {spec['name']}", cy - 40, GOLD, self.tiny_bold, center_x=cx)

            if is_rescuing or prog_ms > 0:
                self.draw_bar(cx - 50, cy + 34, 100, 10, prog_ms, dur_ms, GREEN if is_rescuing else ORANGE, bg_color=(12, 18, 32))

        # Hieu ung moi truong tram bo hoang (khoi & tia dien)
        self._draw_ambient_station_fx(state, ox, oy, ticks)

        # Lop 3 & 4: Y-SORTING vat can khoi 3D + nhan vat + dong doi + quai vat + Boss + phan than
        y_drawables = []

        # 3a. Vat can 3D co chieu sau va do day rieng theo tung man
        for prop in getattr(smap, "prop_obstacles", []):
            pr = prop["rect"]
            sx_p, sy_p = int(pr.x + ox), int(pr.y + oy)
            if PLAY_VIEWPORT.left - 90 <= sx_p <= PLAY_VIEWPORT.right + 90 and -90 <= sy_p <= HEIGHT + 90:
                y_drawables.append((pr.bottom, lambda p=prop: self._draw_extruded_obstacle(p, ox, oy, ticks, smap.id)))

        # 3b. Quai vat
        for en in state.enemies:
            ex, ey = en["rect"].centerx + ox, en["rect"].centery + oy
            if PLAY_VIEWPORT.left - 80 <= ex <= PLAY_VIEWPORT.right + 80 and -80 <= ey <= HEIGHT + 80:
                def _draw_enemy(e=en):
                    ex_i, ey_i = e["rect"].centerx + ox, e["rect"].centery + oy
                    mtype = e["type"]
                    sh_key = "lg" if mtype == "alien_tank" else "md"
                    self.screen.blit(self._shadows[sh_key], self._shadows[sh_key].get_rect(center=(ex_i, ey_i + e["rect"].height // 2 - 2)))
                    est = e.get("state", "move")
                    mode = "hit" if e["hit_flash_ms"] > 0 else ("attack" if e["attack_anim_ms"] > 0 else "move")
                    if e["attack_anim_ms"] > 0 and not state.low_fx_mode:
                        atk_aura = self._get_aura(36 if mtype == "alien_tank" else 28, e["color"], 115)
                        self.screen.blit(atk_aura, atk_aura.get_rect(center=(ex_i, ey_i)))
                    frames = self.sprites.get_anim_frames(f"st_{mtype}_{mode}")
                    if frames:
                        f_idx = 0 if (mode == "move" and est == "idle") else (int(e["anim_ms"] // 100) % len(frames))
                        img = frames[f_idx]
                        if e.get("facing_left", False):
                            img = pygame.transform.flip(img, True, False)
                        if e.get("white_flash_ms", 0) > 0:
                            f_img = img.copy()
                            f_img.fill((110, 185, 215, 0), special_flags=pygame.BLEND_RGB_ADD)
                            self.screen.blit(f_img, f_img.get_rect(center=(ex_i, ey_i)))
                        else:
                            self.screen.blit(img, img.get_rect(center=(ex_i, ey_i)))
                    else:
                        self.draw_icon(f"st_{mtype}", (ex_i, ey_i), max_size=54, fallback_color=e["color"])
                    bw = max(46, e["rect"].width)
                    bx = ex_i - bw // 2
                    by = ey_i - e["rect"].height // 2 - 15
                    ratio = max(0.0, e["hp"] / max(1.0, e["max_hp"]))
                    bcol = GREEN if ratio > 0.5 else (YELLOW if ratio > 0.25 else RED)
                    pygame.draw.rect(self.screen, (24, 16, 30), (bx, by, bw, 6), border_radius=3)
                    if ratio > 0:
                        pygame.draw.rect(self.screen, bcol, (bx, by, int(bw * ratio), 6), border_radius=3)
                    pygame.draw.rect(self.screen, WHITE, (bx, by, bw, 6), 1, border_radius=3)
                y_drawables.append((en["rect"].bottom, _draw_enemy))

        # 3b-2. Quai vat dang phat animation chet (khong bien mat dot ngot)
        for de in getattr(state, "dying_enemies", []):
            def _draw_dying(d=de):
                dx_i, dy_i = int(d["x"] + ox), int(d["y"] + oy)
                d_frames = self.sprites.get_anim_frames(f"st_{d['type']}_death")
                if d_frames:
                    prog = min(0.99, d["elapsed"] / max(1.0, float(d["duration"])))
                    img = d_frames[int(prog * len(d_frames))].copy()
                    if d["facing_left"]:
                        img = pygame.transform.flip(img, True, False)
                    img.set_alpha(int(255 * (1.0 - prog * 0.75)))
                    self.screen.blit(img, img.get_rect(center=(dx_i, dy_i)))
                else:
                    pygame.draw.circle(self.screen, d["color"], (dx_i, dy_i), 18, 2)
            y_drawables.append((int(de["y"]) + 24, _draw_dying))

        # 3c. Dong doi (kich thuoc dong bo voi KAEL 50%)
        for ally in state.allies:
            def _draw_ally(a=ally):
                spec = CREW_SPECS[a["crew_id"]]
                ax, ay = a["rect"].centerx + ox, a["rect"].centery + oy
                self.screen.blit(self._shadows["sm"], self._shadows["sm"].get_rect(center=(ax, ay + 12)))
                pygame.draw.circle(self.screen, spec["color"], (ax, ay + 8), 12, 2)
                self.draw_icon(spec["icon_key"], (ax, ay - 2), max_size=34, fallback_color=spec["color"])
                self.draw_center(spec["name"].split()[0], ay - 24, spec["color"], self.hud_tiny_bold, center_x=ax)
            y_drawables.append((ally["rect"].bottom, _draw_ally))

        # 3d. Nhan vat chinh KAEL (kich thuoc 50%, hieu ung buff & aura dong bo)
        def _draw_kael():
            px, py = state.player.centerx + ox, state.player.centery + oy
            self.screen.blit(self._shadows["sm"], self._shadows["sm"].get_rect(center=(px, py + 12)))
            if not state.low_fx_mode:
                p_glow = self._get_aura(18, CYAN, 75)
                self.screen.blit(p_glow, p_glow.get_rect(center=(px, py + 2)))
            if getattr(state, "buff_damage_ms", 0) > 0:
                pygame.draw.circle(self.screen, RED, (px, py), 21, 1)
            if getattr(state, "buff_shield_ms", 0) > 0 or getattr(state, "shield_timer_ms", 0) > 0:
                pygame.draw.circle(self.screen, BLUE, (px, py), 24, 2)
            if getattr(state, "buff_speed_ms", 0) > 0:
                pygame.draw.circle(self.screen, YELLOW, (px, py), 18, 1)
            if state.pickup_aura_ms > 0:
                p_ratio = state.pickup_aura_ms / 460.0
                pygame.draw.circle(self.screen, GOLD, (px, py), int(14 + (1.0 - p_ratio) * 16), 2)
            fx_dir, fy_dir = state.player_facing
            aim_x = px + int(fx_dir * 26)
            aim_y = py + int(fy_dir * 26)
            pygame.draw.line(self.screen, (56, 232, 255), (px + int(fx_dir * 10), py + int(fy_dir * 10)), (aim_x, aim_y), 1)
            pygame.draw.circle(self.screen, CYAN, (aim_x, aim_y), 2)
            if getattr(state, "dash_finish_ms", 0) > 0 and getattr(state, "dash_timer_ms", 0) == 0:
                df_p = 1.0 - (state.dash_finish_ms / 140.0)
                pygame.draw.circle(self.screen, CYAN, (px, py + 12), int(16 + df_p * 26), 2)
            if state.player_invuln_ms == 0 or (ticks // 65) % 2 == 0:
                pframe = state.player_anim.get_frame() if state.player_anim is not None else self.sprites.get("alien_hunter")
                if pframe is not None:
                    # Ve bong mo toc do (afterimage) khi KAEL chay nhanh / Dash / Dodge
                    for ai in getattr(state, "player_afterimages", []):
                        a_img = pygame.transform.flip(pframe, True, False) if ai["facing_left"] else pframe
                        a_copy = a_img.copy()
                        a_copy.set_alpha(int(95 * (ai["life"] / max(1.0, float(ai["max_life"])))))
                        self.screen.blit(a_copy, a_copy.get_rect(center=(int(ai["x"] + ox), int(ai["y"] + oy))))
                    if getattr(state, "player_facing_left", False) or (fx_dir < -0.25 and state.player_anim is not None and state.player_anim.current_state == "shoot"):
                        pframe = pygame.transform.flip(pframe, True, False)
                    # Nghieng nhe theo huong van toc de tao cam giac quan tinh khi doi huong
                    vx_p = getattr(state, "player_vel_x", 0.0)
                    if abs(vx_p) > 65.0:
                        tilt = max(-7.0, min(7.0, -vx_p / 65.0))
                        pframe = pygame.transform.rotate(pframe, tilt)
                    self.screen.blit(pframe, pframe.get_rect(center=(px, py)))
                else:
                    pygame.draw.circle(self.screen, CYAN, (px, py), 18)
            if "scientist" in state.rescued_crew:
                target_pt = self._get_scientist_radar_target(state)
                if target_pt is not None:
                    dx = target_pt[0] - state.player.centerx
                    dy = target_pt[1] - state.player.centery
                    if math.hypot(dx, dy) > 60:
                        ang = math.atan2(dy, dx)
                        rx = px + int(math.cos(ang) * 42)
                        ry = py + int(math.sin(ang) * 42)
                        tip = (px + int(math.cos(ang) * 56), py + int(math.sin(ang) * 56))
                        pygame.draw.line(self.screen, CYAN, (rx, ry), tip, 3)
                        pygame.draw.circle(self.screen, GOLD, tip, 4)
        y_drawables.append((state.player.bottom, _draw_kael))

        # 3e. Boss (giu hien thi ca trang thai death khi dang ket lieu / thoai cuoi)
        boss = getattr(state, "active_boss", None)
        if boss is not None and (boss["hp"] > 0 or boss.get("defeated_locked")):
            def _draw_boss(b=boss):
                bx_s, by_s = int(b["rect"].centerx + ox), int(b["rect"].centery + oy)
                self.screen.blit(self._shadows["lg"], self._shadows["lg"].get_rect(center=(bx_s, by_s + b["rect"].height // 2 - 4)))
                if b["hp"] <= 0 or b.get("defeated_locked"):
                    b_state = "death"
                elif b.get("phase_flash_ms", 0) > 0:
                    b_state = "phase"
                elif b.get("attack_anim_ms", 0) > 0:
                    b_state = "attack"
                else:
                    b_state = "idle"
                b_frames = self.sprites.get_anim_frames(f"boss_{b['id']}_{b_state}") or self.sprites.get_anim_frames(f"boss_{b['id']}_idle")
                # Aura dac trung cho Boss Man 4 (bong toi), Boss Man 5 (manh khong gian xoay) va Enraged (GD 3)
                is_multi_phase = b.get("total_phases", 1) > 1
                is_enraged = is_multi_phase and b["phase"] >= 3
                if b["hp"] > 0 and not state.low_fx_mode:
                    aura_col = RED if is_enraged else b["color"]
                    aura_s = self._get_aura(92 if is_enraged else 76, aura_col, 72)
                    self.screen.blit(aura_s, aura_s.get_rect(center=(bx_s, by_s)))
                    if b["id"] == "void_emperor":
                        for si in range(6):
                            sa = ticks * 0.0025 + si * (math.pi / 3.0)
                            sx_b = bx_s + int(math.cos(sa) * 86)
                            sy_b = by_s + int(math.sin(sa) * 62)
                            pygame.draw.polygon(self.screen, CYAN if si % 2 == 0 else PURPLE, [(sx_b, sy_b - 6), (sx_b + 5, sy_b), (sx_b, sy_b + 6), (sx_b - 5, sy_b)])
                if b_state in ("phase", "attack") or b.get("teleport_anim_ms", 0) > 0:
                    pulse_r = b["rect"].width // 2 + 14 + int(6 * math.sin(ticks * 0.02))
                    pygame.draw.circle(self.screen, GOLD if b_state == "phase" else b["color"], (bx_s, by_s), pulse_r, 2)
                if b_frames:
                    bimg = b_frames[int(b["anim_ms"] // 110) % len(b_frames)]
                    if b.get("hit_flash_ms", 0) > 0:
                        bimg = bimg.copy()
                        bimg.fill((95, 70, 125, 0), special_flags=pygame.BLEND_RGB_ADD)
                    self.screen.blit(bimg, bimg.get_rect(center=(bx_s, by_s)))
                else:
                    self.draw_icon(f"boss_{b['sprite_prefix']}", (bx_s, by_s), max_size=b["rect"].width, fallback_color=b["color"])
                if b.get("frozen_ms", 0) > 0:
                    pygame.draw.circle(self.screen, PURPLE, (bx_s, by_s), 92, 3)
                    self.draw_center("BỊ KHỐNG CHẾ (VÔ LƯỢNG KHÔNG XỨ)", by_s - b["rect"].height // 2 - 36, CYAN, self.tiny_bold, center_x=bx_s)
                elif b.get("attack_anim_ms", 0) > 0 and b["hp"] > 0:
                    self.draw_center("CẢNH BÁO: BOSS TUNG CHIÊU!", by_s - b["rect"].height // 2 - 42, RED, self.tiny_bold, center_x=bx_s)
                if b["hp"] > 0 and getattr(state, "stage_phase", "BOSS_FIGHT") != "BOSS_INTRO":
                    self.draw_bar(bx_s - 80, by_s - b["rect"].height // 2 - 18, 160, 10, b["hp"], b["max_hp"], b["color"])
                    if is_multi_phase:
                        enr_txt = " [CUỒNG NỘ]" if is_enraged else ""
                        boss_lbl = f"{b['name']} (GĐ {b['phase']}/{b['total_phases']}{enr_txt})"
                        lbl_col = RED if is_enraged else GOLD
                    else:
                        boss_lbl = b["name"]
                        lbl_col = GOLD
                    self.draw_center(boss_lbl, by_s - b["rect"].height // 2 - 26, lbl_col, self.tiny_bold, center_x=bx_s)
            y_drawables.append((boss["rect"].bottom, _draw_boss))

        # 3f. 3 Phan than dang nguoi
        run_frames = self.sprites.get_anim_frames("player_run")
        idle_frames = self.sprites.get_anim_frames("player_idle")
        c_frames = self.sprites.get_anim_frames("hunter_clones")
        for cl in getattr(state, "human_clones", []):
            if cl.get("spawn_delay_ms", 0) > 0:
                continue
            def _draw_clone(c=cl):
                cx_s, cy_s = int(c["x"] + ox), int(c["y"] + oy)
                self.screen.blit(self._shadows["sm"], self._shadows["sm"].get_rect(center=(cx_s, cy_s + 12)))
                # Tia dien ket noi giua KAEL va phan than + bong mo chuyen dong
                px_k, py_k = state.player.centerx + ox, state.player.centery + oy
                if (ticks // 90 + c["idx"]) % 3 == 0:
                    mid_x = (px_k + cx_s) // 2 + int(math.sin(ticks * 0.08 + c["idx"]) * 12)
                    mid_y = (py_k + cy_s) // 2 + int(math.cos(ticks * 0.08 + c["idx"]) * 12)
                    pygame.draw.lines(self.screen, CYAN, False, [(px_k, py_k), (mid_x, mid_y), (cx_s, cy_s)], 2)
                tr_pts = [(int(tx + ox), int(ty + oy)) for tx, ty in c.get("trail", [])]
                if len(tr_pts) >= 2:
                    pygame.draw.lines(self.screen, (45, 195, 255), False, tr_pts + [(cx_s, cy_s)], 4)
                src_list = (run_frames if c.get("moving") else idle_frames) or c_frames
                if src_list:
                    cimg = src_list[(ticks // 90 + c["idx"]) % len(src_list)]
                    if c.get("facing_left"):
                        cimg = pygame.transform.flip(cimg, True, False)
                    cimg = cimg.copy()
                    cimg.fill((120, 240, 255, 210), special_flags=pygame.BLEND_RGBA_MULT)
                    self.screen.blit(cimg, cimg.get_rect(center=(cx_s, cy_s)))
                else:
                    self.draw_icon(f"clone_{c['idx']}", (cx_s, cy_s), max_size=64, fallback_color=CYAN)
                self.draw_center(f"PHÂN THÂN {c['idx']}", cy_s - 28, CYAN, self.hud_tiny_bold, center_x=cx_s)
            y_drawables.append((int(cl["y"]) + 28, _draw_clone))

        # Sap xep va ve theo thu tu do sau Y-sorting
        y_drawables.sort(key=lambda item: item[0])
        for _, fn in y_drawables:
            fn()

        px, py = state.player.centerx + ox, state.player.centery + oy

        # Vung nguy hiem & Ban sao Boss
        for hz in getattr(state, "boss_hazards", []):
            hx, hy = int(hz["x"] + ox), int(hz["y"] + oy)
            if hz["kind"] == "black_hole":
                pygame.draw.circle(self.screen, (18, 8, 36), (hx, hy), 46)
                pygame.draw.circle(self.screen, PURPLE, (hx, hy), 66 + int(8 * math.sin(ticks * 0.02)), 3)
                pygame.draw.circle(self.screen, CYAN, (hx, hy), 32, 2)
            else:
                col_h = RED if hz["kind"] in ("void_collapse", "shadow_blast") else ORANGE
                pygame.draw.circle(self.screen, col_h, (hx, hy), int(hz["radius"]), 2)
                pygame.draw.circle(self.screen, YELLOW, (hx, hy), max(8, int(hz["radius"] * min(1.0, hz["elapsed_ms"] / max(1, hz["delay_ms"])))), 2)

        for sc in getattr(state, "boss_clones", []):
            sx_c, sy_c = int(sc["x"] + ox), int(sc["y"] + oy)
            self.draw_icon("boss_shadow_overlord", (sx_c, sy_c), max_size=110, fallback_color=PURPLE)
            pygame.draw.circle(self.screen, PURPLE, (sx_c, sy_c), 56, 2)

        # 4. Ve Cot sam set, Song xung kich, Manh khong gian & Ten lua truy duoi (Ky nang 3)
        for lp in getattr(state, "lightning_pillars", []):
            lx, ly = int(lp["x"] + ox), int(lp["y"] + oy)
            ratio_lp = max(0.0, lp["life"] / max(1.0, float(lp["max_life"])))
            pw = max(4, int(22 * ratio_lp))
            pygame.draw.line(self.screen, CYAN, (lx, ly - 320), (lx, ly + 12), pw)
            pygame.draw.line(self.screen, WHITE, (lx, ly - 320), (lx, ly + 12), max(2, pw // 3))

        for sw in getattr(state, "shockwaves", []):
            sx_w, sy_w = int(sw["x"] + ox), int(sw["y"] + oy)
            pygame.draw.circle(self.screen, sw["color"], (sx_w, sy_w), max(4, int(sw["r"])), 3)

        for sh in getattr(state, "void_shards", []):
            sx_v = int(PLAY_VIEWPORT.centerx + math.cos(sh["angle"]) * sh["dist"])
            sy_v = int(PLAY_VIEWPORT.centery + math.sin(sh["angle"]) * sh["dist"] * 0.72)
            pygame.draw.polygon(
                self.screen,
                PURPLE,
                [(sx_v, sy_v - sh["size"]), (sx_v + sh["size"], sy_v), (sx_v, sy_v + sh["size"]), (sx_v - sh["size"], sy_v)],
            )

        run_frames = self.sprites.get_anim_frames("player_run")
        idle_frames = self.sprites.get_anim_frames("player_idle")
        c_frames = self.sprites.get_anim_frames("hunter_clones")
        for cl in getattr(state, "human_clones", []):
            cx_s, cy_s = int(cl["x"] + ox), int(cl["y"] + oy)
            self.screen.blit(self._shadows["sm"], self._shadows["sm"].get_rect(center=(cx_s, cy_s + 22)))
            src_list = (run_frames if cl.get("moving") else idle_frames) or c_frames
            if src_list:
                cimg = src_list[(ticks // 90 + cl["idx"]) % len(src_list)]
                if cl.get("facing_left"):
                    cimg = pygame.transform.flip(cimg, True, False)
                cimg = cimg.copy()
                cimg.fill((120, 240, 255, 210), special_flags=pygame.BLEND_RGBA_MULT)
                self.screen.blit(cimg, cimg.get_rect(center=(cx_s, cy_s)))
            else:
                self.draw_icon(f"clone_{cl['idx']}", (cx_s, cy_s), max_size=64, fallback_color=CYAN)
            self.draw_center(f"PHÂN THÂN {cl['idx']}", cy_s - 44, CYAN, self.hud_tiny_bold, center_x=cx_s)

        ms_img = self.sprites.get("missile_sprite")
        for ms in getattr(state, "homing_missiles", []):
            mx_s, my_s = int(ms["x"] + ox), int(ms["y"] + oy)
            if len(ms["trail"]) >= 2:
                pts = [(int(tx + ox), int(ty + oy)) for tx, ty in ms["trail"]]
                pygame.draw.lines(self.screen, ORANGE, False, pts, 5)
                pygame.draw.lines(self.screen, (255, 240, 180), False, pts[-3:], 2)
            t_glow = self._get_aura(18, ORANGE, 120)
            self.screen.blit(t_glow, t_glow.get_rect(center=(mx_s, my_s)), special_flags=pygame.BLEND_RGB_ADD)
            if ms_img is not None:
                ang_deg = math.degrees(math.atan2(-ms["vy"], ms["vx"]))
                rot = pygame.transform.rotate(ms_img, ang_deg)
                self.screen.blit(rot, rot.get_rect(center=(mx_s, my_s)))
            else:
                pygame.draw.circle(self.screen, ORANGE, (mx_s, my_s), 7)

        # 4.5. Lop hieu ung noi bat tren cao cho Special Skill 4: ORBITAL ANNIHILATION (0.0-5.0s)
        orb_fg = getattr(state, "orbital_strike", None)
        if orb_fg is not None:
            el8 = orb_fg["elapsed"]
            ox_s, oy_s = int(orb_fg["x"] + ox), int(orb_fg["y"] + oy)
            top_y = PLAY_VIEWPORT.y
            t_lbl = orb_fg.get("target_name", "ALIEN")
            if el8 < 3600:
                self.draw_center(f"TARGET LOCKED: {t_lbl}", oy_s - 108, RED if el8 < 600 else WHITE, self.tiny_bold, center_x=ox_s)
            # 0.6-4.4s: Ve tinh chien dau hologram (mo vu khi 0.6-1.8s -> tap trung diem sang 1.8-2.7s -> ban 2.7-3.6s -> tat dan 3.6-4.4s)
            if 600 <= el8 < 4400:
                open_p = min(1.0, (el8 - 600.0) / 800.0)
                sat_fade = 1.0 if el8 < 3600 else max(0.0, 1.0 - (el8 - 3600.0) / 800.0)
                sat_y = top_y + 48
                wing_w = int(28 + 44 * open_p)
                sat_g = self._get_aura(int(56 * sat_fade + 8), CYAN, int(135 * sat_fade))
                self.screen.blit(sat_g, sat_g.get_rect(center=(ox_s, sat_y + 8)), special_flags=pygame.BLEND_RGB_ADD)
                c_sat = (int(60 * sat_fade), int(235 * sat_fade), int(255 * sat_fade))
                c_wht = (int(245 * sat_fade), int(250 * sat_fade), int(255 * sat_fade))
                pygame.draw.ellipse(self.screen, c_sat, (ox_s - 50, sat_y - 6, 100, 32), 2)
                pygame.draw.polygon(self.screen, c_sat, [(ox_s - 36, sat_y), (ox_s + 36, sat_y), (ox_s + 20, sat_y + 20), (ox_s - 20, sat_y + 20)], 2)
                pygame.draw.line(self.screen, c_wht, (ox_s - wing_w, sat_y + 10), (ox_s + wing_w, sat_y + 10), 3)
                core_r8 = int((6 + 6 * open_p) * sat_fade)
                if 1800 <= el8 < 2700:
                    # 1.8-2.7s WEAPON RELEASE: diem sang cuc manh + tia dien Cyan hoi tu
                    rel_p = (el8 - 1800.0) / 900.0
                    core_r8 = int(12 + 12 * rel_p)
                    for k in range(6):
                        ka = ticks * 0.02 + k * (math.tau / 6.0)
                        pygame.draw.line(self.screen, CYAN, (ox_s + int(math.cos(ka) * 44 * (1.0 - rel_p * 0.5)), sat_y + 18 + int(math.sin(ka) * 24)), (ox_s, sat_y + 18), 2)
                if core_r8 > 1:
                    pygame.draw.circle(self.screen, c_wht, (ox_s, sat_y + 16), core_r8)
                if el8 < 2700:
                    pygame.draw.line(self.screen, (125, 240, 255), (ox_s, sat_y + 22), (ox_s, oy_s), 2 if el8 < 1800 else 4)
            # 2.7-4.3s: ORBITAL STRIKE (chum tia plasma trang xanh ban xuong 2.7-3.6s, tat dan 3.6-4.3s)
            if 2700 <= el8 < 4300:
                b_alpha = 1.0 if el8 < 3600 else max(0.0, 1.0 - (el8 - 3600.0) / 700.0)
                if b_alpha > 0.04:
                    beam_w = max(10, int((86 + 14 * math.sin(ticks * 0.04)) * b_alpha))
                    core_w = max(4, int(beam_w * 0.42))
                    glow_b = self._get_aura(int(beam_w * 1.55), CYAN, int(170 * b_alpha))
                    self.screen.blit(glow_b, glow_b.get_rect(center=(ox_s, oy_s)), special_flags=pygame.BLEND_RGB_ADD)
                    pygame.draw.rect(self.screen, (35, 205, 255), (ox_s - beam_w // 2, top_y, beam_w, max(12, oy_s - top_y)))
                    pygame.draw.rect(self.screen, (242, 252, 255), (ox_s - core_w // 2, top_y, core_w, max(12, oy_s - top_y)))
                    for seg_y in range(top_y + 24, oy_s, 44):
                        jx = int(math.sin(ticks * 0.035 + seg_y * 0.1) * beam_w * 0.62)
                        pygame.draw.line(self.screen, WHITE, (ox_s + jx, seg_y), (ox_s - jx, min(oy_s, seg_y + 34)), 2)
            # Manh nang luong vang ra khi va cham (2.85-4.7s)
            for sh8 in orb_fg.get("shards", []):
                if el8 < 4700:
                    pygame.draw.circle(self.screen, WHITE, (int(sh8["x"] + ox), int(sh8["y"] + oy)), sh8["sz"])

        # 5. Khien Nang Luong luc giac (Ky nang 2) + goi song va cham quanh nhan vat
        if getattr(state, "shield_timer_ms", 0) > 0:
            self.screen.blit(self._hex_shield_surf, self._hex_shield_surf.get_rect(center=(px, py)), special_flags=pygame.BLEND_RGB_ADD)
            sh_frames = self.sprites.get_anim_frames("skill_2_shield")
            if sh_frames:
                sf = sh_frames[(ticks // 95) % len(sh_frames)]
                self.screen.blit(sf, sf.get_rect(center=(px, py)), special_flags=pygame.BLEND_RGB_ADD)
            else:
                pygame.draw.circle(self.screen, CYAN, (px, py), 46, 2)
            for sr in getattr(state, "shield_ripples", []):
                rp = sr["elapsed"] / max(1.0, float(sr["duration"]))
                rx = px + int(math.cos(sr["angle"]) * 34)
                ry = py + int(math.sin(sr["angle"]) * 34)
                pygame.draw.circle(self.screen, WHITE, (rx, ry), int(6 + rp * 20), 2)

        # 6. Ve Buff ngau nhien (Man 1-5, KHONG co o Man 6): hao quang, hat quay & hieu ung den gan
        for wb in getattr(state, "world_buffs", []):
            bspec = BUFF_SPECS[wb["kind"]]
            bx_w, by_w = int(wb["rect"].centerx + ox), int(wb["rect"].centery + oy)
            if not state.low_fx_mode:
                b_aura = self._get_aura(26, bspec["color"], 95)
                self.screen.blit(b_aura, b_aura.get_rect(center=(bx_w, by_w)))
                for o_i in range(3):
                    oa = ticks * 0.004 + o_i * (math.tau / 3.0)
                    pygame.draw.circle(self.screen, WHITE if o_i == 0 else bspec["color"],
                                       (bx_w + int(math.cos(oa) * 22), by_w + int(math.sin(oa) * 16)), 2)
                if math.hypot(wb["rect"].centerx - state.player.centerx, wb["rect"].centery - state.player.centery) <= 110:
                    pygame.draw.circle(self.screen, GOLD, (bx_w, by_w), 26 + int(3 * math.sin(ticks * 0.015)), 2)
            bframes = self.sprites.get_anim_frames(f"buff_{wb['kind']}_anim")
            if bframes:
                bimg = bframes[(ticks // 95) % len(bframes)]
                self.screen.blit(bimg, bimg.get_rect(center=(bx_w, by_w)))
            else:
                self.draw_icon(bspec["icon_key"], (bx_w, by_w), max_size=40, fallback_color=bspec["color"])
            self.draw_center(bspec["name"], by_w - 30, bspec["color"], self.hud_tiny_bold, center_x=bx_w)

        # Dan Plasma, Muzzle Flash, Tia dien & Tan bien nang luong
        state.bullet_mgr.draw(self.screen, state, self.sprites, cam_eff_x, cam_eff_y)
        state.effects.draw(self.screen, self.sprites, cam_eff_x, cam_eff_y)
        for p in state.particles:
            pygame.draw.rect(self.screen, p["color"], (int(p["x"] + ox), int(p["y"] + oy), p["size"], p["size"]))
        for ft in state.floating_texts:
            self.draw_center(ft["text"], int(ft["y"] + oy), ft["color"], self.small_bold, center_x=int(ft["x"] + ox))

        # Hieu ung canh bao vien do nhap nhay khi HP thap (<= 35% HP)
        if state.player_hp > 0 and state.player_hp <= int(state.player_max_hp * 0.35):
            vig_alpha = int(115 + 100 * math.sin(ticks * 0.011))
            self._low_hp_vignette.set_alpha(max(40, min(230, vig_alpha)))
            self.screen.blit(self._low_hp_vignette, PLAY_VIEWPORT.topleft)

        # Loe sang ngan khi ky nang toi thuong va cham + vignette dien anh
        self.screen.blit(self._cinematic_vignette, PLAY_VIEWPORT.topleft)
        if getattr(state, "screen_flash_ms", 0) > 0:
            fl_col = getattr(state, "screen_flash_color", WHITE)
            fl_a = min(130, int(130 * (state.screen_flash_ms / 140.0)))
            self._vp_overlay.fill((*fl_col[:3], fl_a))
            self.screen.blit(self._vp_overlay, PLAY_VIEWPORT.topleft)

        self.screen.set_clip(prev_clip)

    @staticmethod
    def _get_scientist_radar_target(state):
        smap = state.station_map
        if smap is None:
            return None
        for wi in state.world_items:
            if not wi["collected"]:
                return wi["rect"].center
        for term in smap.terminals:
            if not term["completed"]:
                return term["pos"]
        for pod in smap.crew_pods:
            if pod["crew_id"] not in state.map_rescued_crew:
                return pod["pos"]
        if state.enemies:
            return state.enemies[0]["rect"].center
        return None

    # ====================================================================
    # 2. SIDEBAR BEN TRAI: MINIMAP THOI GIAN THUC + CHU THICH + MEDIAPIPE
    # ====================================================================
    def _draw_minimap(self, state, rect):
        smap = state.station_map
        if smap is None:
            return
        pygame.draw.rect(self.screen, (7, 11, 22), rect, border_radius=8)
        pygame.draw.rect(self.screen, CYAN, rect, 2, border_radius=8)

        pad = 6
        inner_w = rect.width - pad * 2
        inner_h = rect.height - pad * 2
        sx = inner_w / float(MAP_COLS)
        sy = inner_h / float(MAP_ROWS)
        ox, oy = rect.x + pad, rect.y + pad

        # Toan bo bo cuc ban do thuc te (da pre-bake thanh 1 surface)
        if self._baked_minimap is not None:
            self.screen.blit(self._baked_minimap, (ox, oy))

        # Cua khoa (do + gach cheo X) va cua da mo (xanh la sang) bang ky hieu khac nhau
        for door in smap.doors:
            for c, r in door["tiles"]:
                dx = ox + int(c * sx)
                dy = oy + int(r * sy)
                dw = max(4, int(math.ceil(sx)))
                dh = max(4, int(math.ceil(sy)))
                if door["locked"]:
                    pygame.draw.rect(self.screen, RED, (dx, dy, dw, dh))
                    pygame.draw.line(self.screen, WHITE, (dx, dy), (dx + dw, dy + dh), 1)
                    pygame.draw.line(self.screen, WHITE, (dx + dw, dy), (dx, dy + dh), 1)
                else:
                    pygame.draw.rect(self.screen, GREEN, (dx, dy, dw, dh), 2)

        ww = float(getattr(smap, "world_w", WORLD_W))
        wh = float(getattr(smap, "world_h", WORLD_H))

        # Tram sua chua
        for term in smap.terminals:
            tx = ox + int((term["pos"][0] / ww) * inner_w)
            ty = oy + int((term["pos"][1] / wh) * inner_h)
            pygame.draw.rect(self.screen, GREEN if term["completed"] else PURPLE, (tx - 4, ty - 4, 8, 8))

        # Vi tri vat pham (hinh thoi sang)
        for wi in state.world_items:
            if not wi["collected"]:
                mx = ox + int((wi["rect"].centerx / ww) * inner_w)
                my = oy + int((wi["rect"].centery / wh) * inner_h)
                col = MISSION_ITEMS[wi["item_id"]]["color"]
                pygame.draw.polygon(self.screen, col, [(mx, my - 4), (mx + 4, my), (mx, my + 4), (mx - 4, my)])

        # Vi tri phi hanh doan can giai cuu (vong vang ruc)
        for pod in smap.crew_pods:
            if pod["crew_id"] not in state.map_rescued_crew:
                px = ox + int((pod["pos"][0] / ww) * inner_w)
                py = oy + int((pod["pos"][1] / wh) * inner_h)
                pygame.draw.circle(self.screen, GOLD, (px, py), 5)
                pygame.draw.circle(self.screen, WHITE, (px, py), 2)

        # Vi tri quai vat (cham do)
        for en in state.enemies:
            ex = ox + int((en["rect"].centerx / ww) * inner_w)
            ey = oy + int((en["rect"].centery / wh) * inner_h)
            pygame.draw.circle(self.screen, RED, (ex, ey), 3)

        # Vi tri Boss (cham tim lon nhap nhay nhe)
        now_mm = pygame.time.get_ticks()
        pulse_mm = 0.5 + 0.5 * math.sin(now_mm * 0.008)
        boss = getattr(state, "active_boss", None)
        if boss is not None and boss["hp"] > 0:
            bx = ox + int((boss["rect"].centerx / ww) * inner_w)
            by = oy + int((boss["rect"].centery / wh) * inner_h)
            pygame.draw.circle(self.screen, GOLD, (bx, by), 7 + int(pulse_mm * 3), 1)
            pygame.draw.circle(self.screen, PURPLE, (bx, by), 6)
            pygame.draw.circle(self.screen, WHITE, (bx, by), 2)

        # Vi tri nguoi choi thoi gian thuc (vong cyan + loi trang)
        ppx = ox + int((state.player.centerx / ww) * inner_w)
        ppy = oy + int((state.player.centery / wh) * inner_h)
        pygame.draw.circle(self.screen, CYAN, (ppx, ppy), 6 + int(pulse_mm * 2), 2)
        pygame.draw.circle(self.screen, WHITE, (ppx, ppy), 3)

    def _draw_left_sidebar(self, state, mp):
        pygame.draw.rect(self.screen, BLACK, LEFT_PANEL_RECT)
        pygame.draw.line(self.screen, CYAN, (LEFT_PANEL_RECT.right - 1, 0), (LEFT_PANEL_RECT.right - 1, HEIGHT), 2)

        smap = state.station_map
        self.draw_text("BẢN ĐỒ TRẠM (MINIMAP)", 14, 12, CYAN, self.small_bold)
        self.draw_text_fit(f"{smap.code}: {smap.name}", 14, 32, 248, BLUE, self.tiny_bold)

        # Minimap lon ro net (ty le dung 32x22)
        mm_rect = pygame.Rect(14, 54, 248, 174)
        self._draw_minimap(state, mm_rect)

        # Chu thich ky hieu Minimap
        ly = 238
        self.draw_text("CHÚ THÍCH BẢN ĐỒ:", 14, ly, CYAN, self.tiny_bold)
        ly += 20
        legend = [
            ("Người chơi", WHITE, "player"),
            ("Quái vật", RED, "dot"),
            ("Vật phẩm", CYAN, "diamond"),
            ("Phi hành đoàn", GOLD, "crew"),
            ("Cửa khóa [X]", RED, "door_lock"),
            ("Cửa đã mở", GREEN, "door_open"),
        ]
        for idx, (lbl, col, shape) in enumerate(legend):
            lx = 16 + (idx % 2) * 126
            ry = ly + (idx // 2) * 22
            if shape == "player":
                pygame.draw.circle(self.screen, CYAN, (lx + 6, ry + 7), 5, 2)
                pygame.draw.circle(self.screen, WHITE, (lx + 6, ry + 7), 2)
            elif shape == "dot":
                pygame.draw.circle(self.screen, col, (lx + 6, ry + 7), 4)
            elif shape == "diamond":
                pygame.draw.polygon(self.screen, col, [(lx + 6, ry + 2), (lx + 11, ry + 7), (lx + 6, ry + 12), (lx + 1, ry + 7)])
            elif shape == "crew":
                pygame.draw.circle(self.screen, GOLD, (lx + 6, ry + 7), 5)
            elif shape == "door_lock":
                pygame.draw.rect(self.screen, RED, (lx + 1, ry + 2, 10, 10))
                pygame.draw.line(self.screen, WHITE, (lx + 1, ry + 2), (lx + 11, ry + 12), 1)
            else:
                pygame.draw.rect(self.screen, GREEN, (lx + 1, ry + 2, 10, 10), 2)
            self.draw_text(lbl, lx + 18, ry, WHITE, self.tiny_font)

        # Khung trang thai dieu khien MediaPipe 2 tay doc lap & 8 ky nang
        ctrl_box = pygame.Rect(14, 336, 248, 298)
        pygame.draw.rect(self.screen, PANEL, ctrl_box, border_radius=10)
        pygame.draw.rect(self.screen, BLUE, ctrl_box, 1, border_radius=10)
        cy = ctrl_box.y + 8
        self.draw_text("ĐIỀU KHIỂN MEDIAPIPE", ctrl_box.x + 10, cy, CYAN, self.small_bold)
        cy += 20
        l_st = state.leftHandState or {}
        r_st = state.rightHandState or {}
        tel = getattr(state, "hand_telemetry", None) or {}
        l_det = bool(l_st.get("detected", False))
        r_det = bool(r_st.get("detected", False))
        l_gest = l_st.get("gesture_label", "Không thấy tay") if l_det else "Không thấy tay"
        r_gest = r_st.get("gesture_label", "Không thấy tay") if r_det else "Không thấy tay"

        self.draw_text(f"LEFT HAND: {'DETECTED' if l_det else 'NOT DETECTED'}", ctrl_box.x + 10, cy, GREEN if l_det else MUTED, self.hud_tiny_bold)
        cy += 14
        self.draw_text_fit(f"LEFT GESTURE: {l_gest}", ctrl_box.x + 10, cy, 228, CYAN if l_det else MUTED, self.hud_tiny)
        cy += 15
        self.draw_text(f"RIGHT HAND: {'DETECTED' if r_det else 'NOT DETECTED'}", ctrl_box.x + 10, cy, GREEN if r_det else MUTED, self.hud_tiny_bold)
        cy += 14
        r_col = GREEN if state.auto_attack_firing else (BLUE if r_det else MUTED)
        self.draw_text_fit(f"RIGHT GESTURE: {r_gest}", ctrl_box.x + 10, cy, 228, r_col, self.hud_tiny)
        cy += 16

        det_sid = int(tel.get("detected_skill_id", 0))
        det_sname = tel.get("detected_skill_name", "Không có")
        det_status = str(tel.get("skill_detect_status", "WAITING"))
        now_hud = pygame.time.get_ticks()
        if det_sid > 0 and state.skill_cooldowns.get(det_sid, 0) > now_hud and det_status != "ACTIVATED":
            det_status = "COOLDOWN"

        st_colors = {
            "WAITING": MUTED,
            "DETECTING": GOLD,
            "ACTIVATED": GREEN,
            "COOLDOWN": ORANGE,
        }
        st_col = st_colors.get(det_status, MUTED)
        self.draw_text_fit(f"DETECTED SKILL: {det_sname}", ctrl_box.x + 10, cy, 228, CYAN if det_sid > 0 else WHITE, self.hud_tiny_bold)
        cy += 15
        self.draw_text(f"STATUS: {det_status}", ctrl_box.x + 10, cy, st_col, self.hud_tiny_bold)
        cy += 16
        pygame.draw.line(self.screen, (36, 62, 100), (ctrl_box.x + 10, cy), (ctrl_box.right - 10, cy), 1)
        cy += 6

        guide_lines = [
            ("• Trái 1 ngón:", "Di chuyển 8 hướng", CYAN),
            ("• Trái 2 / 5 ngón:", "Cứu đồng đội / Nhặt đồ", GREEN),
            ("• Phải 1 / 2 / 3:", "Kỹ năng thường 1–3", BLUE),
            ("• Phải 5 ngón:", "Bắn Plasma (<5 ngừng)", GREEN),
            ("• 2 tay 1/2/3/Nắm:", "Kỹ năng đặc biệt 1–4", GOLD),
            ("• WASD / SPC / E:", "Dự phòng bàn phím", MUTED),
        ]
        for k_lbl, v_lbl, col in guide_lines:
            self.draw_text(k_lbl, ctrl_box.x + 10, cy, col, self.hud_tiny_bold)
            self.draw_text_fit(v_lbl, ctrl_box.x + 124, cy, 116, WHITE if col != MUTED else MUTED, self.hud_tiny)
            cy += 18

        # Nut mo Scanner AI & dung Medkit
        scan_lbl = "SCANNER AI [O]: BẬT" if state.scanner_open else "MỞ SCANNER AI [O]"
        self.draw_button(HUD_SCANNER_BUTTON, scan_lbl, hovered=HUD_SCANNER_BUTTON.collidepoint(mp), accent=PURPLE)
        mk_cnt = state.inventory.get("medical_kit", 0)
        self.draw_button(
            HUD_MEDKIT_BUTTON,
            f"DÙNG MEDKIT ({mk_cnt}) [M]",
            active=mk_cnt > 0 and state.player_hp < state.player_max_hp,
            hovered=HUD_MEDKIT_BUTTON.collidepoint(mp),
            accent=GREEN,
        )

    # ====================================================================
    # 3. BANG PHU DUY NHAT BEN PHAI (252px ~18.5%): 4 TAB MINIMAP / MISSION / ITEMS / CREW
    # ====================================================================
    def _draw_right_sidebar(self, state, mouse_pos=None):
        mp = mouse_pos or (-1, -1)
        pygame.draw.rect(self.screen, (8, 12, 24), RIGHT_PANEL_RECT)
        pygame.draw.line(self.screen, CYAN, (RIGHT_PANEL_RECT.left, 0), (RIGHT_PANEL_RECT.left, HEIGHT), 2)
        pygame.draw.line(self.screen, PURPLE, (RIGHT_PANEL_RECT.left + 2, 0), (RIGHT_PANEL_RECT.left + 2, HEIGHT), 1)

        smap = state.station_map
        if smap is not None and smap.id == 6:
            self._draw_training_right_panel(state, mp)
            return

        rx = RIGHT_PANEL_RECT.x + 10
        max_w = RIGHT_PANEL_RECT.width - 20
        active_tab = getattr(state, "right_panel_tab", "minimap")
        if getattr(state, "right_tab_anim_ms", 0) > 0:
            state.right_tab_anim_ms = max(0, state.right_tab_anim_ms - 16)

        # 4 Tab chuyen doi ngay trong 1 bang duy nhat
        tab_labels = {
            "minimap": "MAP",
            "mission": "NV",
            "items": "ĐỒ",
            "crew": "ĐỘI",
        }
        for tk, tr in RIGHT_TAB_RECTS.items():
            is_act = (tk == active_tab)
            hov = tr.collidepoint(mp)
            bg = (26, 20, 56) if is_act else ((18, 28, 52) if hov else (12, 18, 34))
            pygame.draw.rect(self.screen, bg, tr, border_radius=6)
            pygame.draw.rect(self.screen, CYAN if is_act else (PURPLE if hov else (40, 62, 102)), tr, 2 if is_act else 1, border_radius=6)
            self.draw_center(tab_labels[tk], tr.centery, GOLD if is_act else WHITE, self.hud_tiny_bold, center_x=tr.centerx)
            if is_act:
                pygame.draw.line(self.screen, CYAN, (tr.x + 4, tr.bottom - 2), (tr.right - 4, tr.bottom - 2), 2)

        # Khung noi dung cua Tab dang chon (co hieu ung chuyen tab muot)
        anim_slide = int(10 * (getattr(state, "right_tab_anim_ms", 0) / 220.0))
        content_y = 52 + anim_slide
        content_box = pygame.Rect(rx, 50, max_w, 578)
        pygame.draw.rect(self.screen, PANEL, content_box, border_radius=10)
        pygame.draw.rect(self.screen, PURPLE, content_box, 1, border_radius=10)

        if active_tab == "minimap":
            self.draw_text("MINIMAP – BẢN ĐỒ", rx + 8, content_y + 6, CYAN, self.small_bold)
            mm_rect = pygame.Rect(rx + 8, content_y + 30, max_w - 16, 178)
            self._draw_minimap(state, mm_rect)
            ly = mm_rect.bottom + 14
            self.draw_text("CHÚ THÍCH:", rx + 8, ly, GOLD, self.tiny_bold)
            ly += 20
            legend = [
                ("Người chơi", CYAN),
                ("Quái vật", RED),
                ("Boss", PURPLE),
                ("Vật phẩm", BLUE),
                ("Phi hành đoàn", GOLD),
                ("Cửa mở", GREEN),
            ]
            for idx, (lbl, col) in enumerate(legend):
                lx = rx + 10 + (idx % 2) * 110
                ry = ly + (idx // 2) * 24
                pygame.draw.circle(self.screen, col, (lx + 5, ry + 7), 4)
                self.draw_text(lbl, lx + 15, ry, WHITE, self.hud_tiny)

        elif active_tab == "mission":
            rows, progress_ratio = state.get_mission_checklist()
            pct = int(round(progress_ratio * 100))
            done_steps = sum(r["cur"] for r in rows)
            total_steps = max(1, sum(r["req"] for r in rows))
            self.draw_text("MISSION – NHIỆM VỤ", rx + 8, content_y + 6, CYAN, self.small_bold)
            self.draw_text(f"TIẾN ĐỘ: {pct}% ({done_steps}/{total_steps})", rx + 8, content_y + 30, GREEN if pct >= 100 else GOLD, self.tiny_bold)
            bar_rect = pygame.Rect(rx + 8, content_y + 50, max_w - 16, 14)
            pygame.draw.rect(self.screen, (14, 20, 34), bar_rect, border_radius=4)
            fw = int((bar_rect.width - 4) * max(0.0, min(1.0, progress_ratio)))
            if fw > 0:
                pygame.draw.rect(self.screen, GREEN if pct >= 100 else CYAN, (bar_rect.x + 2, bar_rect.y + 2, fw, 10), border_radius=3)
            pygame.draw.rect(self.screen, CYAN, bar_rect, 1, border_radius=4)
            my = content_y + 76
            for r in rows:
                mark = "[OK]" if r["done"] else "[..]"
                col = GREEN if r["done"] else WHITE
                self.draw_text_fit(f"{mark} {r['label']} ({r['cur']}/{r['req']})", rx + 8, my, max_w - 16, col, self.tiny_bold if r["done"] else self.tiny_font)
                my += 24

        elif active_tab == "items":
            req_items_map = smap.objectives.get("items", {})
            rem_on_map = sum(1 for wi in state.world_items if not wi["collected"] and wi["item_id"] in req_items_map)
            self.draw_text(f"ITEMS – VẬT PHẨM ({rem_on_map})", rx + 8, content_y + 6, CYAN, self.small_bold)
            room_by_item = {}
            for it in smap.initial_items:
                room_by_item.setdefault(it["item_id"], it["room"])
            iy = content_y + 34
            for item_id, req in req_items_map.items():
                spec = MISSION_ITEMS[item_id]
                cur = min(req, state.get_item_progress_count(item_id))
                done_it = cur >= req
                room_lbl = room_by_item.get(item_id, "Trạm")
                self.draw_icon(spec["icon_key"], (rx + 22, iy + 18), max_size=26, fallback_color=spec["color"])
                self.draw_text_fit(spec["name"], rx + 40, iy + 1, 134, GREEN if done_it else spec["color"], self.tiny_bold)
                self.draw_text(f"{cur}/{req}", rx + max_w - 34, iy + 1, GREEN if done_it else GOLD, self.tiny_bold)
                self.draw_text_fit(f"Phòng: {room_lbl}", rx + 40, iy + 17, max_w - 50, MUTED if done_it else WHITE, self.hud_tiny)
                self.draw_bar(rx + 40, iy + 33, max_w - 50, 6, cur, req, GREEN if done_it else spec["color"])
                iy += 54
            pygame.draw.line(self.screen, (36, 52, 86), (rx + 8, iy + 4), (rx + max_w - 8, iy + 4), 1)
            iy += 14
            mk_spec = MISSION_ITEMS["medical_kit"]
            mk_qty = state.inventory.get("medical_kit", 0)
            self.draw_icon(mk_spec["icon_key"], (rx + 22, iy + 14), max_size=24, fallback_color=RED)
            self.draw_text_fit(f"MEDICAL KIT: {mk_qty}", rx + 40, iy + 2, max_w - 48, RED if mk_qty > 0 else MUTED, self.tiny_bold)
            self.draw_text_fit("Phím [M] hồi HP • [O] Scanner", rx + 40, iy + 18, max_w - 48, WHITE, self.hud_tiny)

        elif active_tab == "crew":
            pod_crews_here = {cp["crew_id"]: cp for cp in smap.crew_pods}
            self.draw_text("CREW – PHI HÀNH ĐOÀN", rx + 8, content_y + 6, GOLD, self.small_bold)
            cy = content_y + 36
            for cid in CREW_ORDER:
                spec = CREW_SPECS[cid]
                in_this_map = cid in pod_crews_here
                rescued_here = cid in state.map_rescued_crew
                active_ally = any(a["crew_id"] == cid for a in state.allies)
                self.draw_icon(spec["icon_key"], (rx + 24, cy + 18), max_size=32, fallback_color=spec["color"])
                self.draw_text_fit(spec["name"], rx + 46, cy + 2, max_w - 54, spec["color"] if (rescued_here or active_ally) else (GOLD if in_this_map else MUTED), self.tiny_bold)
                if in_this_map and not rescued_here:
                    pod_obj = pod_crews_here[cid]
                    st_t = f"CẦN CỨU • {pod_obj['room']}"
                    st_c = GOLD
                elif rescued_here or active_ally:
                    st_t = "ĐÃ GIẢI CỨU • Đang hỗ trợ"
                    st_c = GREEN
                else:
                    st_t = f"CHƯA CỨU • Map {spec['home_map']}"
                    st_c = MUTED
                self.draw_text_fit(st_t, rx + 46, cy + 20, max_w - 54, st_c, self.hud_tiny)
                cy += 64

        # Chan bang phu (tich hop trang thai MediaPipe / AI ngay trong cung 1 bang, khong tao bang noi rieng)
        foot = pygame.Rect(rx, 636, max_w, 112)
        pygame.draw.rect(self.screen, (12, 18, 34), foot, border_radius=8)
        pygame.draw.rect(self.screen, (56, 150, 235), foot, 1, border_radius=8)
        l_st = state.leftHandState or {}
        r_st = state.rightHandState or {}
        tel = getattr(state, "hand_telemetry", None) or {}
        l_det = bool(l_st.get("detected", False))
        r_det = bool(r_st.get("detected", False))
        mode_tag = "AI AUTO" if getattr(state, "play_mode", "player") == "ai" else "MEDIAPIPE"
        self.draw_text(f"{mode_tag} STATUS", foot.x + 8, foot.y + 8, CYAN, self.hud_tiny_bold)
        self.draw_text(f"L: {'OK' if l_det else '--'}  |  R: {'OK' if r_det else '--'}", foot.x + 8, foot.y + 26, GREEN if (l_det or r_det) else MUTED, self.hud_tiny_bold)
        det_sid = int(tel.get("detected_skill_id", 0))
        det_sname = tel.get("detected_skill_name", "Không có")
        det_status = str(tel.get("skill_detect_status", "WAITING"))
        now_hud = pygame.time.get_ticks()
        if det_sid > 0 and state.skill_cooldowns.get(det_sid, 0) > now_hud and det_status != "ACTIVATED":
            det_status = "COOLDOWN"
        st_col = {"WAITING": MUTED, "DETECTING": GOLD, "ACTIVATED": GREEN, "COOLDOWN": ORANGE}.get(det_status, MUTED)
        self.draw_text_fit(f"SKILL: {det_sname}", foot.x + 8, foot.y + 46, max_w - 16, CYAN if det_sid > 0 else WHITE, self.hud_tiny)
        self.draw_text(f"STATUS: {det_status}", foot.x + 8, foot.y + 64, st_col, self.hud_tiny_bold)
        self.draw_text("[O] Scanner • [M] Medkit", foot.x + 8, foot.y + 86, MUTED, self.hud_tiny)

    def _get_webcam_glow(self, w, h):
        key = (w, h)
        g = self._webcam_glow_cache.get(key)
        if g is not None:
            return g
        pad = 10
        s = pygame.Surface((w + pad * 2, h + pad * 2), pygame.SRCALPHA)
        for i in range(5):
            a = 18 + i * 10
            pygame.draw.rect(
                s,
                (56, 232, 255, a),
                (pad - (5 - i) * 2, pad - (5 - i) * 2, w + (5 - i) * 4, h + (5 - i) * 4),
                2,
                border_radius=12,
            )
        self._webcam_glow_cache[key] = s
        return s

    def _draw_webcam_preview(self, card, state, hand_ctrl):
        if card is None:
            return
        tel = state.hand_telemetry or {}
        cam_ok = bool(tel.get("camera_ok", getattr(hand_ctrl, "camera_ok", False)))
        cam_status = str(tel.get("camera_status", getattr(hand_ctrl, "camera_status", "offline")))
        cam_fps = float(tel.get("camera_fps", getattr(hand_ctrl, "camera_fps", 0.0)))
        mp_fps = float(tel.get("mediapipe_fps", getattr(hand_ctrl, "mediapipe_fps", 0.0)))
        infer_ms = float(tel.get("infer_ms", getattr(hand_ctrl, "infer_ms", 0.0)))
        boosted = bool(tel.get("brightness_boosted", getattr(hand_ctrl, "brightness_boosted", False)))

        left_st = tel.get("leftHandState") or state.leftHandState or {}
        right_st = tel.get("rightHandState") or state.rightHandState or {}

        left_found = bool(left_st.get("detected", tel.get("left_found", getattr(hand_ctrl, "left_found", False))))
        left_fingers = int(left_st.get("finger_count", tel.get("left_fingers", getattr(hand_ctrl, "left_fingers", 0))))
        left_gest_lbl = str(left_st.get("gesture_label", "Không thấy tay" if not left_found else "Đang nhận diện"))
        left_act_lbl = str(left_st.get("action_label", "Chờ tay trái" if not left_found else "Chờ lệnh"))
        left_act_on = bool(left_st.get("action_active", False))
        left_id = left_st.get("track_id") or "--"

        right_found = bool(right_st.get("detected", tel.get("right_found", getattr(hand_ctrl, "right_found", False))))
        right_fingers = int(right_st.get("finger_count", tel.get("right_fingers", getattr(hand_ctrl, "right_fingers", 0))))
        right_gest_lbl = str(right_st.get("gesture_label", "Không thấy tay" if not right_found else "Đang nhận diện"))
        right_fire = bool(right_st.get("action_active", tel.get("right_fire", getattr(hand_ctrl, "right_firing", False))))
        right_act_lbl = str(right_st.get("action_label", "NGỪNG BẮN" if not right_found else "NGỪNG BẮN"))
        right_id = right_st.get("track_id") or "--"

        tracking_active = left_found or right_found

        glow_surf = self._get_webcam_glow(card.width, card.height)
        self.screen.blit(glow_surf, (card.x - 10, card.y - 10))

        pygame.draw.rect(self.screen, (8, 15, 30), card, border_radius=10)
        bcol = CYAN if cam_ok else (YELLOW if cam_status == "connecting" else ORANGE)
        pygame.draw.rect(self.screen, bcol, card, 2, border_radius=10)

        # Header trang thai CAMERA & FPS + nut doi goc [V] (gon gang, khong che khuat gameplay)
        led_col = GREEN if cam_ok else (YELLOW if cam_status == "connecting" else RED)
        pygame.draw.circle(self.screen, led_col, (card.x + 10, card.y + 11), 4)
        cam_lbl = "CAM ONLINE" if cam_ok else ("CONNECTING" if cam_status == "connecting" else "CAM OFFLINE")
        self.draw_text(cam_lbl, card.x + 18, card.y + 4, led_col, self.hud_tiny_bold)

        fps_lbl = f"{cam_fps:.0f}/{mp_fps:.0f}fps • {infer_ms:.0f}ms"
        self.draw_text(fps_lbl, card.x + 108, card.y + 4, CYAN, self.hud_tiny)
        self.draw_text("[V] Góc", card.right - 54, card.y + 4, MUTED, self.hud_tiny_bold)

        # Khung anh webcam gon (160x120 ben trai)
        video_rect = pygame.Rect(card.x + 6, card.y + 22, WEBCAM_SIZE[0], WEBCAM_SIZE[1])
        surf = getattr(hand_ctrl, "webcam_surface", None)
        if (cam_ok or tracking_active) and surf is not None:
            if surf.get_size() != WEBCAM_SIZE:
                surf = pygame.transform.scale(surf, WEBCAM_SIZE)
            self.screen.blit(surf, video_rect.topleft)
            if not tracking_active:
                hint_rect = pygame.Rect(video_rect.x + 6, video_rect.bottom - 18, video_rect.width - 12, 15)
                pygame.draw.rect(self.screen, (6, 14, 28), hint_rect, border_radius=4)
                pygame.draw.rect(self.screen, CYAN, hint_rect, 1, border_radius=4)
                self.draw_center("Đưa 2 tay vào cam", hint_rect.centery, CYAN, self.hud_tiny, center_x=hint_rect.centerx)
        else:
            pygame.draw.rect(self.screen, (10, 16, 30), video_rect)
            msg = "Đang mở cam..." if cam_ok or cam_status == "connecting" else "Không thấy webcam"
            self.draw_center(msg, video_rect.centery - 8, CYAN if cam_ok else ORANGE, self.hud_tiny_bold, center_x=video_rect.centerx)
            self.draw_center("WASD + SPACE + E", video_rect.centery + 9, MUTED, self.hud_tiny, center_x=video_rect.centerx)
        pygame.draw.rect(self.screen, bcol, video_rect, 1)

        # Bang theo doi hai tay doc lap gon ben phai khung anh: TAY TRAI & TAY PHAI
        panel_x = video_rect.right + 6
        panel_w = card.right - panel_x - 6

        # 1. LEFT HAND
        l_box = pygame.Rect(panel_x, video_rect.y, panel_w, 58)
        pygame.draw.rect(self.screen, (12, 24, 46) if left_found else (9, 13, 24), l_box, border_radius=6)
        pygame.draw.rect(self.screen, CYAN if left_found else (48, 62, 88), l_box, 1, border_radius=6)
        self.draw_text("TAY TRÁI:", l_box.x + 6, l_box.y + 3, CYAN if left_found else MUTED, self.hud_tiny_bold)
        self.draw_text("OK" if left_found else "OFF", l_box.right - 30, l_box.y + 3, GREEN if left_found else RED, self.hud_tiny_bold)
        self.draw_text_fit(
            f"{left_fingers}F • {left_gest_lbl}",
            l_box.x + 6,
            l_box.y + 21,
            l_box.width - 12,
            YELLOW if left_found else MUTED,
            self.hud_tiny,
        )
        self.draw_text_fit(
            left_act_lbl,
            l_box.x + 6,
            l_box.y + 39,
            l_box.width - 12,
            GREEN if left_act_on else (CYAN if left_found else MUTED),
            self.hud_tiny_bold,
        )

        # 2. RIGHT HAND
        r_box = pygame.Rect(panel_x, video_rect.y + 62, panel_w, 58)
        pygame.draw.rect(
            self.screen,
            (12, 30, 38) if right_fire else ((12, 22, 44) if right_found else (9, 13, 24)),
            r_box,
            border_radius=6,
        )
        pygame.draw.rect(
            self.screen,
            GREEN if right_fire else (BLUE if right_found else (48, 62, 88)),
            r_box,
            1,
            border_radius=6,
        )
        self.draw_text("TAY PHẢI:", r_box.x + 6, r_box.y + 3, GREEN if right_fire else (BLUE if right_found else MUTED), self.hud_tiny_bold)
        self.draw_text("OK" if right_found else "OFF", r_box.right - 30, r_box.y + 3, GREEN if right_found else RED, self.hud_tiny_bold)
        self.draw_text_fit(
            f"{right_fingers}F • {right_gest_lbl}",
            r_box.x + 6,
            r_box.y + 21,
            r_box.width - 12,
            YELLOW if right_found else MUTED,
            self.hud_tiny,
        )
        self.draw_text_fit(
            right_act_lbl,
            r_box.x + 6,
            r_box.y + 39,
            r_box.width - 12,
            GREEN if right_fire else (ORANGE if right_found else MUTED),
            self.hud_tiny_bold,
        )

        # Dong trang thai duoi cung
        light_txt = "+Sáng" if boosted else "Sáng OK"
        self.draw_text_fit(
            f"Trái: 1F đi / 2F cứu / 5F nhặt • Phải: 5F bắn ({light_txt})",
            card.x + 8,
            video_rect.bottom + 2,
            card.width - 16,
            MUTED,
            self.hud_tiny,
        )

        # Cac goc bracket Sci-Fi phat sang
        for bx, by, sx, sy in (
            (card.left + 2, card.top + 2, 1, 1),
            (card.right - 3, card.top + 2, -1, 1),
            (card.left + 2, card.bottom - 3, 1, -1),
            (card.right - 3, card.bottom - 3, -1, -1),
        ):
            pygame.draw.line(self.screen, WHITE, (bx, by), (bx + sx * 9, by), 2)
            pygame.draw.line(self.screen, WHITE, (bx, by), (bx, by + sy * 9), 2)

    def draw_playing(self, state, hand_ctrl, mouse_pos=None):
        mp = mouse_pos or (-1, -1)
        smap = state.station_map

        # KHU VUC 1 (BEN TRAI ~81.5% = 1108px): Man hinh gameplay chinh
        self._draw_world_in_viewport(state)

        # KHU VUC 2 (BEN PHAI ~18.5% = 252px): Bang phu duy nhat co 4 tab (hoac Bang chon ky nang Man 6)
        self._draw_right_sidebar(state, mp)

        # Webcam gon o goc duoi ben phai man hinh chinh (khong che nhan vat hay ky nang)
        if not state.scanner_open:
            cam_rect = state.get_webcam_rect()
            if cam_rect is not None:
                self._draw_webcam_preview(cam_rect, state, hand_ctrl)

        # Banner thong bao & Goi y tuong tac can giua man hinh chinh
        hud_cx = PLAY_VIEWPORT.centerx
        if state.banner_timer > 0 and state.banner_text:
            max_bw = min(PLAY_VIEWPORT.width - 40, 720)
            btxt = state.banner_text
            if self.small_bold.size(btxt)[0] > max_bw - 24:
                while len(btxt) > 12 and self.small_bold.size(btxt + "...")[0] > max_bw - 24:
                    btxt = btxt[:-1]
                btxt += "..."
            bw = min(max_bw, max(280, self.small_bold.size(btxt)[0] + 28))
            bx = hud_cx - bw // 2
            box = pygame.Rect(bx, 18, bw, 32)
            pygame.draw.rect(self.screen, (10, 18, 36), box, border_radius=8)
            pygame.draw.rect(self.screen, state.banner_color, box, 2, border_radius=8)
            self.draw_center(btxt, box.centery, state.banner_color, self.small_bold, center_x=box.centerx)

        if state.nearby_prompt and not state.scanner_open:
            pw = min(520, max(240, self.tiny_bold.size(state.nearby_prompt)[0] + 24))
            pbox = pygame.Rect(hud_cx - pw // 2, PLAY_VIEWPORT.bottom - 134, pw, 28)
            pygame.draw.rect(self.screen, (12, 24, 48), pbox, border_radius=8)
            pygame.draw.rect(self.screen, GOLD, pbox, 2, border_radius=8)
            self.draw_text_fit(state.nearby_prompt, pbox.x + 12, pbox.y + 6, pbox.width - 24, GOLD, self.tiny_bold)

        # Thanh HP va Thanh Ky Nang can giua phia duoi man hinh chinh (khong tao bang noi phu nao khac)
        self._draw_bottom_hp_and_skills(state, now=pygame.time.get_ticks(), center_x=hud_cx)
        self._draw_active_buffs_hud(state)
        if smap is not None and smap.id == 6:
            self._draw_training_hud(state, mp)
        if getattr(state, "finisher_cutscene", None) is not None:
            self._draw_finisher_overlay(state)
        self._draw_anime_dialogue_box(state)

        # Modal AI Scanner khi mo
        if state.scanner_open:
            self._draw_scanner_overlay(state, hand_ctrl, mp)

    def _draw_bottom_hp_and_skills(self, state, now, center_x):
        """Thanh HP co animation mat/hoi mau nam ngay phia tren thanh ky nang, can giua khu vuc gameplay."""
        # A. Thanh HP can giua phia tren thanh ky nang
        hp_w = 340
        hp_h = 24
        hp_x = int(center_x - hp_w // 2)
        hp_y = PLAY_VIEWPORT.bottom - 94
        hp_bg = pygame.Rect(hp_x - 36, hp_y - 4, hp_w + 46, hp_h + 8)
        pygame.draw.rect(self.screen, (10, 16, 30), hp_bg, border_radius=10)
        pygame.draw.rect(self.screen, (60, 180, 255), hp_bg, 1, border_radius=10)

        self.draw_icon("hud_hp", (hp_x - 16, hp_y + hp_h // 2), max_size=20, fallback_color=RED)

        if abs(self._smooth_hp - float(state.player_hp)) > 0.2:
            self._smooth_hp += (float(state.player_hp) - self._smooth_hp) * 0.16
        else:
            self._smooth_hp = float(state.player_hp)

        max_hp = max(1.0, float(state.player_max_hp))
        cur_hp = max(0.0, float(state.player_hp))
        ratio = cur_hp / max_hp
        hp_col = GREEN if ratio > 0.50 else (GOLD if ratio > 0.25 else RED)
        trail_col = (255, 195, 110) if self._smooth_hp > cur_hp else (120, 255, 190)

        pygame.draw.rect(self.screen, (18, 24, 42), (hp_x, hp_y, hp_w, hp_h), border_radius=6)
        trail_w = int(hp_w * max(0.0, min(1.0, self._smooth_hp / max_hp)))
        if trail_w > 0:
            pygame.draw.rect(self.screen, trail_col, (hp_x, hp_y, trail_w, hp_h), border_radius=6)
        fill_w = int(hp_w * max(0.0, min(1.0, ratio)))
        if fill_w > 0:
            pygame.draw.rect(self.screen, hp_col, (hp_x, hp_y, fill_w, hp_h), border_radius=6)
        low_hp = ratio <= 0.30
        rim_col = (255, 70, 90) if (low_hp and (now // 180) % 2 == 0) else CYAN
        pygame.draw.rect(self.screen, rim_col, (hp_x, hp_y, hp_w, hp_h), 2 if low_hp else 1, border_radius=6)
        self.draw_center(f"HP  {int(state.player_hp)} / {int(state.player_max_hp)}", hp_y + hp_h // 2, WHITE, self.tiny_bold, center_x=hp_x + hp_w // 2)

        # B. Thanh ky nang can giua ngay duoi thanh HP
        self._draw_skill_bar(state, now=now, center_x=center_x)

    def _draw_compact_mediapipe_hud(self, state):
        """Khung trang thai MediaPipe thu gon o goc duoi trai (khong che nhan vat va thanh ky nang)."""
        box = pygame.Rect(12, HEIGHT - 84, 244, 72)
        pygame.draw.rect(self.screen, (10, 16, 30), box, border_radius=10)
        pygame.draw.rect(self.screen, (60, 150, 255), box, 1, border_radius=10)
        l_st = state.leftHandState or {}
        r_st = state.rightHandState or {}
        tel = getattr(state, "hand_telemetry", None) or {}
        l_det = bool(l_st.get("detected", False))
        r_det = bool(r_st.get("detected", False))
        mode_tag = "AI AUTO" if getattr(state, "play_mode", "player") == "ai" else "MEDIAPIPE"
        self.draw_text(f"{mode_tag} • [B] Bảng phụ", box.x + 10, box.y + 6, CYAN, self.hud_tiny_bold)
        self.draw_text(
            f"L: {'OK' if l_det else '--'}  |  R: {'OK' if r_det else '--'}",
            box.x + 10,
            box.y + 24,
            GREEN if (l_det or r_det) else MUTED,
            self.hud_tiny_bold,
        )
        det_sid = int(tel.get("detected_skill_id", 0))
        det_sname = tel.get("detected_skill_name", "Không có")
        det_status = str(tel.get("skill_detect_status", "WAITING"))
        now_hud = pygame.time.get_ticks()
        if det_sid > 0 and state.skill_cooldowns.get(det_sid, 0) > now_hud and det_status != "ACTIVATED":
            det_status = "COOLDOWN"
        st_col = {"WAITING": MUTED, "DETECTING": GOLD, "ACTIVATED": GREEN, "COOLDOWN": ORANGE}.get(det_status, MUTED)
        self.draw_text_fit(f"SKILL: {det_sname}", box.x + 10, box.y + 40, 224, CYAN if det_sid > 0 else WHITE, self.hud_tiny)
        self.draw_text(f"STATUS: {det_status}", box.x + 10, box.y + 55, st_col, self.hud_tiny_bold)

    def _draw_skill_bar(self, state, now, center_x=None):
        sk_y = PLAY_VIEWPORT.bottom - 60
        max_sid = 7 if (hasattr(state, "is_special_skill_allowed") and state.is_special_skill_allowed(4)) else 3
        shared_ms = getattr(state, "special_lock_remaining_ms", 0)
        step_x = 64 if max_sid == 7 else 82
        box_w = 58 if max_sid == 7 else 76
        total_w = (max_sid - 1) * step_x + box_w
        cx = PLAY_VIEWPORT.centerx if center_x is None else center_x
        sk_x0 = int(cx - total_w // 2)
        for sid in range(1, max_sid + 1):
            cfg = SKILL_CONFIG[sid]
            box = pygame.Rect(sk_x0 + (sid - 1) * step_x, sk_y, box_w, 50)
            rem_ms = max(0, state.skill_cooldowns.get(sid, 0) - now)
            shared_blocked = sid in (4, 5, 6, 7) and shared_ms > 0 and rem_ms <= shared_ms
            ready = (rem_ms == 0) and not shared_blocked
            is_spec = sid in (4, 5, 6, 7)
            ex_cur = getattr(state, "active_skill_exec", None)
            is_casting = ex_cur is not None and ex_cur.get("skill_id") == sid and ex_cur.get("elapsed_ms", 999) < 480
            bg_col = (24, 18, 48) if (is_spec and ready) else ((14, 24, 46) if ready else (10, 14, 26))
            pygame.draw.rect(self.screen, bg_col, box, border_radius=8)
            if not ready:
                total_cd = float(cfg.get("cooldown_ms", 3000)) if not shared_blocked else 3000.0
                active_cd = float(shared_ms if shared_blocked else rem_ms)
                cd_ratio = max(0.0, min(1.0, active_cd / max(1.0, total_cd)))
                cd_h = max(2, int((box.height - 4) * cd_ratio))
                self._cd_overlay.fill((0, 0, 0, 0))
                self._cd_overlay.fill((8, 12, 24, 165) if not shared_blocked else (42, 32, 8, 130), (0, 0, box.width - 4, cd_h))
                self.screen.blit(self._cd_overlay, (box.x + 2, box.bottom - 2 - cd_h), area=(0, 0, box.width - 4, cd_h))
            b_col = WHITE if is_casting else ((PURPLE if is_spec else CYAN) if ready else (YELLOW if shared_blocked else MUTED))
            pygame.draw.rect(self.screen, b_col, box, 2 if (ready or is_casting) else 1, border_radius=8)
            self.draw_icon(f"skill_icon_{sid}", (box.x + 17, box.centery), max_size=26 if max_sid == 7 else 32, fallback_color=CYAN)
            tx_lbl = box.x + (31 if max_sid == 7 else 42)
            self.draw_text(f"[{sid}]", tx_lbl, box.y + 6, GOLD, self.hud_tiny_bold)
            if ready:
                self.draw_text("OK" if max_sid == 7 else "SẴN", tx_lbl, box.y + 26, GREEN, self.hud_tiny_bold)
            elif shared_blocked:
                self.draw_text(f"{(shared_ms + 999) // 1000}s", tx_lbl, box.y + 26, YELLOW, self.hud_tiny_bold)
            else:
                self.draw_text(f"{(rem_ms + 999) // 1000}s", tx_lbl, box.y + 26, ORANGE, self.hud_tiny_bold)

    def _draw_anime_dialogue_box(self, state):
        boss_dlg = getattr(state, "boss_dialogue_active", None)
        dlg = boss_dlg or getattr(state, "active_dialogue", None)
        if not dlg or state.scanner_open:
            return
        if boss_dlg is not None:
            self._vp_overlay.fill((6, 8, 22, 165 if state.battle_state == "BOSS_INTRO_DIALOGUE" else 105))
            self.screen.blit(self._vp_overlay, PLAY_VIEWPORT.topleft)
            # Hieu ung dien anh BOSS APPROACHING khi Boss xuat hien
            if state.battle_state == "BOSS_INTRO_DIALOGUE" and state.active_boss is not None:
                b_cur = state.active_boss
                cx_i = PLAY_VIEWPORT.centerx
                top_strip = pygame.Rect(PLAY_VIEWPORT.x, PLAY_VIEWPORT.y + 52, PLAY_VIEWPORT.width, 46)
                pygame.draw.rect(self.screen, (90, 10, 22), top_strip)
                pygame.draw.line(self.screen, RED, (top_strip.left, top_strip.top), (top_strip.right, top_strip.top), 3)
                pygame.draw.line(self.screen, RED, (top_strip.left, top_strip.bottom), (top_strip.right, top_strip.bottom), 3)
                self.draw_center("⚠  BOSS APPROACHING  ⚠", top_strip.centery, GOLD, self.big_font, center_x=cx_i)
                # Hinh anh Boss lon o giua + Ten & Danh hieu
                aura_i = self._get_aura(135, b_cur["color"], 150)
                self.screen.blit(aura_i, aura_i.get_rect(center=(cx_i, PLAY_VIEWPORT.centery - 60)), special_flags=pygame.BLEND_RGB_ADD)
                self.draw_icon(dlg["portrait"], (cx_i, PLAY_VIEWPORT.centery - 60), max_size=210, fallback_color=b_cur["color"])
                self.draw_center(b_cur["name"], PLAY_VIEWPORT.centery + 66, b_cur["color"], self.big_font, center_x=cx_i)
                self.draw_center(b_cur.get("vn_name", ""), PLAY_VIEWPORT.centery + 98, WHITE, self.font, center_x=cx_i)
        box = pygame.Rect(PLAY_VIEWPORT.x + 24, PLAY_VIEWPORT.bottom - 254, PLAY_VIEWPORT.width - 48, 94)
        card = pygame.Surface((box.width, box.height), pygame.SRCALPHA)
        pygame.draw.rect(card, (10, 14, 30, 236), (0, 0, box.width, box.height), border_radius=12)
        self.screen.blit(card, box.topleft)
        pygame.draw.rect(self.screen, dlg["color"], box, 2, border_radius=12)
        if boss_dlg is not None:
            self.draw_text("[SPACE / CLICK] TIẾP TỤC", box.right - 168, box.bottom - 20, GOLD, self.hud_tiny_bold)

        pbox = pygame.Rect(box.x + 10, box.y + 8, 72, 72)
        pygame.draw.rect(self.screen, (16, 24, 46), pbox, border_radius=8)
        pygame.draw.rect(self.screen, dlg["color"], pbox, 2, border_radius=8)
        self.draw_icon(dlg["portrait"], pbox.center, max_size=62, fallback_color=dlg["color"])

        tx = pbox.right + 14
        tw = box.right - tx - 14
        self.draw_text(dlg["speaker"], tx, box.y + 8, dlg["color"], self.small_bold)

        shown = dlg["text"][: max(0, int(dlg["chars"]))]
        words = shown.split(" ")
        lines = []
        cur = ""
        for w in words:
            cand = f"{cur} {w}".strip()
            if self.small_font.size(cand)[0] <= tw:
                cur = cand
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        ly = box.y + 30
        for ln in lines[:3]:
            self.draw_text(ln, tx, ly, WHITE, self.small_font)
            ly += 18

    def _draw_active_buffs_hud(self, state):
        bx = PLAY_VIEWPORT.x + 14
        by = 56
        for attr, lbl, col in (
            ("buff_damage_ms", "ATK +50%", RED),
            ("buff_shield_ms", "DEF -50%", BLUE),
            ("buff_speed_ms", "SPD +40%", YELLOW),
        ):
            rem = getattr(state, attr, 0)
            if rem > 0:
                pill = pygame.Rect(bx, by, 108, 22)
                pygame.draw.rect(self.screen, (14, 22, 42), pill, border_radius=6)
                pygame.draw.rect(self.screen, col, pill, 1, border_radius=6)
                self.draw_center(f"{lbl} ({(rem + 999)//1000}s)", pill.centery, col, self.hud_tiny_bold, center_x=pill.centerx)
                bx += 114

    def _draw_training_right_panel(self, state, mouse_pos=None):
        mp = mouse_pos or (-1, -1)
        rx = RIGHT_PANEL_RECT.x + 10
        now = pygame.time.get_ticks()
        sel_id = int(getattr(state, "training_selected_skill", 0))
        cd_on = bool(getattr(state, "training_cooldown_enabled", False))

        self.draw_text("CHỌN KỸ NĂNG (MÀN 6)", rx, 10, CYAN, self.small_bold)
        self.draw_text("Click icon để chọn • USE SKILL", rx, 28, GOLD, self.hud_tiny)

        # 1. Luoi 8 ky nang (0: Plasma, 1-3: Thuong, 4-7: Dac biet 1-4)
        short_lbls = {
            0: "PLASMA", 1: "KN 1", 2: "KN 2", 3: "KN 3",
            4: "ĐB 1", 5: "ĐB 2", 6: "ĐB 3", 7: "ĐB 4",
        }
        for sid, rect in TRAIN_SKILL_RECTS.items():
            is_sel = (sid == sel_id)
            hovered = rect.collidepoint(mp)
            is_spec = sid >= 4
            rem_ms = max(0, state.skill_cooldowns.get(sid, 0) - now) if (cd_on and sid > 0) else 0
            bg = (28, 22, 60) if is_sel else ((20, 32, 58) if hovered else (12, 18, 34))
            pygame.draw.rect(self.screen, bg, rect, border_radius=8)
            bcol = GOLD if is_sel else (WHITE if hovered else (PURPLE if is_spec else CYAN))
            pygame.draw.rect(self.screen, bcol, rect, 2 if is_sel else 1, border_radius=8)
            icon_key = "fx_plasma" if sid == 0 else ("skill_icon_8" if sid == 7 else f"skill_icon_{sid}")
            self.draw_icon(icon_key, (rect.centerx, rect.y + 20), max_size=24, fallback_color=CYAN if not is_spec else PURPLE)
            self.draw_center(short_lbls[sid], rect.bottom - 12, GOLD if is_sel else WHITE, self.hud_tiny_bold, center_x=rect.centerx)
            if rem_ms > 0:
                self.draw_text(f"{(rem_ms + 999)//1000}s", rect.x + 4, rect.y + 3, ORANGE, self.hud_tiny_bold)

        # 2. Hop thong tin chi tiet ky nang dang chon
        meta = TRAINING_SKILL_META.get(sel_id, TRAINING_SKILL_META[0])
        info_box = pygame.Rect(rx, 176, 232, 134)
        pygame.draw.rect(self.screen, PANEL, info_box, border_radius=8)
        pygame.draw.rect(self.screen, CYAN, info_box, 1, border_radius=8)
        self.draw_text_fit(meta["name"], info_box.x + 10, info_box.y + 8, 232, GOLD, self.small_bold)
        self.draw_text(f"Loại: {meta['cat']} • ĐANG CHỌN", info_box.x + 10, info_box.y + 30, CYAN, self.hud_tiny_bold)
        self.draw_text_fit(meta["desc"], info_box.x + 10, info_box.y + 48, 232, WHITE, self.hud_tiny)
        self.draw_text(f"Sát thương: {meta['dmg']}", info_box.x + 10, info_box.y + 72, GREEN, self.hud_tiny_bold)
        self.draw_text(f"Phạm vi: {meta['range']}", info_box.x + 10, info_box.y + 90, BLUE, self.hud_tiny_bold)
        if sel_id > 0:
            cd_txt = f"{SKILL_CONFIG[sel_id]['cooldown_ms'] // 1000}s" if cd_on else "TẮT (0s)"
        else:
            cd_txt = "Liên tục"
        self.draw_text(f"Hồi chiêu: {cd_txt}", info_box.x + 10, info_box.y + 108, ORANGE if cd_on else GREEN, self.hud_tiny_bold)

        # 3. Nut USE SKILL
        self.draw_button(TRAIN_USE_SKILL_BUTTON, "USE SKILL (THI TRIỂN)", hovered=TRAIN_USE_SKILL_BUTTON.collidepoint(mp), accent=GREEN)

        # 4. Cac tuy chon che do kiem tra & tao muc tieu
        res_on = bool(getattr(state, "training_resource_limit", False))
        god_on = bool(getattr(state, "training_god_mode", True))
        aoe_on = bool(getattr(state, "training_show_aoe", True))
        self.draw_button(TRAIN_TOGGLE_CD_BUTTON, f"Hồi chiêu: {'BẬT' if cd_on else 'TẮT'}", hovered=TRAIN_TOGGLE_CD_BUTTON.collidepoint(mp), accent=ORANGE if cd_on else CYAN)
        self.draw_button(TRAIN_TOGGLE_RES_BUTTON, f"TN: {'GIỚI HẠN' if res_on else 'VÔ HẠN'}", hovered=TRAIN_TOGGLE_RES_BUTTON.collidepoint(mp), accent=PURPLE if res_on else CYAN)
        self.draw_button(TRAIN_TOGGLE_GOD_BUTTON, f"Bất tử: {'BẬT' if god_on else 'TẮT'}", hovered=TRAIN_TOGGLE_GOD_BUTTON.collidepoint(mp), accent=GREEN if god_on else RED)
        self.draw_button(TRAIN_TOGGLE_AOE_BUTTON, f"Vùng AoE: {'BẬT' if aoe_on else 'TẮT'}", hovered=TRAIN_TOGGLE_AOE_BUTTON.collidepoint(mp), accent=CYAN if aoe_on else MUTED)
        self.draw_button(TRAIN_SPAWN_ALIEN_BUTTON, "+ Tạo Alien", hovered=TRAIN_SPAWN_ALIEN_BUTTON.collidepoint(mp), accent=ORANGE)
        self.draw_button(TRAIN_SPAWN_BOSS_BUTTON, "+ Tạo Boss", hovered=TRAIN_SPAWN_BOSS_BUTTON.collidepoint(mp), accent=PURPLE)
        self.draw_button(TRAIN_RESPAWN_BUTTON, "Hồi sinh MT", hovered=TRAIN_RESPAWN_BUTTON.collidepoint(mp), accent=GREEN)
        self.draw_button(TRAIN_CLEAR_TARGETS_BUTTON, "Xóa mục tiêu", hovered=TRAIN_CLEAR_TARGETS_BUTTON.collidepoint(mp), accent=RED)
        self.draw_button(TRAIN_RESET_ROOM_BUTTON, "RESET PHÒNG HUẤN LUYỆN", hovered=TRAIN_RESET_ROOM_BUTTON.collidepoint(mp), accent=GOLD)

        orb_cur = getattr(state, "orbital_strike", None)
        locked_lbl = f"Đang khóa: {orb_cur.get('target_name', 'ALIEN')}" if orb_cur is not None else "Chưa khóa mục tiêu"
        self.draw_text_fit(locked_lbl, rx, 584, 252, RED if orb_cur is not None else MUTED, self.hud_tiny_bold)
        self.draw_text(f"Mục tiêu: {len(state.enemies)} Alien | Boss: {'Có' if (state.active_boss and state.active_boss['hp'] > 0) else 'Không'}", rx, 604, WHITE, self.hud_tiny)

    def _draw_training_hud(self, state, mp):
        self.draw_button(TRAIN_RESET_HP_BUTTON, "ĐẶT LẠI HP [R]", hovered=TRAIN_RESET_HP_BUTTON.collidepoint(mp), accent=GREEN)
        self.draw_button(TRAIN_RESET_CD_BUTTON, "ĐẶT LẠI HỒI CHIÊU", hovered=TRAIN_RESET_CD_BUTTON.collidepoint(mp), accent=CYAN)
        seal_box = pygame.Rect(PLAY_VIEWPORT.right - 252, 58, 240, 62)
        pygame.draw.rect(self.screen, (10, 18, 36), seal_box, border_radius=10)
        pygame.draw.rect(self.screen, CYAN, seal_box, 2, border_radius=10)
        self.draw_text("PHÒNG HUẤN LUYỆN AEGIS", seal_box.x + 10, seal_box.y + 8, GOLD, self.hud_tiny_bold)
        self.draw_text("Chọn kỹ năng bên phải & USE SKILL", seal_box.x + 10, seal_box.y + 30, CYAN, self.hud_tiny)

        # Hien thi diem muc tieu & vung anh huong (AoE) trong PLAY_VIEWPORT
        ox = int(PLAY_VIEWPORT.x - state.cam_x)
        oy = int(PLAY_VIEWPORT.y - state.cam_y)
        tpos = getattr(state, "training_target_pos", None)
        sel_id = int(getattr(state, "training_selected_skill", 0))
        if tpos is not None:
            tx_s, ty_s = int(tpos[0] + ox), int(tpos[1] + oy)
            if PLAY_VIEWPORT.collidepoint((tx_s, ty_s)):
                pygame.draw.circle(self.screen, GOLD, (tx_s, ty_s), 16, 2)
                pygame.draw.line(self.screen, GOLD, (tx_s - 22, ty_s), (tx_s + 22, ty_s), 1)
                pygame.draw.line(self.screen, GOLD, (tx_s, ty_s - 22), (tx_s, ty_s + 22), 1)
                self.draw_center("TARGET", ty_s - 24, GOLD, self.hud_tiny_bold, center_x=tx_s)
        if getattr(state, "training_show_aoe", True):
            aoe_r = {6: 440, 7: 520}.get(sel_id, 0)
            if aoe_r > 0:
                ax_s, ay_s = int(state.player.centerx + ox), int(state.player.centery + oy)
                self.screen.set_clip(PLAY_VIEWPORT)
                pygame.draw.circle(self.screen, RED if sel_id == 6 else CYAN, (ax_s, ay_s), aoe_r, 1)
                self.screen.set_clip(None)

    def _draw_finisher_overlay(self, state):
        fc = state.finisher_cutscene
        if not fc:
            return
        st = fc["stage"]
        bid = fc["boss_id"]
        el = float(fc.get("elapsed_ms", 0.0))
        ticks = pygame.time.get_ticks()
        self._vp_overlay.fill((18, 8, 42, 165) if bid == "void_emperor" else (8, 12, 32, 155))
        self.screen.blit(self._vp_overlay, PLAY_VIEWPORT.topleft)

        vp = PLAY_VIEWPORT
        cx, cy = vp.centerx, vp.centery
        hy = vp.y + int(vp.height * 0.34)  # Duong chan troi 3D

        # Luoi san phoi canh 3D + tia toc do Anime tu diem tu
        for k in range(-6, 7):
            bx = cx + k * 95
            pygame.draw.line(self.screen, (45, 75, 130) if bid != "void_emperor" else (95, 55, 165), (cx, hy), (bx, vp.bottom), 1)
        for d_i in range(1, 7):
            u = (d_i / 6.0) ** 1.6
            ly = hy + int((vp.bottom - hy) * u)
            pygame.draw.line(self.screen, (38, 62, 110), (vp.x, ly), (vp.right, ly), 1)

        # Thanh letterbox dien anh tren/duoi
        bar_h = 38
        pygame.draw.rect(self.screen, (4, 6, 12), (vp.x, vp.y, vp.width, bar_h))
        pygame.draw.rect(self.screen, (4, 6, 12), (vp.x, vp.bottom - bar_h, vp.width, bar_h))

        if st == 0:
            dbox = pygame.Rect(vp.x + 60, vp.bottom - 148, vp.width - 120, 96)
            pygame.draw.rect(self.screen, (14, 12, 32), dbox, border_radius=12)
            pygame.draw.rect(self.screen, PURPLE, dbox, 2, border_radius=12)
            self.draw_text("LỜI CUỐI CỦA BOSS:", dbox.x + 18, dbox.y + 12, RED, self.small_bold)
            self.draw_text(f'"{fc["last_words"]}"', dbox.x + 18, dbox.y + 44, GOLD, self.font)
        elif st == 1:
            dbox = pygame.Rect(vp.x + 60, vp.bottom - 148, vp.width - 120, 96)
            pygame.draw.rect(self.screen, (10, 22, 46), dbox, border_radius=12)
            pygame.draw.rect(self.screen, CYAN, dbox, 2, border_radius=12)
            self.draw_text("KAEL – ALIEN HUNTER:", dbox.x + 18, dbox.y + 12, CYAN, self.small_bold)
            self.draw_text(f'"{fc.get("hunter_line", "Kết thúc rồi!")}"', dbox.x + 18, dbox.y + 44, WHITE, self.font)
        elif st == 2:
            # Hieu ung 3D chieu sau Z-depth: vong phoi canh nghieng + tia nang luong tu xa lao toi
            for sp_i in range(14):
                sa = ticks * 0.005 + sp_i * (math.tau / 14.0)
                r1 = 90 + ((ticks * 0.25 + sp_i * 30) % 140)
                r2 = r1 + 85
                pygame.draw.line(self.screen, CYAN if bid != "void_emperor" else PURPLE,
                                 (cx + int(math.cos(sa) * r1), cy + int(math.sin(sa) * r1 * 0.72)),
                                 (cx + int(math.cos(sa) * r2), cy + int(math.sin(sa) * r2 * 0.72)), 2)
            if bid == "shadow_overlord":
                self.draw_center("3 PHÂN THÂN THIÊN LÔI — KẾT LIỄU 3D!", vp.y + 58, CYAN, self.font, center_x=cx)
                # 3 phan than quay theo quy dao elip 3D co chieu sau Z (xa nho, gan lon)
                clone_nodes = []
                for idx in range(1, 4):
                    ang = el * 0.0045 + idx * (math.tau / 3.0)
                    z = math.sin(ang)  # -1 (xa) .. +1 (gan)
                    sc_z = 0.72 + (z + 1.0) * 0.34
                    px_3 = cx + int(math.cos(ang) * 165)
                    py_3 = cy + int(z * 58)
                    clone_nodes.append((z, idx, px_3, py_3, sc_z))
                clone_nodes.sort(key=lambda it: it[0])
                for z, idx, px_3, py_3, sc_z in clone_nodes:
                    g_c = self._get_aura(int(48 * sc_z), CYAN, 125)
                    self.screen.blit(g_c, g_c.get_rect(center=(px_3, py_3)), special_flags=pygame.BLEND_RGB_ADD)
                    self.draw_icon(f"clone_{idx}", (px_3, py_3), max_size=int(92 * sc_z), fallback_color=CYAN)
                    pygame.draw.line(self.screen, CYAN, (px_3, py_3), (cx, cy - 10), max(2, int(5 * sc_z)))
                    pygame.draw.line(self.screen, WHITE, (px_3, py_3), (cx, cy - 10), 1)
            elif bid == "void_emperor":
                self.draw_center("KHAI TRIỂN: VÔ LƯỢNG KHÔNG XỨ 3D!", vp.y + 58, PURPLE, self.font, center_x=cx)
                rot_vg = pygame.transform.rotozoom(self._void_galaxy_surf, (ticks * 0.06) % 360, 0.95)
                tilt_vg = pygame.transform.smoothscale(rot_vg, (rot_vg.get_width(), max(40, int(rot_vg.get_height() * 0.48))))
                self.screen.blit(tilt_vg, tilt_vg.get_rect(center=(cx, cy + 28)), special_flags=pygame.BLEND_RGB_ADD)
                # Cot anh sang doc 3D xuyen tam
                pygame.draw.rect(self.screen, (115, 65, 235), (cx - 26, vp.y + bar_h, 52, vp.height - bar_h * 2))
                pygame.draw.rect(self.screen, (235, 225, 255), (cx - 9, vp.y + bar_h, 18, vp.height - bar_h * 2))
            else:
                self.draw_center("ĐÒN KẾT LIỄU TỐI THƯỢNG!", vp.y + 58, GOLD, self.font, center_x=cx)
                prog_z = min(1.0, (el % 1400) / 1400.0)
                k_sz = int(68 + prog_z * 64)
                self.draw_icon("alien_hunter", (cx - int(90 * (1.0 - prog_z)), cy + 16), max_size=k_sz, fallback_color=CYAN)
                self._draw_tapered_slash(self.screen, cx, cy, -0.45, 260 + int(prog_z * 120), 28, CYAN, WHITE)
        else:
            # Stage 3: Vu no song xung kich 3D nghieng + manh vo bay ve phia camera (Z -> 0)
            u3 = min(1.0, max(0.0, (el - 3800.0) / 1400.0) if bid in ("shadow_overlord", "void_emperor") else max(0.0, (el - 1200.0) / 1200.0))
            ex_col = PURPLE if bid == "void_emperor" else CYAN
            g_core = self._get_aura(int(75 + u3 * 90), ex_col, int(190 * (1.0 - u3 * 0.6)))
            self.screen.blit(g_core, g_core.get_rect(center=(cx, cy)), special_flags=pygame.BLEND_RGB_ADD)
            for r_i in range(3):
                rw = int((110 + r_i * 75) * (0.4 + u3 * 1.1))
                rh = max(16, int(rw * 0.42))
                pygame.draw.ellipse(self.screen, WHITE if r_i == 0 else ex_col, (cx - rw, cy - rh, rw * 2, rh * 2), 3)
            for s_i in range(16):
                sa = s_i * (math.tau / 16.0)
                z_p = max(0.22, 1.2 - u3 * 0.95)
                dist_p = (40 + u3 * 240) / z_p
                px_p = cx + int(math.cos(sa) * dist_p)
                py_p = cy + int(math.sin(sa) * dist_p * 0.65)
                sz_p = max(2, int(4 / z_p))
                pygame.draw.circle(self.screen, GOLD if s_i % 2 == 0 else WHITE, (px_p, py_p), sz_p)
            self.draw_center("BOSS ĐÃ BỊ TIÊU DIỆT!", cy - 24, GREEN, self.big_font, center_x=cx)
            self.draw_center("HOÀN THÀNH CHIẾN DỊCH!" if bid == "void_emperor" else "CHIẾN THẮNG!", cy + 28, GOLD, self.font, center_x=cx)

    def _draw_scanner_overlay(self, state, hand_ctrl, mp):
        self.screen.blit(self._dim_full, (0, 0))

        modal = pygame.Rect(WIDTH // 2 - 470, 82, 940, 560)
        pygame.draw.rect(self.screen, (12, 20, 40), modal, border_radius=16)
        pygame.draw.rect(self.screen, CYAN, modal, 3, border_radius=16)

        self.draw_center("CHẾ ĐỘ AI SCANNER — NHẬN DIỆN VẬT PHẨM NHIỆM VỤ", modal.y + 30, CYAN, self.font)
        self.draw_center(
            "Đưa đồ vật thật vào trước camera -> Kiểm tra kết quả AI -> Nhấn XÁC NHẬN THU THẬP [ENTER]",
            modal.y + 58,
            MUTED,
            self.tiny_font,
        )

        cam_box = pygame.Rect(modal.x + 32, modal.y + 88, 360, 270)
        surf = getattr(hand_ctrl, "webcam_large_surface", None)
        if hand_ctrl.camera_ok and surf is not None:
            self.screen.blit(surf, cam_box.topleft)
        else:
            pygame.draw.rect(self.screen, (16, 22, 38), cam_box)
            self.draw_center("KHÔNG KẾT NỐI ĐƯỢC CAMERA!", cam_box.centery - 12, RED, self.small_bold, center_x=cam_box.centerx)
            self.draw_center("Không tự cấp vật phẩm khi không có camera.", cam_box.centery + 14, ORANGE, self.tiny_font, center_x=cam_box.centerx)
        pygame.draw.rect(self.screen, PURPLE, cam_box, 2)

        info_box = pygame.Rect(cam_box.right + 24, cam_box.y, modal.right - cam_box.right - 56, 270)
        pygame.draw.rect(self.screen, (16, 26, 50), info_box, border_radius=12)
        pygame.draw.rect(self.screen, BLUE, info_box, 2, border_radius=12)

        summary = state.scanner_summary or {}
        ready = bool(summary.get("ready", False))
        cand = summary.get("candidate_item")
        cd_ms = int(summary.get("candidate_cooldown_ms", 0))

        self.draw_text("KẾT QUẢ NHẬN DIỆN AI (EfficientDet-Lite0):", info_box.x + 14, info_box.y + 12, CYAN, self.tiny_bold)
        if not ready:
            self.draw_text("LỖI: Chưa nạp được mô hình AI!", info_box.x + 14, info_box.y + 44, RED, self.small_bold)
            self.draw_text_fit(summary.get("error_reason", ""), info_box.x + 14, info_box.y + 72, info_box.width - 28, ORANGE, self.tiny_font)
        elif cand is not None and cand.get("mission_item"):
            spec = MISSION_ITEMS[cand["mission_item"]]
            self.draw_icon(spec["icon_key"], (info_box.x + 56, info_box.y + 92), max_size=70, fallback_color=spec["color"])
            self.draw_text(spec["name"], info_box.x + 106, info_box.y + 52, spec["color"], self.font)
            self.draw_text(spec["vn_name"], info_box.x + 106, info_box.y + 78, WHITE, self.small_bold)
            self.draw_text(f"Lớp AI: {cand['label']}  |  Độ tin cậy: {int(cand['score'] * 100)}%", info_box.x + 106, info_box.y + 102, GREEN, self.tiny_bold)
            self.draw_text_fit(f"Công dụng: {spec['usage']}", info_box.x + 14, info_box.y + 148, info_box.width - 28, CYAN, self.tiny_font)
            cur_qty = state.inventory.get(cand["mission_item"], 0)
            self.draw_text(f"Số lượng trong kho hiện tại: {cur_qty}", info_box.x + 14, info_box.y + 170, GOLD, self.tiny_bold)
            if cd_ms > 0:
                sec = max(1, (cd_ms + 999) // 1000)
                self.draw_text(f"Đang chờ chống cộng lặp: {sec}s", info_box.x + 14, info_box.y + 196, ORANGE, self.tiny_bold)
            else:
                self.draw_text("HỢP LỆ! Nhấn XÁC NHẬN THU THẬP [ENTER] để cộng vào kho.", info_box.x + 14, info_box.y + 196, GREEN, self.tiny_bold)
        else:
            self.draw_text("CHƯA NHẬN DIỆN ĐƯỢC VẬT PHẨM HỢP LỆ", info_box.x + 14, info_box.y + 56, ORANGE, self.small_bold)
            self.draw_text_fit(summary.get("status_text", "Đưa vật thể vào khung hình camera..."), info_box.x + 14, info_box.y + 88, info_box.width - 28, WHITE, self.tiny_font)
            self.draw_text("Hệ thống chỉ chấp nhận các lớp COCO được hỗ trợ", info_box.x + 14, info_box.y + 118, MUTED, self.tiny_font)
            self.draw_text(
                f"với độ tin cậy >= {int(EASY_MODE_CONFIG['scanner_score_threshold'] * 100)}% — Nhấn THỬ QUÉT LẠI [R] để thử lại.",
                info_box.x + 14,
                info_box.y + 138,
                CYAN,
                self.tiny_font,
            )

        if state.scanner_feedback_timer > 0 and state.scanner_feedback:
            self.draw_text_fit(state.scanner_feedback, info_box.x + 14, info_box.bottom - 30, info_box.width - 28, state.scanner_feedback_color, self.tiny_bold)

        hint_y = cam_box.bottom + 18
        self.draw_text("GỢI Ý ĐỒ VẬT THẬT CHO CÁC VẬT PHẨM NHIỆM VỤ (COCO):", modal.x + 32, hint_y, GOLD, self.tiny_bold)
        hy = hint_y + 22
        req_items = list(state.station_map.objectives.get("items", {}).keys()) + ["medical_kit"]
        seen = []
        for k in req_items:
            if k not in seen:
                seen.append(k)
        for item_id in seen[:4]:
            spec = MISSION_ITEMS[item_id]
            cur = state.get_item_progress_count(item_id)
            req = state.station_map.objectives.get("items", {}).get(item_id, 0)
            req_s = f" ({cur}/{req})" if req > 0 else f" (Kho: {cur})"
            self.draw_text_fit(f"• {spec['name']}{req_s}: {spec['scan_hint']}", modal.x + 36, hy, 560, WHITE, self.tiny_font)
            hy += 20

        can_confirm = bool(ready and cand is not None and cand.get("mission_item") and cd_ms == 0)
        self.draw_button(SCANNER_CONFIRM_BUTTON, "XÁC NHẬN THU THẬP [ENTER]", active=can_confirm, hovered=SCANNER_CONFIRM_BUTTON.collidepoint(mp), accent=GREEN)
        self.draw_button(SCANNER_RETRY_BUTTON, "THỬ QUÉT LẠI [R]", hovered=SCANNER_RETRY_BUTTON.collidepoint(mp), accent=CYAN)
        self.draw_button(SCANNER_CLOSE_BUTTON, "ĐÓNG [ESC]", hovered=SCANNER_CLOSE_BUTTON.collidepoint(mp), accent=ORANGE)

    # ====================================================================
    # 4. CAC MAN HINH CHINH (HOME, MAP SELECT, CREW, MISSION COMPLETED, VICTORY, GAME OVER)
    # ====================================================================
    def draw_home(self, state, mouse_pos=None):
        mp = mouse_pos or (-1, -1)
        self.draw_center("KẺ SĂN ALIEN", 58, CYAN, self.title_font)
        self.draw_center("DI SẢN HƯ VÔ • TỔ CHỨC AEGIS & TẬP ĐOÀN NOVA", 104, PURPLE, self.font)

        # Nhan vat chinh KAEL dung ben trai + bieu tuong 5 ky nang & 2 Boss moi
        self.draw_icon("alien_hunter_full", (196, 385), max_size=300)
        self.draw_icon("boss_shadow_overlord", (WIDTH // 2 - 360, 210), max_size=120)
        self.draw_icon("alien_hunter", (WIDTH // 2 - 200, 210), max_size=120)
        for sid in range(1, 6):
            self.draw_icon(f"skill_icon_{sid}", (WIDTH // 2 - 105 + (sid - 1) * 52, 210), max_size=44)
        self.draw_icon("boss_void_emperor", (WIDTH // 2 + 280, 210), max_size=126)

        self.draw_button(HOME_PLAY_BUTTON, f"BẮT ĐẦU (MÀN {min(state.unlocked_map, state.selected_map)})", hovered=HOME_PLAY_BUTTON.collidepoint(mp), accent=CYAN)
        self.draw_button(HOME_STAGE_BUTTON, "CHỌN MÀN (6 MÀN)", hovered=HOME_STAGE_BUTTON.collidepoint(mp), accent=BLUE)
        p_active = state.play_mode == "player"
        self.draw_button(HOME_MODE_PLAYER_BTN, f"NGƯỜI CHƠI {'[ĐANG CHỌN]' if p_active else ''}", hovered=HOME_MODE_PLAYER_BTN.collidepoint(mp), accent=GREEN if p_active else MUTED)
        self.draw_button(HOME_MODE_AI_BTN, f"AI TỰ CHƠI {'[ĐANG CHỌN]' if not p_active else ''}", hovered=HOME_MODE_AI_BTN.collidepoint(mp), accent=PURPLE if not p_active else MUTED)
        self.draw_button(HOME_INTRO_BUTTON, "HƯỚNG DẪN", hovered=HOME_INTRO_BUTTON.collidepoint(mp), accent=CYAN)
        self.draw_button(HOME_SETTINGS_BUTTON, "CÀI ĐẶT", hovered=HOME_SETTINGS_BUTTON.collidepoint(mp), accent=BLUE)
        self.draw_button(HOME_ACHIEVEMENTS_BUTTON, "THÀNH TÍCH", hovered=HOME_ACHIEVEMENTS_BUTTON.collidepoint(mp), accent=GOLD)
        self.draw_button(HOME_CREW_BUTTON, f"PHI HÀNH ĐOÀN ({len(state.rescued_crew)}/4)", hovered=HOME_CREW_BUTTON.collidepoint(mp), accent=GOLD)
        self.draw_button(HOME_EXIT_BUTTON, "THOÁT", hovered=HOME_EXIT_BUTTON.collidepoint(mp), accent=RED)

        self.draw_text(f"MÀN MỞ KHÓA: {state.unlocked_map}/6", 24, 18, CYAN, self.small_bold)
        self.draw_text(f"CHẾ ĐỘ: {'NGƯỜI CHƠI' if p_active else 'AI TỰ CHƠI'}", 24, 42, GREEN if p_active else PURPLE, self.small_bold)
        self.draw_text(f"QUÁI DIỆT: {state.total_kills}", 24, 66, WHITE, self.tiny_font)

        story_card = pygame.Rect(WIDTH // 2 - 430, 628, 860, 74)
        pygame.draw.rect(self.screen, (10, 16, 34), story_card, border_radius=10)
        pygame.draw.rect(self.screen, PURPLE, story_card, 2, border_radius=10)
        self.draw_center("CỐT TRUYỆN: DI SẢN HƯ VÔ", story_card.y + 18, GOLD, self.tiny_bold)
        self.draw_center(
            "Tập đoàn NOVA mở cổng không gian giải phóng Nguồn Năng Lượng Hư Vô. Chiến binh KAEL (AEGIS)",
            story_card.y + 40,
            WHITE,
            self.tiny_font,
        )
        self.draw_center(
            "tiến qua 5 chiến trường từ Thành Phố Sụp Đổ đến Vương Quốc Hư Vô để giải mã sự thật và khép lại thảm họa.",
            story_card.y + 58,
            CYAN,
            self.tiny_font,
        )
        self.draw_text("ENTER: Bắt đầu | F11: Toàn màn hình | ESC: Thoát", 24, HEIGHT - 28, MUTED, self.tiny_font)
        if state.banner_timer > 0 and state.banner_text:
            self.draw_center(state.banner_text, HEIGHT - 64, state.banner_color, self.small_bold)

    def draw_map_select(self, state, mouse_pos=None):
        mp = mouse_pos or (-1, -1)
        self.draw_center("CHỌN MÀN CHƠI (6 KHU VỰC)", 68, CYAN, self.big_font)
        self.draw_center("Màn 1: Thành phố • Màn 2: Hành tinh • Màn 3: Pháo đài • Màn 4: Hắc Ảnh • Màn 5: Vương Chủ • Màn 6: Huấn Luyện", 114, MUTED, self.small_font)

        icons = {1: "st_alien_grunt", 2: "st_alien_runner", 3: "st_alien_tank", 4: "boss_shadow_overlord", 5: "boss_void_emperor", 6: "alien_hunter"}
        for mid in (1, 2, 3, 4, 5, 6):
            rect = MAP_BUTTONS[mid]
            meta = MAP_META[mid]
            unlocked = True
            completed = mid in state.completed_maps
            hov = rect.collidepoint(mp) and unlocked

            fill = (24, 42, 78) if hov else ((14, 24, 46) if unlocked else (14, 16, 28))
            border = YELLOW if hov else (GREEN if completed else (meta["accent"] if unlocked else (58, 66, 92)))
            pygame.draw.rect(self.screen, fill, rect, border_radius=14)
            bg_thumb = self.sprites.get_background(f"bg_map{mid}")
            if bg_thumb is not None:
                thumb = pygame.transform.smoothscale(bg_thumb, (rect.width - 14, rect.height - 14))
                thumb.set_alpha(95 if hov else 68)
                self.screen.blit(thumb, (rect.x + 7, rect.y + 7))
            pygame.draw.rect(self.screen, border, rect, 3 if unlocked else 2, border_radius=14)

            self.draw_center(f"MÀN {mid}", rect.y + 24, WHITE if unlocked else MUTED, self.font, center_x=rect.centerx)
            self.draw_center(meta["vn_name"], rect.y + 50, meta["accent"] if unlocked else MUTED, self.small_bold, center_x=rect.centerx)
            self.draw_icon(icons[mid], (rect.centerx, rect.y + 114), max_size=82, fallback_color=meta["accent"])
            self.draw_center(meta["summary"], rect.y + 174, CYAN if unlocked else MUTED, self.tiny_font, center_x=rect.centerx)

            st_txt = "[HOÀN THÀNH] CHƠI LẠI" if completed else ("SẴN SÀNG" if unlocked else f"KHÓA (QUA MÀN {mid - 1})")
            st_col = GREEN if completed else (GOLD if unlocked else RED)
            self.draw_center(st_txt, rect.bottom - 24, st_col, self.small_bold, center_x=rect.centerx)

        self.draw_button(BACK_BUTTON, "QUAY LẠI", hovered=BACK_BUTTON.collidepoint(mp))
        if state.banner_timer > 0 and state.banner_text:
            self.draw_center(state.banner_text, HEIGHT - 54, state.banner_color, self.small_bold)

    def draw_settings(self, state, mouse_pos=None):
        mp = mouse_pos or (-1, -1)
        self.draw_center("CÀI ĐẶT HỆ THỐNG", 90, CYAN, self.big_font)
        if state.audio is not None:
            m_txt = "ÂM THANH: TẮT" if state.audio.muted else f"ÂM THANH: {int(round(state.audio.volume * 100))}%"
            self.draw_button(AUDIO_MUTE_BUTTON, m_txt, hovered=AUDIO_MUTE_BUTTON.collidepoint(mp))
            self.draw_button(AUDIO_VOL_DOWN_BUTTON, "-", hovered=AUDIO_VOL_DOWN_BUTTON.collidepoint(mp))
            self.draw_button(AUDIO_VOL_UP_BUTTON, "+", hovered=AUDIO_VOL_UP_BUTTON.collidepoint(mp))
        self.draw_button(LOW_FX_BUTTON, "GIẢM HIỆU ỨNG [F9]: BẬT" if state.low_fx_mode else "GIẢM HIỆU ỨNG [F9]: TẮT", hovered=LOW_FX_BUTTON.collidepoint(mp), accent=PURPLE)
        self.draw_center("Nhấn [F11] để bật/tắt Toàn màn hình • [V] để đổi góc Webcam • [F9] để tối ưu FPS", 320, WHITE, self.font)
        self.draw_button(BACK_BUTTON, "QUAY LẠI", hovered=BACK_BUTTON.collidepoint(mp))

    def draw_achievements(self, state, mouse_pos=None):
        mp = mouse_pos or (-1, -1)
        self.draw_center("THÀNH TÍCH CHIẾN DỊCH", 84, GOLD, self.big_font)
        self.draw_center(f"Tổng quái tiêu diệt: {state.total_kills}  |  Màn hoàn thành: {len(state.completed_maps)}/5  |  Phi hành đoàn: {len(state.rescued_crew)}/4", 142, CYAN, self.font)
        y = 200
        for mid in range(1, 6):
            rec = state.level_records.get(mid, {})
            done = mid in state.completed_maps
            txt = f"MÀN {mid} ({MAP_META[mid]['vn_name']}): {'HOÀN THÀNH' if done else 'CHƯA HOÀN THÀNH'} — Quái: {rec.get('kills', 0)}"
            self.draw_center(txt, y, GREEN if done else MUTED, self.small_bold)
            y += 46
        self.draw_button(BACK_BUTTON, "QUAY LẠI", hovered=BACK_BUTTON.collidepoint(mp))

    def draw_crew_status(self, state, mouse_pos=None):
        mp = mouse_pos or (-1, -1)
        self.draw_center("PHI HÀNH ĐOÀN & KHO VẬT PHẨM NHIỆM VỤ", 64, CYAN, self.big_font)

        self.draw_text("ĐỘI PHI HÀNH ĐOÀN HỖ TRỢ (LƯU QUA CÁC MÀN):", 74, 114, GOLD, self.small_bold)
        cw = 292
        for i, cid in enumerate(CREW_ORDER):
            spec = CREW_SPECS[cid]
            rescued = cid in state.rescued_crew
            card = pygame.Rect(74 + i * (cw + 14), 144, cw, 224)
            pygame.draw.rect(self.screen, (14, 24, 48) if rescued else (14, 16, 30), card, border_radius=12)
            pygame.draw.rect(self.screen, GOLD if rescued else (60, 68, 92), card, 2, border_radius=12)
            self.draw_icon(spec["icon_key"], (card.centerx, card.y + 62), max_size=90, fallback_color=spec["color"])
            self.draw_center(spec["name"], card.y + 122, spec["color"] if rescued else MUTED, self.small_bold, center_x=card.centerx)
            self.draw_center(spec["role"], card.y + 144, WHITE if rescued else MUTED, self.tiny_font, center_x=card.centerx)
            st = "ĐÃ GIẢI CỨU" if rescued else f"Mắc kẹt: Map {spec['home_map']}"
            self.draw_center(st, card.y + 168, GREEN if rescued else ORANGE, self.tiny_bold, center_x=card.centerx)
            self.draw_text_fit(spec["ability_desc"], card.x + 12, card.y + 194, card.width - 24, MUTED, self.tiny_font)

        self.draw_text("KHO ĐỒ 7 VẬT PHẨM NHIỆM VỤ:", 74, 396, PURPLE, self.small_bold)
        iw = 166
        for i, item_id in enumerate(MISSION_ITEM_ORDER):
            spec = MISSION_ITEMS[item_id]
            qty = state.inventory.get(item_id, 0)
            card = pygame.Rect(74 + i * (iw + 8), 426, iw, 182)
            pygame.draw.rect(self.screen, (14, 22, 44), card, border_radius=10)
            pygame.draw.rect(self.screen, spec["color"] if qty > 0 else (56, 66, 88), card, 2, border_radius=10)
            self.draw_icon(spec["icon_key"], (card.centerx, card.y + 52), max_size=62, fallback_color=spec["color"])
            self.draw_center(spec["name"].split()[0], card.y + 98, spec["color"], self.tiny_bold, center_x=card.centerx)
            self.draw_center(f"Số lượng: {qty}", card.y + 122, WHITE if qty > 0 else MUTED, self.small_bold, center_x=card.centerx)
            self.draw_center(spec["vn_name"][:18], card.y + 150, MUTED, self.tiny_font, center_x=card.centerx)

        self.draw_button(BACK_BUTTON, "QUAY LẠI", hovered=BACK_BUTTON.collidepoint(mp))

    def draw_mission_completed(self, state, mouse_pos=None):
        mp = mouse_pos or (-1, -1)
        self.screen.blit(self._dim_full, (0, 0))

        panel = pygame.Rect(WIDTH // 2 - 430, 62, 860, 630)
        pygame.draw.rect(self.screen, (12, 22, 44), panel, border_radius=16)
        pygame.draw.rect(self.screen, GREEN, panel, 3, border_radius=16)

        smap = state.station_map
        self.draw_center("HOÀN THÀNH NHIỆM VỤ MÀN CHƠI!", panel.y + 42, GREEN, self.big_font)
        self.draw_center(f"{smap.code} – {smap.name} ({smap.vn_name})", panel.y + 84, CYAN, self.font)
        self.draw_center("Tất cả mục tiêu nhiệm vụ, vật phẩm và giải cứu của khu vực đã hoàn tất 100%!", panel.y + 110, GOLD, self.tiny_bold)

        lx = panel.x + 38
        y = panel.y + 136
        self.draw_text("NHIỆM VỤ ĐÃ HOÀN THÀNH:", lx, y, GOLD, self.small_bold)
        y += 28
        rows, _ = state.get_mission_checklist()
        for r in rows:
            self.draw_text(f"[OK] {r['label']} ({r['cur']}/{r['req']})", lx + 8, y, GREEN, self.small_font)
            y += 26

        y += 14
        kills_total = sum(state.map_kills_by_type.values())
        self.draw_text(f"SỐ QUÁI ĐÃ TIÊU DIỆT TRONG MÀN: {kills_total}", lx, y, ORANGE, self.small_bold)
        y += 30
        self.draw_text(f"PHI HÀNH ĐOÀN ĐÃ GIẢI CỨU: {len(state.map_rescued_crew)} (Tổng đội: {len(state.rescued_crew)}/4)", lx, y, CYAN, self.small_bold)
        y += 32
        cx = lx + 36
        for cid in sorted(state.map_rescued_crew):
            spec = CREW_SPECS[cid]
            self.draw_icon(spec["icon_key"], (cx, y + 26), max_size=54, fallback_color=spec["color"])
            self.draw_center(spec["name"].split()[0], y + 64, GOLD, self.tiny_bold, center_x=cx)
            cx += 98

        rx = panel.centerx + 30
        ry = panel.y + 136
        self.draw_text("VẬT PHẨM ĐÃ THU THẬP TRONG MÀN:", rx, ry, PURPLE, self.small_bold)
        ry += 28
        shown_any = False
        for item_id in MISSION_ITEM_ORDER:
            cnt = state.map_items_collected.get(item_id, 0)
            if cnt > 0:
                shown_any = True
                spec = MISSION_ITEMS[item_id]
                self.draw_icon(spec["icon_key"], (rx + 18, ry + 12), max_size=26, fallback_color=spec["color"])
                self.draw_text(f"{spec['name']}  x{cnt}", rx + 42, ry + 4, spec["color"], self.small_bold)
                ry += 32
        if not shown_any:
            self.draw_text("Không có vật phẩm phát sinh.", rx, ry, MUTED, self.small_font)

        # Hien thi Du lieu bi mat giai ma duoc sau khi ha Boss
        sec = getattr(state, "unlocked_secret_data", None)
        if sec:
            sbox = pygame.Rect(rx, max(ry + 18, panel.y + 300), panel.right - rx - 28, 128)
            pygame.draw.rect(self.screen, (14, 18, 38), sbox, border_radius=10)
            pygame.draw.rect(self.screen, PURPLE, sbox, 2, border_radius=10)
            self.draw_text_fit(f"{sec['code']} — {sec['title']}", sbox.x + 10, sbox.y + 8, sbox.width - 20, GOLD, self.tiny_bold)
            words = sec["body"].split()
            lines_s, cur_l = [], ""
            for w in words:
                cand = f"{cur_l} {w}".strip()
                if self.hud_tiny.size(cand)[0] <= sbox.width - 20:
                    cur_l = cand
                else:
                    if cur_l:
                        lines_s.append(cur_l)
                    cur_l = w
            if cur_l:
                lines_s.append(cur_l)
            for idx_l, ln in enumerate(lines_s[:4]):
                self.draw_text(ln, sbox.x + 10, sbox.y + 32 + idx_l * 20, CYAN, self.hud_tiny)

        if smap.id < 5:
            unlock_msg = f"ĐÃ MỞ KHÓA: MÀN {smap.id + 1} – {MAP_META[smap.id + 1]['name']}!"
            btn_lbl = "TIẾP TỤC [ENTER]"
        else:
            unlock_msg = "TẤT CẢ 5 MÀN CHIẾN DỊCH ĐÃ ĐƯỢC GIẢI PHÓNG!"
            btn_lbl = "TIẾP TỤC — KẾT THÚC"
        self.draw_center(unlock_msg, panel.bottom - 110, GOLD, self.font)

        self.draw_button(MISSION_REPLAY_BUTTON, "CHƠI LẠI [R]", hovered=MISSION_REPLAY_BUTTON.collidepoint(mp), accent=ORANGE)
        self.draw_button(MISSION_CONTINUE_BUTTON, btn_lbl, hovered=MISSION_CONTINUE_BUTTON.collidepoint(mp), accent=GREEN)
        self.draw_button(MISSION_HOME_BUTTON, "VỀ MENU [ESC]", hovered=MISSION_HOME_BUTTON.collidepoint(mp), accent=CYAN)

    def draw_paused(self, state, hand_ctrl, mouse_pos=None):
        mp = mouse_pos or (-1, -1)
        self.draw_playing(state, hand_ctrl)
        self.screen.blit(self._dim_full, (0, 0))
        panel = pygame.Rect(WIDTH // 2 - 240, 210, 480, 360)
        pygame.draw.rect(self.screen, (10, 18, 36), panel, border_radius=14)
        pygame.draw.rect(self.screen, CYAN, panel, 2, border_radius=14)
        self.draw_center("TẠM DỪNG NHIỆM VỤ", panel.y + 42, CYAN, self.big_font)
        self.draw_center(f"{state.station_map.code} – {state.station_map.name}", panel.y + 84, GOLD, self.small_bold)
        self.draw_button(PAUSE_RESUME_BUTTON, "TIẾP TỤC [P]", hovered=PAUSE_RESUME_BUTTON.collidepoint(mp), accent=GREEN)
        self.draw_button(PAUSE_REPLAY_BUTTON, "CHƠI LẠI [R]", hovered=PAUSE_REPLAY_BUTTON.collidepoint(mp), accent=ORANGE)
        self.draw_button(PAUSE_STAGE_SELECT_BUTTON, "VỀ CHỌN MÀN", hovered=PAUSE_STAGE_SELECT_BUTTON.collidepoint(mp), accent=BLUE)
        self.draw_button(PAUSE_HOME_BUTTON, "VỀ TRANG CHỦ [ESC]", hovered=PAUSE_HOME_BUTTON.collidepoint(mp), accent=CYAN)

    def draw_victory(self, state, mouse_pos=None):
        mp = mouse_pos or (-1, -1)
        ekey = getattr(state, "active_ending", None) or resolve_ending_key(state, won=True)
        ending = ENDINGS.get(ekey, ENDINGS["good"])
        ecol = ending["color"]

        panel = pygame.Rect(WIDTH // 2 - 470, 56, 940, 510)
        pygame.draw.rect(self.screen, (10, 16, 36), panel, border_radius=16)
        pygame.draw.rect(self.screen, ecol, panel, 3, border_radius=16)

        self.draw_icon("victory_crest", (panel.centerx, panel.y + 52), max_size=110, fallback_color=GOLD)
        self.draw_center(ending["tag"], panel.y + 104, ecol, self.small_bold)
        self.draw_center(ending["title"], panel.y + 138, WHITE, self.big_font)
        self.draw_center(ending["subtitle"], panel.y + 174, CYAN, self.small_bold)

        self.draw_icon(ending["portrait"], (panel.x + 110, panel.y + 290), max_size=136, fallback_color=ecol)

        lx = panel.x + 210
        tw = panel.width - 246
        ly = panel.y + 206
        for para in ending["lines"]:
            words = para.split(" ")
            cur = ""
            for w in words:
                cand = f"{cur} {w}".strip()
                if self.small_font.size(cand)[0] <= tw:
                    cur = cand
                else:
                    if cur:
                        self.draw_text(cur, lx, ly, WHITE, self.small_font)
                        ly += 22
                    cur = w
            if cur:
                self.draw_text(cur, lx, ly, WHITE, self.small_font)
                ly += 22
            ly += 10

        self.draw_center(
            f"Tổng quái tiêu diệt: {state.total_kills}  |  Chiến binh AEGIS giải cứu: {len(state.rescued_crew)}/4  |  Màn hoàn thành: {len(state.completed_maps)}/5",
            panel.bottom - 52,
            GOLD,
            self.small_bold,
        )
        self.draw_button(VICTORY_REPLAY_BUTTON, "CHƠI LẠI MÀN 5 [R]", hovered=VICTORY_REPLAY_BUTTON.collidepoint(mp), accent=ORANGE)
        self.draw_button(VICTORY_STAGE_BUTTON, "CHỌN MÀN CHƠI", hovered=VICTORY_STAGE_BUTTON.collidepoint(mp), accent=GREEN)
        self.draw_button(VICTORY_HOME_BUTTON, "VỀ TRANG CHỦ", hovered=VICTORY_HOME_BUTTON.collidepoint(mp), accent=CYAN)

    def draw_game_over(self, state, mouse_pos=None):
        mp = mouse_pos or (-1, -1)
        bad_end = ENDINGS["bad"]
        panel = pygame.Rect(WIDTH // 2 - 360, 110, 720, 450)
        pygame.draw.rect(self.screen, (14, 18, 36), panel, border_radius=16)
        pygame.draw.rect(self.screen, RED, panel, 3, border_radius=16)

        self.draw_icon("defeat_crest", (panel.centerx, panel.y + 56), max_size=110, fallback_color=RED)
        self.draw_center(bad_end["tag"], panel.y + 112, RED, self.small_bold)
        self.draw_center(bad_end["title"], panel.y + 150, RED, self.big_font)
        map_lbl = f"{state.station_map.code} – {state.station_map.name}" if state.station_map is not None else f"MÀN {state.selected_map}"
        self.draw_center(f"KAEL đã cạn HP tại {map_lbl}!", panel.y + 190, ORANGE, self.font)
        self.draw_center(bad_end["subtitle"], panel.y + 224, PURPLE, self.small_bold)
        self.draw_center(
            f"Tổng quái tiêu diệt: {state.total_kills}  |  Chiến binh AEGIS giải cứu: {len(state.rescued_crew)}/4",
            panel.y + 264,
            WHITE,
            self.small_bold,
        )
        self.draw_center(
            "Chơi lại màn này sẽ khôi phục đầy HP và giữ nguyên các màn đã hoàn thành trước đó!",
            panel.y + 302,
            CYAN,
            self.small_font,
        )
        self.draw_button(GAME_OVER_RETRY_BUTTON, "CHƠI LẠI [ENTER]", hovered=GAME_OVER_RETRY_BUTTON.collidepoint(mp), accent=GREEN)
        self.draw_button(GAME_OVER_MENU_BUTTON, "TRANG CHỦ [ESC]", hovered=GAME_OVER_MENU_BUTTON.collidepoint(mp), accent=CYAN)

    def render(self, state, hand_ctrl, mouse_pos=None):
        if getattr(state, "video_player", None) is not None and state.video_player.is_playing() and state.cinematic_frame is not None:
            self.screen.fill((0, 0, 0))
            fw, fh = state.cinematic_frame.get_size()
            self.screen.blit(state.cinematic_frame, ((WIDTH - fw) // 2, (HEIGHT - fh) // 2))
            self.draw_text("[SPACE / ESC] BỎ QUA", WIDTH - 190, HEIGHT - 28, MUTED, self.tiny_bold)
            return

        if state.game_state in ("playing", "paused", "mission_completed"):
            if state.game_state == "playing":
                self.draw_playing(state, hand_ctrl, mouse_pos=mouse_pos)
            elif state.game_state == "paused":
                self.draw_paused(state, hand_ctrl, mouse_pos=mouse_pos)
            else:
                mp = mouse_pos or (-1, -1)
                self._draw_world_in_viewport(state)
                self._draw_left_sidebar(state, (-1, -1))
                self._draw_right_sidebar(state, mp)
                self.draw_mission_completed(state, mouse_pos=mp)
            return

        self.draw_menu_bg(state)
        if state.game_state == "home":
            self.draw_home(state, mouse_pos)
        elif state.game_state == "map_select":
            self.draw_map_select(state, mouse_pos)
        elif state.game_state == "crew_status":
            self.draw_crew_status(state, mouse_pos)
        elif state.game_state == "settings":
            self.draw_settings(state, mouse_pos)
        elif state.game_state == "achievements":
            self.draw_achievements(state, mouse_pos)
        elif state.game_state == "story":
            draw_story(self, state, mouse_pos)
        elif state.game_state == "intro_menu":
            draw_intro_menu(self, state, mouse_pos)
        elif state.game_state == "intro_how_to_play":
            draw_how_to_play(self, state, mouse_pos)
        elif state.game_state == "intro_items":
            draw_items_info(self, state, mouse_pos)
        elif state.game_state == "intro_enemies":
            draw_enemies_and_crew_info(self, state, mouse_pos)
        elif state.game_state == "victory":
            self.draw_victory(state, mouse_pos)
        elif state.game_state == "game_over":
            self.draw_game_over(state, mouse_pos)
