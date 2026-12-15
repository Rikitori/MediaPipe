"""
Quan ly hieu ung chien dau Sci-Fi cho ALIEN HUNTER - ABANDONED SPACE STATION:
- Muzzle Flash tai dau sung (anh sang loe xanh cyan/trang + tia sang dinh huong + hat tia lua)
- Va cham nang luong + tia dien nho khi trung quai + vong xung kich
- Hieu ung bien mat nhe khi dan cham tuong hoac het tam bay
- Hieu ung tan bien nang luong + no Plasma + hoat anh bien mat khi tieu diet quai
- Hieu ung thu thap vat pham (vong sang mo rong + hat nang luong bay len)
"""

import math
import random
import pygame

from game.config import BLUE, CYAN, GOLD, GREEN, WHITE


class EffectManager:
    MAX_EFFECTS = 48
    MAX_EFFECTS_LOW_FX = 18

    def __init__(self):
        self.effects = []          # Sprite-sheet animations (st_alien_*_death, fx_explosion, fx_hit)
        self.muzzle_flashes = []   # Loe sang dau sung Plasma
        self.plasma_impacts = []   # Va cham nang luong + tia dien nho
        self.plasma_fades = []     # Hieu ung tan bien khi dan het tam / cham tuong
        self.dissolve_rings = []   # Vong nang luong & manh vo khi tieu diet quai
        self.pickup_bursts = []    # Hieu ung sang khi thu thap vat pham
        self.rescue_pulses = []    # Hieu ung quet holo & hat nang luong trong qua trinh giai cuu
        self.rescue_bursts = []    # Hieu ung bung sang khi hoan thanh giai cuu phi hanh doan
        self.low_fx_mode = False
        self._glow_cache = {}

    def _get_glow_surf(self, radius, color, alpha):
        key = (int(radius) // 2 * 2, color, int(alpha) // 16 * 16)
        surf = self._glow_cache.get(key)
        if surf is not None:
            return surf
        r = max(2, int(radius))
        s = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
        c = (r + 2, r + 2)
        pygame.draw.circle(s, (*color, max(0, min(255, int(alpha * 0.45)))), c, r)
        pygame.draw.circle(s, (*color, max(0, min(255, int(alpha)))), c, max(2, int(r * 0.54)))
        if len(self._glow_cache) > 128:
            self._glow_cache.clear()
        self._glow_cache[key] = s
        return s

    def clear(self):
        self.effects.clear()
        self.muzzle_flashes.clear()
        self.plasma_impacts.clear()
        self.plasma_fades.clear()
        self.dissolve_rings.clear()
        self.pickup_bursts.clear()
        self.rescue_pulses.clear()
        self.rescue_bursts.clear()

    def spawn(self, anim_key, x, y, fps=14.0):
        cap = self.MAX_EFFECTS_LOW_FX if self.low_fx_mode else self.MAX_EFFECTS
        if len(self.effects) >= cap:
            self.effects.pop(0)
        self.effects.append(
            {
                "anim_key": anim_key,
                "x": float(x),
                "y": float(y),
                "fps": float(fps),
                "elapsed_ms": 0.0,
                "frame_idx": 0,
            }
        )

    def spawn_muzzle_flash(self, x, y, angle_rad):
        """Anh sang loe dau sung Plasma da tia + loi sang (ton tai ~105ms)."""
        if len(self.muzzle_flashes) >= 8:
            self.muzzle_flashes.pop(0)
        self.muzzle_flashes.append(
            {
                "x": float(x),
                "y": float(y),
                "angle": float(angle_rad),
                "elapsed_ms": 0.0,
                "duration_ms": 105.0,
            }
        )

    def spawn_plasma_impact(self, x, y, color=CYAN):
        """Hieu ung va cham nang luong + tia dien + tia lua khi trung quai."""
        if len(self.plasma_impacts) >= (10 if self.low_fx_mode else 24):
            self.plasma_impacts.pop(0)
        bolts = []
        bolt_count = 3 if self.low_fx_mode else 6
        for _ in range(bolt_count):
            ang = random.uniform(0, math.tau)
            length = random.uniform(15.0, 29.0)
            mid_ang = ang + random.uniform(-0.48, 0.48)
            mid_len = length * 0.52
            bolts.append(
                (
                    (math.cos(mid_ang) * mid_len, math.sin(mid_ang) * mid_len),
                    (math.cos(ang) * length, math.sin(ang) * length),
                )
            )
        self.plasma_impacts.append(
            {
                "x": float(x),
                "y": float(y),
                "color": color,
                "bolts": bolts,
                "elapsed_ms": 0.0,
                "duration_ms": 220.0,
            }
        )

    def spawn_plasma_fade(self, x, y, color=CYAN):
        """Hieu ung bien mat nhe khi dan Plasma het tam bay hoac cham tuong."""
        if len(self.plasma_fades) >= 18:
            self.plasma_fades.pop(0)
        self.plasma_fades.append(
            {
                "x": float(x),
                "y": float(y),
                "color": color,
                "elapsed_ms": 0.0,
                "duration_ms": 180.0,
            }
        )

    def spawn_energy_dissolve(self, x, y, color=CYAN):
        """Hieu ung no & tan bien nang luong Sci-Fi khi tieu diet quai."""
        if len(self.dissolve_rings) >= 14:
            self.dissolve_rings.pop(0)
        sparks = []
        for _ in range(6 if self.low_fx_mode else 14):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(1.2, 4.0)
            sparks.append([float(x), float(y), math.cos(ang) * spd, math.sin(ang) * spd - 0.5])
        self.dissolve_rings.append(
            {
                "x": float(x),
                "y": float(y),
                "color": color,
                "sparks": sparks,
                "elapsed_ms": 0.0,
                "duration_ms": 420.0,
            }
        )

    def spawn_pickup_fx(self, x, y, color=GOLD):
        """Hieu ung Pixel Art sang ruc ro khi thu thap vat pham nhiem vu."""
        if len(self.pickup_bursts) >= 10:
            self.pickup_bursts.pop(0)
        motes = []
        for _ in range(5 if self.low_fx_mode else 12):
            ang = random.uniform(0, math.tau)
            dist = random.uniform(8.0, 24.0)
            motes.append([float(x) + math.cos(ang) * dist, float(y) + math.sin(ang) * dist * 0.65, random.uniform(-2.8, -1.3)])
        self.pickup_bursts.append(
            {
                "x": float(x),
                "y": float(y),
                "color": color,
                "motes": motes,
                "elapsed_ms": 0.0,
                "duration_ms": 480.0,
            }
        )

    def spawn_rescue_channel_fx(self, x, y, color=GREEN):
        """Hieu ung hinh anh holo nang luong trong qua trinh giu 2 ngon tay trai giai cuu phi hanh doan."""
        if len(self.rescue_pulses) >= (6 if self.low_fx_mode else 14):
            self.rescue_pulses.pop(0)
        motes = []
        for _ in range(3 if self.low_fx_mode else 6):
            ox = random.uniform(-22.0, 22.0)
            oy = random.uniform(-10.0, 18.0)
            motes.append([float(x) + ox, float(y) + oy, random.uniform(-2.4, -1.1)])
        self.rescue_pulses.append(
            {
                "x": float(x),
                "y": float(y),
                "color": color,
                "motes": motes,
                "elapsed_ms": 0.0,
                "duration_ms": 380.0,
            }
        )

    def spawn_rescue_complete_fx(self, x, y, color=GOLD):
        """Hieu ung bung sang Sci-Fi Pixel Art khi giai cuu thanh cong phi hanh doan."""
        if len(self.rescue_bursts) >= 6:
            self.rescue_bursts.pop(0)
        sparks = []
        for _ in range(8 if self.low_fx_mode else 18):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(1.4, 3.8)
            sparks.append([float(x), float(y), math.cos(ang) * spd, math.sin(ang) * spd - 0.8])
        self.rescue_bursts.append(
            {
                "x": float(x),
                "y": float(y),
                "color": color,
                "sparks": sparks,
                "elapsed_ms": 0.0,
                "duration_ms": 620.0,
            }
        )

    def update(self, dt_ms, sprites=None):
        if dt_ms <= 0:
            return
        dt_scale = dt_ms / 16.6667

        for fx in self.effects[:]:
            frames = sprites.get_anim_frames(fx["anim_key"]) if sprites is not None else []
            n = max(1, len(frames))
            step_ms = 1000.0 / max(1.0, fx["fps"])
            fx["elapsed_ms"] += dt_ms
            idx = int(fx["elapsed_ms"] // step_ms)
            if idx >= n:
                self.effects.remove(fx)
            else:
                fx["frame_idx"] = idx

        for mf in self.muzzle_flashes[:]:
            mf["elapsed_ms"] += dt_ms
            if mf["elapsed_ms"] >= mf["duration_ms"]:
                self.muzzle_flashes.remove(mf)

        for imp in self.plasma_impacts[:]:
            imp["elapsed_ms"] += dt_ms
            if imp["elapsed_ms"] >= imp["duration_ms"]:
                self.plasma_impacts.remove(imp)

        for fd in self.plasma_fades[:]:
            fd["elapsed_ms"] += dt_ms
            if fd["elapsed_ms"] >= fd["duration_ms"]:
                self.plasma_fades.remove(fd)

        for dr in self.dissolve_rings[:]:
            dr["elapsed_ms"] += dt_ms
            for sp in dr["sparks"]:
                sp[0] += sp[2] * dt_scale
                sp[1] += sp[3] * dt_scale
            if dr["elapsed_ms"] >= dr["duration_ms"]:
                self.dissolve_rings.remove(dr)

        for pb in self.pickup_bursts[:]:
            pb["elapsed_ms"] += dt_ms
            for mt in pb["motes"]:
                mt[1] += mt[2] * dt_scale
            if pb["elapsed_ms"] >= pb["duration_ms"]:
                self.pickup_bursts.remove(pb)

        for rp in self.rescue_pulses[:]:
            rp["elapsed_ms"] += dt_ms
            for mt in rp["motes"]:
                mt[1] += mt[2] * dt_scale
            if rp["elapsed_ms"] >= rp["duration_ms"]:
                self.rescue_pulses.remove(rp)

        for rb in self.rescue_bursts[:]:
            rb["elapsed_ms"] += dt_ms
            for sp in rb["sparks"]:
                sp[0] += sp[2] * dt_scale
                sp[1] += sp[3] * dt_scale
            if rb["elapsed_ms"] >= rb["duration_ms"]:
                self.rescue_bursts.remove(rb)

    def draw(self, screen, sprites, cam_x, cam_y):
        # 1. Sprite-sheet animations (quai tan bien, no, hit)
        for fx in self.effects:
            frames = sprites.get_anim_frames(fx["anim_key"])
            if frames and fx["frame_idx"] < len(frames):
                img = frames[fx["frame_idx"]]
                sx = int(fx["x"] - cam_x)
                sy = int(fx["y"] - cam_y)
                screen.blit(img, img.get_rect(center=(sx, sy)))

        # 2. Muzzle Flash tai dau sung (quang sang cyan + tia chinh + 2 tia phu + loi trang)
        for mf in self.muzzle_flashes:
            ratio = max(0.0, 1.0 - mf["elapsed_ms"] / mf["duration_ms"])
            sx = int(mf["x"] - cam_x)
            sy = int(mf["y"] - cam_y)
            ang = mf["angle"]
            glow_r = max(6, int(24 * ratio))
            glow = self._get_glow_surf(glow_r, CYAN, int(155 * ratio))
            screen.blit(glow, glow.get_rect(center=(sx, sy)))
            tip_len = int(22 * ratio) + 5
            tx = sx + int(math.cos(ang) * tip_len)
            ty = sy + int(math.sin(ang) * tip_len)
            pygame.draw.line(screen, CYAN, (sx, sy), (tx, ty), max(2, int(6 * ratio)))
            for side in (-0.42, 0.42):
                sl = tip_len * 0.55
                pygame.draw.line(
                    screen,
                    BLUE,
                    (sx, sy),
                    (sx + int(math.cos(ang + side) * sl), sy + int(math.sin(ang + side) * sl)),
                    max(1, int(3 * ratio)),
                )
            pygame.draw.circle(screen, WHITE, (sx, sy), max(2, int(7 * ratio)))

        # 3. Va cham nang luong + tia dien nho khi trung quai
        for imp in self.plasma_impacts:
            prog = imp["elapsed_ms"] / imp["duration_ms"]
            inv = max(0.0, 1.0 - prog)
            sx = int(imp["x"] - cam_x)
            sy = int(imp["y"] - cam_y)
            col = imp["color"]
            ring_r = int(8 + prog * 26)
            glow = self._get_glow_surf(max(6, int(20 * inv)), col, int(165 * inv))
            screen.blit(glow, glow.get_rect(center=(sx, sy)))
            pygame.draw.circle(screen, col, (sx, sy), ring_r, 2)
            if inv > 0.30:
                pygame.draw.circle(screen, WHITE, (sx, sy), max(2, int(8 * inv)))
            for (mx, my), (ex, ey) in imp["bolts"]:
                scale = 0.6 + 0.55 * prog
                p_mid = (sx + int(mx * scale), sy + int(my * scale))
                p_end = (sx + int(ex * scale), sy + int(ey * scale))
                pygame.draw.lines(screen, WHITE if inv > 0.52 else col, False, [(sx, sy), p_mid, p_end], 2)

        # 4. Hieu ung tan bien khi dan het tam bay / cham tuong
        for fd in self.plasma_fades:
            prog = fd["elapsed_ms"] / fd["duration_ms"]
            inv = max(0.0, 1.0 - prog)
            sx = int(fd["x"] - cam_x)
            sy = int(fd["y"] - cam_y)
            r = max(2, int(11 * (1.0 - prog * 0.45) + prog * 7))
            glow = self._get_glow_surf(max(4, int(14 * inv)), fd["color"], int(125 * inv))
            screen.blit(glow, glow.get_rect(center=(sx, sy)))
            pygame.draw.circle(screen, fd["color"], (sx, sy), r, 1)

        # 5. Vong no tan bien nang luong khi tieu diet quai
        for dr in self.dissolve_rings:
            prog = dr["elapsed_ms"] / dr["duration_ms"]
            inv = max(0.0, 1.0 - prog)
            sx = int(dr["x"] - cam_x)
            sy = int(dr["y"] - cam_y)
            col = dr["color"]
            rad = int(14 + prog * 44)
            if inv > 0.25:
                glow = self._get_glow_surf(max(8, int(26 * inv)), col, int(140 * inv))
                screen.blit(glow, glow.get_rect(center=(sx, sy)))
            pygame.draw.circle(screen, col, (sx, sy), rad, 2)
            pygame.draw.circle(screen, CYAN, (sx, sy), max(4, int(rad * 0.62)), 2)
            for sp in dr["sparks"]:
                psx, psy = int(sp[0] - cam_x), int(sp[1] - cam_y)
                sz = max(2, int(4.5 * inv))
                pygame.draw.circle(screen, WHITE if inv > 0.55 else col, (psx, psy), sz)

        # 6. Hieu ung thu thap vat pham (vong holo kim cuong Pixel Art + hat sang bay len)
        for pb in self.pickup_bursts:
            prog = pb["elapsed_ms"] / pb["duration_ms"]
            inv = max(0.0, 1.0 - prog)
            sx = int(pb["x"] - cam_x)
            sy = int(pb["y"] - cam_y)
            col = pb["color"]
            rad = int(14 + prog * 40)
            glow = self._get_glow_surf(max(6, int(22 * inv)), col, int(135 * inv))
            screen.blit(glow, glow.get_rect(center=(sx, sy)))
            pygame.draw.circle(screen, col, (sx, sy), rad, 2)
            d_rad = max(5, int(rad * 0.72))
            diamond = [(sx, sy - d_rad), (sx + d_rad, sy), (sx, sy + d_rad), (sx - d_rad, sy)]
            pygame.draw.polygon(screen, WHITE, diamond, 2)
            for mt in pb["motes"]:
                mx, my = int(mt[0] - cam_x), int(mt[1] - cam_y)
                sz = max(2, int(4 * inv))
                pygame.draw.rect(screen, WHITE if inv > 0.5 else col, (mx - sz // 2, my - sz // 2, sz, sz))

        # 7. Hieu ung trong qua trinh giai cuu phi hanh doan (vong quet holo nang len + hat sinh hoc)
        for rp in self.rescue_pulses:
            prog = rp["elapsed_ms"] / rp["duration_ms"]
            inv = max(0.0, 1.0 - prog)
            sx = int(rp["x"] - cam_x)
            sy = int(rp["y"] - cam_y)
            col = rp["color"]
            ring_y = sy + 14 - int(prog * 34)
            rx_w = int(28 + prog * 10)
            ry_h = max(8, int(rx_w * 0.48))
            pygame.draw.ellipse(screen, GREEN if prog < 0.5 else col, (sx - rx_w, ring_y - ry_h, rx_w * 2, ry_h * 2), 2)
            for mt in rp["motes"]:
                mx, my = int(mt[0] - cam_x), int(mt[1] - cam_y)
                pygame.draw.rect(screen, WHITE if inv > 0.55 else GOLD, (mx - 1, my - 2, 3, 5))

        # 8. Hieu ung hoan thanh giai cuu phi hanh doan
        for rb in self.rescue_bursts:
            prog = rb["elapsed_ms"] / rb["duration_ms"]
            inv = max(0.0, 1.0 - prog)
            sx = int(rb["x"] - cam_x)
            sy = int(rb["y"] - cam_y)
            col = rb["color"]
            rad = int(16 + prog * 56)
            if inv > 0.2:
                glow = self._get_glow_surf(max(8, int(30 * inv)), GOLD, int(155 * inv))
                screen.blit(glow, glow.get_rect(center=(sx, sy)))
            pygame.draw.circle(screen, GOLD, (sx, sy), rad, 3)
            pygame.draw.circle(screen, col, (sx, sy), max(6, int(rad * 0.65)), 2)
            d_rad = max(6, int(rad * 0.85))
            pygame.draw.polygon(screen, WHITE, [(sx, sy - d_rad), (sx + d_rad, sy), (sx, sy + d_rad), (sx - d_rad, sy)], 2)
            for sp in rb["sparks"]:
                psx, psy = int(sp[0] - cam_x), int(sp[1] - cam_y)
                sz = max(2, int(5 * inv))
                pygame.draw.rect(screen, WHITE if inv > 0.5 else GOLD, (psx - sz // 2, psy - sz // 2, sz, sz))
