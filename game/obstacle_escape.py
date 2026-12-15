"""
He thong Tu Dong Phat Hien & Thoat Vat Can Thong Minh cho ALIEN HUNTER:
- Tich hop truc tiep vao _move_player (khong tao he thong dieu khien trung lap, giu nguyen PLAYER_MOVE_SPEED).
- Phat hien mac ket thuc su (nguoi choi giu lenh di chuyen nhung vi tri khong tien duoc va cham tuong/vat can/goc ban do).
- Phan biet tuyet doi giua dung yen theo dieu khien va bi mac ket.
- Tu dong chon huong thoat toi uu: uu tien Trai/Phai -> Len/Xuong -> Lui khoi goc -> ket hop A* tren luoi ban do
  khi khu vuc co nhieu chuong ngai vat.
- Chong rung lac (hysteresis + commit window), khong xuyen tuong, khong dich chuyen tuc thoi.
- Uu tien tuyet doi MediaPipe: tra quyen dieu khien ngay khi thoat xong, ngung lenh, doi huong, hoac dang thi trien ky nang/bi khong che.
"""

import heapq
import math
import pygame

from game.station_maps import MAP_COLS, MAP_ROWS


class ObstacleEscapeController:
    """Bo ho tro tu dong thoat vat can tich hop vao vong lap di chuyen cua nhan vat."""

    STUCK_TRIGGER_MS = 170.0
    WINDOW_CHECK_MS = 230.0
    WINDOW_MIN_MOVE_PX = 6.0
    MIN_COMMIT_MS = 200.0
    MAX_ESCAPE_MS = 950.0
    ESCAPE_CLEAR_DIST_PX = 48.0
    PROBE_STEP_PX = 10.0
    PROBE_MAX_PX = 150.0

    def __init__(self):
        self.reset()

    def reset(self):
        self.stuck_ms = 0.0
        self.window_ms = 0.0
        self.anchor_pos = None
        self.escape_active = False
        self.escape_elapsed_ms = 0.0
        self.escape_dir = (0.0, 0.0)
        self.blocked_dir = (0.0, 0.0)
        self.stuck_origin = (0.0, 0.0)
        self.last_escape_dir = (0.0, 0.0)
        self.escape_stalled_ms = 0.0
        self.cooldown_ms = 0.0
        self.used_astar = False

    def can_run(self, state, hand_data):
        """Khong tu dong di chuyen khi dang tung ky nang, ket an, dash/dodge, hoac bi khong che."""
        if state is None or state.station_map is None:
            return False
        if getattr(state, "battle_state", "PLAYING") != "PLAYING":
            return False
        if getattr(state, "player_dead_timer_ms", 0) > 0:
            return False
        if getattr(state, "dash_timer_ms", 0) > 0 or getattr(state, "dodge_timer_ms", 0) > 0:
            return False
        if getattr(state, "player_stun_ms", 0) > 0 or getattr(state, "player_cc_ms", 0) > 0:
            return False
        if isinstance(hand_data, dict) and hand_data.get("special_combo_active", False):
            return False
        exec_st = getattr(state, "active_skill_exec", None)
        if exec_st is not None and exec_st.get("skill_id") in (4, 5, 6, 7) and exec_st.get("phase") == "PREPARATION":
            return False
        return True

    def adjust_input(self, state, smap, ix, iy, dt_ms, hand_data):
        """
        Goi truoc khi lam muot/tinh van toc trong _move_player.
        - Neu nguoi choi KHONG ra lenh di chuyen hoac dang khoa ky nang/khong che: tra nguyen (ix, iy) va reset.
        - Neu dang trong trang thai tu thoat vat can: tra vector thoat muot, hoac tra quyen cho MediaPipe ngay khi da thoat.
        """
        if self.cooldown_ms > 0.0:
            self.cooldown_ms = max(0.0, self.cooldown_ms - dt_ms)

        in_mag = math.hypot(ix, iy)
        if in_mag <= 0.08 or not self.can_run(state, hand_data):
            # Nguoi choi dang dung yen theo dieu khien hoac dang thi trien ky nang -> KHONG bao gio tu di chuyen
            self.stuck_ms = 0.0
            self.window_ms = 0.0
            self.anchor_pos = None
            if self.escape_active:
                self._stop_escape(cooldown_ms=0.0)
            return ix, iy

        if not self.escape_active:
            return ix, iy

        self.escape_elapsed_ms += dt_ms
        nix, niy = ix / in_mag, iy / in_mag
        bx, by = self.blocked_dir
        px, py = float(state.player.centerx), float(state.player.centery)
        escaped_dist = math.hypot(px - self.stuck_origin[0], py - self.stuck_origin[1])

        # 1. Neu nguoi choi chu dong doi huong ro ret so voi huong bi chan va huong moi thong thoang -> tra MediaPipe ngay
        dot_blocked = nix * bx + niy * by
        if dot_blocked < 0.42:
            if self._probe_clearance(smap, state.player, nix, niy, max_dist=36.0) >= 24.0:
                self._stop_escape(cooldown_ms=80.0)
                return ix, iy

        # 2. Sau thoi gian cam ket toi thieu (chong rung lac), kiem tra da thoat khoi vat can chua
        if self.escape_elapsed_ms >= self.MIN_COMMIT_MS:
            backing_out = (self.escape_dir[0] * bx + self.escape_dir[1] * by) < -0.82
            want_clear = self._probe_clearance(smap, state.player, nix, niy, max_dist=54.0)
            if not backing_out:
                # Khi dang ne sang ngang/doc: neu huong muon di da thong thoang -> tra MediaPipe ngay
                if want_clear >= 34.0:
                    self._stop_escape(cooldown_ms=90.0)
                    return ix, iy
                if escaped_dist >= self.ESCAPE_CLEAR_DIST_PX and want_clear >= 22.0:
                    self._stop_escape(cooldown_ms=90.0)
                    return ix, iy
            else:
                # Khi dang lui khoi goc/ngo cut: khong quay lai dam vao cung vat can;
                # khi da lui du xa va co loi re vuong goc thong thoang -> chuyen huong re hoac tra quyen
                if escaped_dist >= self.ESCAPE_CLEAR_DIST_PX:
                    replan_dir, used_astar = self._choose_escape_vector(
                        smap, state.player, nix, niy, exclude_dir=self.escape_dir
                    )
                    if replan_dir is not None and (replan_dir[0] * bx + replan_dir[1] * by) >= -0.4:
                        self.escape_dir = replan_dir
                        self.last_escape_dir = replan_dir
                        self.used_astar = used_astar
                        self.escape_elapsed_ms = 0.0
                        self.stuck_origin = (px, py)
                    else:
                        self._stop_escape(cooldown_ms=90.0)
                        return ix, iy

        # 3. Qua thoi gian toi da -> danh gia lai hoac tra quyen dieu khien de tranh ket vinh vien
        if self.escape_elapsed_ms >= self.MAX_ESCAPE_MS:
            self._stop_escape(cooldown_ms=110.0)
            return ix, iy

        # Giu dung do lon lenh cua nguoi choi (khong thay doi toc do di chuyen thong thuong)
        scale = min(1.0, in_mag)
        return self.escape_dir[0] * scale, self.escape_dir[1] * scale

    def record_move_result(self, state, smap, ix, iy, intended_dx, intended_dy, actual_dx, actual_dy, dt_ms, hand_data):
        """
        Goi ngay sau smap.move_rect_with_collision trong _move_player.
        Phat hien bi mac ket dua tren:
        - Va cham voi tuong, goc ban do, chuong ngai vat, cua khoa.
        - Nguoi choi lien tuc di chuyen nhung vi tri thuc te khong thay doi.
        """
        in_mag = math.hypot(ix, iy)
        if in_mag <= 0.08 or not self.can_run(state, hand_data):
            self.stuck_ms = 0.0
            self.window_ms = 0.0
            self.anchor_pos = None
            return

        intended_move = math.hypot(intended_dx, intended_dy)
        actual_move = math.hypot(actual_dx, actual_dy)
        cur_pos = (float(state.player.centerx), float(state.player.centery))

        # Neu dang trong che do tu thoat nhung huong thoat hien tai cung bi chan -> tinh lai huong thoat (co A*)
        if self.escape_active:
            if intended_move > 0.4 and actual_move < max(0.55, intended_move * 0.25):
                self.escape_stalled_ms += dt_ms
                if self.escape_stalled_ms >= 110.0:
                    self.escape_stalled_ms = 0.0
                    nix, niy = ix / in_mag, iy / in_mag
                    new_dir, used_astar = self._choose_escape_vector(
                        smap, state.player, nix, niy, exclude_dir=self.escape_dir
                    )
                    if new_dir is not None:
                        self.escape_dir = new_dir
                        self.last_escape_dir = new_dir
                        self.used_astar = used_astar
                        self.escape_elapsed_ms = 0.0
            else:
                self.escape_stalled_ms = max(0.0, self.escape_stalled_ms - dt_ms * 1.5)
            return

        if self.cooldown_ms > 0.0:
            self.anchor_pos = cur_pos
            self.window_ms = 0.0
            return

        nix, niy = ix / in_mag, iy / in_mag
        near_obstacle = self._is_blocked_ahead(smap, state.player, nix, niy)

        # Tin hieu 1: Buoc di hien tai bi chan truc tiep boi vat can / goc tuong
        step_blocked = (
            intended_move > 0.45
            and actual_move < max(0.70, intended_move * 0.28)
            and near_obstacle
        )
        if step_blocked:
            self.stuck_ms += dt_ms
        else:
            self.stuck_ms = max(0.0, self.stuck_ms - dt_ms * 1.6)

        # Tin hieu 2: Theo doi tien do dich chuyen thuc te trong cua so thoi gian (~230ms)
        if self.anchor_pos is None:
            self.anchor_pos = cur_pos
            self.window_ms = 0.0
        else:
            self.window_ms += dt_ms
            net_moved = math.hypot(cur_pos[0] - self.anchor_pos[0], cur_pos[1] - self.anchor_pos[1])
            if net_moved >= self.WINDOW_MIN_MOVE_PX * 1.6:
                self.anchor_pos = cur_pos
                self.window_ms = 0.0
            elif self.window_ms >= self.WINDOW_CHECK_MS:
                if net_moved < self.WINDOW_MIN_MOVE_PX and near_obstacle:
                    self.stuck_ms = max(self.stuck_ms, self.STUCK_TRIGGER_MS)
                self.anchor_pos = cur_pos
                self.window_ms = 0.0

        # Kich hoat tu dong tim duong thoat khi xac nhan bi mac ket
        if self.stuck_ms >= self.STUCK_TRIGGER_MS:
            esc_dir, used_astar = self._choose_escape_vector(smap, state.player, nix, niy)
            if esc_dir is not None:
                self.escape_active = True
                self.escape_elapsed_ms = 0.0
                self.escape_stalled_ms = 0.0
                self.escape_dir = esc_dir
                self.last_escape_dir = esc_dir
                self.blocked_dir = (nix, niy)
                self.stuck_origin = cur_pos
                self.used_astar = used_astar
                self.stuck_ms = 0.0
                self.window_ms = 0.0
                self.anchor_pos = cur_pos

    def _stop_escape(self, cooldown_ms=90.0):
        self.escape_active = False
        self.escape_elapsed_ms = 0.0
        self.escape_stalled_ms = 0.0
        self.stuck_ms = 0.0
        self.window_ms = 0.0
        self.anchor_pos = None
        self.used_astar = False
        self.cooldown_ms = max(self.cooldown_ms, cooldown_ms)

    def _rect_collides(self, smap, test_rect):
        min_x = int(round(smap.tile_w))
        min_y = int(round(smap.tile_h))
        max_x = smap.world_w - min_x - test_rect.width
        max_y = smap.world_h - min_y - test_rect.height
        if test_rect.x < min_x or test_rect.x > max_x or test_rect.y < min_y or test_rect.y > max_y:
            return True
        for wall in smap.get_all_solid_rects():
            if test_rect.colliderect(wall):
                return True
        return False

    def _is_blocked_ahead(self, smap, player_rect, dx_unit, dy_unit):
        """Kiem tra nhan vat co dang cham / bi chan phia truoc boi tuong, goc ban do hoac chuong ngai vat khong."""
        probe = player_rect.move(int(round(dx_unit * 6.0)), int(round(dy_unit * 6.0)))
        if self._rect_collides(smap, probe):
            return True
        # Kiem tra them 2 goc nhe de bat dung truong hop kep giua 2 vat can
        probe_far = player_rect.move(int(round(dx_unit * 12.0)), int(round(dy_unit * 12.0)))
        return self._rect_collides(smap, probe_far)

    def _probe_clearance(self, smap, player_rect, ux, uy, max_dist=None):
        """Do khoang trong lien tuc (pixel) theo huong (ux, uy) ma khong va cham vat can."""
        limit = self.PROBE_MAX_PX if max_dist is None else max_dist
        step = self.PROBE_STEP_PX
        dist = 0.0
        while dist + step <= limit:
            nxt = dist + step
            test_rect = player_rect.move(int(round(ux * nxt)), int(round(uy * nxt)))
            if self._rect_collides(smap, test_rect):
                break
            dist = nxt
        return dist

    def _open_space_bonus(self, smap, player_rect, ux, uy, travel_dist):
        """Danh gia do thong thoang tai diem dich (uu tien huong co khoang trong va it vat can)."""
        if travel_dist < 12.0:
            return 0.0
        probe_d = min(travel_dist, 44.0)
        dest = player_rect.move(int(round(ux * probe_d)), int(round(uy * probe_d)))
        free_dirs = 0
        for cx, cy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if not self._rect_collides(smap, dest.move(cx * 18, cy * 18)):
                free_dirs += 1
        return free_dirs * 10.0

    def _score_candidate(self, smap, player_rect, ux, uy, bx, by, tier_bonus, exclude_dir=None):
        """Cham diem huong thoat: khoang trong + do mo + tranh dao huong rung lac + tranh huong vua bi chan."""
        if exclude_dir is not None:
            if ux * exclude_dir[0] + uy * exclude_dir[1] > 0.85:
                return -9999.0

        clearance = self._probe_clearance(smap, player_rect, ux, uy)
        if clearance < 14.0:
            return -9999.0

        # Neu di theo huong thoat nay mot doan ngan, kiem tra xem co vong qua duoc vat can de di tiep theo (bx, by) khong
        bypass_bonus = 0.0
        step_d = min(clearance, 52.0)
        shifted = player_rect.move(int(round(ux * step_d)), int(round(uy * step_d)))
        if self._probe_clearance(smap, shifted, bx, by, max_dist=48.0) >= 26.0:
            bypass_bonus = 45.0

        open_bonus = self._open_space_bonus(smap, player_rect, ux, uy, clearance)

        # Uu tien giu nhat quan voi huong thoat truoc do de khong bi rung lac trai/phai o goc tuong
        lx, ly = self.last_escape_dir
        continuity = 0.0
        if lx != 0.0 or ly != 0.0:
            continuity = (ux * lx + uy * ly) * 18.0

        return clearance + bypass_bonus + open_bonus + tier_bonus + continuity

    def _choose_escape_vector(self, smap, player_rect, bx, by, exclude_dir=None):
        """
        Chon huong thoat thong minh theo dung thu tu uu tien:
        1. Thu sang Trai / Phai (va 2 huong vuong goc).
        2. Neu van bi chan, thu Len / Xuong.
        3. Neu khu vuc nhieu vat can / kep giua 2 vat can, ket hop A* tim duong vong.
        4. Neu can thiet, di chuyen lui de thoat khoi goc tuong.
        """
        best_dir = None
        best_score = -9999.0

        # Nhom 1: Trai / Phai va 2 huong vuong goc (LOAI TRU huong bi chan va huong lui thang)
        lateral_candidates = []
        for cx, cy in ((-1.0, 0.0), (1.0, 0.0), (-by, bx), (by, -bx)):
            clen = math.hypot(cx, cy)
            if clen < 0.1:
                continue
            ux, uy = cx / clen, cy / clen
            dot_b = ux * bx + uy * by
            if abs(dot_b) > 0.72:
                continue
            lateral_candidates.append((ux, uy))

        for ux, uy in lateral_candidates:
            sc = self._score_candidate(smap, player_rect, ux, uy, bx, by, tier_bonus=22.0, exclude_dir=exclude_dir)
            if sc > best_score:
                best_score = sc
                best_dir = (ux, uy)

        # Nhom 2: Neu Trai/Phai bi chan hoac hep -> thu Len / Xuong (loai tru huong bi chan va lui thang)
        if best_dir is None or best_score < 85.0:
            for ux, uy in ((0.0, -1.0), (0.0, 1.0)):
                if abs(ux * bx + uy * by) > 0.72:
                    continue
                sc = self._score_candidate(smap, player_rect, ux, uy, bx, by, tier_bonus=16.0, exclude_dir=exclude_dir)
                if sc > best_score:
                    best_score = sc
                    best_dir = (ux, uy)

        # Nhom 3: Neu khu vuc co nhieu vat can (ket giua 2 vat can / ngo cut) -> dung A* tren luoi ban do
        if best_dir is None or best_score < 95.0:
            astar_dir = self._astar_escape_direction(smap, player_rect, bx, by)
            if astar_dir is not None:
                sc = self._score_candidate(
                    smap, player_rect, astar_dir[0], astar_dir[1], bx, by, tier_bonus=28.0, exclude_dir=exclude_dir
                )
                if sc > best_score:
                    best_score = sc
                    best_dir = astar_dir
                    return best_dir, True

        # Nhom 4: Neu van bi chan trong goc tuong -> lui lai va lui cheo de thoat khoi goc
        if best_dir is None or best_score < 65.0:
            inv_bx, inv_by = -bx, -by
            back_candidates = [
                (inv_bx, inv_by),
                (inv_bx * 0.707 - inv_by * 0.707, inv_bx * 0.707 + inv_by * 0.707),
                (inv_bx * 0.707 + inv_by * 0.707, -inv_bx * 0.707 + inv_by * 0.707),
            ]
            for ux, uy in back_candidates:
                ulen = math.hypot(ux, uy)
                if ulen < 0.1:
                    continue
                ux, uy = ux / ulen, uy / ulen
                sc = self._score_candidate(smap, player_rect, ux, uy, bx, by, tier_bonus=6.0, exclude_dir=exclude_dir)
                if sc > best_score:
                    best_score = sc
                    best_dir = (ux, uy)

        if best_dir is not None:
            return best_dir, False
        return None, False

    def _astar_escape_direction(self, smap, player_rect, bx, by):
        """
        Thuat toan A* nhe tren luoi ban do (toi da ~220 nut) de tim duong vong qua cum nhieu chuong ngai vat.
        Tim o thong thoang nhat theo huong nguoi choi muon di (hoac o rong gan nhat) va tra ve vector buoc tiep theo.
        """
        tw = max(1.0, float(smap.tile_w))
        th = max(1.0, float(smap.tile_h))
        sc = max(1, min(MAP_COLS - 2, int(player_rect.centerx / tw)))
        sr = max(1, min(MAP_ROWS - 2, int(player_rect.centery / th)))

        locked_cells = set()
        for door in smap.doors:
            if door.get("locked"):
                for c, r in door.get("tiles", []):
                    locked_cells.add((c, r))

        def walkable(c, r):
            if c <= 0 or c >= MAP_COLS - 1 or r <= 0 or r >= MAP_ROWS - 1:
                return False
            if smap.grid[r][c] in ("#", "O"):
                return False
            if (c, r) in locked_cells:
                return False
            return True

        # Tim o dich (goal) thong thoang uu tien phia truoc huong (bx, by) cach 2..4 o
        goal = None
        best_g_score = -9999.0
        for dr in range(-4, 5):
            for dc in range(-4, 5):
                if dc == 0 and dr == 0:
                    continue
                nc, nr = sc + dc, sr + dr
                if not walkable(nc, nr):
                    continue
                # Uu tien o co nhieu o lan can trong (khong phai ngo cut)
                neighbors_free = sum(
                    1 for ac, ar in ((1, 0), (-1, 0), (0, 1), (0, -1)) if walkable(nc + ac, nr + ar)
                )
                if neighbors_free < 2:
                    continue
                dist = math.hypot(dc, dr)
                align = (dc * bx + dr * by) / max(1e-4, dist)
                score = align * 12.0 + neighbors_free * 3.0 - abs(dist - 2.6) * 2.0
                if score > best_g_score:
                    best_g_score = score
                    goal = (nc, nr)

        if goal is None or goal == (sc, sr):
            return None

        start = (sc, sr)
        open_heap = [(0.0, 0.0, start)]
        came_from = {start: None}
        g_cost = {start: 0.0}
        visited = 0
        dirs = ((1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0))

        found = False
        while open_heap and visited < 220:
            _, cur_g, cur = heapq.heappop(open_heap)
            if cur == goal:
                found = True
                break
            visited += 1
            cc, cr = cur
            for dc, dr, step_cost in dirs:
                nc, nr = cc + dc, cr + dr
                if not walkable(nc, nr):
                    continue
                nxt = (nc, nr)
                ng = cur_g + step_cost
                if ng < g_cost.get(nxt, 1e9):
                    g_cost[nxt] = ng
                    came_from[nxt] = cur
                    h = abs(goal[0] - nc) + abs(goal[1] - nr)
                    heapq.heappush(open_heap, (ng + h, ng, nxt))

        if not found:
            return None

        # Truy vet buoc dau tien sau o start
        node = goal
        while came_from.get(node) is not None and came_from[node] != start:
            node = came_from[node]
        tx = (node[0] + 0.5) * tw
        ty = (node[1] + 0.5) * th
        vx = tx - float(player_rect.centerx)
        vy = ty - float(player_rect.centery)
        vlen = math.hypot(vx, vy)
        if vlen < 1e-3:
            return None
        return (vx / vlen, vy / vlen)
