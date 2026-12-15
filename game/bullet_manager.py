"""
Quan ly dan Plasma Sci-Fi & va cham trong ban do 2D:
- Vien dan Plasma phat sang Cyan / Xanh duong co loi sang trang, quang nang luong va vet sang phia sau
- Muzzle Flash tai dau sung khi ban
- Gioi han tam bay (520px) + hieu ung tan bien khi het tam hoac cham tuong
- Va cham quai vat: tia sang + tia dien nho, phan ung hit + nhap nhay ngan, hien thi sat thuong noi
"""

import math
import pygame

from game.config import BLUE, CYAN, MAX_ENEMY_BULLETS, MAX_PLAYER_BULLETS, ORANGE, RED, WHITE, YELLOW
from game.station_maps import WORLD_H, WORLD_W


class BulletManager:
    PLASMA_MAX_RANGE = 520.0

    def __init__(self):
        self.anim_ms = 0
        self._halo_player = self._build_halo(13, CYAN, BLUE)
        self._halo_ally = self._build_halo(11, BLUE, CYAN)

    @staticmethod
    def _build_halo(radius, inner_col, outer_col):
        s = pygame.Surface((radius * 2 + 4, radius * 2 + 4), pygame.SRCALPHA)
        c = (radius + 2, radius + 2)
        pygame.draw.circle(s, (*outer_col, 72), c, radius)
        pygame.draw.circle(s, (*inner_col, 155), c, max(3, int(radius * 0.62)))
        pygame.draw.circle(s, (*WHITE, 235), c, max(2, int(radius * 0.30)))
        return s

    def spawn_player_bullet(self, state, x, y, dx, dy, damage, owner="player", effects=None):
        if len(state.bullets) >= MAX_PLAYER_BULLETS:
            return False
        dist = max(1e-4, math.hypot(dx, dy))
        ux, uy = dx / dist, dy / dist
        speed = 12.2 if owner == "player" else 10.5
        # Vi tri dau sung lech ve phia huong ban 20px de Muzzle Flash & vien dan khop dau nong
        muzzle_x = float(x) + ux * 20.0
        muzzle_y = float(y) + uy * 20.0
        ang_rad = math.atan2(uy, ux)

        state.bullets.append(
            {
                "rect": pygame.Rect(int(muzzle_x) - 7, int(muzzle_y) - 7, 14, 14),
                "x": muzzle_x,
                "y": muzzle_y,
                "vx": ux * speed,
                "vy": uy * speed,
                "speed": speed,
                "traveled": 0.0,
                "max_range": self.PLASMA_MAX_RANGE,
                "damage": float(damage),
                "owner": owner,
                "angle": math.degrees(math.atan2(-uy, ux)),
                "trail": [(int(muzzle_x), int(muzzle_y))],
            }
        )
        if effects is not None:
            effects.spawn_muzzle_flash(muzzle_x, muzzle_y, ang_rad)
        return True

    def spawn_enemy_bullet(self, state, x, y, dx, dy, speed, damage):
        if len(state.enemy_bullets) >= MAX_ENEMY_BULLETS:
            return False
        dist = max(1e-4, math.hypot(dx, dy))
        state.enemy_bullets.append(
            {
                "rect": pygame.Rect(int(x) - 8, int(y) - 8, 16, 16),
                "x": float(x),
                "y": float(y),
                "vx": (dx / dist) * float(speed),
                "vy": (dy / dist) * float(speed),
                "damage": int(damage),
            }
        )
        return True

    def update(self, dt_ms, state, effects):
        self.anim_ms += dt_ms
        dt_scale = max(0.0, dt_ms / 16.6667)
        smap = state.station_map
        world_w = smap.world_w if smap is not None else WORLD_W
        world_h = smap.world_h if smap is not None else WORLD_H

        # 1. Dan Plasma cua nguoi choi & Security Officer
        for b in state.bullets[:]:
            b["trail"].append((int(b["x"]), int(b["y"])))
            if len(b["trail"]) > 8:
                b["trail"].pop(0)
            b["x"] += b["vx"] * dt_scale
            b["y"] += b["vy"] * dt_scale
            b["traveled"] += b["speed"] * dt_scale
            b["rect"].center = (int(b["x"]), int(b["y"]))

            # Het tam bay hoac cham tuong/vat can -> hieu ung theo chat lieu (kim loai/be tong/alien)
            hit_wall, mat = (smap.point_hit_material(b["x"], b["y"]) if smap is not None else (False, None))
            if (
                b["traveled"] >= b["max_range"]
                or b["x"] < 0
                or b["x"] > world_w
                or b["y"] < 0
                or b["y"] > world_h
                or hit_wall
            ):
                if hit_wall and mat == "metal":
                    effects.spawn_plasma_impact(b["x"], b["y"], color=(255, 212, 72))
                    state.add_particles(b["x"], b["y"], (255, 212, 72), count=5)
                elif hit_wall and mat == "concrete":
                    effects.spawn_plasma_fade(b["x"], b["y"], color=(190, 200, 215))
                    state.add_particles(b["x"], b["y"], (185, 195, 210), count=5)
                elif hit_wall and mat == "alien":
                    effects.spawn_plasma_impact(b["x"], b["y"], color=(180, 86, 255))
                    state.add_particles(b["x"], b["y"], (180, 86, 255), count=6)
                else:
                    effects.spawn_plasma_fade(b["x"], b["y"], color=CYAN if b["owner"] == "player" else BLUE)
                if b in state.bullets:
                    state.bullets.remove(b)
                continue

            hit_any = False
            boss = getattr(state, "active_boss", None)
            if boss is not None and boss["hp"] > 0 and boss["rect"].colliderect(b["rect"]):
                from game.skills_and_bosses import damage_target
                effects.spawn_plasma_impact(b["x"], b["y"], color=CYAN if b["owner"] == "player" else BLUE)
                state.play_sfx("bullet_hit", min_gap_ms=90)
                damage_target(state, boss, b["damage"], color=CYAN if b["owner"] == "player" else YELLOW)
                if b in state.bullets:
                    state.bullets.remove(b)
                hit_any = True
            if hit_any:
                continue

            for enemy in state.enemies[:]:
                if not enemy.get("dead") and enemy.get("hp", 0) > 0 and enemy["rect"].colliderect(b["rect"]):
                    from game.skills_and_bosses import damage_target
                    hx, hy = b["x"], b["y"]
                    effects.spawn_plasma_impact(hx, hy, color=CYAN if b["owner"] == "player" else BLUE)
                    state.play_sfx("bullet_hit", min_gap_ms=90)
                    damage_target(state, enemy, b["damage"], color=CYAN if b["owner"] == "player" else YELLOW)
                    if b in state.bullets:
                        state.bullets.remove(b)
                    break

        # 2. Dan cua Alien Tank
        for eb in state.enemy_bullets[:]:
            eb["x"] += eb["vx"] * dt_scale
            eb["y"] += eb["vy"] * dt_scale
            eb["rect"].center = (int(eb["x"]), int(eb["y"]))
            if (
                eb["x"] < 0
                or eb["x"] > world_w
                or eb["y"] < 0
                or eb["y"] > world_h
                or (smap is not None and smap.point_hits_wall(eb["x"], eb["y"]))
            ):
                effects.spawn_plasma_fade(eb["x"], eb["y"], color=ORANGE)
                if eb in state.enemy_bullets:
                    state.enemy_bullets.remove(eb)
                continue
            if eb["rect"].colliderect(state.player):
                dmg = eb["damage"]
                if eb in state.enemy_bullets:
                    state.enemy_bullets.remove(eb)
                state.damage_player(dmg)

    def draw(self, screen, state, sprites, cam_x, cam_y):
        p_frames = sprites.get_anim_frames("plasma_shot_fx")
        p_base = p_frames[int(self.anim_ms // 55) % len(p_frames)] if p_frames else None
        b_sprite = sprites.get("bullet_energy") or sprites.get("bullet_normal")

        for b in state.bullets:
            sx = int(b["x"] - cam_x)
            sy = int(b["y"] - cam_y)
            is_player = b.get("owner") == "player"
            outer_col = BLUE if is_player else (68, 130, 255)
            core_col = CYAN if is_player else (130, 215, 255)

            # Vet sang phia sau (lop ngoai xanh duong + loi cyan sang + dau nhon plasma)
            pts = [(int(px - cam_x), int(py - cam_y)) for px, py in b.get("trail", [])]
            if len(pts) >= 2:
                pts_full = pts + [(sx, sy)]
                pygame.draw.lines(screen, outer_col, False, pts_full, 7)
                pygame.draw.lines(screen, core_col, False, pts_full[-4:], 3)
                pygame.draw.lines(screen, WHITE, False, pts_full[-2:], 2)
                tx_0, ty_0 = pts_full[-2]
                vx, vy = sx - tx_0, sy - ty_0
                vlen = math.hypot(vx, vy)
                if vlen > 0.5:
                    ux, uy = vx / vlen, vy / vlen
                    px_n, py_n = -uy * 4.5, ux * 4.5
                    tip = (sx + int(ux * 10), sy + int(uy * 10))
                    pygame.draw.polygon(screen, WHITE, [tip, (int(sx + px_n), int(sy + py_n)), (int(sx - px_n), int(sy - py_n))])

            # Quang nang luong bao quanh + sprite dan tach tu anh tham chieu
            halo = self._halo_player if is_player else self._halo_ally
            screen.blit(halo, halo.get_rect(center=(sx, sy)))

            if b_sprite is not None:
                rot = pygame.transform.rotate(b_sprite, b.get("angle", 0.0))
                screen.blit(rot, rot.get_rect(center=(sx, sy)))
            elif p_base is not None:
                rot = pygame.transform.rotate(p_base, b.get("angle", 0.0))
                screen.blit(rot, rot.get_rect(center=(sx, sy)))

            # Loi sang trang ben trong vien dan Plasma
            pygame.draw.circle(screen, WHITE, (sx, sy), 3)

        for eb in state.enemy_bullets:
            sx = int(eb["x"] - cam_x)
            sy = int(eb["y"] - cam_y)
            pygame.draw.circle(screen, ORANGE, (sx, sy), 8)
            pygame.draw.circle(screen, RED, (sx, sy), 5)
            pygame.draw.circle(screen, (255, 240, 180), (sx, sy), 2)
