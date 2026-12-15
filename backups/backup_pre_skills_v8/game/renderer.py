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
    SCANNER_CLOSE_BUTTON,
    SCANNER_CONFIRM_BUTTON,
    SCANNER_RETRY_BUTTON,
    SKILL_CONFIG,
    TRAIN_RESET_CD_BUTTON,
    TRAIN_RESET_HP_BUTTON,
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
        self._baked_minimap = None
        self._ambient_nodes = []
        self._ambient_sparks = []
        self._smoke_puffs = []
        self._smooth_hp = 100.0

        self._dim_full = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self._dim_full.fill((6, 10, 22, 205))
        self._dim_menu = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self._dim_menu.fill((6, 12, 26, 158))

        self._shadows = {
            "sm": self._make_shadow(40, 15, 130),
            "md": self._make_shadow(54, 19, 140),
            "lg": self._make_shadow(72, 24, 150),
        }
        self._aura_cache = {}
        self._low_hp_vignette = self._build_low_hp_vignette(PLAY_VIEWPORT.width, PLAY_VIEWPORT.height)
        self._webcam_glow_cache = {}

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
        rng_map = random.Random(404 + smap.id * 73)

        shadow_tile_v = pygame.Surface((TILE_SIZE, 14), pygame.SRCALPHA)
        shadow_tile_v.fill((2, 4, 12, 135))
        shadow_tile_h = pygame.Surface((12, TILE_SIZE), pygame.SRCALPHA)
        shadow_tile_h.fill((2, 4, 12, 95))

        for r in range(MAP_ROWS):
            wy = r * TILE_SIZE
            row_data = smap.grid[r]
            for c in range(MAP_COLS):
                wx = c * TILE_SIZE
                ch = row_data[c]
                if ch == "#":
                    # Tuong 3D co chieu sau (mat tren + mat dung + vien sang)
                    pygame.draw.rect(base_world, wall_c, (wx, wy, TILE_SIZE, TILE_SIZE))
                    front_c = (max(4, wall_c[0] - 12), max(4, wall_c[1] - 14), max(8, wall_c[2] - 18))
                    pygame.draw.rect(base_world, front_c, (wx, wy + TILE_SIZE - 14, TILE_SIZE, 14))
                    pygame.draw.rect(base_world, accent_c if (r + c) % 4 == 0 else sec_c, (wx + 2, wy + 2, TILE_SIZE - 4, 3))
                    pygame.draw.line(base_world, (4, 8, 16), (wx, wy + TILE_SIZE - 1), (wx + TILE_SIZE, wy + TILE_SIZE - 1), 2)
                else:
                    if r > 0 and smap.grid[r - 1][c] == "#":
                        base_world.blit(shadow_tile_v, (wx, wy))
                    if c > 0 and smap.grid[r][c - 1] == "#":
                        base_world.blit(shadow_tile_h, (wx, wy))

        if (smap.world_w, smap.world_h) != (WORLD_W, WORLD_H):
            world = pygame.transform.scale(base_world, (smap.world_w, smap.world_h)).convert()
        else:
            world = base_world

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
            1: ((28, 42, 74), (48, 72, 118), CYAN),
            2: ((22, 54, 40), (38, 88, 64), GREEN),
            3: ((48, 20, 48), (82, 34, 82), PURPLE),
            4: ((26, 16, 48), (48, 28, 86), PURPLE),
            5: ((20, 28, 66), (40, 56, 116), BLUE),
            6: ((24, 48, 78), (44, 86, 134), CYAN),
        }.get(smap_id, ((28, 42, 74), (48, 72, 118), CYAN))
        front_col, top_col, glow_col = pal

        # 1. Bong do xuong mat dat + vung toi chan vat the
        shadow = pygame.Surface((w + 16, h + 14), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (3, 6, 14, 150), (0, 6, w + 16, h + 8))
        self.screen.blit(shadow, (sx - 6, sy + 4))

        # 2. Than mat truoc (chieu cao top_h) & mat tren noi khoi
        body_rect = pygame.Rect(sx, sy - top_h, w, h + top_h)
        front_rect = pygame.Rect(sx, sy + h - top_h, w, top_h)
        top_rect = pygame.Rect(sx, sy - top_h, w, h)

        pygame.draw.rect(self.screen, front_col, body_rect, border_radius=6)
        pygame.draw.rect(self.screen, (10, 14, 26), (sx, sy + h - 5, w, 5), border_radius=2)
        pygame.draw.rect(self.screen, top_col, top_rect, border_radius=6)
        pygame.draw.rect(self.screen, glow_col, top_rect, 2, border_radius=6)
        pygame.draw.rect(self.screen, (14, 20, 36), body_rect, 1, border_radius=6)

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
                dark_v = pygame.Surface((vp.width, vp.height), pygame.SRCALPHA)
                dark_v.fill((6, 4, 16, 115))
                self.screen.blit(dark_v, vp.topleft)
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

        # Hieu ung Lanh Dia Vo Luong Khong Xu (Khong gian vu tru xoay chuyen da lop, khong dung vong tron tinh don gian)
        if getattr(state, "void_domain_ms", 0) > 0:
            dom = pygame.Surface((PLAY_VIEWPORT.width, PLAY_VIEWPORT.height), pygame.SRCALPHA)
            dom.fill((22, 8, 56, 130))
            self.screen.blit(dom, PLAY_VIEWPORT.topleft)
            t_v = pygame.time.get_ticks() * 0.0022
            cx_v, cy_v = PLAY_VIEWPORT.center
            for k in range(18):
                ang_s = t_v * (0.6 if k % 2 == 0 else -0.4) + k * 0.35
                rad_s = 70 + (k % 5) * 65
                sx_v = int(cx_v + math.cos(ang_s) * rad_s)
                sy_v = int(cy_v + math.sin(ang_s) * rad_s * 0.78)
                pygame.draw.circle(self.screen, WHITE if k % 3 == 0 else CYAN, (sx_v, sy_v), 2 + (k % 2))
            d_frames = self.sprites.get_anim_frames("ult_vfx_vo_luong") or self.sprites.get_anim_frames("skill_5_domain")
            if d_frames:
                df = d_frames[(pygame.time.get_ticks() // 75) % len(d_frames)]
                self.screen.blit(df, df.get_rect(center=(state.player.centerx + ox, state.player.centery + oy)))

        # Hieu ung Hac Nguyet Chung Cuc (Ky nang 7: man toi tuong phan + luoi chem den tim xe khong gian)
        dm = getattr(state, "dark_moon_slash", None)
        if dm is not None:
            ddom = pygame.Surface((PLAY_VIEWPORT.width, PLAY_VIEWPORT.height), pygame.SRCALPHA)
            ddom.fill((6, 4, 14, 145))
            self.screen.blit(ddom, PLAY_VIEWPORT.topleft)
            dx_s, dy_s = int(dm["x"] + ox), int(dm["y"] + oy)
            p_x, p_y = state.player.centerx + ox, state.player.centery + oy
            slash_ang = math.atan2(dy_s - p_y, dx_s - p_x)
            # Luoi liem Hac Nguyet khong lo den tuyen + vien tim ruc
            crescent_pts = []
            c_rad = 118
            for step in range(-8, 9):
                u = step / 8.0
                a = slash_ang + u * 1.15
                crescent_pts.append((dx_s + int(math.cos(a) * c_rad), dy_s + int(math.sin(a) * c_rad)))
            for step in range(8, -9, -1):
                u = step / 8.0
                a = slash_ang + u * 1.15
                ir = c_rad - 44 * (1.0 - u * u)
                crescent_pts.append((dx_s + int(math.cos(a) * ir), dy_s + int(math.sin(a) * ir)))
            if len(crescent_pts) >= 3:
                pygame.draw.polygon(self.screen, (14, 8, 28), crescent_pts)
                pygame.draw.polygon(self.screen, (175, 95, 255), crescent_pts, 3)
            dm_frames = self.sprites.get_anim_frames("ult_vfx_hac_nguyet")
            if dm_frames:
                dmf = dm_frames[(dm["elapsed"] // 80) % len(dm_frames)]
                self.screen.blit(dmf, dmf.get_rect(center=(dx_s, dy_s)))
            # Vet xe khong gian den tim
            pygame.draw.line(self.screen, (145, 70, 245), (p_x, p_y), (dx_s, dy_s), 18)
            pygame.draw.line(self.screen, (10, 6, 18), (p_x, p_y), (dx_s, dy_s), 9)
            pygame.draw.line(self.screen, (235, 210, 255), (p_x, p_y), (dx_s, dy_s), 2)

        # Hieu ung Thien Thach Diet Gioi (Ky nang 8: bau troi bao tim + song thien thach da nham thach)
        if getattr(state, "twin_meteors", []):
            sdom = pygame.Surface((PLAY_VIEWPORT.width, PLAY_VIEWPORT.height), pygame.SRCALPHA)
            sdom.fill((26, 10, 32, 110))
            self.screen.blit(sdom, PLAY_VIEWPORT.topleft)
            for idx_m, mt in enumerate(state.twin_meteors):
                if mt["delay"] > 0:
                    continue
                mx_s, my_s = int(mt["x"] + ox), int(mt["y"] + oy)
                tx_s, ty_s = int(mt["tx"] + ox), int(mt["ty"] + oy)
                warn_r = int(mt["radius"] * 0.35)
                pygame.draw.circle(self.screen, (255, 70, 45), (tx_s, ty_s), warn_r, 2)
                for crk in range(5):
                    ca = idx_m * 0.9 + crk * 1.25
                    pygame.draw.line(self.screen, (255, 130, 50), (tx_s, ty_s),
                                     (tx_s + int(math.cos(ca) * warn_r * 0.85), ty_s + int(math.sin(ca) * warn_r * 0.85)), 2)
                # Khoi den & duoi lua thien thach
                for sm_i in range(4):
                    sy_off = sm_i * 34 + 26
                    sx_off = int(math.sin(idx_m + sm_i * 1.4) * 10)
                    pygame.draw.circle(self.screen, (36, 28, 34), (mx_s + sx_off, my_s - sy_off), max(10, int(mt["r"] * (0.72 - sm_i * 0.12))))
                pygame.draw.line(self.screen, (255, 110, 35), (mx_s, my_s - 125), (mx_s, my_s), 30)
                pygame.draw.line(self.screen, (255, 200, 90), (mx_s, my_s - 105), (mx_s, my_s), 12)
                # Da giac thien thach 12 dinh lom chom + lop lua boc ngoai
                mr = mt["r"]
                flame_pts = []
                rock_pts = []
                for v in range(12):
                    va = v * (2 * math.pi / 12) + idx_m * 0.5
                    jitter = 0.78 + 0.34 * ((v * 7 + idx_m * 3) % 5) / 4.0
                    fr = int((mr + 10) * (0.9 + 0.22 * math.sin(va * 3 + pygame.time.get_ticks() * 0.02)))
                    flame_pts.append((mx_s + int(math.cos(va) * fr), my_s + int(math.sin(va) * fr)))
                    rock_pts.append((mx_s + int(math.cos(va) * mr * jitter), my_s + int(math.sin(va) * mr * jitter)))
                pygame.draw.polygon(self.screen, (255, 115, 30), flame_pts)
                pygame.draw.polygon(self.screen, (54, 38, 48), rock_pts)
                pygame.draw.polygon(self.screen, (255, 195, 85), rock_pts, 3)

        # Hieu ung Lanh Dia Ma Dien Huyet Nguc (Ky nang 6: do mau - den - tram kich)
        if getattr(state, "crimson_shrine_ms", 0) > 0:
            cdom = pygame.Surface((PLAY_VIEWPORT.width, PLAY_VIEWPORT.height), pygame.SRCALPHA)
            cdom.fill((58, 6, 14, 96))
            self.screen.blit(cdom, PLAY_VIEWPORT.topleft)
            px_k, py_k = state.player.centerx + ox, state.player.centery + oy
            pygame.draw.circle(self.screen, RED, (px_k, py_k), 220 + int(10 * math.sin(pygame.time.get_ticks() * 0.015)), 3)
            pygame.draw.circle(self.screen, ORANGE, (px_k, py_k), 130, 2)
            # Kien truc Ma Dien mo phia sau KAEL + Spritesheet PNG tram kich
            c_frames = self.sprites.get_anim_frames("ult_vfx_ma_dien")
            if c_frames:
                cf = c_frames[(pygame.time.get_ticks() // 75) % len(c_frames)]
                self.screen.blit(cf, cf.get_rect(center=(px_k, py_k)))
            pygame.draw.rect(self.screen, (110, 14, 24), (px_k - 74, py_k - 110, 148, 12), border_radius=3)
            pygame.draw.rect(self.screen, (90, 10, 20), (px_k - 52, py_k - 98, 14, 72))
            pygame.draw.rect(self.screen, (90, 10, 20), (px_k + 38, py_k - 98, 14, 72))
            for sl in getattr(state, "crimson_slashes", []):
                sx_s, sy_s = int(sl["x"] + ox), int(sl["y"] + oy)
                dx_s = int(math.cos(sl["angle"]) * sl["len"] * 0.5)
                dy_s = int(math.sin(sl["angle"]) * sl["len"] * 0.5)
                pygame.draw.line(self.screen, RED, (sx_s - dx_s, sy_s - dy_s), (sx_s + dx_s, sy_s + dy_s), 5)
                pygame.draw.line(self.screen, GOLD, (sx_s - dx_s // 2, sy_s - dy_s // 2), (sx_s + dx_s // 2, sy_s + dy_s // 2), 2)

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
                    mode = "hit" if e["hit_flash_ms"] > 0 else ("attack" if e["attack_anim_ms"] > 0 else "move")
                    if e["attack_anim_ms"] > 0 and not state.low_fx_mode:
                        atk_aura = self._get_aura(36 if mtype == "alien_tank" else 28, e["color"], 115)
                        self.screen.blit(atk_aura, atk_aura.get_rect(center=(ex_i, ey_i)))
                    frames = self.sprites.get_anim_frames(f"st_{mtype}_{mode}")
                    if frames:
                        img = frames[int(e["anim_ms"] // 100) % len(frames)]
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

        # 3c. Dong doi
        for ally in state.allies:
            def _draw_ally(a=ally):
                spec = CREW_SPECS[a["crew_id"]]
                ax, ay = a["rect"].centerx + ox, a["rect"].centery + oy
                self.screen.blit(self._shadows["sm"], self._shadows["sm"].get_rect(center=(ax, ay + 18)))
                pygame.draw.circle(self.screen, spec["color"], (ax, ay + 14), 16, 2)
                self.draw_icon(spec["icon_key"], (ax, ay - 2), max_size=46, fallback_color=spec["color"])
                self.draw_center(spec["name"].split()[0], ay - 30, spec["color"], self.tiny_bold, center_x=ax)
            y_drawables.append((ally["rect"].bottom, _draw_ally))

        # 3d. Nhan vat chinh KAEL
        def _draw_kael():
            px, py = state.player.centerx + ox, state.player.centery + oy
            self.screen.blit(self._shadows["md"], self._shadows["md"].get_rect(center=(px, py + 22)))
            if not state.low_fx_mode:
                p_glow = self._get_aura(28, CYAN, 75)
                self.screen.blit(p_glow, p_glow.get_rect(center=(px, py + 4)))
            if state.pickup_aura_ms > 0:
                p_ratio = state.pickup_aura_ms / 460.0
                pygame.draw.circle(self.screen, GOLD, (px, py), int(24 + (1.0 - p_ratio) * 26), 2)
            fx_dir, fy_dir = state.player_facing
            aim_x = px + int(fx_dir * 40)
            aim_y = py + int(fy_dir * 40)
            pygame.draw.line(self.screen, (56, 232, 255), (px + int(fx_dir * 16), py + int(fy_dir * 16)), (aim_x, aim_y), 1)
            pygame.draw.circle(self.screen, CYAN, (aim_x, aim_y), 2)
            if state.player_invuln_ms == 0 or (ticks // 65) % 2 == 0:
                pframe = state.player_anim.get_frame() if state.player_anim is not None else self.sprites.get("alien_hunter")
                if pframe is not None:
                    # Ve bong mo toc do (afterimage) khi KAEL chay nhanh
                    for ai in getattr(state, "player_afterimages", []):
                        a_img = pygame.transform.flip(pframe, True, False) if ai["facing_left"] else pframe
                        a_copy = a_img.copy()
                        a_copy.set_alpha(int(95 * (ai["life"] / max(1.0, float(ai["max_life"])))))
                        self.screen.blit(a_copy, a_copy.get_rect(center=(int(ai["x"] + ox), int(ai["y"] + oy))))
                    if getattr(state, "player_facing_left", False) or (fx_dir < -0.25 and state.player_anim is not None and state.player_anim.current_state == "shoot"):
                        pframe = pygame.transform.flip(pframe, True, False)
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

        # 3e. Boss
        boss = getattr(state, "active_boss", None)
        if boss is not None and boss["hp"] > 0:
            def _draw_boss(b=boss):
                bx_s, by_s = int(b["rect"].centerx + ox), int(b["rect"].centery + oy)
                self.screen.blit(self._shadows["lg"], self._shadows["lg"].get_rect(center=(bx_s, by_s + b["rect"].height // 2 - 4)))
                b_state = "phase" if b.get("phase_flash_ms", 0) > 0 else ("attack" if b.get("attack_anim_ms", 0) > 0 else "idle")
                b_frames = self.sprites.get_anim_frames(f"boss_{b['id']}_{b_state}") or self.sprites.get_anim_frames(f"boss_{b['id']}_idle")
                if b_state in ("phase", "attack"):
                    pulse_r = b["rect"].width // 2 + 12 + int(6 * math.sin(ticks * 0.02))
                    pygame.draw.circle(self.screen, GOLD if b_state == "phase" else b["color"], (bx_s, by_s), pulse_r, 2)
                if b_frames:
                    bimg = b_frames[int(b["anim_ms"] // 110) % len(b_frames)]
                    self.screen.blit(bimg, bimg.get_rect(center=(bx_s, by_s)))
                else:
                    self.draw_icon(f"boss_{b['sprite_prefix']}", (bx_s, by_s), max_size=b["rect"].width, fallback_color=b["color"])
                if b.get("frozen_ms", 0) > 0:
                    pygame.draw.circle(self.screen, PURPLE, (bx_s, by_s), 92, 3)
                    self.draw_center("BỊ KHỐNG CHẾ (VÔ LƯỢNG KHÔNG XỨ)", by_s - b["rect"].height // 2 - 36, CYAN, self.tiny_bold, center_x=bx_s)
                elif b.get("attack_anim_ms", 0) > 0:
                    self.draw_center("CẢNH BÁO: BOSS TUNG CHIÊU!", by_s - b["rect"].height // 2 - 42, RED, self.tiny_bold, center_x=bx_s)
                self.draw_bar(bx_s - 80, by_s - b["rect"].height // 2 - 18, 160, 10, b["hp"], b["max_hp"], b["color"])
                self.draw_center(f"{b['name']} (GĐ {b['phase']}/{b['total_phases']})", by_s - b["rect"].height // 2 - 26, GOLD, self.tiny_bold, center_x=bx_s)
            y_drawables.append((boss["rect"].bottom, _draw_boss))

        # 3f. 3 Phan than dang nguoi
        run_frames = self.sprites.get_anim_frames("player_run")
        idle_frames = self.sprites.get_anim_frames("player_idle")
        c_frames = self.sprites.get_anim_frames("hunter_clones")
        for cl in getattr(state, "human_clones", []):
            def _draw_clone(c=cl):
                cx_s, cy_s = int(c["x"] + ox), int(c["y"] + oy)
                self.screen.blit(self._shadows["sm"], self._shadows["sm"].get_rect(center=(cx_s, cy_s + 22)))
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
                self.draw_center(f"PHÂN THÂN {c['idx']}", cy_s - 44, CYAN, self.hud_tiny_bold, center_x=cx_s)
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
                pygame.draw.lines(self.screen, ORANGE, False, pts, 3)
            if ms_img is not None:
                ang_deg = math.degrees(math.atan2(-ms["vy"], ms["vx"]))
                rot = pygame.transform.rotate(ms_img, ang_deg)
                self.screen.blit(rot, rot.get_rect(center=(mx_s, my_s)))
            else:
                pygame.draw.circle(self.screen, ORANGE, (mx_s, my_s), 7)

        # 5. Khien Nang Luong luc giac (Ky nang 2) + goi song va cham quanh nhan vat
        if getattr(state, "shield_timer_ms", 0) > 0:
            sh_frames = self.sprites.get_anim_frames("skill_2_shield")
            if sh_frames:
                sf = sh_frames[(ticks // 95) % len(sh_frames)]
                self.screen.blit(sf, sf.get_rect(center=(px, py)))
            else:
                pygame.draw.circle(self.screen, CYAN, (px, py), 46, 2)
            for sr in getattr(state, "shield_ripples", []):
                rp = sr["elapsed"] / max(1.0, float(sr["duration"]))
                rx = px + int(math.cos(sr["angle"]) * 34)
                ry = py + int(math.sin(sr["angle"]) * 34)
                pygame.draw.circle(self.screen, WHITE, (rx, ry), int(6 + rp * 20), 2)

        # 6. Ve Buff ngau nhien (Man 1-5, KHONG co o Man 6)
        for wb in getattr(state, "world_buffs", []):
            bspec = BUFF_SPECS[wb["kind"]]
            bx_w, by_w = int(wb["rect"].centerx + ox), int(wb["rect"].centery + oy)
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

        # Khung trang thai dieu khien MediaPipe 2 tay doc lap
        ctrl_box = pygame.Rect(14, 336, 248, 298)
        pygame.draw.rect(self.screen, PANEL, ctrl_box, border_radius=10)
        pygame.draw.rect(self.screen, BLUE, ctrl_box, 1, border_radius=10)
        cy = ctrl_box.y + 10
        self.draw_text("ĐIỀU KHIỂN MEDIAPIPE", ctrl_box.x + 10, cy, CYAN, self.small_bold)
        cy += 22
        l_st = state.leftHandState or {}
        r_st = state.rightHandState or {}
        l_det = bool(l_st.get("detected", False))
        r_det = bool(r_st.get("detected", False))
        self.draw_text(
            f"TAY TRÁI: {'DETECTED' if l_det else 'NOT DETECTED'}",
            ctrl_box.x + 10,
            cy,
            GREEN if l_det else MUTED,
            self.hud_tiny_bold,
        )
        cy += 15
        self.draw_text_fit(state.left_hand_status, ctrl_box.x + 12, cy, 224, CYAN if l_det else MUTED, self.hud_tiny_bold)
        cy += 20
        self.draw_text(
            f"TAY PHẢI: {'DETECTED' if r_det else 'NOT DETECTED'}",
            ctrl_box.x + 10,
            cy,
            GREEN if r_det else MUTED,
            self.hud_tiny_bold,
        )
        cy += 15
        r_col = GREEN if state.auto_attack_firing else (BLUE if r_det else MUTED)
        self.draw_text_fit(state.right_hand_status, ctrl_box.x + 12, cy, 224, r_col, self.hud_tiny_bold)
        cy += 20
        pygame.draw.line(self.screen, (36, 62, 100), (ctrl_box.x + 10, cy), (ctrl_box.right - 10, cy), 1)
        cy += 8

        guide_lines = [
            ("• Trái 1 ngón:", "Di chuyển nhân vật", CYAN),
            ("• Trái 2 ngón:", "Giải cứu đồng đội", GREEN),
            ("• Trái 5 ngón:", "Thu thập vật phẩm", GOLD),
            ("• Phải 5 ngón:", "Bắn quái vật", GREEN),
            ("• Phải ≠5 ngón:", "Ngừng bắn ngay", ORANGE),
            ("• Phím E / R:", "Tương tác / Chơi lại", WHITE),
            ("• WASD / SPC:", "Dự phòng bàn phím", MUTED),
            ("• Phím V / P:", "Đổi góc cam / Dừng", MUTED),
        ]
        for k_lbl, v_lbl, col in guide_lines:
            self.draw_text(k_lbl, ctrl_box.x + 10, cy, col, self.hud_tiny_bold)
            self.draw_text_fit(v_lbl, ctrl_box.x + 114, cy, 126, WHITE if col != MUTED else MUTED, self.hud_tiny)
            cy += 20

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
    # 3. SIDEBAR BEN PHAI (BANG DEN): NHIEM VU + THANH TIEN TRINH + VAT PHAM MAN + PHI HANH DOAN
    # ====================================================================
    def _draw_right_sidebar(self, state):
        pygame.draw.rect(self.screen, BLACK, RIGHT_PANEL_RECT)
        pygame.draw.line(self.screen, CYAN, (RIGHT_PANEL_RECT.left, 0), (RIGHT_PANEL_RECT.left, HEIGHT), 2)

        rx = RIGHT_PANEL_RECT.x + 12
        max_w = RIGHT_PANEL_RECT.width - 24
        smap = state.station_map
        rows, progress_ratio = state.get_mission_checklist()
        pct = int(round(progress_ratio * 100))
        done_steps = sum(r["cur"] for r in rows)
        total_steps = max(1, sum(r["req"] for r in rows))

        self.draw_text("BẢNG NHIỆM VỤ", rx, 12, CYAN, self.small_bold)
        self.draw_text_fit(f"{smap.code}: {smap.vn_name}", rx, 32, max_w, BLUE, self.tiny_bold)

        # Thanh tien trinh nhiem vu phan doan Pixel Art ro rang
        self.draw_text(f"TIẾN TRÌNH NHIỆM VỤ: {pct}% ({done_steps}/{total_steps})", rx, 54, GREEN if pct >= 100 else GOLD, self.tiny_bold)
        bar_rect = pygame.Rect(rx, 72, max_w, 16)
        pygame.draw.rect(self.screen, (14, 20, 34), bar_rect, border_radius=4)
        fw = int((max_w - 4) * max(0.0, min(1.0, progress_ratio)))
        if fw > 0:
            pygame.draw.rect(self.screen, GREEN if pct >= 100 else CYAN, (rx + 2, 74, fw, 12), border_radius=3)
        for seg_x in range(rx + 25, rx + max_w - 10, 25):
            pygame.draw.line(self.screen, (8, 12, 22), (seg_x, 73), (seg_x, 87), 1)
        pygame.draw.rect(self.screen, GREEN if pct >= 100 else CYAN, bar_rect, 1, border_radius=4)

        # Danh sach muc tieu nhiem vu (quai, vat pham, sua chua, giai cuu)
        y = 96
        box_m = pygame.Rect(rx, y, max_w, 142)
        pygame.draw.rect(self.screen, PANEL, box_m, border_radius=8)
        pygame.draw.rect(self.screen, BLUE, box_m, 1, border_radius=8)
        my = box_m.y + 8
        for r in rows:
            mark = "[OK]" if r["done"] else "[..]"
            col = GREEN if r["done"] else WHITE
            self.draw_text_fit(f"{mark} {r['label']} ({r['cur']}/{r['req']})", box_m.x + 8, my, max_w - 16, col, self.tiny_bold if r["done"] else self.tiny_font)
            my += 21

        # Danh sach vat pham nhiem vu RIENG cua man choi hien tai (ten, vi tri phong, da nhat / can tim)
        y = box_m.bottom + 12
        req_items_map = smap.objectives.get("items", {})
        rem_on_map = sum(1 for wi in state.world_items if not wi["collected"] and wi["item_id"] in req_items_map)
        self.draw_text(f"VẬT PHẨM NHIỆM VỤ MÀN {smap.id} (Còn: {rem_on_map})", rx, y, CYAN, self.tiny_bold)
        y += 18
        box_i = pygame.Rect(rx, y, max_w, 194)
        pygame.draw.rect(self.screen, PANEL, box_i, border_radius=8)
        pygame.draw.rect(self.screen, PURPLE, box_i, 1, border_radius=8)
        iy = box_i.y + 8

        # Anh xa vi tri phong xuat hien vat pham tren ban do hien tai
        room_by_item = {}
        for it in smap.initial_items:
            room_by_item.setdefault(it["item_id"], it["room"])

        for item_id, req in req_items_map.items():
            spec = MISSION_ITEMS[item_id]
            cur = min(req, state.get_item_progress_count(item_id))
            done_it = cur >= req
            room_lbl = room_by_item.get(item_id, "Trạm không gian")
            self.draw_icon(spec["icon_key"], (box_i.x + 20, iy + 18), max_size=28, fallback_color=spec["color"])
            self.draw_text_fit(spec["name"], box_i.x + 40, iy + 1, 148, GREEN if done_it else spec["color"], self.tiny_bold)
            self.draw_text(f"{cur}/{req}", box_i.right - 32, iy + 1, GREEN if done_it else GOLD, self.tiny_bold)
            self.draw_text_fit(f"Vị trí: {room_lbl}", box_i.x + 40, iy + 17, max_w - 50, MUTED if done_it else WHITE, self.hud_tiny)
            self.draw_bar(box_i.x + 40, iy + 33, max_w - 50, 6, cur, req, GREEN if done_it else spec["color"])
            iy += 48

        pygame.draw.line(self.screen, (36, 52, 86), (box_i.x + 8, iy + 2), (box_i.right - 8, iy + 2), 1)
        iy += 10
        mk_spec = MISSION_ITEMS["medical_kit"]
        mk_qty = state.inventory.get("medical_kit", 0)
        mk_map_left = sum(1 for wi in state.world_items if not wi["collected"] and wi["item_id"] == "medical_kit")
        self.draw_icon(mk_spec["icon_key"], (box_i.x + 20, iy + 14), max_size=24, fallback_color=RED)
        self.draw_text_fit(f"MEDICAL KIT (Kho: {mk_qty})", box_i.x + 40, iy + 2, max_w - 48, RED if mk_qty > 0 else MUTED, self.tiny_bold)
        self.draw_text_fit(
            f"Bản đồ còn: {mk_map_left} • Phím [M] hồi HP",
            box_i.x + 40,
            iy + 18,
            max_w - 48,
            WHITE if mk_map_left > 0 else MUTED,
            self.hud_tiny,
        )
        iy += 40
        self.draw_text_fit("Tay trái 5 ngón gần vật phẩm để thu thập", box_i.x + 10, min(box_i.bottom - 18, iy + 2), max_w - 20, GOLD, self.hud_tiny_bold)

        # Danh sach 4 phi hanh doan & trang thai giai cuu
        y = box_i.bottom + 12
        pod_crews_here = {cp["crew_id"]: cp for cp in smap.crew_pods}
        self.draw_text(f"PHI HÀNH ĐOÀN ({len(state.map_rescued_crew)}/{len(pod_crews_here)} màn này)", rx, y, GOLD, self.tiny_bold)
        y += 18
        box_c = pygame.Rect(rx, y, max_w, HEIGHT - y - 12)
        pygame.draw.rect(self.screen, PANEL, box_c, border_radius=8)
        pygame.draw.rect(self.screen, GOLD, box_c, 1, border_radius=8)

        cy = box_c.y + 8
        row_h = max(42, (box_c.height - 12) // 4)
        for cid in CREW_ORDER:
            spec = CREW_SPECS[cid]
            in_this_map = cid in pod_crews_here
            rescued_here = cid in state.map_rescued_crew
            active_ally = any(a["crew_id"] == cid for a in state.allies)
            self.draw_icon(spec["icon_key"], (box_c.x + 22, cy + 17), max_size=32, fallback_color=spec["color"])
            self.draw_text_fit(
                spec["name"],
                box_c.x + 46,
                cy + 1,
                max_w - 54,
                spec["color"] if (rescued_here or active_ally) else (GOLD if in_this_map else MUTED),
                self.tiny_bold,
            )
            if in_this_map and not rescued_here:
                pod_obj = pod_crews_here[cid]
                p_pct = int(round((float(pod_obj.get("progress_ms", 0.0)) / max(1.0, float(pod_obj.get("duration_ms", 1500.0)))) * 100))
                if pod_obj.get("rescuing"):
                    st_t = f"ĐANG CỨU {p_pct}% • 2 ngón trái"
                    st_c = GREEN
                elif p_pct > 0:
                    st_t = f"TẠM DỪNG {p_pct}% • {pod_obj['room']}"
                    st_c = ORANGE
                else:
                    st_t = f"CẦN CỨU • {pod_obj['room']}"
                    st_c = GOLD
            elif rescued_here or active_ally:
                if cid == "security_officer":
                    st_t = "ĐÃ CỨU • Đang bắn hỗ trợ"
                elif cid == "medical_officer":
                    max_h = EASY_MODE_CONFIG["medic_ally_max_heals"]
                    st_t = f"ĐÃ CỨU • Hồi HP ({state.medic_heals_left}/{max_h})"
                elif cid == "engineer":
                    st_t = "ĐÃ CỨU • Sửa nhanh 2x"
                else:
                    st_t = "ĐÃ CỨU • Radar dẫn đường"
                st_c = GREEN
            else:
                st_t = f"CHƯA CỨU • Map {spec['home_map']}"
                st_c = MUTED
            self.draw_text_fit(st_t, box_c.x + 46, cy + 18, max_w - 54, st_c, self.hud_tiny)
            cy += row_h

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

        # 1. Khu vuc giua: Gameplay ban do thuc te (khong bi bang che)
        self._draw_world_in_viewport(state)

        # 2. Thanh chien dau gon tren mep tren khu vuc gameplay (HP + Quai + Ten khu vuc)
        bar_x = PLAY_VIEWPORT.x + 10
        bar_y = 8
        self.screen.blit(self._top_combat_bar, (bar_x, bar_y))
        self.draw_icon("hud_hp", (bar_x + 20, bar_y + 21), max_size=18, fallback_color=RED)
        self.draw_text("HP", bar_x + 34, bar_y + 13, WHITE, self.small_bold)
        hp_col = GREEN if state.player_hp > 35 else RED
        if self._smooth_hp < state.player_hp or self._smooth_hp > state.player_max_hp:
            self._smooth_hp = float(state.player_hp)
        else:
            self._smooth_hp += (float(state.player_hp) - self._smooth_hp) * 0.14
        self.draw_bar(bar_x + 58, bar_y + 13, 146, 16, self._smooth_hp, state.player_max_hp, (255, 195, 110))
        if state.player_hp > 0:
            fill_w = max(2, int(146 * max(0.0, min(1.0, state.player_hp / max(1.0, float(state.player_max_hp))))))
            pygame.draw.rect(self.screen, hp_col, (bar_x + 58, bar_y + 13, fill_w, 16), border_radius=4)
            pygame.draw.rect(self.screen, (140, 210, 255), (bar_x + 58, bar_y + 13, 146, 16), 1, border_radius=4)
        self.draw_text(f"{int(state.player_hp)}/{int(state.player_max_hp)}", bar_x + 210, bar_y + 13, WHITE, self.small_bold)

        smap = state.station_map
        self.draw_center(f"{smap.code} – {smap.name} [EASY]", bar_y + 21, CYAN, self.tiny_bold, center_x=PLAY_VIEWPORT.centerx + 46)
        kills_now = sum(state.map_kills_by_type.values())
        rem_total = len(state.enemies) + len(state.pending_monster_spawns)
        self.draw_text(
            f"QUÁI DIỆT: {kills_now} | CÒN: {rem_total}",
            PLAY_VIEWPORT.right - 188,
            bar_y + 14,
            ORANGE,
            self.tiny_bold,
        )

        # 3. Hai sidebar Ben Trai (Minimap) & Ben Phai (Nhiem vu)
        self._draw_left_sidebar(state, mp)
        self._draw_right_sidebar(state)

        # 4. Webcam gon o goc duoi ben phai KHU VUC GAMEPLAY
        if not state.scanner_open:
            cam_rect = state.get_webcam_rect()
            if cam_rect is not None:
                self._draw_webcam_preview(cam_rect, state, hand_ctrl)

        # 5. Banner thong bao & Goi y tuong tac (nam gon trong khu vuc gameplay)
        if state.banner_timer > 0 and state.banner_text:
            max_bw = PLAY_VIEWPORT.width - 40
            btxt = state.banner_text
            if self.small_bold.size(btxt)[0] > max_bw - 24:
                while len(btxt) > 12 and self.small_bold.size(btxt + "...")[0] > max_bw - 24:
                    btxt = btxt[:-1]
                btxt += "..."
            bw = min(max_bw, max(280, self.small_bold.size(btxt)[0] + 28))
            bx = PLAY_VIEWPORT.centerx - bw // 2
            box = pygame.Rect(bx, 58, bw, 32)
            pygame.draw.rect(self.screen, (10, 18, 36), box, border_radius=8)
            pygame.draw.rect(self.screen, state.banner_color, box, 2, border_radius=8)
            self.draw_center(btxt, box.centery, state.banner_color, self.small_bold, center_x=box.centerx)

        if state.nearby_prompt and not state.scanner_open:
            if state.webcam_corner == "hidden":
                max_pw = PLAY_VIEWPORT.width - 28
                px_box = PLAY_VIEWPORT.x + 14
            else:
                max_pw = PLAY_VIEWPORT.width - WEBCAM_CARD_SIZE[0] - 32
                px_box = (PLAY_VIEWPORT.right - min(max_pw, max(240, self.tiny_bold.size(state.nearby_prompt)[0] + 24)) - 12) if state.webcam_corner == "play_bottom_left" else (PLAY_VIEWPORT.x + 12)
            pw = min(max_pw, max(240, self.tiny_bold.size(state.nearby_prompt)[0] + 24))
            pbox = pygame.Rect(px_box, PLAY_VIEWPORT.bottom - 44, pw, 30)
            pygame.draw.rect(self.screen, (12, 24, 48), pbox, border_radius=8)
            pygame.draw.rect(self.screen, GOLD, pbox, 2, border_radius=8)
            self.draw_text_fit(state.nearby_prompt, pbox.x + 12, pbox.y + 7, pbox.width - 24, GOLD, self.tiny_bold)

        # 7. Thanh 5 Ky Nang & Hoi chieu + Trang thai Buff + Phong Huan Luyen (Man 6) + Cutscene Ket Lieu Boss
        self._draw_skill_bar(state, now=pygame.time.get_ticks())
        self._draw_active_buffs_hud(state)
        if smap.id == 6:
            self._draw_training_hud(state, mp)
        if getattr(state, "finisher_cutscene", None) is not None:
            self._draw_finisher_overlay(state)
        self._draw_anime_dialogue_box(state)

        # 8. Modal AI Scanner khi mo
        if state.scanner_open:
            self._draw_scanner_overlay(state, hand_ctrl, mp)

    def _draw_skill_bar(self, state, now):
        sk_x0 = PLAY_VIEWPORT.x + 12
        sk_y = PLAY_VIEWPORT.bottom - 60
        max_sid = 8 if (hasattr(state, "is_special_skill_allowed") and state.is_special_skill_allowed(4)) else 3
        shared_ms = getattr(state, "special_lock_remaining_ms", 0)
        step_x = 58 if max_sid == 8 else 82
        box_w = 54 if max_sid == 8 else 76
        for sid in range(1, max_sid + 1):
            cfg = SKILL_CONFIG[sid]
            box = pygame.Rect(sk_x0 + (sid - 1) * step_x, sk_y, box_w, 50)
            rem_ms = max(0, state.skill_cooldowns.get(sid, 0) - now)
            shared_blocked = sid in (4, 5, 6, 7, 8) and shared_ms > 0 and rem_ms <= shared_ms
            ready = (rem_ms == 0) and not shared_blocked
            pygame.draw.rect(self.screen, (14, 24, 46) if ready else (10, 14, 26), box, border_radius=8)
            if not ready:
                total_cd = float(cfg.get("cooldown_ms", 3000)) if not shared_blocked else 3000.0
                active_cd = float(shared_ms if shared_blocked else rem_ms)
                cd_ratio = max(0.0, min(1.0, active_cd / max(1.0, total_cd)))
                cd_h = max(2, int((box.height - 4) * cd_ratio))
                cd_ov = pygame.Surface((box.width - 4, cd_h), pygame.SRCALPHA)
                cd_ov.fill((8, 12, 24, 165) if not shared_blocked else (42, 32, 8, 130))
                self.screen.blit(cd_ov, (box.x + 2, box.bottom - 2 - cd_h))
            pygame.draw.rect(self.screen, CYAN if ready else (YELLOW if shared_blocked else MUTED), box, 2 if ready else 1, border_radius=8)
            self.draw_icon(f"skill_icon_{sid}", (box.x + 17, box.centery), max_size=26 if max_sid == 8 else 32, fallback_color=CYAN)
            tx_lbl = box.x + (31 if max_sid == 8 else 42)
            self.draw_text(f"[{sid}]", tx_lbl, box.y + 6, GOLD, self.hud_tiny_bold)
            if ready:
                self.draw_text("OK" if max_sid == 8 else "SẴN", tx_lbl, box.y + 26, GREEN, self.hud_tiny_bold)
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
            dim = pygame.Surface((PLAY_VIEWPORT.width, PLAY_VIEWPORT.height), pygame.SRCALPHA)
            dim.fill((6, 8, 22, 95))
            self.screen.blit(dim, PLAY_VIEWPORT.topleft)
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

    def _draw_training_hud(self, state, mp):
        self.draw_button(TRAIN_RESET_HP_BUTTON, "ĐẶT LẠI HP [R]", hovered=TRAIN_RESET_HP_BUTTON.collidepoint(mp), accent=GREEN)
        self.draw_button(TRAIN_RESET_CD_BUTTON, "ĐẶT LẠI HỒI CHIÊU", hovered=TRAIN_RESET_CD_BUTTON.collidepoint(mp), accent=CYAN)
        seal_box = pygame.Rect(PLAY_VIEWPORT.right - 252, 58, 240, 62)
        pygame.draw.rect(self.screen, (10, 18, 36), seal_box, border_radius=10)
        pygame.draw.rect(self.screen, CYAN, seal_box, 2, border_radius=10)
        self.draw_text("PHÒNG HUẤN LUYỆN AEGIS", seal_box.x + 10, seal_box.y + 8, GOLD, self.hud_tiny_bold)
        self.draw_text("Thử nghiệm Kỹ năng 1–3 & di chuyển", seal_box.x + 10, seal_box.y + 30, CYAN, self.hud_tiny)

    def _draw_finisher_overlay(self, state):
        fc = state.finisher_cutscene
        if not fc:
            return
        st = fc["stage"]
        bid = fc["boss_id"]
        overlay = pygame.Surface((PLAY_VIEWPORT.width, PLAY_VIEWPORT.height), pygame.SRCALPHA)
        overlay.fill((28, 12, 58, 145) if bid == "void_emperor" else (12, 16, 40, 130))
        self.screen.blit(overlay, PLAY_VIEWPORT.topleft)

        cx, cy = PLAY_VIEWPORT.centerx, PLAY_VIEWPORT.centery
        if st == 0:
            # Hop thoai Boss (Buoc 4 quy trinh ket lieu)
            dbox = pygame.Rect(PLAY_VIEWPORT.x + 60, PLAY_VIEWPORT.bottom - 140, PLAY_VIEWPORT.width - 120, 96)
            pygame.draw.rect(self.screen, (14, 12, 32), dbox, border_radius=12)
            pygame.draw.rect(self.screen, PURPLE, dbox, 2, border_radius=12)
            self.draw_text("LỜI CUỐI CỦA BOSS:", dbox.x + 18, dbox.y + 12, RED, self.small_bold)
            self.draw_text(f'"{fc["last_words"]}"', dbox.x + 18, dbox.y + 44, GOLD, self.font)
        elif st == 1:
            # Hop thoai Nhan vat chinh (Buoc 5 quy trinh ket lieu)
            dbox = pygame.Rect(PLAY_VIEWPORT.x + 60, PLAY_VIEWPORT.bottom - 140, PLAY_VIEWPORT.width - 120, 96)
            pygame.draw.rect(self.screen, (10, 22, 46), dbox, border_radius=12)
            pygame.draw.rect(self.screen, CYAN, dbox, 2, border_radius=12)
            self.draw_text("ALIEN HUNTER:", dbox.x + 18, dbox.y + 12, CYAN, self.small_bold)
            self.draw_text(f'"{fc.get("hunter_line", "Kết thúc rồi!")}"', dbox.x + 18, dbox.y + 44, WHITE, self.font)
        elif st == 2:
            if bid == "shadow_overlord":
                self.draw_center("3 PHÂN THÂN THIÊN LÔI & SẤM SÉT XANH!", cy - 110, CYAN, self.font, center_x=cx)
                for idx, dx in enumerate((-110, 0, 110), start=1):
                    self.draw_icon(f"clone_{idx}", (cx + dx, cy), max_size=92, fallback_color=CYAN)
                    pygame.draw.line(self.screen, CYAN, (cx + dx, cy), (cx, cy - 20), 4)
            elif bid == "void_emperor":
                self.draw_center("KHAI TRIỂN: VÔ LƯỢNG KHÔNG XỨ!", cy - 110, PURPLE, self.font, center_x=cx)
                pygame.draw.circle(self.screen, PURPLE, (cx, cy), 140, 4)
                pygame.draw.circle(self.screen, CYAN, (cx, cy), 95, 2)
            else:
                self.draw_center("ĐÒN KẾT LIỄU!", cy - 90, GOLD, self.font, center_x=cx)
                pygame.draw.circle(self.screen, CYAN, (cx, cy), 80, 4)
        else:
            self.draw_center("BOSS ĐÃ BỊ TIÊU DIỆT!", cy - 20, GREEN, self.big_font, center_x=cx)
            self.draw_center("HOÀN THÀNH CHIẾN DỊCH!" if bid == "void_emperor" else "CHIẾN THẮNG!", cy + 32, GOLD, self.font, center_x=cx)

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
                self._draw_world_in_viewport(state)
                self._draw_left_sidebar(state, (-1, -1))
                self._draw_right_sidebar(state)
                self.draw_mission_completed(state, mouse_pos=mouse_pos)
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
