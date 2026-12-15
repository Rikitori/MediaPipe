"""
He thong 5 Ky nang Nhan vat, Boss Man 1-5 (bao gom Hac Anh Thong Linh 30.000 HP
va Vuong Chu Hu Khong 50.000 HP, moi Boss 3 giai doan + 4 chieu thuc rieng),
2 Hoat anh ket lieu Boss (Man 4 & Man 5) va Hinh nom Phong Huan Luyen (Man 6).
"""

import math
import random
import pygame

from game.config import BLUE, CYAN, GOLD, GREEN, ORANGE, PURPLE, RED, SKILL_CONFIG, WHITE, YELLOW
from game.dialogue_data import EVENT_DIALOGUES
from game.items_data import BUFF_SPECS

BUFF_ORDER = ("health", "damage", "shield", "speed", "cooldown", "ultimate")
MAX_ACTIVE_BUFFS = 4
BUFF_LIFETIME_MS = 15000


BOSS_SPECS = {
    "commander": {
        "name": "ALIEN COMMANDER",
        "vn_name": "Chỉ Huy Quái Vật",
        "hp": 4500.0,
        "speed": 2.1,
        "size": (128, 128),
        "color": CYAN,
        "sprite_prefix": "old_commander",
        "stages": 3,
    },
    "mutant_king": {
        "name": "MUTANT KING",
        "vn_name": "Vua Dị Biến",
        "hp": 7500.0,
        "speed": 2.4,
        "size": (136, 136),
        "color": GREEN,
        "sprite_prefix": "old_mutant_king",
        "stages": 3,
    },
    "overlord": {
        "name": "ALIEN OVERLORD",
        "vn_name": "Chúa Tể Ngoài Hành Tinh",
        "hp": 11000.0,
        "speed": 2.3,
        "size": (144, 144),
        "color": ORANGE,
        "sprite_prefix": "old_overlord",
        "stages": 3,
    },
    "shadow_overlord": {
        "name": "HẮC ẢNH THỐNG LĨNH",
        "vn_name": "Boss Màn 4",
        "hp": 30000.0,
        "speed": 2.6,
        "size": (172, 172),
        "color": PURPLE,
        "sprite_prefix": "shadow_overlord",
        "stages": 3,
    },
    "void_emperor": {
        "name": "VƯƠNG CHỦ HƯ KHÔNG",
        "vn_name": "Boss Màn 5",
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
    # Quy tac 11.1: Khoa sat thuong khi Boss da ve 0 HP
    if target is state.active_boss and target.get("defeated_locked"):
        return
    if getattr(state, "buff_damage_ms", 0) > 0:
        dmg = float(dmg) * 1.5
    target["hp"] -= float(dmg)
    target["hit_flash_ms"] = 180
    state.add_floating_text(target["rect"].centerx, target["rect"].top - 12, f"-{int(round(dmg))}", color)
    if target is state.active_boss:
        if target["id"] == "training_dummy":
            if target["hp"] < 10000:
                target["hp"] = target["max_hp"]
            return
        # Kiem tra chuyen giai doan (3 phases: >66%, 33%-66%, <33%)
        ratio = max(0.0, target["hp"] / max(1.0, target["max_hp"]))
        new_phase = 1 if ratio > 0.66 else (2 if ratio > 0.33 else 3)
        if new_phase > target["phase"]:
            target["phase"] = new_phase
            target["phase_flash_ms"] = 900
            state.screen_shake_ms = max(state.screen_shake_ms, 380)
            state.show_banner(f"{target['name']} CHUYỂN GIAI ĐOẠN {new_phase}/3!", PURPLE, frames=120)
            ph_key = "boss_phase_2" if new_phase == 2 else "boss_phase_3"
            ph_map = EVENT_DIALOGUES.get(ph_key, {})
            ph_dlg = ph_map.get(target["id"]) or ph_map.get("default")
            kael_reply = ("KAEL", "alien_hunter", CYAN, f"Sức mạnh của {target['name']} đang tăng vọt! Phải giữ vững đội hình!")
            lines = [ph_dlg, kael_reply] if ph_dlg else [kael_reply]
            state.start_boss_dialogue("BOSS_PHASE_DIALOGUE", lines, focus_pos=target["rect"].center, on_done="resume")

        if 0 < ratio <= 0.15 and not target.get("low_hp_notified"):
            target["low_hp_notified"] = True
            low_map = EVENT_DIALOGUES.get("boss_low_hp", {})
            low_dlg = low_map.get(target["id"]) or low_map.get("default")
            if low_dlg:
                state.trigger_dialogue(*low_dlg, duration_ms=4200)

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
    # Quy tac 11: Khong xoa Boss ngay khi HP bang 0 -> Dung tran dau -> Thoai cuoi Boss & KAEL -> Ket lieu -> Thang
    bid = boss["id"]
    state.total_kills += 1
    state.boss_hazards.clear()
    state.boss_clones.clear()
    state.enemy_bullets.clear()
    state.bullets.clear()
    boss_lines = {
        "shadow_overlord": "Không thể nào... Bóng tối của ta đang tan rã!",
        "void_emperor": "Lãnh địa này... đã nghiền nát cả Hư Không...",
    }
    hunter_lines = {
        "shadow_overlord": "Phân Thân Thiên Lôi — Kết liễu hắn ngay!",
        "void_emperor": "Vô Lượng Không Xứ — Mọi thứ kết thúc tại đây!",
    }
    b_port = f"boss_{bid}" if bid in ("shadow_overlord", "void_emperor") else f"boss_old_{bid}"
    lines = [
        (boss["name"], b_port, RED, boss_lines.get(bid, "Ta... không thể thua một chiến binh Trái Đất...")),
        ("KAEL", "alien_hunter", CYAN, hunter_lines.get(bid, "Đòn quyết định — Nhiệm vụ khu vực kết thúc tại đây!")),
    ]
    state._pending_finisher_boss = (bid, boss["rect"].center)
    state.start_boss_dialogue("BOSS_FINAL_DIALOGUE", lines, focus_pos=boss["rect"].center, on_done="start_finisher")


def begin_boss_finisher_after_dialogue(state):
    info = getattr(state, "_pending_finisher_boss", None)
    if info is None and state.active_boss is not None:
        info = (state.active_boss["id"], state.active_boss["rect"].center)
    if info is not None:
        start_boss_finisher(state, info[0], info[1])
        state._pending_finisher_boss = None


def activate_skill(state, skill_id, now):
    """Kich hoat 1 trong 6 ky nang nhan vat (Ky nang 4, 5, 6 CHI hoat dong o Man 4 & Man 5 + cho chung 3 giay)."""
    if getattr(state, "battle_state", "PLAYING") != "PLAYING":
        return False
    if hasattr(state, "is_special_skill_allowed") and not state.is_special_skill_allowed(skill_id):
        return False
    cfg = SKILL_CONFIG.get(skill_id)
    if not cfg:
        return False
    if skill_id in (4, 5, 6, 7, 8) and getattr(state, "special_lock_remaining_ms", 0) > 0:
        state.show_banner("VUI LÒNG CHỜ 3 GIÂY GIỮA HAI KỸ NĂNG ĐẶC BIỆT", ORANGE, frames=75)
        return False
    if state.skill_cooldowns.get(skill_id, 0) > now:
        return False

    state.skill_cooldowns[skill_id] = now + cfg["cooldown_ms"]
    if skill_id in (4, 5, 6, 7, 8):
        state.special_lock_remaining_ms = 3000
        state.last_special_skill_used = skill_id
    state.active_skill_exec = {"skill_id": skill_id, "phase": "PREPARE", "elapsed_ms": 0}
    zoom_map = {5: 0.94, 6: 0.95, 7: 1.10, 8: 0.94}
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
        # KY NANG 4: PHAN THAN THIEN LOI (3 phan than dang nguoi tan cong 5s, hoi chieu 30s)
        state.human_clones.clear()
        offsets = [(-78, -46), (78, -46), (0, -86)]
        for idx, (ox, oy) in enumerate(offsets):
            cx_init = max(80.0, min(float(state.station_map.world_w - 80), float(px + ox)))
            cy_init = max(80.0, min(float(state.station_map.world_h - 80), float(py + oy)))
            state.human_clones.append(
                {
                    "idx": idx + 1,
                    "x": cx_init,
                    "y": cy_init,
                    "offset": (ox, oy),
                    "life_ms": cfg["duration_ms"],
                    "last_shot_ms": now - 200,
                    "moving": False,
                    "facing_left": False,
                }
            )
            state.lightning_pillars.append({"x": cx_init, "y": cy_init, "life": 480, "max_life": 480})
        state.shockwaves.append({"x": float(px), "y": float(py), "r": 20.0, "max_r": 140.0, "color": CYAN, "life": 400, "max_life": 400})
        state.effects.spawn_energy_dissolve(px, py, color=CYAN)
        played = state.play_cinematic("skill_thunder_clones", now_ms=now)
        if not played:
            state.play_sfx("thunder_clones", min_gap_ms=200)
        state.show_banner("KỸ NĂNG 4: PHÂN THÂN THIÊN LÔI (3 PHÂN THÂN - 5s)!", CYAN, frames=110)
        ult4 = EVENT_DIALOGUES.get("kael_ultimate", {}).get(4)
        if ult4:
            state.trigger_dialogue(*ult4, duration_ms=3800)

    elif skill_id == 5:
        # KY NANG 5: VO LUONG KHONG XU (Lanh dia xanh tim khong che Boss 6s, hoi chieu 60s)
        state.void_domain_ms = cfg["duration_ms"]
        state.void_domain_tick_ms = 0
        state.screen_shake_ms = max(state.screen_shake_ms, 450)
        state.shockwaves.append({"x": float(px), "y": float(py), "r": 24.0, "max_r": 260.0, "color": PURPLE, "life": 520, "max_life": 520})
        state.void_shards = [
            {"angle": k * 0.52, "dist": 90 + (k % 3) * 65, "speed": 0.002 + (k % 2) * 0.001, "size": 5 + (k % 4) * 2}
            for k in range(12)
        ]
        if state.active_boss is not None and state.active_boss["hp"] > 0:
            state.active_boss["frozen_ms"] = cfg["duration_ms"]
        played = state.play_cinematic("skill_void_domain", now_ms=now)
        if not played:
            state.play_sfx("void_domain", min_gap_ms=300)
        state.show_banner("KỸ NĂNG 5: VÔ LƯỢNG KHÔNG XỨ (6s)!", PURPLE, frames=130)
        ult5 = EVENT_DIALOGUES.get("kael_ultimate", {}).get(5)
        if ult5:
            state.trigger_dialogue(*ult5, duration_ms=4200)

    elif skill_id == 6:
        # KY NANG 6: MA DIEN HUYET NGUC (Lanh dia do den + tram kich lien tuc 6s, hoi chieu 75s)
        state.crimson_shrine_ms = cfg["duration_ms"]
        state.crimson_shrine_tick_ms = 0
        state.crimson_slashes.clear()
        state.screen_shake_ms = max(state.screen_shake_ms, 500)
        state.shockwaves.append({"x": float(px), "y": float(py), "r": 24.0, "max_r": 290.0, "color": RED, "life": 520, "max_life": 520})
        played = state.play_cinematic("skill_crimson_shrine", now_ms=now)
        if not played:
            state.play_sfx("crimson_shrine", min_gap_ms=300)
        state.show_banner("KỸ NĂNG 6: MA ĐIỆN HUYẾT NGỤC (6s)!", RED, frames=130)
        state.trigger_dialogue("KAEL", "alien_hunter", RED, "Khai triển: MA ĐIỆN HUYẾT NGỤC! Vạn trảm huyết ngục — nghiền nát toàn bộ!", duration_ms=4200)

    elif skill_id == 7:
        # KY NANG 7: HAC NGUYET CHUNG CUC (Mugetsu - Nhat chem den tim xuyen chien truong)
        state.dark_moon_slash = {
            "x": float(px),
            "y": float(py),
            "dx": math.cos(ang),
            "dy": math.sin(ang),
            "elapsed": 0,
            "duration": 2200,
            "hit_ids": set(),
            "damage": cfg["damage"],
        }
        state.add_particles(px, py, PURPLE, count=18)
        state.play_sfx("dark_moon_slash", min_gap_ms=250)
        state.show_banner("KỸ NĂNG 7: HẮC NGUYỆT CHUNG CỰC!", PURPLE, frames=120)

    elif skill_id == 8:
        # KY NANG 8: THIEN THACH DIET GIOI (Tengai Shinsei - Song thien thach khong lo)
        tx_m, ty_m = (target["rect"].center if target is not None else (px + math.cos(ang) * 260, py + math.sin(ang) * 260))
        state.twin_meteors = [
            {"x": float(tx_m), "y": float(ty_m - 540), "tx": float(tx_m), "ty": float(ty_m), "r": 58, "delay": 0, "hit": False, "damage": cfg["damage"] * 0.55, "radius": cfg["radius"]},
            {"x": float(tx_m + 95), "y": float(ty_m - 680), "tx": float(tx_m + 95), "ty": float(ty_m + 35), "r": 74, "delay": 420, "hit": False, "damage": cfg["damage"] * 0.65, "radius": cfg["radius"]},
        ]
        state.screen_shake_ms = max(state.screen_shake_ms, 300)
        state.show_banner("KỸ NĂNG 8: THIÊN THẠCH DIỆT GIỚI!", ORANGE, frames=120)

    if state.player_anim is not None:
        state.player_anim.play_once("shoot" if skill_id == 1 else "skill")
    return True


def update_skills_and_combat(state, dt_ms, now):
    # -1. Cap nhat may trang thai 7 pha (PREPARE -> CHARGE -> CAST -> TRAVEL -> IMPACT -> EXPLOSION -> FINISH)
    ex = getattr(state, "active_skill_exec", None)
    if ex is not None:
        ex["elapsed_ms"] += dt_ms
        t_ex = ex["elapsed_ms"]
        if t_ex < 150:
            ex["phase"] = "PREPARE"
        elif t_ex < 420:
            ex["phase"] = "CHARGE"
        elif t_ex < 700:
            ex["phase"] = "CAST"
        elif t_ex < 1600:
            ex["phase"] = "TRAVEL"
        elif t_ex < 2600:
            ex["phase"] = "IMPACT"
        elif t_ex < 3400:
            ex["phase"] = "EXPLOSION"
        elif t_ex < 4000:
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

    # 3. 3 Phan than dang nguoi (Skill 4: di chuyen tranh tuong & tranh Boss, tan cong phoi hop)
    for cl in state.human_clones[:]:
        cl["life_ms"] -= dt_ms
        if cl["life_ms"] <= 0:
            state.effects.spawn_plasma_fade(cl["x"], cl["y"], color=CYAN)
            state.add_particles(cl["x"], cl["y"], CYAN, count=10)
            state.human_clones.remove(cl)
            continue
        tx = state.player.centerx + cl["offset"][0]
        ty = state.player.centery + cl["offset"][1]
        nx = cl["x"] + (tx - cl["x"]) * 0.16
        ny = cl["y"] + (ty - cl["y"]) * 0.16
        # Khong de phan than xuyen tuong hoac xuyen Boss
        if state.station_map is not None and not state.station_map.point_hits_wall(nx, ny):
            if state.active_boss is not None and state.active_boss["hp"] > 0:
                bx_c, by_c = state.active_boss["rect"].center
                b_dist = math.hypot(nx - bx_c, ny - by_c)
                if b_dist >= 88.0:
                    cl["x"], cl["y"] = nx, ny
            else:
                cl["x"], cl["y"] = nx, ny
        cl["moving"] = math.hypot(tx - cl["x"], ty - cl["y"]) > 12.0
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
            if state.active_boss is not None and state.active_boss["hp"] > 0:
                damage_target(state, state.active_boss, dmg, color=PURPLE)
            for en in state.enemies[:]:
                damage_target(state, en, dmg * 0.65, color=PURPLE)
        if state.void_domain_ms == 0:
            state.void_shards.clear()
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
        state.crimson_shrine_tick_ms += dt_ms
        if state.crimson_shrine_tick_ms >= 400:
            state.crimson_shrine_tick_ms = 0
            cfg6 = SKILL_CONFIG[6]
            rad6 = cfg6["radius"]
            dmg6 = cfg6["damage_per_tick"]
            px_k, py_k = state.player.center
            for _ in range(4):
                ang = random.uniform(0, math.tau)
                dist_s = random.uniform(50.0, rad6 * 0.78)
                sx_s = px_k + math.cos(ang) * dist_s
                sy_s = py_k + math.sin(ang) * dist_s
                s_ang = random.uniform(0, math.tau)
                state.crimson_slashes.append({"x": sx_s, "y": sy_s, "angle": s_ang, "len": random.randint(80, 150), "life": 220})
            if state.active_boss is not None and state.active_boss["hp"] > 0:
                if math.hypot(state.active_boss["rect"].centerx - px_k, state.active_boss["rect"].centery - py_k) <= rad6 + 80:
                    damage_target(state, state.active_boss, dmg6, color=RED)
                    state.add_particles(state.active_boss["rect"].centerx, state.active_boss["rect"].centery, RED, count=8)
            for en in state.enemies[:]:
                if math.hypot(en["rect"].centerx - px_k, en["rect"].centery - py_k) <= rad6:
                    damage_target(state, en, dmg6 * 0.85, color=RED)
                    state.add_particles(en["rect"].centerx, en["rect"].centery, ORANGE, count=5)
        if state.crimson_shrine_ms == 0:
            state.shockwaves.append({"x": float(state.player.centerx), "y": float(state.player.centery), "r": 28.0, "max_r": 340.0, "color": RED, "life": 460, "max_life": 460})
            state.add_particles(state.player.centerx, state.player.centery, RED, count=20)
            state.show_banner("MA ĐIỆN HUYẾT NGỤC TAN BIẾN!", ORANGE, frames=70)

    # 6. Hac Nguyet Chung Cuc (Skill 7: Luoi chem den tim lao xuyen chien truong)
    dm = getattr(state, "dark_moon_slash", None)
    if dm is not None:
        dm["elapsed"] += dt_ms
        if 350 <= dm["elapsed"] <= 1650:
            state.camera_zoom_target = 1.0
            spd_dm = 19.0 * max(0.2, dt_ms / 16.6667)
            dm["x"] += dm["dx"] * spd_dm
            dm["y"] += dm["dy"] * spd_dm
            s_rect = pygame.Rect(int(dm["x"]) - 95, int(dm["y"]) - 95, 190, 190)
            if state.active_boss is not None and state.active_boss["hp"] > 0 and "boss" not in dm["hit_ids"]:
                if state.active_boss["rect"].colliderect(s_rect):
                    dm["hit_ids"].add("boss")
                    state.screen_shake_ms = max(state.screen_shake_ms, 420)
                    state.shockwaves.append({"x": dm["x"], "y": dm["y"], "r": 24.0, "max_r": 260.0, "color": PURPLE, "life": 420, "max_life": 420})
                    damage_target(state, state.active_boss, dm["damage"], color=PURPLE)
            for en in state.enemies[:]:
                eid = id(en)
                if eid not in dm["hit_ids"] and en["rect"].colliderect(s_rect):
                    dm["hit_ids"].add(eid)
                    damage_target(state, en, dm["damage"], color=PURPLE)
                    state.add_particles(en["rect"].centerx, en["rect"].centery, PURPLE, count=10)
        if dm["elapsed"] >= dm["duration"]:
            state.dark_moon_slash = None

    # 7. Thien Thach Diet Gioi (Skill 8: Song thien thach khong lo roi xuong va cham)
    for mt in getattr(state, "twin_meteors", [])[:]:
        if mt["delay"] > 0:
            mt["delay"] -= dt_ms
            continue
        if not mt["hit"]:
            mt["y"] += 16.5 * max(0.2, dt_ms / 16.6667)
            if mt["y"] >= mt["ty"]:
                mt["y"] = mt["ty"]
                mt["hit"] = True
                state.screen_shake_ms = max(state.screen_shake_ms, 560)
                state.play_sfx("meteor_impact", min_gap_ms=150)
                state.shockwaves.append({"x": mt["tx"], "y": mt["ty"], "r": 30.0, "max_r": 340.0, "color": ORANGE, "life": 520, "max_life": 520})
                state.add_particles(mt["tx"], mt["ty"], ORANGE, count=22)
                rad8 = mt["radius"]
                if state.active_boss is not None and state.active_boss["hp"] > 0:
                    if math.hypot(state.active_boss["rect"].centerx - mt["tx"], state.active_boss["rect"].centery - mt["ty"]) <= rad8 + 70:
                        damage_target(state, state.active_boss, mt["damage"], color=ORANGE)
                for en in state.enemies[:]:
                    if math.hypot(en["rect"].centerx - mt["tx"], en["rect"].centery - mt["ty"]) <= rad8:
                        damage_target(state, en, mt["damage"], color=ORANGE)
                state.twin_meteors.remove(mt)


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
    if not boss.get("met_notified") and dist <= 680:
        boss["met_notified"] = True
        meet_dlg = EVENT_DIALOGUES.get("boss_first_meet", {}).get(boss["id"])
        kael_intro = ("KAEL", "alien_hunter", CYAN, "Tôi sẽ không lùi bước! Chuẩn bị chiến đấu!")
        lines = [meet_dlg, kael_intro] if meet_dlg else [kael_intro]
        state.start_boss_dialogue("BOSS_INTRO_DIALOGUE", lines, focus_pos=boss["rect"].center, on_done="resume")
        return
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
    spoken = boss.setdefault("spoken_skills", set())
    if sk_key in spoken:
        return
    spoken.add(sk_key)
    dlg = EVENT_DIALOGUES.get("boss_special_skill", {}).get(sk_key)
    if dlg:
        state.trigger_dialogue(*dlg, duration_ms=3600)


def _execute_boss_skill(state, boss, sk_idx, now):
    px, py = state.player.center
    bx, by = boss["rect"].center
    bid = boss["id"]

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
    played = state.play_cinematic("boss_finisher", now_ms=pygame.time.get_ticks(), on_complete="finish_boss")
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
        return True
    return False
