"""
He thong AI Tu Dong Dieu Khien Nhan Vat (AI Auto-Play Mode) cho ALIEN HUNTER:
- Tim duong bang thuat toan BFS tren luoi ban do (tranh tuong '#', vat can 'O' va cua khoa).
- Cache duong di (~220ms/lan) de toi uu FPS cho may pho thong.
- Phat hien mac ket (stuck detection) & tu doi huong thay the.
- Tu dong tim vat pham nhiem vu, tim quai vat gan nhat/nguy hiem nhat, giu khoang cach an toan,
  ne dan dich / ho den / thien thach, huong ve muc tieu va ban/dung ky nang thong minh.
- Khong ban lien tuc khi khong co muc tieu. Khong can webcam.
"""

from collections import deque
import math

from game.station_maps import MAP_COLS, MAP_ROWS


class _AINavigatorState:
    def __init__(self):
        self.map_uid = None
        self.last_bfs_ms = -9999
        self.goal_cell = None
        self.path_cells = []
        self.stuck_check_ms = 0
        self.stuck_origin = None
        self.unstuck_until_ms = 0
        self.unstuck_dir = (0.0, 0.0)


_NAV = _AINavigatorState()


def reset_ai_navigator():
    """Khoi tao lai trang thai dieu huong AI sach se khi chuyen man (khong tao controller trung lap)."""
    _NAV.map_uid = None
    _NAV.last_bfs_ms = -9999
    _NAV.goal_cell = None
    _NAV.path_cells = []
    _NAV.stuck_check_ms = 0
    _NAV.stuck_origin = None
    _NAV.unstuck_until_ms = 0
    _NAV.unstuck_dir = (0.0, 0.0)


def _world_to_cell(smap, wx, wy):
    c = max(1, min(MAP_COLS - 2, int(wx / max(1.0, smap.tile_w))))
    r = max(1, min(MAP_ROWS - 2, int(wy / max(1.0, smap.tile_h))))
    return (c, r)


def _cell_to_world(smap, col, row):
    return (int((col + 0.5) * smap.tile_w), int((row + 0.5) * smap.tile_h))


def _is_cell_walkable(smap, col, row, locked_cells):
    if col < 0 or col >= MAP_COLS or row < 0 or row >= MAP_ROWS:
        return False
    ch = smap.grid[row][col]
    if ch in ("#", "O"):
        return False
    if (col, row) in locked_cells:
        return False
    return True


def _nearest_walkable_cell(smap, col, row, locked_cells):
    if _is_cell_walkable(smap, col, row, locked_cells):
        return (col, row)
    for rad in range(1, 5):
        for dr in range(-rad, rad + 1):
            for dc in range(-rad, rad + 1):
                nc, nr = col + dc, row + dr
                if _is_cell_walkable(smap, nc, nr, locked_cells):
                    return (nc, nr)
    return (col, row)


def _bfs_path(smap, start_cell, goal_cell):
    locked_cells = set()
    for door in smap.doors:
        if door.get("locked"):
            for c, r in door.get("tiles", []):
                locked_cells.add((c, r))

    start = _nearest_walkable_cell(smap, start_cell[0], start_cell[1], locked_cells)
    goal = _nearest_walkable_cell(smap, goal_cell[0], goal_cell[1], locked_cells)
    if start == goal:
        return [goal]

    q = deque([start])
    parent = {start: None}
    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))

    while q:
        cur = q.popleft()
        if cur == goal:
            break
        cc, cr = cur
        for dc, dr in dirs:
            nc, nr = cc + dc, cr + dr
            if (nc, nr) in parent:
                continue
            if not _is_cell_walkable(smap, nc, nr, locked_cells):
                continue
            # Tranh cat cheo qua goc tuong
            if dc != 0 and dr != 0:
                if not (_is_cell_walkable(smap, cc + dc, cr, locked_cells) and _is_cell_walkable(smap, cc, cr + dr, locked_cells)):
                    continue
            parent[(nc, nr)] = cur
            q.append((nc, nr))

    if goal not in parent:
        return [goal]

    path = []
    cur = goal
    while cur is not None:
        path.append(cur)
        cur = parent[cur]
    path.reverse()
    return path


def _safe_steer_around_walls(smap, px, py, vx, vy):
    """Kiem tra huong di chuyen hop le de nhan vat khong dam dau vao tuong/vat can."""
    mag = math.hypot(vx, vy)
    if mag < 1e-4:
        return (0.0, 0.0)
    ux, uy = vx / mag, vy / mag
    probe = 46.0
    if not smap.point_hits_wall(px + ux * probe, py + uy * probe):
        return (ux, uy)

    # Thu xoay goc +-45, +-90 do de tim duong tranh vat can
    base_ang = math.atan2(uy, ux)
    for delta in (0.65, -0.65, 1.25, -1.25, 1.85, -1.85, math.pi):
        ca = base_ang + delta
        cx, cy = math.cos(ca), math.sin(ca)
        if not smap.point_hits_wall(px + cx * probe, py + cy * probe):
            return (cx, cy)
    return (0.0, 0.0)


def compute_ai_actions(state, now):
    """
    Tinh toan hanh dong AI cho frame hien tai:
    - Tra ve move_vec, aim_vec, shoot, use_skill, pickup, rescue.
    """
    smap = getattr(state, "station_map", None)
    if smap is None:
        return {"move_vec": (0.0, 0.0), "aim_vec": None, "shoot": False, "use_skill": 0, "pickup": False, "rescue": False}

    session_uid = (getattr(state, "map_session_id", 0), smap.id, id(smap))
    if _NAV.map_uid != session_uid:
        _NAV.map_uid = session_uid
        _NAV.last_bfs_ms = -9999
        _NAV.goal_cell = None
        _NAV.path_cells = []
        _NAV.stuck_check_ms = now
        _NAV.stuck_origin = state.player.center
        _NAV.unstuck_until_ms = 0
        _NAV.unstuck_dir = (0.0, 0.0)

    px, py = state.player.center
    vx, vy = 0.0, 0.0
    aim_vec = None
    shoot = False
    use_skill = 0
    pickup = False
    rescue = False

    # 1. Ne tranh dan dich & vung nguy hiem (ho den / thien thach / no dien rong)
    dodge_x, dodge_y = 0.0, 0.0
    for eb in state.enemy_bullets:
        ex, ey = eb["x"], eb["y"]
        d = math.hypot(px - ex, py - ey)
        if d < 155.0 and d > 1e-3:
            w = (155.0 - d) / 155.0
            dodge_x += ((px - ex) / d) * w * 1.9
            dodge_y += ((py - ey) / d) * w * 1.9

    for hz in getattr(state, "boss_hazards", []):
        hx, hy = hz["x"], hz["y"]
        rad = hz.get("radius", 90) + 60
        d = math.hypot(px - hx, py - hy)
        if d < rad and d > 1e-3:
            dodge_x += ((px - hx) / d) * 1.8
            dodge_y += ((py - hy) / d) * 1.8

    # 2. Uu tien nhat Buff (neu co) hoac tim vat pham nhiem vu / giai cuu phi hanh doan
    nav_target_pt = None
    for wb in getattr(state, "world_buffs", []):
        d_b = math.hypot(wb["rect"].centerx - px, wb["rect"].centery - py)
        if d_b <= 420.0 or (wb["kind"] == "health" and state.player_hp < state.player_max_hp * 0.75):
            nav_target_pt = wb["rect"].center
            break

    req_items = smap.objectives.get("items", {})
    if nav_target_pt is None:
        for wi in state.world_items:
            if wi["collected"]:
                continue
            iid = wi["item_id"]
            need_it = state.get_item_progress_count(iid) < req_items.get(iid, 0)
            low_hp_med = (iid == "medical_kit" and state.player_hp < state.player_max_hp * 0.65)
            if need_it or low_hp_med:
                d = math.hypot(wi["rect"].centerx - px, wi["rect"].centery - py)
                if d <= 124.0:
                    pickup = True
                nav_target_pt = wi["rect"].center
                break

    if nav_target_pt is None:
        for pod in smap.crew_pods:
            if not pod.get("rescued") and pod["crew_id"] not in state.map_rescued_crew:
                d = math.hypot(pod["pos"][0] - px, pod["pos"][1] - py)
                if d <= 105.0:
                    rescue = True
                nav_target_pt = pod["pos"]
                break

    # 2b. Sua chua / khoi phuc Tram Dien (Man 2) & Tram Lien Lac (Man 3) khi da du vat pham
    repairing_hold = False
    if nav_target_pt is None:
        for term in smap.terminals:
            if term.get("completed") or term["id"] in state.map_completed_repairs:
                continue
            ready = all(state.get_item_progress_count(k) >= v for k, v in term.get("requires_items", {}).items())
            if ready:
                d = math.hypot(term["pos"][0] - px, term["pos"][1] - py)
                if d <= 68.0:
                    repairing_hold = True
                nav_target_pt = term["pos"]
                break

    # 3. Phat hien quai vat & Boss: tim muc tieu gan nhat / nguy hiem nhat
    combat_target = None
    best_d = 999999.0
    for en in state.enemies:
        d = math.hypot(en["rect"].centerx - px, en["rect"].centery - py)
        if d < best_d:
            best_d = d
            combat_target = en["rect"].center

    boss = getattr(state, "active_boss", None)
    if boss is not None and boss["hp"] > 0:
        bd = math.hypot(boss["rect"].centerx - px, boss["rect"].centery - py)
        if combat_target is None or bd < best_d * 0.9:
            combat_target = boss["rect"].center
            best_d = bd

    # Neu khong can nhat vat pham/giai cuu -> chu dong tim den muc tieu chien dau & luon giu di chuyen ne tranh
    if nav_target_pt is None and combat_target is not None:
        cx, cy = combat_target
        if best_d > 270.0:
            nav_target_pt = (cx, cy)
        elif best_d < 145.0:
            ang = math.atan2(py - cy, px - cx)
            nav_target_pt = (
                max(int(smap.tile_w * 1.5), min(int(smap.world_w - smap.tile_w * 1.5), int(px + math.cos(ang) * 160))),
                max(int(smap.tile_h * 1.5), min(int(smap.world_h - smap.tile_h * 1.5), int(py + math.sin(ang) * 160))),
            )
        else:
            # Di chuyen vong ngang quanh muc tieu thay vi dung im ban
            ang = math.atan2(py - cy, px - cx) + 0.65
            nav_target_pt = (
                max(int(smap.tile_w * 1.5), min(int(smap.world_w - smap.tile_w * 1.5), int(cx + math.cos(ang) * 210))),
                max(int(smap.tile_h * 1.5), min(int(smap.world_h - smap.tile_h * 1.5), int(cy + math.sin(ang) * 210))),
            )

    # 4. Phat hien mac ket (Stuck detection) & dieu huong bang BFS tranh tuong/vat can
    if now - _NAV.stuck_check_ms >= 650:
        if _NAV.stuck_origin is not None and nav_target_pt is not None and not rescue and not repairing_hold:
            moved = math.hypot(px - _NAV.stuck_origin[0], py - _NAV.stuck_origin[1])
            if moved < 8.0:
                ang = math.atan2(nav_target_pt[1] - py, nav_target_pt[0] - px) + 1.45
                _NAV.unstuck_dir = (math.cos(ang), math.sin(ang))
                _NAV.unstuck_until_ms = now + 450
                _NAV.last_bfs_ms = -9999
        _NAV.stuck_check_ms = now
        _NAV.stuck_origin = (px, py)

    if now < _NAV.unstuck_until_ms:
        vx, vy = _NAV.unstuck_dir
    elif nav_target_pt is not None and not rescue and not repairing_hold:
        start_c = _world_to_cell(smap, px, py)
        goal_c = _world_to_cell(smap, nav_target_pt[0], nav_target_pt[1])
        if (goal_c != _NAV.goal_cell) or (now - _NAV.last_bfs_ms >= 220) or not _NAV.path_cells:
            _NAV.goal_cell = goal_c
            _NAV.path_cells = _bfs_path(smap, start_c, goal_c)
            _NAV.last_bfs_ms = now

        # Chon diem waypoint tiep theo tren duong BFS
        wp_x, wp_y = nav_target_pt
        while len(_NAV.path_cells) > 1:
            nx, ny = _cell_to_world(smap, _NAV.path_cells[0][0], _NAV.path_cells[0][1])
            if math.hypot(nx - px, ny - py) <= max(28.0, smap.tile_w * 0.55):
                _NAV.path_cells.pop(0)
            else:
                break
        if _NAV.path_cells:
            if len(_NAV.path_cells) > 1:
                wp_x, wp_y = _cell_to_world(smap, _NAV.path_cells[1][0], _NAV.path_cells[1][1])
            else:
                wp_x, wp_y = nav_target_pt

        tdx, tdy = wp_x - px, wp_y - py
        td = math.hypot(tdx, tdy)
        if td > 8.0:
            vx = (tdx / td) + dodge_x
            vy = (tdy / td) + dodge_y
        else:
            vx, vy = dodge_x, dodge_y
    else:
        vx, vy = dodge_x, dodge_y

    vx, vy = _safe_steer_around_walls(smap, px, py, vx, vy)

    # 5. Huong ve phia quai vat & CHI ban/dung ky nang khi co muc tieu hop le
    if combat_target is not None and best_d <= 720.0:
        adx = combat_target[0] - px
        ady = combat_target[1] - py
        ad = max(1e-4, math.hypot(adx, ady))
        aim_vec = (adx / ad, ady / ad)
        shoot = True
        cds = getattr(state, "skill_cooldowns", {})
        allow_ult = smap is not None and smap.id in (4, 5, 6)
        ult_busy = (
            getattr(state, "special_lock_remaining_ms", 0) > 0
            or getattr(state, "active_skill_exec", None) is not None
            or getattr(state, "orbital_strike", None) is not None
            or getattr(state, "void_domain_ms", 0) > 0
            or getattr(state, "crimson_shrine_ms", 0) > 0
            or bool(getattr(state, "human_clones", []))
        )
        near_enemies = [
            e for e in state.enemies
            if not e.get("dead") and e.get("hp", 0) > 0 and math.hypot(e["rect"].centerx - px, e["rect"].centery - py) <= 440.0
        ]
        boss_alive = boss is not None and boss.get("hp", 0) > 0 and not boss.get("defeated_locked")
        boss_near = boss_alive and math.hypot(boss["rect"].centerx - px, boss["rect"].centery - py) <= 680.0

        if state.player_hp < state.player_max_hp * 0.65 and cds.get(2, 0) <= now:
            use_skill = 2
        elif allow_ult and not ult_busy:
            from game.skills_and_bosses import _find_orbital_target
            if cds.get(7, 0) <= now and _find_orbital_target(state, 960.0) is not None and (boss_alive or len(near_enemies) >= 1):
                use_skill = 7
            elif cds.get(6, 0) <= now and (boss_near or len(near_enemies) >= 2):
                use_skill = 6
            elif cds.get(5, 0) <= now and ((boss_alive and boss.get("frozen_ms", 0) <= 0) or len(near_enemies) >= 2):
                use_skill = 5
            elif cds.get(4, 0) <= now and (boss_alive or len(near_enemies) >= 1):
                use_skill = 4
            elif cds.get(3, 0) <= now:
                use_skill = 3
            elif cds.get(1, 0) <= now:
                use_skill = 1
        elif cds.get(3, 0) <= now:
            use_skill = 3
        elif cds.get(1, 0) <= now:
            use_skill = 1

    return {
        "move_vec": (vx, vy),
        "aim_vec": aim_vec,
        "shoot": shoot,
        "use_skill": use_skill,
        "pickup": pickup,
        "rescue": rescue,
    }
