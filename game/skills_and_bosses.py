"""
He thong 5 Ky nang Nhan vat, Boss Man 1-5 (bao gom Hac Anh Thong Linh 30.000 HP
va Vuong Chu Hu Khong 50.000 HP, moi Boss 3 giai doan + 4 chieu thuc rieng),
2 Hoat anh ket lieu Boss (Man 4 & Man 5) va Hinh nom Phong Huan Luyen (Man 6).
"""

import math
import random
import pygame

from game.config import BLUE, CYAN, GOLD, GREEN, ORANGE, PURPLE, RED, SKILL_CONFIG, WHITE, YELLOW
from game.dialogue_data import EVENT_DIALOGUES, SECRET_DATA_LOGS
from game.items_data import BUFF_SPECS

BUFF_ORDER = ("health", "damage", "shield", "speed", "cooldown", "ultimate")
MAX_ACTIVE_BUFFS = 4
BUFF_LIFETIME_MS = 15000


BOSS_SPECS = {
    "commander": {
        "name": "THE WATCHER",
        "vn_name": "Kẻ Giám Sát Trạm ECLIPSE-09",
        "hp": 4500.0,
        "speed": 2.1,
        "size": (128, 128),
        "color": CYAN,
        "sprite_prefix": "old_commander",
        "stages": 1,
    },
    "mutant_king": {
        "name": "BIO-TYRANT",
        "vn_name": "Quái Vật Thí Nghiệm Đột Biến",
        "hp": 7500.0,
        "speed": 2.4,
        "size": (136, 136),
        "color": GREEN,
        "sprite_prefix": "old_mutant_king",
        "stages": 1,
    },
    "overlord": {
        "name": "HIVE QUEEN",
        "vn_name": "Nữ Hoàng Tổ Quái ECLIPSE-09",
        "hp": 11000.0,
        "speed": 2.3,
        "size": (144, 144),
        "color": ORANGE,
        "sprite_prefix": "old_overlord",
        "stages": 1,
    },
    "shadow_overlord": {
        "name": "GENESIS CORE",
        "vn_name": "Lõi Sinh Học Dự Án GENESIS",
        "hp": 30000.0,
        "speed": 2.6,
        "size": (172, 172),
        "color": PURPLE,
        "sprite_prefix": "shadow_overlord",
        "stages": 3,
    },
    "void_emperor": {
        "name": "THE OVERLORD",
        "vn_name": "Thủ Lĩnh Tối Cao Xâm Lược",
        "hp": 50000.0,
        "speed": 2.5,
        "size": (184, 184),
        "color": BLUE,
        "sprite_prefix": "void_emperor",
        "stages": 3,
    },
    "training_dummy": {
        "name": "HÌNH NỘM BOSS HUẤN LUYỆN",
        "vn_name": "Mục Tiêu Thử Kỹ Năng",
        "hp": 100000.0,
        "speed": 0.0,
        "size": (150, 150),
        "color": GOLD,
        "sprite_prefix": "shadow_overlord",
        "stages": 1,
    },
}


def spawn_boss_for_map(state, boss_id, now):
    if not boss_id or boss_id not in BOSS_SPECS:
        state.active_boss = None
        return None
    spec = BOSS_SPECS[boss_id]
    smap = state.station_map
    if smap.id in (4, 5):
        # Man 4 & 5: Boss xuat hien tu phia BEN PHAI ban do, tien ve phia nhan vat (ben trai)
        bx = int(smap.world_w * 0.80)
        by = int(smap.world_h * 0.48)
    else:
        bx = int(smap.world_w * 0.5)
        by = int(smap.world_h * 0.24)
    w, h = spec["size"]
    boss = {
        "id": boss_id,
        "name": spec["name"],
        "vn_name": spec["vn_name"],
        "rect": pygame.Rect(bx - w // 2, by - h // 2, w, h),
        "hp": float(spec["hp"]),
        "max_hp": float(spec["hp"]),
        "speed": float(spec["speed"]),
        "color": spec["color"],
        "sprite_prefix": spec["sprite_prefix"],
        "phase": 1,
        "total_phases": spec["stages"],
        "last_skill_ms": now + 1200,
        "skill_index": 0,
        "hit_flash_ms": 0,
        "phase_flash_ms": 0,
        "anim_ms": 0,
        "frozen_ms": 0,
        "hover_phase": 0.0,
        "defeated_locked": False,
        "buff_milestones_hit": set(),
        "met_notified": False,
        "low_hp_notified": False,
        "spoken_skills": set(),
    }
    state.active_boss = boss
    if boss_id != "training_dummy":
        state.show_banner(f"CẢNH BÁO BOSS: {spec['name']} ({int(spec['hp']):,} HP)!", RED, frames=150)
        state.play_sfx("boss_appear", min_gap_ms=300)
        # Quy tac Buff: Khi Boss bat dau chien dau (moc 100%) -> xuat hien 1 Buff (CHI Man 1-5)
        if smap.id in (1, 2, 3, 4, 5):
            boss["buff_milestones_hit"].add(100)
            spawn_random_buff(state, count=1)
    return boss


def check_and_spawn_stage_boss(state, now):
    """
    Quy trinh xuat hien Boss bat buoc cho Man 1-5:
    CLEARING_ENEMIES -> CHECK_ENEMIES_ALIVE (0 quai song & 0 quai cho) -> BOSS_INTRO -> BOSS_FIGHT.
    Chi cho phep Boss xuat hien DUNG 1 LAN va CHI thoai 1 lan khi xuat hien.
    """
    smap = state.station_map
    if smap is None or smap.id not in (1, 2, 3, 4, 5):
        return False
    if state.game_state != "playing" or getattr(state, "battle_state", "PLAYING") != "PLAYING":
        return False
    if getattr(state, "boss_spawned", False):
        return False
    # Khong bao gio sinh Boss khi con bat ky quai thuong nao song hoac cho spawn
    if len(state.enemies) > 0 or len(state.pending_monster_spawns) > 0:
        return False
    boss_id = smap.objectives.get("boss")
    if not boss_id or boss_id == "training_dummy":
        return False

    state.boss_spawned = True
    state.stage_phase = "BOSS_INTRO"
    boss = spawn_boss_for_map(state, boss_id, now)
    if boss is None:
        return False

    # Dat Boss o vi tri hop le trong tam nhin (hoac giu nguyen neu an toan) + hieu ung cong dich chuyen
    px, py = state.player.center
    tx = min(float(smap.world_w - 140), max(140.0, float(px + 280)))
    ty = min(float(smap.world_h - 140), max(140.0, float(py - 40)))
    if not smap.point_hits_wall(tx, ty):
        boss["rect"].center = (int(tx), int(ty))
    bx, by = boss["rect"].center
    state.screen_shake_ms = max(state.screen_shake_ms, 520)
    state.shockwaves.append({"x": float(bx), "y": float(by), "r": 24.0, "max_r": 260.0, "color": boss["color"], "life": 540, "max_life": 540})
    state.add_particles(bx, by, boss["color"], count=20)
    if state.audio is not None and hasattr(state.audio, "play_bgm"):
        state.audio.play_bgm("boss")

    # Thoai Boss LAN 1 DUY NHAT (khi Boss xuat hien)
    if not getattr(state, "boss_intro_dialogue_done", False):
        state.boss_intro_dialogue_done = True
        intro_line = EVENT_DIALOGUES.get("boss_intro", {}).get(boss_id)
        if intro_line:
            state.start_boss_dialogue("BOSS_INTRO_DIALOGUE", [intro_line], focus_pos=(bx, by), on_done="start_boss_fight")
        else:
            state.stage_phase = "BOSS_FIGHT"
    return True


def spawn_random_buff(state, count=1):
    """Sinh Buff ngau nhien tai vi tri hop le (CHI ap dung Man 1-5, tuyet doi KHONG co o Man 6)."""
    smap = getattr(state, "station_map", None)
    if smap is None or smap.id == 6:
        return
    for _ in range(max(1, int(count))):
        if len(state.world_buffs) >= MAX_ACTIVE_BUFFS:
            break
        bx, by = smap.spawn
        for _try in range(25):
            cx = random.randint(int(smap.tile_w * 2), max(int(smap.tile_w * 3), int(smap.world_w - smap.tile_w * 2)))
            cy = random.randint(int(smap.tile_h * 2), max(int(smap.tile_h * 3), int(smap.world_h - smap.tile_h * 2)))
            if not smap.point_hits_wall(cx, cy):
                bx, by = cx, cy
                break
        bkind = random.choice(BUFF_ORDER)
        state.world_buffs.append(
            {
                "kind": bkind,
                "rect": pygame.Rect(bx - 22, by - 22, 44, 44),
                "life_ms": BUFF_LIFETIME_MS,
            }
        )


def apply_buff_to_player(state, bkind, now):
    spec = BUFF_SPECS.get(bkind)
    if not spec:
        return
    if bkind == "health":
        heal_amt = int(round(state.player_max_hp * 0.30))
        state.player_hp = min(state.player_max_hp, state.player_hp + heal_amt)
        state.effects.spawn("fx_heal", state.player.centerx, state.player.centery, fps=12)
        state.add_floating_text(state.player.centerx, state.player.top - 16, f"+{heal_amt} HP", GREEN)
    elif bkind == "damage":
        state.buff_damage_ms = 10000
    elif bkind == "shield":
        state.buff_shield_ms = 8000
    elif bkind == "speed":
        state.buff_speed_ms = 10000
    elif bkind == "cooldown":
        for sid in range(1, 7):
            rem = max(0, state.skill_cooldowns.get(sid, 0) - now)
            if rem > 0:
                state.skill_cooldowns[sid] = now + int(rem * 0.5)
    elif bkind == "ultimate":
        # Nap day nang luong ky nang dac biet (KHONG tu dong kich hoat ky nang)
        if state.skill_cooldowns.get(6, 0) > now:
            state.skill_cooldowns[6] = 0
        elif state.skill_cooldowns.get(5, 0) > now:
            state.skill_cooldowns[5] = 0
        else:
            state.skill_cooldowns[4] = 0

    state.effects.spawn("fx_pickup_v2", state.player.centerx, state.player.centery, fps=14)
    state.effects.spawn_pickup_fx(state.player.centerx, state.player.centery, color=spec["color"])
    state.play_sfx("buff_pickup", min_gap_ms=80)
    state.show_banner(f"BUFF: {spec['name']} ({spec['desc']})", spec["color"], frames=90)


def update_world_buffs(state, dt_ms, now):
    if state.station_map is None or state.station_map.id == 6:
        if state.world_buffs:
            state.world_buffs.clear()
        return
    if state.buff_damage_ms > 0:
        state.buff_damage_ms = max(0, state.buff_damage_ms - dt_ms)
    if state.buff_shield_ms > 0:
        state.buff_shield_ms = max(0, state.buff_shield_ms - dt_ms)
    if state.buff_speed_ms > 0:
        state.buff_speed_ms = max(0, state.buff_speed_ms - dt_ms)

    for wb in state.world_buffs[:]:
        wb["life_ms"] -= dt_ms
        if wb["life_ms"] <= 0:
            state.world_buffs.remove(wb)
            continue
        if wb["rect"].colliderect(state.player):
            apply_buff_to_player(state, wb["kind"], now)
            state.world_buffs.remove(wb)


def _get_primary_target(state):
    px, py = state.player.center
    best = None
    best_d = 99999.0
    if state.active_boss is not None and state.active_boss["hp"] > 0:
        bx, by = state.active_boss["rect"].center
        best = state.active_boss
        best_d = math.hypot(bx - px, by - py)
    for en in state.enemies:
        d = math.hypot(en["rect"].centerx - px, en["rect"].centery - py)
        if d < best_d:
            best_d = d
            best = en
    return best


def damage_target(state, target, dmg, color=CYAN):
    if target is None or getattr(state, "battle_state", "PLAYING") != "PLAYING":
        return
    if getattr(state, "game_state", "playing") != "playing" or getattr(state, "player_dead_timer_ms", 0) > 0:
        return
    if target.get("dead") or target.get("defeated_locked") or target.get("hp", 0.0) <= 0:
        return
    if getattr(state, "buff_damage_ms", 0) > 0:
        dmg = float(dmg) * 1.5
    target["hp"] -= float(dmg)
    target["hit_flash_ms"] = 200
    target["white_flash_ms"] = 110
    if target is not state.active_boss:
        kx = target["rect"].centerx - state.player.centerx
        ky = target["rect"].centery - state.player.centery
        kd = max(1.0, math.hypot(kx, ky))
        kb_str = 2.6 if target.get("type") == "alien_tank" else 4.8
        target["kb_vx"] = (kx / kd) * kb_str
        target["kb_vy"] = (ky / kd) * kb_str
    state.add_floating_text(target["rect"].centerx, target["rect"].top - 12, f"-{int(round(dmg))}", color)
    if target is state.active_boss:
        if target["id"] == "training_dummy":
            if target["hp"] < 10000:
                target["hp"] = target["max_hp"]
            return
        ratio = max(0.0, target["hp"] / max(1.0, target["max_hp"]))
        # Chi Boss Man 4 & Man 5 (total_phases > 1) moi co co che 3 giai doan; Boss Man 1-3 giu 1 trang thai duy nhat
        if target.get("total_phases", 1) > 1:
            new_phase = 1 if ratio > 0.66 else (2 if ratio > 0.33 else 3)
            if new_phase > target["phase"]:
                target["phase"] = new_phase
                target["phase_flash_ms"] = 900
                state.screen_shake_ms = max(state.screen_shake_ms, 380)
                state.play_sfx("boss_phase", min_gap_ms=400)
                state.show_banner(f"{target['name']} GIAI ĐOẠN {new_phase}/3!", PURPLE, frames=90)

        # Quy tac Buff theo moc HP Boss (75%, 50%, 25% — moi moc 1 lan, CHI Man 1-5)
        if state.station_map is not None and state.station_map.id in (1, 2, 3, 4, 5):
            hits = target.setdefault("buff_milestones_hit", set())
            if ratio <= 0.75 and 75 not in hits:
                hits.add(75)
                spawn_random_buff(state, count=1)
            if ratio <= 0.50 and 50 not in hits:
                hits.add(50)
                spawn_random_buff(state, count=random.choice((1, 2)))
            if ratio <= 0.25 and 25 not in hits:
                hits.add(25)
                spawn_random_buff(state, count=1)

        if target["hp"] <= 0:
            target["hp"] = 0.0
            target["defeated_locked"] = True
            on_boss_defeated(state, target)
    else:
        if target["hp"] <= 0:
            state.destroy_enemy(target)


def on_boss_defeated(state, boss):
    # Boss chet: Hieu ung no/tan ra -> Thoai Boss LAN 2 DUY NHAT -> Du lieu bi mat -> Ket lieu / Chien thang
    if getattr(state, "boss_death_dialogue_done", False):
        return
    state.boss_death_dialogue_done = True
    state.stage_phase = "BOSS_DEATH"
    bid = boss["id"]
    state.total_kills += 1
    state.boss_hazards.clear()
    state.boss_clones.clear()
    state.enemy_bullets.clear()
    state.bullets.clear()
    state.active_skill_exec = None
    state.dash_timer_ms = 0
    state.dodge_timer_ms = 0
    state.camera_zoom_target = 1.0
    bx, by = boss["rect"].center
    state.effects.spawn("fx_explosion", bx, by, fps=16)
    state.shockwaves.append({"x": float(bx), "y": float(by), "r": 24.0, "max_r": 280.0, "color": boss["color"], "life": 520, "max_life": 520})
    state.add_particles(bx, by, boss["color"], count=24)
    if state.station_map is not None:
        state.unlocked_secret_data = SECRET_DATA_LOGS.get(state.station_map.id)

    death_line = EVENT_DIALOGUES.get("boss_death", {}).get(bid)
    if death_line is None:
        b_port = f"boss_{bid}" if bid in ("shadow_overlord", "void_emperor") else f"boss_old_{bid}"
        death_line = (boss["name"], b_port, RED, "Không thể nào...")
    state._pending_finisher_boss = (bid, boss["rect"].center)
    state.start_boss_dialogue("BOSS_FINAL_DIALOGUE", [death_line], focus_pos=boss["rect"].center, on_done="start_finisher")


def begin_boss_finisher_after_dialogue(state):
    info = getattr(state, "_pending_finisher_boss", None)
    if info is None and state.active_boss is not None:
        info = (state.active_boss["id"], state.active_boss["rect"].center)
    if info is not None:
        start_boss_finisher(state, info[0], info[1])
        state._pending_finisher_boss = None


def _find_orbital_target(state, max_range=960.0):
    """
    Tu dong chon muc tieu cho Special Skill 4 (ORBITAL ANNIHILATION) dong nhat tren Man 4, Man 5, Man 6:
    1. Kiem tra toan bo Alien & Boss con song co duong nhin hop le (khong xuyen tuong).
    2. Uu tien muc tieu dang chu dong tan cong hoac truy duoi nguoi choi (gan nhat trong pham vi).
    3. Neu khong co muc tieu dang tan cong, chon muc tieu hop le gan nhat trong pham vi (va tren dau truong rong Man 4-5 cho phep khoa muc tieu hop le gan nhat co duong nhin).
    4. Neu khong co muc tieu hop le -> tra ve None (khong tieu hao ky nang).
    """
    px, py = state.player.center
    smap = state.station_map
    is_open_arena = (smap is not None and smap.id in (4, 5))
    attacking = []
    passive = []
    far_los = []

    for en in state.enemies:
        if en.get("dead") or en.get("hp", 0.0) <= 0:
            continue
        ex, ey = en["rect"].center
        dist = math.hypot(ex - px, ey - py)
        if smap is not None and not smap.has_line_of_sight((px, py), (ex, ey)):
            continue
        if dist <= max_range:
            is_atk = (
                en.get("state") in ("chase", "attack")
                or en.get("attack_anim_ms", 0) > 0
                or dist <= float(en.get("aggro_range", 420.0))
            )
            (attacking if is_atk else passive).append((dist, en))
        elif is_open_arena:
            far_los.append((dist, en))

    boss = getattr(state, "active_boss", None)
    if boss is not None and boss.get("hp", 0.0) > 0 and not boss.get("defeated_locked"):
        bx, by = boss["rect"].center
        dist = math.hypot(bx - px, by - py)
        if smap is None or smap.has_line_of_sight((px, py), (bx, by)):
            if dist <= max_range + 120.0:
                is_boss_atk = (
                    boss.get("id") != "training_dummy"
                    and (dist <= 760.0 or boss.get("attack_anim_ms", 0) > 0 or boss.get("met_notified", False))
                )
                (attacking if is_boss_atk else passive).append((dist, boss))
            elif is_open_arena:
                far_los.append((dist, boss))

    if attacking:
        attacking.sort(key=lambda item: item[0])
        return attacking[0][1]
    if passive:
        passive.sort(key=lambda item: item[0])
        return passive[0][1]
    if far_los:
        far_los.sort(key=lambda item: item[0])
        return far_los[0][1]
    return None


def activate_skill(state, skill_id, now):
    """Kich hoat 1 trong 6 ky nang nhan vat (Ky nang 4, 5, 6 CHI hoat dong o Man 4 & Man 5 + cho chung 3 giay)."""
    if getattr(state, "battle_state", "PLAYING") != "PLAYING":
        return False
    if hasattr(state, "is_special_skill_allowed") and not state.is_special_skill_allowed(skill_id):
        return False
    cfg = SKILL_CONFIG.get(skill_id)
    if not cfg:
        return False

    # Khong cho kich hoat lap lai cung 1 ky nang dac biet trong 5 giay dang thi trien
    if skill_id == 4 and state.human_clones:
        return False
    if skill_id == 5 and state.void_domain_ms > 0:
        return False
    if skill_id == 6 and getattr(state, "crimson_shrine_ms", 0) > 0:
        return False
    if skill_id == 7 and getattr(state, "orbital_strike", None) is not None:
        return False

    # Special Skill 4 (skill_id == 7: ORBITAL ANNIHILATION): kiem tra muc tieu hop le TRUOC khi tieu hao hoi chieu
    orbital_target = None
    if skill_id == 7:
        orbital_target = _find_orbital_target(state, max_range=float(cfg.get("radius", 520.0)))
        if orbital_target is None:
            state.show_banner("KHÔNG CÓ MỤC TIÊU!", ORANGE, frames=80)
            return False

    skip_cd = (
        state.station_map is not None
        and state.station_map.id == 6
        and not getattr(state, "training_cooldown_enabled", False)
    )
    if not skip_cd:
        if skill_id in (4, 5, 6, 7) and getattr(state, "special_lock_remaining_ms", 0) > 0:
            state.show_banner("VUI LÒNG CHỜ 3 GIÂY GIỮA HAI KỸ NĂNG ĐẶC BIỆT", ORANGE, frames=75)
            return False
        if state.skill_cooldowns.get(skill_id, 0) > now:
            return False

        state.skill_cooldowns[skill_id] = now + cfg["cooldown_ms"]
        if skill_id in (4, 5, 6, 7):
            state.special_lock_remaining_ms = 3000
            state.last_special_skill_used = skill_id
    elif skill_id in (4, 5, 6, 7):
        state.last_special_skill_used = skill_id
    state.active_skill_exec = {"skill_id": skill_id, "phase": "PREPARE", "elapsed_ms": 0, "cast_sfx_played": False}
    if skill_id in (4, 5, 6, 7):
        sfx_key = "s8_charge" if skill_id == 7 else f"s{skill_id}_charge"
        state.play_sfx(sfx_key, min_gap_ms=200)
        if state.audio is not None and hasattr(state.audio, "duck_bgm"):
            state.audio.duck_bgm(2400 if skill_id == 7 else 1600, factor=0.28)
    zoom_map = {4: 1.04, 5: 0.92, 6: 0.95, 7: 0.92}
    state.camera_zoom_target = zoom_map.get(skill_id, 1.0)
    px, py = state.player.center
    target = _get_primary_target(state)
    if target is not None:
        tx, ty = target["rect"].center
        ang = math.atan2(ty - py, tx - px)
        state.player_facing = (math.cos(ang), math.sin(ang))
    else:
        ang = math.atan2(state.player_facing[1], state.player_facing[0])

    if skill_id == 1:
        # KY NANG 1: BAO DAN (ban quat nhieu tia nang luong xanh)
        for off in (-0.28, -0.14, 0.0, 0.14, 0.28):
            a = ang + off
            state.bullet_mgr.spawn_player_bullet(
                state, px, py, math.cos(a), math.sin(a), cfg["damage"], owner="player", effects=state.effects
            )
        state.play_sfx("plasma_shot", min_gap_ms=80)
        state.show_banner("KỸ NĂNG 1: BÃO ĐẠN!", CYAN, frames=60)

    elif skill_id == 2:
        # KY NANG 2: KHIEN NANG LUONG (khien luc giac xanh da tang + hieu ung hinh thanh)
        state.shield_hp = cfg["shield_hp"]
        state.shield_max_hp = cfg["shield_hp"]
        state.shield_timer_ms = cfg["duration_ms"]
        state.shockwaves.append({"x": float(px), "y": float(py), "r": 16.0, "max_r": 84.0, "color": CYAN, "life": 260, "max_life": 260})
        state.add_particles(px, py, CYAN, count=12)
        state.play_sfx("energy_shield", min_gap_ms=120)
        state.show_banner("KỸ NĂNG 2: KHIÊN NĂNG LƯỢNG!", BLUE, frames=75)

    elif skill_id == 3:
        # KY NANG 3: TEN LUA TRUY DUOI (phong tu giap + khoi lua + song xung kich khi no)
        state.shockwaves.append({"x": float(px), "y": float(py), "r": 10.0, "max_r": 54.0, "color": ORANGE, "life": 220, "max_life": 220})
        state.add_particles(px, py, ORANGE, count=10)
        for off in (-0.35, 0.35):
            a = ang + off
            state.homing_missiles.append(
                {
                    "x": float(px),
                    "y": float(py),
                    "vx": math.cos(a) * 6.5,
                    "vy": math.sin(a) * 6.5,
                    "damage": cfg["damage"],
                    "life_ms": 3200,
                    "trail": [],
                }
            )
        state.play_sfx("plasma_bomb", min_gap_ms=100)
        state.show_banner("KỸ NANG 3: TÊN LỬA TRUY ĐUỔI!", ORANGE, frames=75)

    elif skill_id == 4:
        # KY NANG 4: PHAN THAN THIEN LOI (3 phan than xuat hien tuan tu, luot tan cong tu nhieu huong)
        state.human_clones.clear()
        offsets = [(-86, -42), (86, -42), (0, -96)]
        for idx, (ox, oy) in enumerate(offsets):
            cx_init = max(80.0, min(float(state.station_map.world_w - 80), float(px + ox)))
            cy_init = max(80.0, min(float(state.station_map.world_h - 80), float(py + oy)))
            state.human_clones.append(
                {
                    "idx": idx + 1,
                    "x": cx_init,
                    "y": cy_init,
                    "offset": (ox, oy),
                    "spawn_delay_ms": idx * 95,
                    "life_ms": cfg["duration_ms"],
                    "last_shot_ms": now - 200,
                    "moving": False,
                    "facing_left": False,
                    "trail": [],
                    "dash_phase": idx * 2.1,
                }
            )
            state.lightning_pillars.append({"x": cx_init, "y": cy_init, "life": 520, "max_life": 520})
        state.shockwaves.append({"x": float(px), "y": float(py), "r": 20.0, "max_r": 150.0, "color": CYAN, "life": 420, "max_life": 420})
        state.effects.spawn_energy_dissolve(px, py, color=CYAN)
        state.play_sfx("thunder_clones", min_gap_ms=200)
        state.show_banner("KỸ NĂNG ĐẶC BIỆT 1: PHÂN THÂN THIÊN LÔI (5s)!", CYAN, frames=110)

    elif skill_id == 5:
        # KY NANG 5: VO LUONG KHONG XU (Lanh dia xanh tim khong che Boss 6s, hoi chieu 60s)
        state.void_domain_ms = cfg["duration_ms"]
        state.void_domain_total_ms = cfg["duration_ms"]
        state.void_domain_tick_ms = 0
        state.screen_shake_ms = max(state.screen_shake_ms, 450)
        state.shockwaves.append({"x": float(px), "y": float(py), "r": 24.0, "max_r": 260.0, "color": PURPLE, "life": 520, "max_life": 520})
        state.void_shards = [
            {"angle": k * 0.52, "dist": 90 + (k % 3) * 65, "speed": 0.002 + (k % 2) * 0.001, "size": 5 + (k % 4) * 2}
            for k in range(14)
        ]
        if state.active_boss is not None and state.active_boss["hp"] > 0:
            state.active_boss["frozen_ms"] = cfg["duration_ms"]
        state.play_sfx("void_domain", min_gap_ms=300)
        state.show_banner("KỸ NĂNG ĐẶC BIỆT 2: VÔ LƯỢNG KHÔNG XỨ (5s)!", PURPLE, frames=130)

    elif skill_id == 6:
        # KY NANG 6: MA DIEN HUYET NGUC (Lanh dia do den + xay dung Ma Dien tung phan + tram kich 6s)
        state.crimson_shrine_ms = cfg["duration_ms"]
        state.crimson_shrine_elapsed_ms = 0
        state.crimson_shrine_tick_ms = 0
        state.crimson_slashes.clear()
        state.screen_shake_ms = max(state.screen_shake_ms, 500)
        state.shockwaves.append({"x": float(px), "y": float(py), "r": 24.0, "max_r": 290.0, "color": RED, "life": 520, "max_life": 520})
        state.play_sfx("crimson_shrine", min_gap_ms=300)
        state.show_banner("KỸ NĂNG ĐẶC BIỆT 3: MA ĐIỆN HUYẾT NGỤC (5s)!", RED, frames=130)

    elif skill_id == 7:
        # KY NANG DAC BIET 4: ORBITAL ANNIHILATION (tu dong khoa muc tieu dang tan cong & giu khoa suot animation)
        tx_o, ty_o = float(orbital_target["rect"].centerx), float(orbital_target["rect"].centery)
        t_name = str(orbital_target.get("name", "ALIEN"))
        state.orbital_strike = {
            "x": tx_o,
            "y": ty_o,
            "target_ref": orbital_target,
            "target_name": t_name,
            "elapsed": 0,
            "duration": int(cfg.get("duration_ms", 5200)),
            "damage": float(cfg["damage"]),
            "radius": 220.0,
            "impact_done": False,
            "charge_sfx": False,
            "beam_sfx": False,
            "discharge_sfx": False,
            "bolts": [],
            "shards": [],
        }
        state.show_banner(f"ĐẶC BIỆT 4: ORBITAL ANNIHILATION — KHÓA {t_name}!", CYAN, frames=130)

    if state.player_anim is not None:
        if skill_id in (4, 5, 6, 7):
            state.player_anim.set_state("cast_skill")
        else:
            state.player_anim.play_once("shoot" if skill_id == 1 else "skill")
    return True


def update_skills_and_combat(state, dt_ms, now):
    # An toan khi nhan vat chet hoac man choi ket thuc
    if getattr(state, "player_dead_timer_ms", 0) > 0 or getattr(state, "game_state", "playing") != "playing":
        state.active_skill_exec = None
        state.orbital_strike = None
        state.void_domain_ms = 0
        state.crimson_shrine_ms = 0
        state.human_clones.clear()
        state.camera_zoom_target = 1.0
        return

    # -1. May trang thai 6 pha 5.0 giay (0..600 PREPARE -> 600..1800 CHARGE -> 1800..2700 CAST -> 2700..3600 RELEASE/IMPACT -> 3600..4500 AFTERMATH -> 4500..5000 FINISH)
    ex = getattr(state, "active_skill_exec", None)
    if ex is not None:
        ex["elapsed_ms"] += dt_ms
        t_ex = ex["elapsed_ms"]
        is_spec_ex = ex["skill_id"] in (4, 5, 6, 7)
        if not is_spec_ex:
            if t_ex >= 900:
                state.active_skill_exec = None
        else:
            if t_ex < 600:
                ex["phase"] = "PREPARATION"
            elif t_ex < 1800:
                ex["phase"] = "CHARGING"
            elif t_ex < 2700:
                ex["phase"] = "CASTING"
                if not ex.get("cast_sfx_played"):
                    ex["cast_sfx_played"] = True
                    cast_key = "s8_cast" if ex["skill_id"] == 7 else f"s{ex['skill_id']}_cast"
                    state.play_sfx(cast_key, min_gap_ms=150)
                    if state.player_anim is not None:
                        state.player_anim.play_once("skill")
            elif t_ex < 3600:
                ex["phase"] = "RELEASE"
            elif t_ex < 4500:
                ex["phase"] = "AFTERMATH"
            elif t_ex < 5000:
                ex["phase"] = "FINISH"
            else:
                state.active_skill_exec = None
                state.camera_zoom_target = 1.0

    # 0. Cap nhat song xung kich, cot sam set, goi song khien
    for sw in state.shockwaves[:]:
        sw["life"] -= dt_ms
        if sw["life"] <= 0:
            state.shockwaves.remove(sw)
        else:
            prog = 1.0 - (sw["life"] / max(1.0, float(sw["max_life"])))
            sw["r"] = 12.0 + (sw["max_r"] - 12.0) * prog
    for lp in state.lightning_pillars[:]:
        lp["life"] -= dt_ms
        if lp["life"] <= 0:
            state.lightning_pillars.remove(lp)
    for sr in state.shield_ripples[:]:
        sr["elapsed"] += dt_ms
        if sr["elapsed"] >= sr["duration"]:
            state.shield_ripples.remove(sr)

    # 1. Khien nang luong
    if state.shield_timer_ms > 0:
        state.shield_timer_ms = max(0, state.shield_timer_ms - dt_ms)
        if state.shield_timer_ms == 0:
            state.shield_hp = 0.0
            state.add_particles(state.player.centerx, state.player.centery, CYAN, count=14)

    # 2. Ten lua truy duoi
    dt_scale = max(0.0, min(2.5, dt_ms / 16.6667))
    for ms in state.homing_missiles[:]:
        ms["life_ms"] -= dt_ms
        if ms["life_ms"] <= 0:
            state.homing_missiles.remove(ms)
            continue
        ms["trail"].append((int(ms["x"]), int(ms["y"])))
        if len(ms["trail"]) > 10:
            ms["trail"].pop(0)
        tgt = _get_primary_target(state)
        if tgt is not None:
            tx, ty = tgt["rect"].center
            dx, dy = tx - ms["x"], ty - ms["y"]
            d = max(1e-3, math.hypot(dx, dy))
            ms["vx"] = ms["vx"] * 0.85 + (dx / d) * 11.5 * 0.15
            ms["vy"] = ms["vy"] * 0.85 + (dy / d) * 11.5 * 0.15
        ms["x"] += ms["vx"] * dt_scale
        ms["y"] += ms["vy"] * dt_scale
        mrect = pygame.Rect(int(ms["x"]) - 12, int(ms["y"]) - 12, 24, 24)
        hit_tgt = None
        if state.active_boss is not None and state.active_boss["hp"] > 0 and state.active_boss["rect"].colliderect(mrect):
            hit_tgt = state.active_boss
        else:
            for en in state.enemies:
                if en["rect"].colliderect(mrect):
                    hit_tgt = en
                    break
        if hit_tgt is not None:
            state.effects.spawn("fx_explosion", ms["x"], ms["y"], fps=18)
            state.effects.spawn_plasma_impact(ms["x"], ms["y"], color=ORANGE)
            state.shockwaves.append({"x": float(ms["x"]), "y": float(ms["y"]), "r": 12.0, "max_r": 92.0, "color": ORANGE, "life": 320, "max_life": 320})
            state.add_particles(ms["x"], ms["y"], ORANGE, count=12)
            state.screen_shake_ms = max(state.screen_shake_ms, 180)
            damage_target(state, hit_tgt, ms["damage"], color=ORANGE)
            state.homing_missiles.remove(ms)

    # 3. 3 Phan than dang nguoi (Skill 4: xuat hien theo nhip, luot quanh muc tieu voi duoi anh sang)
    for cl in state.human_clones[:]:
        if cl.get("spawn_delay_ms", 0) > 0:
            cl["spawn_delay_ms"] = max(0, cl["spawn_delay_ms"] - dt_ms)
            continue
        cl["life_ms"] -= dt_ms
        if cl["life_ms"] <= 0:
            state.effects.spawn_plasma_fade(cl["x"], cl["y"], color=CYAN)
            state.add_particles(cl["x"], cl["y"], CYAN, count=10)
            for b_i in range(3):
                state.lightning_return_bolts.append({
                    "x": float(cl["x"]) + (b_i - 1) * 10.0,
                    "y": float(cl["y"]) + (b_i % 2) * 8.0,
                    "life": 340,
                    "max_life": 340,
                })
            state.human_clones.remove(cl)
            if not state.human_clones:
                state.play_sfx("s4_finish", min_gap_ms=200)
                state.screen_flash_ms = max(getattr(state, "screen_flash_ms", 0), 110)
                state.screen_flash_color = CYAN
                state.shockwaves.append({"x": float(state.player.centerx), "y": float(state.player.centery), "r": 20.0, "max_r": 180.0, "color": CYAN, "life": 360, "max_life": 360})
            continue
        cl["dash_phase"] = cl.get("dash_phase", 0.0) + dt_ms * 0.0045
        tx = state.player.centerx + cl["offset"][0] + math.cos(cl["dash_phase"]) * 26.0
        ty = state.player.centery + cl["offset"][1] + math.sin(cl["dash_phase"] * 1.3) * 18.0
        nx = cl["x"] + (tx - cl["x"]) * 0.22
        ny = cl["y"] + (ty - cl["y"]) * 0.22
        if state.station_map is not None and not state.station_map.point_hits_wall(nx, ny):
            if state.active_boss is not None and state.active_boss["hp"] > 0:
                bx_c, by_c = state.active_boss["rect"].center
                if math.hypot(nx - bx_c, ny - by_c) >= 88.0:
                    cl["x"], cl["y"] = nx, ny
            else:
                cl["x"], cl["y"] = nx, ny
        tr = cl.setdefault("trail", [])
        tr.append((float(cl["x"]), float(cl["y"])))
        if len(tr) > 5:
            tr.pop(0)
        cl["moving"] = math.hypot(tx - cl["x"], ty - cl["y"]) > 8.0
        if abs(tx - cl["x"]) > 4.0:
            cl["facing_left"] = tx < cl["x"]
        if now - cl["last_shot_ms"] >= 320:
            tgt = _get_primary_target(state)
            if tgt is not None:
                dx = tgt["rect"].centerx - cl["x"]
                dy = tgt["rect"].centery - cl["y"]
                cl["facing_left"] = dx < 0
                state.bullet_mgr.spawn_player_bullet(
                    state, cl["x"], cl["y"], dx, dy, 34.0, owner="player", effects=state.effects
                )
                state.play_sfx("s4_impact", min_gap_ms=260)
                cl["last_shot_ms"] = now

    # 4. Vo Luong Khong Xu (Skill 5: Khong che Boss + vat the lo lung + sat thuong theo dot)
    if state.void_domain_ms > 0:
        state.void_domain_ms = max(0, state.void_domain_ms - dt_ms)
        for sh in state.void_shards:
            sh["angle"] += sh["speed"] * dt_ms
        state.void_domain_tick_ms += dt_ms
        if state.void_domain_tick_ms >= 500:
            state.void_domain_tick_ms = 0
            dmg = SKILL_CONFIG[5]["damage_per_tick"]
            state.play_sfx("s5_impact", min_gap_ms=420)
            if state.active_boss is not None and state.active_boss["hp"] > 0:
                damage_target(state, state.active_boss, dmg, color=PURPLE)
            for en in state.enemies[:]:
                damage_target(state, en, dmg * 0.65, color=PURPLE)
        if state.void_domain_ms == 0:
            state.void_shards.clear()
            state.void_aftermath_ms = 650
            state.play_sfx("s5_finish", min_gap_ms=200)
            state.shockwaves.append({"x": float(state.player.centerx), "y": float(state.player.centery), "r": 20.0, "max_r": 280.0, "color": PURPLE, "life": 420, "max_life": 420})
            state.add_particles(state.player.centerx, state.player.centery, PURPLE, count=18)
            state.show_banner("LÃNH ĐỊA VÔ LƯỢNG KHÔNG XỨ TAN BIẾN!", CYAN, frames=70)

    # 5. Ma Dien Huyet Nguc (Skill 6: Tram kich do den lien tuc trong pham vi quanh KAEL)
    for sl in state.crimson_slashes[:]:
        sl["life"] -= dt_ms
        if sl["life"] <= 0:
            state.crimson_slashes.remove(sl)

    if getattr(state, "crimson_shrine_ms", 0) > 0:
        state.crimson_shrine_ms = max(0, state.crimson_shrine_ms - dt_ms)
        state.crimson_shrine_elapsed_ms = getattr(state, "crimson_shrine_elapsed_ms", 0) + dt_ms
        state.crimson_shrine_tick_ms += dt_ms
        if state.crimson_shrine_tick_ms >= 400:
            state.crimson_shrine_tick_ms = 0
            cfg6 = SKILL_CONFIG[6]
            rad6 = cfg6["radius"]
            dmg6 = cfg6["damage_per_tick"]
            px_k, py_k = state.player.center
            state.play_sfx("s6_impact", min_gap_ms=340)
            state.screen_shake_ms = max(state.screen_shake_ms, 110)
            for idx_s in range(4):
                ang = random.uniform(0, math.tau)
                dist_s = random.uniform(50.0, rad6 * 0.78)
                sx_s = px_k + math.cos(ang) * dist_s
                sy_s = py_k + math.sin(ang) * dist_s
                s_ang = (0.0 if idx_s == 0 else (math.pi * 0.5 if idx_s == 1 else random.uniform(0, math.tau)))
                state.crimson_slashes.append({"x": sx_s, "y": sy_s, "angle": s_ang, "len": random.randint(95, 175), "life": 240, "large": idx_s == 3})
            if state.active_boss is not None and state.active_boss["hp"] > 0:
                if math.hypot(state.active_boss["rect"].centerx - px_k, state.active_boss["rect"].centery - py_k) <= rad6 + 80:
                    damage_target(state, state.active_boss, dmg6, color=RED)
                    state.add_particles(state.active_boss["rect"].centerx, state.active_boss["rect"].centery, RED, count=8)
            for en in state.enemies[:]:
                if math.hypot(en["rect"].centerx - px_k, en["rect"].centery - py_k) <= rad6:
                    damage_target(state, en, dmg6 * 0.85, color=RED)
                    state.add_particles(en["rect"].centerx, en["rect"].centery, ORANGE, count=5)
        if state.crimson_shrine_ms == 0:
            state.play_sfx("s6_finish", min_gap_ms=200)
            state.shrine_aftermath_ms = 650
            state.shockwaves.append({"x": float(state.player.centerx), "y": float(state.player.centery), "r": 28.0, "max_r": 340.0, "color": RED, "life": 460, "max_life": 460})
            state.add_particles(state.player.centerx, state.player.centery, RED, count=20)
            state.show_banner("MA ĐIỆN HUYẾT NGỤC TAN BIẾN!", ORANGE, frames=70)

    # 6. Cap nhat du chan khong gay sat thuong cua Ky nang 4, 5, 6
    for lb in getattr(state, "lightning_return_bolts", [])[:]:
        lb["life"] -= dt_ms
        if lb["life"] <= 0:
            state.lightning_return_bolts.remove(lb)
        else:
            lb["x"] += (state.player.centerx - lb["x"]) * 0.22
            lb["y"] += (state.player.centery - lb["y"]) * 0.22
    if getattr(state, "void_aftermath_ms", 0) > 0:
        state.void_aftermath_ms = max(0, state.void_aftermath_ms - dt_ms)
    if getattr(state, "shrine_aftermath_ms", 0) > 0:
        state.shrine_aftermath_ms = max(0, state.shrine_aftermath_ms - dt_ms)

    # 7. Special Skill 4: ORBITAL ANNIHILATION (giu khoa muc tieu suot animation -> gay sat thuong 1 lan)
    orb = getattr(state, "orbital_strike", None)
    if orb is not None:
        orb["elapsed"] += dt_ms
        el8 = orb["elapsed"]
        smap = state.station_map
        t_ref = orb.get("target_ref")
        if (
            t_ref is not None
            and not t_ref.get("dead")
            and not t_ref.get("defeated_locked")
            and t_ref.get("hp", 0.0) > 0
            and el8 < 3600
        ):
            orb["x"] = float(t_ref["rect"].centerx)
            orb["y"] = float(t_ref["rect"].centery)

        if el8 < 600:
            state.camera_zoom_target = 0.96
        elif el8 >= 1800 and not orb["charge_sfx"]:
            orb["charge_sfx"] = True
            state.play_sfx("s8_cast", min_gap_ms=200)
        if el8 >= 2700 and not orb["beam_sfx"]:
            orb["beam_sfx"] = True
            state.screen_shake_ms = max(state.screen_shake_ms, 520)
            state.camera_zoom_target = 0.94
            state.play_sfx("s8_impact", min_gap_ms=150)

        # Pha IMPACT (2850ms trong khung 2.7-3.6s): Vu no plasma quy mo lon, gay sat thuong DUNG 1 LAN
        if el8 >= 2850 and not orb["impact_done"]:
            orb["impact_done"] = True
            state.screen_shake_ms = max(state.screen_shake_ms, 580)
            state.slow_motion_ms = 240
            state.slow_motion_scale = 0.48
            state.screen_flash_ms = max(getattr(state, "screen_flash_ms", 0), 150)
            state.screen_flash_color = (180, 245, 255)
            state.shockwaves.append({"x": orb["x"], "y": orb["y"], "r": 28.0, "max_r": orb["radius"] * 1.15, "color": CYAN, "life": 560, "max_life": 560})
            state.shockwaves.append({"x": orb["x"], "y": orb["y"], "r": 14.0, "max_r": orb["radius"] * 0.72, "color": WHITE, "life": 420, "max_life": 420})
            state.add_particles(orb["x"], orb["y"], CYAN, count=22)
            damaged_ids = set()
            if (
                t_ref is not None
                and not t_ref.get("dead")
                and not t_ref.get("defeated_locked")
                and t_ref.get("hp", 0.0) > 0
            ):
                damaged_ids.add(id(t_ref))
                damage_target(state, t_ref, orb["damage"], color=CYAN)
                state.add_particles(orb["x"], orb["y"], WHITE, count=10)
            rad8 = orb["radius"]
            if (
                state.active_boss is not None
                and state.active_boss["hp"] > 0
                and id(state.active_boss) not in damaged_ids
            ):
                if math.hypot(state.active_boss["rect"].centerx - orb["x"], state.active_boss["rect"].centery - orb["y"]) <= rad8 + 60.0:
                    damaged_ids.add(id(state.active_boss))
                    damage_target(state, state.active_boss, orb["damage"], color=CYAN)
            for en in state.enemies[:]:
                if id(en) in damaged_ids or en.get("dead") or en.get("hp", 0) <= 0:
                    continue
                ex, ey = en["rect"].center
                if math.hypot(ex - orb["x"], ey - orb["y"]) <= rad8:
                    if smap is None or smap.has_line_of_sight((orb["x"], orb["y"]), (ex, ey)):
                        damaged_ids.add(id(en))
                        damage_target(state, en, orb["damage"], color=CYAN)
                        state.add_particles(ex, ey, CYAN, count=7)
            orb["bolts"] = [
                (random.uniform(0, math.tau), random.uniform(100.0, 240.0))
                for _ in range(14)
            ]
            orb["shards"] = [
                {"x": float(orb["x"]), "y": float(orb["y"]), "vx": math.cos(k * 0.52) * random.uniform(2.5, 6.0), "vy": math.sin(k * 0.52) * random.uniform(2.0, 4.5), "sz": random.randint(2, 5)}
                for k in range(12)
            ]

        for sh8 in orb.get("shards", []):
            sh8["x"] += sh8["vx"] * dt_scale
            sh8["y"] += sh8["vy"] * dt_scale
            sh8["vx"] *= 0.94
            sh8["vy"] *= 0.94

        if el8 >= 3600 and not orb["discharge_sfx"]:
            orb["discharge_sfx"] = True
            state.play_sfx("s8_finish", min_gap_ms=200)

        if el8 >= orb["duration"]:
            state.orbital_strike = None
            state.camera_zoom_target = 1.0


def update_boss_ai(state, dt_ms, now):
    if getattr(state, "battle_state", "PLAYING") != "PLAYING":
        return
    boss = state.active_boss
    if boss is None or boss["hp"] <= 0:
        return
    boss["anim_ms"] += dt_ms
    boss["hover_phase"] += dt_ms * 0.004
    if boss["hit_flash_ms"] > 0:
        boss["hit_flash_ms"] = max(0, boss["hit_flash_ms"] - dt_ms)
    if boss["phase_flash_ms"] > 0:
        boss["phase_flash_ms"] = max(0, boss["phase_flash_ms"] - dt_ms)
    if boss.get("attack_anim_ms", 0) > 0:
        boss["attack_anim_ms"] = max(0, boss["attack_anim_ms"] - dt_ms)
    if boss.get("teleport_anim_ms", 0) > 0:
        boss["teleport_anim_ms"] = max(0, boss["teleport_anim_ms"] - dt_ms)

    # Kiem tra khong che tu Lanh Dia Vo Luong Khong Xu
    if boss.get("frozen_ms", 0) > 0:
        boss["frozen_ms"] = max(0, boss["frozen_ms"] - dt_ms)
        return

    if boss["id"] == "training_dummy":
        return

    px, py = state.player.center
    bx, by = boss["rect"].center
    dx, dy = px - bx, py - by
    dist = max(1.0, math.hypot(dx, dy))
    dt_scale = max(0.0, min(2.5, dt_ms / 16.6667))

    # Di chuyen ve phia nguoi choi
    if dist > 165:
        spd = boss["speed"] * (1.0 + (boss["phase"] - 1) * 0.18) * dt_scale
        state.station_map.move_rect_with_collision(boss["rect"], (dx / dist) * spd, (dy / dist) * spd)

    # Chieu thuc Boss theo giai doan
    cd_ms = max(1300, 2600 - (boss["phase"] - 1) * 450)
    if now - boss["last_skill_ms"] >= cd_ms:
        boss["last_skill_ms"] = now
        sk_idx = boss["skill_index"] % 4
        boss["skill_index"] += 1
        _execute_boss_skill(state, boss, sk_idx, now)

    # Cap nhat cac vung nguy hiem (ho den / thien thach / no dien rong) & ban sao boss
    for hz in state.boss_hazards[:]:
        hz["elapsed_ms"] += dt_ms
        if hz["kind"] == "black_hole":
            # Trong luc tuyet doi: hut nhe nguoi choi ve tam
            hdx, hdy = hz["x"] - state.player.centerx, hz["y"] - state.player.centery
            hd = math.hypot(hdx, hdy)
            if 18 < hd < 340:
                pull = 2.6 * dt_scale
                state.station_map.move_rect_with_collision(state.player, (hdx / hd) * pull, (hdy / hd) * pull)
            if hd <= 48:
                state.damage_player(10)
        elif hz["kind"] in ("meteor", "void_collapse", "shadow_blast"):
            if not hz.get("detonated") and hz["elapsed_ms"] >= hz["delay_ms"]:
                hz["detonated"] = True
                state.effects.spawn("fx_explosion", hz["x"], hz["y"], fps=16)
                if hz["kind"] in ("void_collapse", "shadow_blast"):
                    state.screen_shake_ms = max(state.screen_shake_ms, 280)
                if math.hypot(state.player.centerx - hz["x"], state.player.centery - hz["y"]) <= hz["radius"]:
                    state.damage_player(hz["damage"])
        if hz["elapsed_ms"] >= hz["duration_ms"]:
            state.boss_hazards.remove(hz)

    for sc in state.boss_clones[:]:
        sc["life_ms"] -= dt_ms
        if sc["life_ms"] <= 0:
            state.boss_clones.remove(sc)
            continue
        if now - sc["last_shot_ms"] >= 950:
            sc["last_shot_ms"] = now
            state.bullet_mgr.spawn_enemy_bullet(
                state, sc["x"], sc["y"], px - sc["x"], py - sc["y"], 5.2, 11
            )


def _trigger_boss_skill_dialogue(state, boss, sk_key):
    # Quy tac bat buoc: Tuyet doi KHONG co thoai Boss trong luc chien dau / dung ky nang
    return


def _execute_boss_skill(state, boss, sk_idx, now):
    px, py = state.player.center
    bx, by = boss["rect"].center
    bid = boss["id"]
    boss["attack_anim_ms"] = 520

    if bid == "shadow_overlord":
        if sk_idx == 0:
            # 1. Anh Phan Than (tao ban sao bong toi cung tan cong)
            state.boss_clones.clear()
            for ox, oy in ((-140, 60), (140, 60)):
                state.boss_clones.append({"x": bx + ox, "y": by + oy, "life_ms": 4200, "last_shot_ms": now})
            state.show_banner("HẮC ẢNH THỐNG LĨNH: ẢNH PHÂN THÂN!", PURPLE, frames=70)
            _trigger_boss_skill_dialogue(state, boss, "shadow_clones")
        elif sk_idx == 1:
            # 2. Hac Anh Dich Chuyen
            ang = random.uniform(0, math.tau)
            nx = max(140, min(state.station_map.world_w - 140, px + math.cos(ang) * 240))
            ny = max(140, min(state.station_map.world_h - 140, py + math.sin(ang) * 240))
            boss["rect"].center = (int(nx), int(ny))
            boss["teleport_anim_ms"] = 380
            state.effects.spawn_energy_dissolve(nx, ny, color=PURPLE)
            state.show_banner("HẮC ẢNH DỊCH CHUYỂN!", PURPLE, frames=60)
            _trigger_boss_skill_dialogue(state, boss, "shadow_teleport")
        elif sk_idx == 2:
            # 3. Hac Am Bao Kich (ban nhieu qua cau nang luong tim)
            for k in range(7):
                a = math.atan2(py - by, px - bx) + (k - 3) * 0.24
                state.bullet_mgr.spawn_enemy_bullet(state, bx, by, math.cos(a), math.sin(a), 5.6, 13)
        else:
            # 4. Huy Diet Bong Toi (no dien rong + rung man hinh)
            state.boss_hazards.append(
                {"kind": "shadow_blast", "x": float(px), "y": float(py), "radius": 135, "damage": 22, "delay_ms": 850, "duration_ms": 1250, "elapsed_ms": 0, "detonated": False}
            )
            state.show_banner("CẢNH BÁO: HỦY DIỆT BÓNG TỐI!", RED, frames=75)
            _trigger_boss_skill_dialogue(state, boss, "shadow_blast")

    elif bid == "void_emperor":
        if sk_idx == 0:
            # 1. Tia Hu Khong (chum tia nang luong xanh tim)
            base_a = math.atan2(py - by, px - bx)
            for off in (-0.12, 0.0, 0.12):
                a = base_a + off
                state.bullet_mgr.spawn_enemy_bullet(state, bx, by, math.cos(a), math.sin(a), 7.2, 16)
            state.show_banner("VƯƠNG CHỦ: TIA HƯ KHÔNG!", BLUE, frames=65)
            _trigger_boss_skill_dialogue(state, boss, "void_beam")
        elif sk_idx == 1:
            # 2. Trong Luc Tuyet Doi (ho den hut nguoi choi)
            state.boss_hazards.append(
                {"kind": "black_hole", "x": float((bx + px) * 0.5), "y": float((by + py) * 0.5), "radius": 120, "damage": 12, "delay_ms": 0, "duration_ms": 2600, "elapsed_ms": 0, "detonated": False}
            )
            state.show_banner("VƯƠNG CHỦ: TRỌNG LỰC TUYỆT ĐỐI!", PURPLE, frames=75)
            _trigger_boss_skill_dialogue(state, boss, "black_hole")
        elif sk_idx == 2:
            # 3. Thien Thach Hu Khong
            for _ in range(4):
                mx = px + random.randint(-190, 190)
                my = py + random.randint(-170, 170)
                state.boss_hazards.append(
                    {"kind": "meteor", "x": float(mx), "y": float(my), "radius": 85, "damage": 18, "delay_ms": 800, "duration_ms": 1150, "elapsed_ms": 0, "detonated": False}
                )
            state.show_banner("THIÊN THẠCH HƯ KHÔNG!", ORANGE, frames=70)
        else:
            # 4. Khong Gian Sup Do
            state.boss_hazards.append(
                {"kind": "void_collapse", "x": float(px), "y": float(py), "radius": 155, "damage": 24, "delay_ms": 950, "duration_ms": 1400, "elapsed_ms": 0, "detonated": False}
            )
            state.show_banner("CẢNH BÁO: KHÔNG GIAN SỤP ĐỔ!", RED, frames=80)
            _trigger_boss_skill_dialogue(state, boss, "void_collapse")
    else:
        # Boss cu Man 1-3
        base_a = math.atan2(py - by, px - bx)
        for off in (-0.22, 0.0, 0.22):
            a = base_a + off
            state.bullet_mgr.spawn_enemy_bullet(state, bx, by, math.cos(a), math.sin(a), 5.2, 12)


def start_boss_finisher(state, boss_id, pos):
    """Quy trinh 8 buoc ket lieu Boss: Khoa sat thuong -> Rung -> Thoai Boss -> Thoai Nhan vat -> Ket lieu -> Thang."""
    boss_lines = {
        "shadow_overlord": "Không thể nào... Bóng tối của ta đang tan rã!",
        "void_emperor": "Lãnh địa này... đã nghiền nát cả Hư Không...",
    }
    hunter_lines = {
        "shadow_overlord": "Phân Thân Thiên Lôi — Kết liễu hắn ngay!",
        "void_emperor": "Vô Lượng Không Xứ — Mọi thứ kết thúc tại đây!",
    }
    state.finisher_cutscene = {
        "boss_id": boss_id,
        "pos": (float(pos[0]), float(pos[1])),
        "elapsed_ms": 0.0,
        "duration_ms": 5400.0 if boss_id in ("shadow_overlord", "void_emperor") else 2600.0,
        "stage": 0,
        "last_words": boss_lines.get(boss_id, "Ta... không thể thua một chiến binh Trái Đất..."),
        "hunter_line": hunter_lines.get(boss_id, "Nhiệm vụ khu vực đã hoàn tất!"),
    }
    state.screen_shake_ms = 1200
    has_living_enemies = len(state.enemies) > 0 or len(state.pending_monster_spawns) > 0
    played = False if has_living_enemies else state.play_cinematic("boss_finisher", now_ms=pygame.time.get_ticks(), on_complete="finish_boss")
    if not played:
        state.play_sfx("boss_appear", min_gap_ms=100)


def update_boss_finisher(state, dt_ms):
    fc = state.finisher_cutscene
    if fc is None:
        return False
    fc["elapsed_ms"] += dt_ms
    t = fc["elapsed_ms"]
    prev_stage = fc["stage"]
    is_special = fc["boss_id"] in ("shadow_overlord", "void_emperor")
    if is_special:
        if t < 1100:
            fc["stage"] = 0  # Thoai Boss
        elif t < 2100:
            fc["stage"] = 1  # Thoai Nhan vat
        elif t < 3800:
            fc["stage"] = 2  # Hoat anh ket lieu (3 phan than / Lanh dia)
        else:
            fc["stage"] = 3  # Vu no tan bien & thong bao chien thang
    else:
        fc["stage"] = 0 if t < 1200 else 3

    if fc["stage"] != prev_stage:
        if fc["stage"] == 2:
            state.play_sfx("thunder_clones" if fc["boss_id"] == "shadow_overlord" else "void_domain", min_gap_ms=100)
            state.screen_shake_ms = 1000
        elif fc["stage"] == 3:
            bx, by = fc["pos"]
            state.effects.spawn("fx_explosion", bx, by, fps=16)
            state.effects.spawn_energy_dissolve(bx, by, color=PURPLE if fc["boss_id"] == "shadow_overlord" else CYAN)
            state.play_sfx("finisher_explosion", min_gap_ms=100)

    if t >= fc["duration_ms"]:
        state.finisher_cutscene = None
        state.active_boss = None
        state.active_skill_exec = None
        state.camera_zoom_target = 1.0
        state.no_hand_pause_ms = 0
        state.battle_state = "PLAYING"
        state.last_play_tick = pygame.time.get_ticks()
        return True
    return False
