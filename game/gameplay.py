"""
Vong lap dieu khien & gameplay cho ALIEN HUNTER - ABANDONED SPACE STATION:
- Di chuyen bang MediaPipe Tay Trai (LM8) hoac WASD / Mui ten (co va cham tuong, vat can, cua khoa)
- Chien dau co ban: CHI danh thuong (Plasma shot) — KHONG co ky nang, buff, EXP, Level, Boss
- Che do AI Scanner [O]: nhan dien vat the thuc te qua webcam -> Xac nhan thu thap [ENTER / C / Click]
- Tuong tac ban do [E / F / Nam tay phai]: mo cua khoa, thu thap vat pham tai phong,
  sua chua / khoi phuc dien & lien lac, giai cuu phi hanh doan
- 4 dong doi hoat dong thuc te: Security Officer (ban quai), Medical Officer (hoi HP co gioi han),
  Engineer (sua nhanh 50%), Scientist (radar phan tich dinh vi muc tieu)
"""

import math
import pygame

from game.config import (
    AUDIO_MUTE_BUTTON,
    AUDIO_VOL_DOWN_BUTTON,
    AUDIO_VOL_UP_BUTTON,
    BACK_BUTTON,
    CYAN,
    EASY_MODE_CONFIG,
    GAME_OVER_MENU_BUTTON,
    GAME_OVER_RETRY_BUTTON,
    GOLD,
    GREEN,
    HAND_MOVE_DEADZONE,
    HAND_MOVE_SENSITIVITY,
    HAND_MOVE_SMOOTHING,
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
    INTRO_BACK_BUTTON,
    INTRO_ENEMIES_BTN,
    INTRO_HOW_TO_PLAY_BTN,
    INTRO_ITEMS_BTN,
    INTRO_MENU_BUTTON,
    INTRO_STORY_BTN,
    LOW_FX_BUTTON,
    MAP_BUTTONS,
    MISSION_CONTINUE_BUTTON,
    MISSION_HOME_BUTTON,
    MISSION_REPLAY_BUTTON,
    NO_HAND_AUTO_PAUSE_MS,
    NORMAL_FIRE_DELAY_MS,
    NORMAL_SHOT_DAMAGE,
    ORANGE,
    PAUSE_HOME_BUTTON,
    PAUSE_REPLAY_BUTTON,
    PAUSE_RESUME_BUTTON,
    PAUSE_STAGE_SELECT_BUTTON,
    PLAYER_MOVE_SPEED,
    PLAY_VIEWPORT,
    PURPLE,
    RED,
    RIGHT_TAB_RECTS,
    SCANNER_CLOSE_BUTTON,
    SCANNER_CONFIRM_BUTTON,
    SCANNER_RETRY_BUTTON,
    STORY_CONTINUE_BUTTON,
    STORY_SKIP_BUTTON,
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
    YELLOW,
)
from game.items_data import CREW_SPECS, MISSION_ITEMS
from game.ai_autopilot import compute_ai_actions
from game.skills_and_bosses import activate_skill, check_and_spawn_stage_boss, spawn_boss_for_map, update_boss_ai, update_boss_finisher, update_skills_and_combat, update_world_buffs


def _handle_training_mouse_click(state, mp, now):
    """Xu ly chon ky nang bang chuot, USE SKILL, dat muc tieu & tuy chon che do kiem tra tren Man 6."""
    if state.station_map is None or state.station_map.id != 6:
        return False
    for sid, rect in TRAIN_SKILL_RECTS.items():
        if rect.collidepoint(mp):
            state.training_selected_skill = sid
            meta = TRAINING_SKILL_META.get(sid, {})
            state.show_banner(f"ĐÃ CHỌN: {meta.get('name', sid)}", CYAN, frames=60)
            return True
    if TRAIN_USE_SKILL_BUTTON.collidepoint(mp):
        sel_id = int(getattr(state, "training_selected_skill", 0))
        if sel_id == 0:
            tpos = getattr(state, "training_target_pos", None)
            if tpos is not None:
                aim_dx = tpos[0] - state.player.centerx
                aim_dy = tpos[1] - state.player.centery
            else:
                tgt = _find_nearest_visible_enemy(state, state.player.center, max_range=440.0)
                if tgt is not None:
                    aim_dx = tgt["rect"].centerx - state.player.centerx
                    aim_dy = tgt["rect"].centery - state.player.centery
                else:
                    aim_dx, aim_dy = state.player_facing
            dist = max(1e-4, math.hypot(aim_dx, aim_dy))
            state.player_facing = (aim_dx / dist, aim_dy / dist)
            dmg_mult = 1.50 if getattr(state, "buff_damage_ms", 0) > 0 else 1.0
            state.bullet_mgr.spawn_player_bullet(
                state, state.player.centerx, state.player.centery, aim_dx, aim_dy,
                NORMAL_SHOT_DAMAGE * dmg_mult, owner="player", effects=state.effects,
            )
            state.last_fire_time = now
            state.play_sfx("plasma_shot", min_gap_ms=80)
            state.shoot_anim_ms = 240
            if state.player_anim is not None:
                state.player_anim.play_once("shoot")
        else:
            activate_skill(state, sel_id, now)
        return True
    if TRAIN_TOGGLE_CD_BUTTON.collidepoint(mp):
        state.training_cooldown_enabled = not getattr(state, "training_cooldown_enabled", False)
        if not state.training_cooldown_enabled:
            state.skill_cooldowns = {i: 0 for i in range(1, 8)}
            state.special_lock_remaining_ms = 0
        state.show_banner(f"CHẾ ĐỘ HỒI CHIÊU: {'BẬT' if state.training_cooldown_enabled else 'TẮT'}", CYAN, frames=65)
        return True
    if TRAIN_TOGGLE_RES_BUTTON.collidepoint(mp):
        state.training_resource_limit = not getattr(state, "training_resource_limit", False)
        if not state.training_resource_limit:
            state.player_hp = state.player_max_hp
        state.show_banner(f"TÀI NGUYÊN: {'GIỚI HẠN' if state.training_resource_limit else 'VÔ HẠN'}", PURPLE, frames=65)
        return True
    if TRAIN_TOGGLE_GOD_BUTTON.collidepoint(mp):
        state.training_god_mode = not getattr(state, "training_god_mode", True)
        state.show_banner(f"CHẾ ĐỘ BẤT TỬ: {'BẬT' if state.training_god_mode else 'TẮT'}", GREEN if state.training_god_mode else ORANGE, frames=65)
        return True
    if TRAIN_TOGGLE_AOE_BUTTON.collidepoint(mp):
        state.training_show_aoe = not getattr(state, "training_show_aoe", True)
        state.show_banner(f"HIỂN THỊ VÙNG AOE: {'BẬT' if state.training_show_aoe else 'TẮT'}", CYAN, frames=65)
        return True
    if TRAIN_SPAWN_ALIEN_BUTTON.collidepoint(mp):
        types_order = ("alien_grunt", "alien_runner", "alien_tank")
        idx = getattr(state, "training_spawn_idx", 0)
        mtype = types_order[idx % len(types_order)]
        state.training_spawn_idx = idx + 1
        tpos = getattr(state, "training_target_pos", None)
        sx, sy = (int(tpos[0]), int(tpos[1])) if tpos is not None else (state.player.centerx + 180, state.player.centery)
        smap = state.station_map
        sx = max(100, min(smap.world_w - 100, sx))
        sy = max(100, min(smap.world_h - 100, sy))
        state._spawn_enemy_instance(900 + idx, mtype, sx, sy, now)
        state.show_banner(f"ĐÃ TẠO MỤC TIÊU: {mtype.upper()}", ORANGE, frames=60)
        return True
    if TRAIN_SPAWN_BOSS_BUTTON.collidepoint(mp) or TRAIN_RESPAWN_BUTTON.collidepoint(mp):
        spawn_boss_for_map(state, "training_dummy", now)
        if not state.enemies:
            state._spawn_enemy_instance(950, "alien_grunt", state.player.centerx + 160, state.player.centery, now)
        state.show_banner("ĐÃ HỒI SINH MỤC TIÊU HUẤN LUYỆN!", GREEN, frames=65)
        return True
    if TRAIN_CLEAR_TARGETS_BUTTON.collidepoint(mp):
        state.enemies.clear()
        state.active_boss = None
        state.show_banner("ĐÃ XÓA TẤT CẢ MỤC TIÊU!", RED, frames=65)
        return True
    if TRAIN_RESET_ROOM_BUTTON.collidepoint(mp):
        state.replay_level(6)
        return True
    if PLAY_VIEWPORT.collidepoint(mp):
        wx = float(mp[0] - PLAY_VIEWPORT.x + state.cam_x)
        wy = float(mp[1] - PLAY_VIEWPORT.y + state.cam_y)
        smap = state.station_map
        wx = max(90.0, min(float(smap.world_w - 90), wx))
        wy = max(90.0, min(float(smap.world_h - 90), wy))
        if not smap.point_hits_wall(wx, wy):
            state.training_target_pos = (wx, wy)
            return True
    return False


def _toggle_scanner(state, hand_ctrl, force=None):
    new_val = (not state.scanner_open) if force is None else bool(force)
    state.scanner_open = new_val
    if hand_ctrl is not None:
        hand_ctrl.set_scanner_enabled(new_val)
    if new_val:
        state.set_scanner_feedback("CHẾ ĐỘ SCANNER AI ĐANG BẬT — Đưa vật thể vào trước camera!", CYAN, frames=140)
    else:
        state.last_play_tick = pygame.time.get_ticks()


def _confirm_scanner_collect(state, hand_ctrl, now):
    if hand_ctrl is None:
        state.set_scanner_feedback("Không kết nối được bộ nhận diện camera!", RED, frames=120)
        return False
    ok, item_id, msg = hand_ctrl.confirm_scanned_item(now)
    if ok and item_id:
        state.add_mission_item(item_id, source="scanner")
        state.set_scanner_feedback(msg, GREEN, frames=130)
        return True
    state.set_scanner_feedback(msg, ORANGE, frames=130)
    return False


def _retry_scanner(state, hand_ctrl):
    if hand_ctrl is not None:
        hand_ctrl.retry_object_scan()
    state.set_scanner_feedback("ĐANG THỬ QUÉT LẠI — Đưa vật thể vào giữa camera!", CYAN, frames=110)


def _try_left_open5_pickup(state, now=0, announce_empty=True):
    """
    Tay trai gio DU 5 NGON: thu thap 1 vat pham nhiem vu gan nhan vat (pham vi EASY_MODE_CONFIG["pickup_radius"]).
    - Kiem tra khoang cach den vat pham.
    - Khong bao gio thu thap trung mot vat pham (wi["collected"] = True).
    - Thuc hien hieu ung thu thap va cap nhat so luong vat pham.
    """
    if state.station_map is None:
        return False
    px, py = state.player.center
    pickup_radius = EASY_MODE_CONFIG["pickup_radius"]
    nearest = None
    nearest_d = pickup_radius
    for wi in state.world_items:
        if wi["collected"]:
            continue
        d = math.hypot(wi["rect"].centerx - px, wi["rect"].centery - py)
        if d <= nearest_d:
            nearest_d = d
            nearest = wi
    if nearest is None:
        if announce_empty:
            state.show_banner("KHÔNG CÓ VẬT PHẨM GẦN BẠN", ORANGE, frames=85)
            state.add_floating_text(px, state.player.top - 14, "KHÔNG CÓ VẬT PHẨM GẦN BẠN", ORANGE)
        return False
    nearest["collected"] = True
    state.last_pickup_try_ms = now
    state.add_mission_item(nearest["item_id"], source="station", fx_pos=nearest["rect"].center)
    return True


def _update_crew_rescue(state, hand_data, keys, dt_ms, now):
    """
    He thong giai cuu phi hanh doan bang 2 NGON TAY TRAI (hoac giu phim du phong E / F):
    - Chi kich hoat khi nguoi choi o gan thanh vien phi hanh doan.
    - Tang thanh tien trinh giai cuu & phat hieu ung hinh anh trong qua trinh giai cuu.
    - Neu nguoi choi roi khoi pham vi hoac doi cu chi -> tien trinh TAM DUNG (giu nguyen %).
    - Khong giai cuu trung mot nhan vat.
    - Khi hoan thanh -> thong bao giai cuu thanh cong & thanh vien di theo ho tro nguoi choi.
    """
    smap = state.station_map
    if smap is None:
        state.active_rescue_pod = None
        return

    left_st = hand_data.get("leftHandState") or {}
    left_detected = bool(left_st.get("detected", hand_data.get("left_found", False)))
    left_rescue = bool(
        hand_data.get("left_rescue_active", False)
        or (
            left_detected
            and left_st.get("gesture") == "rescue_2"
            and left_st.get("finger_count") == 2
            and left_st.get("rescue_active", left_st.get("action_active", False))
        )
    )
    kb_rescue = bool(keys[pygame.K_e] or keys[pygame.K_f])
    rescue_active = left_rescue if left_detected else kb_rescue

    px, py = state.player.center
    rescue_radius = EASY_MODE_CONFIG.get("rescue_radius", 118.0)
    state.active_rescue_pod = None

    for pod in smap.crew_pods:
        cid = pod["crew_id"]
        if pod.get("rescued") or cid in state.map_rescued_crew:
            pod["rescued"] = True
            pod["rescuing"] = False
            continue

        cx, cy = pod["pos"]
        dist = math.hypot(cx - px, cy - py)
        in_range = dist <= rescue_radius

        if in_range and rescue_active:
            req_door_id = pod.get("requires_door_open")
            if req_door_id:
                d_obj = smap.get_door_by_id(req_door_id)
                if d_obj and d_obj["locked"]:
                    pod["rescuing"] = False
                    state.show_banner("HÃY MỞ CỬA PHONG TỎA TRƯỚC KHI GIẢI CỨU!", ORANGE, frames=60)
                    continue
            if pod.get("requires_repair") and not any(t["completed"] for t in smap.terminals):
                pod["rescuing"] = False
                state.show_banner("CẦN KHÔI PHỤC HỆ THỐNG TRẠM TRƯỚC KHI MỞ BUỒNG CỨU HỘ!", ORANGE, frames=60)
                continue

            pod["rescuing"] = True
            state.active_rescue_pod = pod
            dur = max(200.0, float(pod.get("duration_ms", EASY_MODE_CONFIG.get("rescue_duration_ms", 1500))))
            pod["progress_ms"] = min(dur, float(pod.get("progress_ms", 0.0)) + dt_ms)

            # Hieu ung hinh anh trong qua trinh giai cuu (vong nang luong & hat anh sang)
            last_fx = pod.get("_last_fx_ms", 0)
            if now - last_fx >= 135:
                pod["_last_fx_ms"] = now
                spec = CREW_SPECS[cid]
                if hasattr(state.effects, "spawn_rescue_channel_fx"):
                    state.effects.spawn_rescue_channel_fx(cx, cy, color=spec["color"])
                state.add_particles(cx, cy, spec["color"], count=3)

            if pod["progress_ms"] >= dur:
                pod["rescued"] = True
                pod["rescuing"] = False
                state.active_rescue_pod = None
                state.rescue_crew_member(cid, pod_pos=(cx, cy))
        else:
            # Roi khoi pham vi hoac doi cu chi -> tien trinh giai cuu TAM DUNG (khong mat tien do da tich luy)
            if pod.get("rescuing"):
                pod["rescuing"] = False


def _try_interact_world(state, now):
    """Tuong tac [E / F / Nam tay phai] voi Cua khoa, Vat pham phong, Tram sua chua & Buong giai cuu."""
    smap = state.station_map
    if smap is None:
        return False

    px, py = state.player.center
    has_engineer = "engineer" in state.rescued_crew
    reach = 82 if has_engineer else 68

    # 1. Thu thap vat pham dat tai toa do phong
    item_reach = max(reach, EASY_MODE_CONFIG["pickup_radius"])
    for wi in state.world_items:
        if wi["collected"]:
            continue
        if math.hypot(wi["rect"].centerx - px, wi["rect"].centery - py) <= item_reach:
            wi["collected"] = True
            state.add_mission_item(wi["item_id"], source="station", fx_pos=wi["rect"].center)
            return True

    # 2. Mo cua an ninh khoa
    for door in smap.doors:
        if not door["locked"]:
            continue
        dcx, dcy = smap.get_door_center(door)
        if math.hypot(dcx - px, dcy - py) <= reach + 24:
            if door.get("requires_item"):
                req_item, req_qty = door["requires_item"]
                if state.get_item_progress_count(req_item) >= req_qty:
                    door["locked"] = False
                    state.show_banner(f"ĐÃ MỞ KHÓA: {door['name']}!", GREEN, frames=110)
                    state.play_sfx("item_pickup", min_gap_ms=80)
                    return True
                iname = MISSION_ITEMS[req_item]["name"]
                state.show_banner(f"CẦN {req_qty} {iname} ĐỂ MỞ {door['name'].upper()}!", ORANGE, frames=100)
                return False
            elif door.get("requires_repair"):
                rep_id = door["requires_repair"]
                if rep_id in state.map_completed_repairs:
                    door["locked"] = False
                    state.show_banner(f"ĐÃ MỞ KHÓA: {door['name']}!", GREEN, frames=110)
                    return True
                state.show_banner("HÃY KHÔI PHỤC HỆ THỐNG TRẠM TRƯỚC KHI MỞ CỬA NÀY!", ORANGE, frames=105)
                return False

    # 3. Goi y giu 2 ngon tay trai (hoac giu phim E) khi dung gan buong cuu ho
    rescue_radius = EASY_MODE_CONFIG.get("rescue_radius", 118.0)
    for pod in smap.crew_pods:
        cid = pod["crew_id"]
        if pod.get("rescued") or cid in state.map_rescued_crew:
            continue
        cx, cy = pod["pos"]
        if math.hypot(cx - px, cy - py) <= rescue_radius:
            cname = CREW_SPECS[cid]["name"]
            state.show_banner(f"GIƠ 2 NGÓN TAY TRÁI (HOẶC GIỮ [E]) ĐỂ GIẢI CỨU {cname}!", GOLD, frames=85)
            return True

    # 4. Kiem tra neu dang dung gan tram sua chua nhung thieu vat pham
    for term in smap.terminals:
        if term["completed"]:
            continue
        tx, ty = term["pos"]
        if math.hypot(tx - px, ty - py) <= reach + 18:
            missing = []
            for req_id, req_qty in term["requires_items"].items():
                cur = state.get_item_progress_count(req_id)
                if cur < req_qty:
                    missing.append(f"{req_qty - cur} {MISSION_ITEMS[req_id]['name']}")
            if missing:
                state.show_banner(f"THIẾU VẬT PHẨM: {', '.join(missing)}!", ORANGE, frames=110)
            else:
                state.show_banner(f"ĐANG SỬA CHỮA {term['name']} — Đứng yên tại trạm...", CYAN, frames=80)
            return True
    return False


def handle_events(state, events, display, hand_ctrl=None):
    running = True
    now = pygame.time.get_ticks()

    for event in events:
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.VIDEORESIZE:
            display.handle_resize(event.w, event.h)
        elif event.type == pygame.MOUSEWHEEL:
            if state.game_state in ("intro_how_to_play", "intro_items", "intro_enemies"):
                state.scroll_info(-event.y * 42)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_F11 or (event.key == pygame.K_RETURN and (event.mod & pygame.KMOD_ALT)):
                display.toggle_fullscreen()
                continue
            if event.key in (pygame.K_EQUALS, pygame.K_KP_PLUS):
                display.resize_by_factor(1.15)
                continue
            if event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                display.resize_by_factor(0.87)
                continue
            if event.key == pygame.K_v:
                state.cycle_webcam_corner()
                continue
            if event.key == pygame.K_F9:
                low = state.toggle_low_fx()
                state.show_banner("GIẢM HIỆU ỨNG: BẬT" if low else "GIẢM HIỆU ỨNG: TẮT", CYAN, frames=60)
                continue
            if event.key == pygame.K_LEFTBRACKET and state.audio is not None:
                vol = state.audio.change_volume(-0.1)
                state.show_banner(f"ÂM LƯỢNG: {int(vol * 100)}%", CYAN, frames=45)
                continue
            if event.key == pygame.K_RIGHTBRACKET and state.audio is not None:
                vol = state.audio.change_volume(0.1)
                state.show_banner(f"ÂM LƯỢNG: {int(vol * 100)}%", CYAN, frames=45)
                continue

            if state.video_player.is_playing():
                if event.key in (pygame.K_SPACE, pygame.K_ESCAPE, pygame.K_RETURN):
                    state.finish_cinematic(now)
                continue

            if event.key == pygame.K_ESCAPE:
                if state.game_state == "playing" and state.scanner_open:
                    _toggle_scanner(state, hand_ctrl, force=False)
                elif state.game_state == "story":
                    state.skip_story()
                elif state.game_state in ("intro_how_to_play", "intro_items", "intro_enemies"):
                    state.open_info_screen("intro_menu")
                elif state.game_state in (
                    "intro_menu",
                    "crew_status",
                    "settings",
                    "achievements",
                    "map_select",
                    "playing",
                    "paused",
                    "mission_completed",
                    "victory",
                    "game_over",
                ):
                    if state.scanner_open:
                        _toggle_scanner(state, hand_ctrl, force=False)
                    state.save_now()
                    state.game_state = "home"
                    state.sync_bgm()
                else:
                    state.save_now()
                    running = False
                continue

            if state.game_state == "story":
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    state.advance_story()
                continue

            if state.game_state in ("intro_how_to_play", "intro_items", "intro_enemies"):
                if event.key == pygame.K_DOWN:
                    state.scroll_info(48)
                elif event.key == pygame.K_UP:
                    state.scroll_info(-48)
                elif event.key == pygame.K_PAGEDOWN:
                    state.scroll_info(180)
                elif event.key == pygame.K_PAGEUP:
                    state.scroll_info(-180)
                continue

            if state.game_state == "playing":
                if getattr(state, "boss_dialogue_active", None) is not None:
                    if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_e):
                        state.advance_boss_dialogue()
                    continue
                if event.key in (pygame.K_o, pygame.K_TAB):
                    _toggle_scanner(state, hand_ctrl)
                    continue
                if state.scanner_open:
                    if event.key in (pygame.K_RETURN, pygame.K_c):
                        _confirm_scanner_collect(state, hand_ctrl, now)
                    elif event.key == pygame.K_r:
                        _retry_scanner(state, hand_ctrl)
                    continue
                if event.key == pygame.K_p:
                    state._paused_at_ms = now
                    state.battle_state = "PAUSED"
                    state.game_state = "paused"
                    continue
                if event.key == pygame.K_SPACE:
                    state.keyboard_shoot = True
                elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5, pygame.K_6, pygame.K_7):
                    sk_id = event.key - pygame.K_0
                    if state.is_special_skill_allowed(sk_id):
                        activate_skill(state, sk_id, now)
                elif event.key in (pygame.K_e, pygame.K_f):
                    _try_interact_world(state, now)
                elif event.key == pygame.K_m:
                    state.use_medical_kit()
                elif event.key == pygame.K_h:
                    _try_manual_medic_heal(state)
                elif event.key == pygame.K_b:
                    state.show_sidebars = not getattr(state, "show_sidebars", False)
                elif event.key == pygame.K_r and state.station_map is not None and state.station_map.id == 6:
                    state.player_hp = state.player_max_hp
                    state.skill_cooldowns = {i: 0 for i in range(1, 8)}
                    state.special_lock_remaining_ms = 0
                    state.show_banner("PHÒNG HUẤN LUYỆN: ĐÃ ĐẶT LẠI HP & HỒI CHIÊU!", GREEN, frames=75)
            elif state.game_state == "paused":
                if event.key == pygame.K_p:
                    if getattr(state, "_paused_at_ms", 0) > 0:
                        state.shift_cooldowns_on_freeze(now - state._paused_at_ms, now)
                        state._paused_at_ms = 0
                    state.no_hand_pause_ms = 0
                    state.last_play_tick = now
                    state.battle_state = "PLAYING" if state.boss_dialogue_active is None else state.battle_state
                    state.game_state = "playing"
                elif event.key == pygame.K_r:
                    state.replay_level(state.selected_map)
            elif state.game_state == "home":
                if event.key == pygame.K_RETURN:
                    state.begin_map_with_story(min(state.unlocked_map, state.selected_map))
                elif event.key == pygame.K_m and state.audio is not None:
                    state.audio.toggle_mute()
            elif state.game_state == "map_select":
                key_map = {pygame.K_1: 1, pygame.K_2: 2, pygame.K_3: 3, pygame.K_4: 4, pygame.K_5: 5, pygame.K_6: 6}
                if event.key in key_map:
                    mid = key_map[event.key]
                    state.unlocked_map = 6
                    if mid in state.completed_maps:
                        state.replay_level(mid)
                    else:
                        state.begin_map_with_story(mid)
                elif event.key == pygame.K_RETURN:
                    state.begin_map_with_story(state.selected_map)
            elif state.game_state == "mission_completed":
                if event.key == pygame.K_RETURN:
                    _advance_after_mission_completed(state)
                elif event.key == pygame.K_r:
                    mid = state.station_map.id if state.station_map is not None else state.selected_map
                    state.replay_level(mid)
            elif state.game_state == "game_over":
                if event.key in (pygame.K_RETURN, pygame.K_r):
                    state.retry_current_map()
            elif state.game_state == "victory":
                if event.key == pygame.K_r:
                    state.replay_level(3)
                elif event.key == pygame.K_RETURN:
                    state.game_state = "map_select"

        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_SPACE:
                state.keyboard_shoot = False

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mp = display.window_to_canvas(event.pos)
            if state.game_state == "home":
                if state.audio is not None and AUDIO_MUTE_BUTTON.collidepoint(mp):
                    state.audio.toggle_mute()
                elif state.audio is not None and AUDIO_VOL_DOWN_BUTTON.collidepoint(mp):
                    state.audio.change_volume(-0.1)
                elif state.audio is not None and AUDIO_VOL_UP_BUTTON.collidepoint(mp):
                    state.audio.change_volume(0.1)
                elif LOW_FX_BUTTON.collidepoint(mp):
                    state.toggle_low_fx()
                elif HOME_PLAY_BUTTON.collidepoint(mp):
                    state.unlocked_map = 6
                    state.begin_map_with_story(state.selected_map)
                elif HOME_STAGE_BUTTON.collidepoint(mp):
                    state.unlocked_map = 6
                    state.game_state = "map_select"
                elif HOME_MODE_PLAYER_BTN.collidepoint(mp):
                    state.play_mode = "player"
                    state.unlocked_map = 6
                    state.show_banner("CHẾ ĐỘ: NGƯỜI CHƠI (ĐÃ MỞ KHÓA 6 MÀN)", CYAN, frames=85)
                    state.save_now()
                elif HOME_MODE_AI_BTN.collidepoint(mp):
                    state.play_mode = "ai"
                    state.unlocked_map = 6
                    state.show_banner("CHẾ ĐỘ: AI TỰ CHƠI (ĐÃ MỞ KHÓA 6 MÀN)", PURPLE, frames=85)
                    state.save_now()
                elif HOME_CREW_BUTTON.collidepoint(mp):
                    state.game_state = "crew_status"
                elif HOME_INTRO_BUTTON.collidepoint(mp):
                    state.open_info_screen("intro_menu")
                elif HOME_SETTINGS_BUTTON.collidepoint(mp):
                    state.game_state = "settings"
                elif HOME_ACHIEVEMENTS_BUTTON.collidepoint(mp):
                    state.game_state = "achievements"
                elif HOME_EXIT_BUTTON.collidepoint(mp):
                    state.save_now()
                    running = False
            elif state.game_state in ("crew_status", "settings", "achievements"):
                if BACK_BUTTON.collidepoint(mp):
                    state.game_state = "home"
                elif state.game_state == "settings":
                    if state.audio is not None and AUDIO_MUTE_BUTTON.collidepoint(mp):
                        state.audio.toggle_mute()
                    elif state.audio is not None and AUDIO_VOL_DOWN_BUTTON.collidepoint(mp):
                        state.audio.change_volume(-0.1)
                    elif state.audio is not None and AUDIO_VOL_UP_BUTTON.collidepoint(mp):
                        state.audio.change_volume(0.1)
                    elif LOW_FX_BUTTON.collidepoint(mp):
                        state.toggle_low_fx()
            elif state.game_state == "map_select":
                if BACK_BUTTON.collidepoint(mp):
                    state.game_state = "home"
                for mid, rect in MAP_BUTTONS.items():
                    if rect.collidepoint(mp):
                        state.unlocked_map = 6
                        if mid in state.completed_maps:
                            state.replay_level(mid)
                        else:
                            state.begin_map_with_story(mid)
                        break
            elif state.game_state == "story":
                if STORY_CONTINUE_BUTTON.collidepoint(mp):
                    state.advance_story()
                elif STORY_SKIP_BUTTON.collidepoint(mp):
                    state.skip_story()
            elif state.game_state == "intro_menu":
                if INTRO_MENU_BUTTON.collidepoint(mp) or INTRO_BACK_BUTTON.collidepoint(mp):
                    state.game_state = "home"
                elif INTRO_HOW_TO_PLAY_BTN.collidepoint(mp):
                    state.open_info_screen("intro_how_to_play")
                elif INTRO_ITEMS_BTN.collidepoint(mp):
                    state.open_info_screen("intro_items")
                elif INTRO_ENEMIES_BTN.collidepoint(mp):
                    state.open_info_screen("intro_enemies")
                elif INTRO_STORY_BTN.collidepoint(mp):
                    state.open_story("prologue", ("state", "intro_menu"))
            elif state.game_state in ("intro_how_to_play", "intro_items", "intro_enemies"):
                if INTRO_MENU_BUTTON.collidepoint(mp):
                    state.game_state = "home"
                elif INTRO_BACK_BUTTON.collidepoint(mp):
                    state.open_info_screen("intro_menu")
            elif state.game_state == "playing":
                if getattr(state, "boss_dialogue_active", None) is not None:
                    state.advance_boss_dialogue()
                elif state.scanner_open:
                    if SCANNER_CONFIRM_BUTTON.collidepoint(mp):
                        _confirm_scanner_collect(state, hand_ctrl, now)
                    elif SCANNER_RETRY_BUTTON.collidepoint(mp):
                        _retry_scanner(state, hand_ctrl)
                    elif SCANNER_CLOSE_BUTTON.collidepoint(mp):
                        _toggle_scanner(state, hand_ctrl, force=False)
                else:
                    cam_rect = state.get_webcam_rect()
                    if getattr(state, "show_sidebars", False) and HUD_SCANNER_BUTTON.collidepoint(mp):
                        _toggle_scanner(state, hand_ctrl)
                    elif getattr(state, "show_sidebars", False) and HUD_MEDKIT_BUTTON.collidepoint(mp):
                        state.use_medical_kit()
                    elif state.station_map is not None and state.station_map.id == 6 and TRAIN_RESET_HP_BUTTON.collidepoint(mp):
                        state.player_hp = state.player_max_hp
                        state.show_banner("PHÒNG HUẤN LUYỆN: ĐÃ ĐẶT LẠI FULL HP!", GREEN, frames=65)
                    elif state.station_map is not None and state.station_map.id == 6 and TRAIN_RESET_CD_BUTTON.collidepoint(mp):
                        state.skill_cooldowns = {i: 0 for i in range(1, 8)}
                        state.special_lock_remaining_ms = 0
                        state.show_banner("PHÒNG HUẤN LUYỆN: ĐÃ ĐẶT LẠI HỒI CHIÊU!", CYAN, frames=65)
                    elif cam_rect is not None and cam_rect.collidepoint(mp):
                        state.cycle_webcam_corner()
                    elif state.station_map is not None and state.station_map.id != 6:
                        for tab_k, tab_r in RIGHT_TAB_RECTS.items():
                            if tab_r.collidepoint(mp):
                                if state.right_panel_tab != tab_k:
                                    state.right_panel_tab = tab_k
                                    state.right_tab_anim_ms = 220
                                break
                    elif state.station_map is not None and state.station_map.id == 6 and _handle_training_mouse_click(state, mp, now):
                        pass
            elif state.game_state == "paused":
                if PAUSE_REPLAY_BUTTON.collidepoint(mp):
                    state.replay_level(state.selected_map)
                elif PAUSE_STAGE_SELECT_BUTTON.collidepoint(mp):
                    state.save_now()
                    state.game_state = "map_select"
                    state.sync_bgm()
                elif PAUSE_HOME_BUTTON.collidepoint(mp):
                    state.save_now()
                    state.game_state = "home"
                    state.sync_bgm()
                elif PAUSE_RESUME_BUTTON.collidepoint(mp):
                    if getattr(state, "_paused_at_ms", 0) > 0:
                        state.shift_cooldowns_on_freeze(now - state._paused_at_ms, now)
                        state._paused_at_ms = 0
                    state.no_hand_pause_ms = 0
                    state.last_play_tick = now
                    state.battle_state = "PLAYING" if state.boss_dialogue_active is None else state.battle_state
                    state.game_state = "playing"
            elif state.game_state == "mission_completed":
                if MISSION_REPLAY_BUTTON.collidepoint(mp):
                    mid = state.station_map.id if state.station_map is not None else state.selected_map
                    state.replay_level(mid)
                elif MISSION_CONTINUE_BUTTON.collidepoint(mp):
                    _advance_after_mission_completed(state)
                elif MISSION_HOME_BUTTON.collidepoint(mp):
                    state.game_state = "home"
            elif state.game_state == "victory":
                if VICTORY_REPLAY_BUTTON.collidepoint(mp):
                    state.replay_level(5)
                elif VICTORY_STAGE_BUTTON.collidepoint(mp):
                    state.game_state = "map_select"
                elif VICTORY_HOME_BUTTON.collidepoint(mp):
                    state.game_state = "home"
            elif state.game_state == "game_over":
                if GAME_OVER_RETRY_BUTTON.collidepoint(mp):
                    state.retry_current_map()
                elif GAME_OVER_MENU_BUTTON.collidepoint(mp):
                    state.save_now()
                    state.game_state = "home"
                    state.sync_bgm()

    return running


def _advance_after_mission_completed(state):
    mid = state.station_map.id if state.station_map is not None else state.selected_map
    if mid < 5:
        state.begin_map_with_story(mid + 1)
    elif mid == 5:
        state.open_story("ending", ("state", "victory"))
    else:
        state.game_state = "map_select"


def _try_manual_medic_heal(state):
    if "medical_officer" not in state.rescued_crew:
        return False
    if state.medic_heals_left <= 0:
        state.show_banner("DR. VEYRA ĐÃ HẾT LƯỢT HỖ TRỢ TRONG MÀN NÀY!", ORANGE, frames=75)
        return False
    if state.medic_cooldown_ms > 0:
        sec = max(1, int((state.medic_cooldown_ms + 999) // 1000))
        state.show_banner(f"DR. VEYRA ĐANG CHUẨN BỊ ({sec}s)!", CYAN, frames=60)
        return False
    heal_amt = EASY_MODE_CONFIG["medic_ally_heal_hp"]
    max_h = EASY_MODE_CONFIG["medic_ally_max_heals"]
    if state.heal_player(heal_amt, label=f"DR. VEYRA +{heal_amt} HP!"):
        state.medic_heals_left -= 1
        state.medic_cooldown_ms = EASY_MODE_CONFIG["medic_ally_cooldown_ms"]
        state.show_banner(f"DR. VEYRA HỒI +{heal_amt} HP (Còn {state.medic_heals_left}/{max_h} lượt)!", GREEN, frames=85)
        return True
    return False


def _move_player(state, hand_data, keys, dt_ms):
    """Di chuyen muot voi gia toc/giam toc thuc te, khong truot & dong bo WALK/RUN/IDLE."""
    smap = state.station_map
    if smap is None:
        return
    exec_st = getattr(state, "active_skill_exec", None)
    if exec_st is not None and exec_st.get("skill_id") in (4, 5, 6, 7) and exec_st.get("phase") == "PREPARATION":
        state.player_vel_x = 0.0
        state.player_vel_y = 0.0
        if getattr(state, "obstacle_escape", None) is not None:
            state.obstacle_escape.reset()
        state.set_player_move_anim(0.0, 0.0)
        return
    dt_sec = max(0.0, min(0.06, dt_ms / 1000.0))
    speed_mult = 1.40 if getattr(state, "buff_speed_ms", 0) > 0 else 1.0
    max_speed = PLAYER_MOVE_SPEED * speed_mult
    ix, iy = 0.0, 0.0

    left_state = hand_data.get("leftHandState") or {}
    left_detected = bool(left_state.get("detected", hand_data.get("left_found", False)))
    left_gesture = left_state.get("gesture", hand_data.get("left_gesture", "no_hand"))

    if left_detected and not hand_data.get("special_combo_active", False):
        if left_gesture == "index_move":
            vx, vy = left_state.get("move_vec", hand_data.get("left_move", (0.0, 0.0)))
            vx *= HAND_MOVE_SENSITIVITY
            vy *= HAND_MOVE_SENSITIVITY
            mag = math.hypot(vx, vy)
            if mag > HAND_MOVE_DEADZONE:
                if mag > 1.0:
                    vx /= mag
                    vy /= mag
                ix, iy = vx, vy
                state.mediapipe_grace_ms = 90
                state.last_valid_move_vec = (ix, iy)
            else:
                state.mediapipe_grace_ms = 0
        else:
            state.mediapipe_grace_ms = 0
    if ix == 0.0 and iy == 0.0:
        kx = (1.0 if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) else 0.0) - (1.0 if (keys[pygame.K_LEFT] or keys[pygame.K_a]) else 0.0)
        ky = (1.0 if (keys[pygame.K_DOWN] or keys[pygame.K_s]) else 0.0) - (1.0 if (keys[pygame.K_UP] or keys[pygame.K_w]) else 0.0)
        if not left_detected:
            state.mediapipe_grace_ms = 0
            state.last_valid_move_vec = (0.0, 0.0)
        if kx != 0.0 or ky != 0.0:
            kmag = math.hypot(kx, ky)
            ix, iy = kx / kmag, ky / kmag
            state.mediapipe_grace_ms = 0

    raw_ix, raw_iy = ix, iy
    esc_ctrl = getattr(state, "obstacle_escape", None)
    if esc_ctrl is not None:
        ix, iy = esc_ctrl.adjust_input(state, smap, raw_ix, raw_iy, dt_ms, hand_data)

    # Lam muot dau vao de tay rung khong lam giat nhan vat
    state.smooth_input_x += (ix - state.smooth_input_x) * HAND_MOVE_SMOOTHING
    state.smooth_input_y += (iy - state.smooth_input_y) * HAND_MOVE_SMOOTHING
    if ix == 0.0 and iy == 0.0 and math.hypot(state.smooth_input_x, state.smooth_input_y) < 0.05:
        state.smooth_input_x = 0.0
        state.smooth_input_y = 0.0
    smag = math.hypot(state.smooth_input_x, state.smooth_input_y)
    if smag > 1.0:
        state.smooth_input_x /= smag
        state.smooth_input_y /= smag

    # Kich hoat Dash (Shift) theo huong di chuyen hoac huong nhin
    if (keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]) and getattr(state, "dash_cooldown_ms", 0) <= 0 and getattr(state, "dash_timer_ms", 0) <= 0 and getattr(state, "dodge_timer_ms", 0) <= 0:
        d_len = math.hypot(ix, iy)
        if d_len > 0.1:
            state.dash_dir = (ix / d_len, iy / d_len)
        else:
            fx, fy = state.player_facing
            fl = max(1e-4, math.hypot(fx, fy))
            state.dash_dir = (fx / fl, fy / fl)
        state.dash_timer_ms = 180
        state.dash_cooldown_ms = 650
        state.dash_finish_ms = 140
        state.player_invuln_ms = max(state.player_invuln_ms, 150)
        state.play_sfx("dash", min_gap_ms=220)

    # Kich hoat Dodge / Ne don (C) — buoc ne nhanh vuong goc huong nhin hoac theo phim bam
    if keys[pygame.K_c] and getattr(state, "dodge_cooldown_ms", 0) <= 0 and getattr(state, "dodge_timer_ms", 0) <= 0 and getattr(state, "dash_timer_ms", 0) <= 0:
        d_len = math.hypot(ix, iy)
        if d_len > 0.1:
            state.dodge_dir = (ix / d_len, iy / d_len)
        else:
            fx, fy = state.player_facing
            fl = max(1e-4, math.hypot(fx, fy))
            state.dodge_dir = (-fy / fl, fx / fl)
        state.dodge_timer_ms = 210
        state.dodge_cooldown_ms = 820
        state.player_invuln_ms = max(state.player_invuln_ms, 220)
        state.play_sfx("dash", min_gap_ms=220)

    if getattr(state, "dash_timer_ms", 0) > 0:
        dash_spd = max_speed * 2.30
        state.player_vel_x = state.dash_dir[0] * dash_spd
        state.player_vel_y = state.dash_dir[1] * dash_spd
    elif getattr(state, "dodge_timer_ms", 0) > 0:
        dodge_spd = max_speed * 1.75
        state.player_vel_x = state.dodge_dir[0] * dodge_spd
        state.player_vel_y = state.dodge_dir[1] * dodge_spd
    else:
        target_vx = state.smooth_input_x * max_speed
        target_vy = state.smooth_input_y * max_speed
        dvx = target_vx - state.player_vel_x
        dvy = target_vy - state.player_vel_y
        dmag = math.hypot(dvx, dvy)
        # Gia toc muot (1950 px/s^2) & Giam toc dut khoat (2700 px/s^2) khong truot xa
        rate = (1950.0 if (ix != 0.0 or iy != 0.0) else 2700.0) * dt_sec
        if dmag <= rate or dmag < 1e-4:
            state.player_vel_x = target_vx
            state.player_vel_y = target_vy
        else:
            state.player_vel_x += (dvx / dmag) * rate
            state.player_vel_y += (dvy / dmag) * rate

    dx = state.player_vel_x * dt_sec
    dy = state.player_vel_y * dt_sec
    prev_x, prev_y = state.player.centerx, state.player.centery
    actual_dx, actual_dy = 0.0, 0.0
    if abs(dx) > 0.01 or abs(dy) > 0.01:
        smap.move_rect_with_collision(state.player, dx, dy)
        actual_dx = state.player.centerx - prev_x
        actual_dy = state.player.centery - prev_y
        if abs(dx) > 0.5 and abs(actual_dx) < 0.05:
            state.player_vel_x = 0.0
        if abs(dy) > 0.5 and abs(actual_dy) < 0.05:
            state.player_vel_y = 0.0
        dist = math.hypot(state.player_vel_x, state.player_vel_y)
        if dist > 12.0:
            state.player_facing = (state.player_vel_x / dist, state.player_vel_y / dist)
    if esc_ctrl is not None:
        esc_ctrl.record_move_result(state, smap, raw_ix, raw_iy, dx, dy, actual_dx, actual_dy, dt_ms, hand_data)

    state.set_player_move_anim(state.player_vel_x, state.player_vel_y, max_speed)

    # Hieu ung bui chan khi di/chay & bong mo toc do (afterimage) khi chay nhanh
    spd_now = math.hypot(state.player_vel_x, state.player_vel_y)
    if spd_now > max_speed * 0.18:
        state.footstep_dust_ms += dt_ms
        if state.footstep_dust_ms >= 155:
            state.footstep_dust_ms = 0
            state.add_particles(state.player.centerx, state.player.bottom - 2, (130, 215, 245), count=2)
            state.play_sfx("footstep", min_gap_ms=250 if spd_now > max_speed * 0.6 else 360)
        if spd_now > max_speed * 0.72 and len(state.player_afterimages) < 5:
            state.player_afterimages.append({
                "x": float(state.player.centerx),
                "y": float(state.player.centery),
                "facing_left": state.player_facing_left,
                "life": 140,
                "max_life": 140,
            })
    for ai in state.player_afterimages[:]:
        ai["life"] -= dt_ms
        if ai["life"] <= 0:
            state.player_afterimages.remove(ai)


def _find_nearest_visible_enemy(state, origin_pos, max_range=430.0):
    smap = state.station_map
    ox, oy = origin_pos
    best = None
    best_d = max_range
    for enemy in state.enemies:
        ex, ey = enemy["rect"].center
        d = math.hypot(ex - ox, ey - oy)
        if d < best_d and (smap is None or smap.has_line_of_sight((ox, oy), (ex, ey))):
            best_d = d
            best = enemy
    boss = getattr(state, "active_boss", None)
    if boss is not None and boss.get("hp", 0) > 0 and not boss.get("defeated_locked"):
        ex, ey = boss["rect"].center
        d = math.hypot(ex - ox, ey - oy)
        if d < best_d and (smap is None or smap.has_line_of_sight((ox, oy), (ex, ey))):
            best_d = d
            best = boss
    return best


def _handle_normal_attack(state, hand_data, keys, now):
    """
    CHI ban sung Plasma khi:
    - Tay phai (rightHandState) gio DU 5 NGON ("fire_5" & action_active == True), HOAC
    - Nguoi choi giu phim du phong SPACE.
    Khong bao gio tu dong ban khi ha ngon tay (<5 ngon), nam tay ("fist"), khong thay tay phai,
    va KHONG BAO GIO de cu chi tay trai kich hoat chuc nang ban!
    """
    right_state = hand_data.get("rightHandState")
    if isinstance(right_state, dict) and right_state:
        right_fire = bool(
            right_state.get("detected", False)
            and right_state.get("gesture") == "fire_5"
            and right_state.get("finger_count") == 5
            and right_state.get("action_active", False)
        )
    else:
        right_fire = bool(hand_data.get("right_fire", False))
    manual = bool(state.keyboard_shoot or keys[pygame.K_SPACE])
    should_fire = right_fire or manual
    state.auto_attack_firing = should_fire

    if should_fire and (now - state.last_fire_time >= NORMAL_FIRE_DELAY_MS):
        target = _find_nearest_visible_enemy(state, state.player.center, max_range=440.0)
        if target is not None:
            tx, ty = target["rect"].center
            aim_dx = tx - state.player.centerx
            aim_dy = ty - state.player.centery
            dist = max(1e-4, math.hypot(aim_dx, aim_dy))
            state.player_facing = (aim_dx / dist, aim_dy / dist)
        else:
            aim_dx, aim_dy = state.player_facing

        dmg_mult = 1.50 if getattr(state, "buff_damage_ms", 0) > 0 else 1.0
        if state.bullet_mgr.spawn_player_bullet(
            state,
            state.player.centerx,
            state.player.centery,
            aim_dx,
            aim_dy,
            NORMAL_SHOT_DAMAGE * dmg_mult,
            owner="player",
            effects=state.effects,
        ):
            state.last_fire_time = now
            state.play_sfx("plasma_shot", min_gap_ms=110)
            state.shoot_anim_ms = 240


def _update_enemies(state, now, dt_ms):
    smap = state.station_map
    px, py = state.player.center
    dt_scale = max(0.0, min(2.5, dt_ms / 16.6667))

    for de in getattr(state, "dying_enemies", [])[:]:
        de["elapsed"] += dt_ms
        if de["elapsed"] >= de["duration"]:
            state.dying_enemies.remove(de)

    for enemy in state.enemies:
        is_chasing = False
        enemy["anim_ms"] += dt_ms * (1.35 if enemy.get("state") == "run" else 1.0)
        if enemy["hit_flash_ms"] > 0:
            enemy["hit_flash_ms"] = max(0, enemy["hit_flash_ms"] - dt_ms)
        if enemy.get("white_flash_ms", 0) > 0:
            enemy["white_flash_ms"] = max(0, enemy["white_flash_ms"] - dt_ms)
        if enemy["attack_anim_ms"] > 0:
            enemy["attack_anim_ms"] = max(0, enemy["attack_anim_ms"] - dt_ms)

        # Phan luc lui nhe khi quai bi ban trung
        kbx = enemy.get("kb_vx", 0.0)
        kby = enemy.get("kb_vy", 0.0)
        if abs(kbx) > 0.15 or abs(kby) > 0.15:
            if smap is not None:
                smap.move_rect_with_collision(enemy["rect"], kbx * dt_scale, kby * dt_scale)
            enemy["kb_vx"] = kbx * 0.72
            enemy["kb_vy"] = kby * 0.72
        else:
            enemy["kb_vx"] = 0.0
            enemy["kb_vy"] = 0.0

        ex, ey = enemy["rect"].center
        dx = px - ex
        dy = py - ey
        dist = math.hypot(dx, dy)

        if (dist <= enemy["aggro_range"] or (smap is not None and smap.id in (4, 5))) and (smap is None or smap.has_line_of_sight((ex, ey), (px, py))):
            if abs(dx) > 4:
                enemy["facing_left"] = dx < 0
            if dist > enemy["attack_range"] - 6:
                is_chasing = True
                mv_x = (dx / max(1.0, dist)) * enemy["speed"] * dt_scale
                mv_y = (dy / max(1.0, dist)) * enemy["speed"] * dt_scale
                smap.move_rect_with_collision(enemy["rect"], mv_x, mv_y)
                enemy["state"] = "run"
            else:
                enemy["state"] = "idle"
                if now - enemy["last_attack_ms"] >= enemy["attack_cooldown_ms"]:
                    enemy["last_attack_ms"] = now
                    enemy["attack_anim_ms"] = 360
                    sfx_key = {"alien_grunt": "grunt_attack", "alien_runner": "runner_attack", "alien_tank": "tank_attack"}.get(enemy["type"], "alien_attack")
                    state.play_sfx(sfx_key, min_gap_ms=140)
                    state.damage_player(enemy["damage"])

            # Alien Tank co kha nang ban cau nang luong tam xa
            if enemy["can_shoot"] and dist > 95 and now - enemy["last_shot_ms"] >= enemy["shot_interval_ms"]:
                enemy["last_shot_ms"] = now
                enemy["attack_anim_ms"] = 420
                state.bullet_mgr.spawn_enemy_bullet(
                    state, ex, ey, dx, dy, enemy["bullet_speed"], enemy["bullet_damage"]
                )
                state.play_sfx("alien_attack", min_gap_ms=220)
        else:
            enemy["state"] = "walk" if enemy.get("patrol_dir", (0, 0)) != (0, 0) else "idle"
            # Tuan tra nhe quanh khu vuc phong
            enemy["patrol_angle"] += dt_ms * 0.0012
            hx, hy = enemy["home"]
            tx = hx + math.cos(enemy["patrol_angle"]) * 38
            ty = hy + math.sin(enemy["patrol_angle"]) * 38
            pdx, pdy = tx - ex, ty - ey
            pdist = math.hypot(pdx, pdy)
            if abs(pdx) > 3:
                enemy["facing_left"] = pdx < 0
            if pdist > 6:
                spd = enemy["speed"] * 0.45 * dt_scale
                smap.move_rect_with_collision(enemy["rect"], (pdx / pdist) * spd, (pdy / pdist) * spd)


def _update_allies(state, now, dt_ms):
    """4 dong doi phi hanh doan thuc su hoat dong & ho tro chien dau/hoi mau/sua chua/phan tich."""
    smap = state.station_map
    if state.medic_cooldown_ms > 0:
        state.medic_cooldown_ms = max(0, state.medic_cooldown_ms - dt_ms)

    for ally in state.allies:
        cid = ally["crew_id"]
        ox, oy = ally["offset"]
        target_x = state.player.centerx + ox
        target_y = state.player.centery + oy
        ax, ay = ally["rect"].center
        dx, dy = target_x - ax, target_y - ay
        dist = math.hypot(dx, dy)
        if dist > 26:
            ally_spd = min(PLAYER_MOVE_SPEED * (dt_ms / 1000.0) * 0.92, dist * 0.16)
            smap.move_rect_with_collision(ally["rect"], (dx / dist) * ally_spd, (dy / dist) * ally_spd)

        # 1. SECURITY OFFICER: Tu dong ban ho tro tan cong quai vat gan nguoi choi
        if cid == "security_officer" and (now - ally["last_action_ms"] >= 950):
            target = _find_nearest_visible_enemy(state, ally["rect"].center, max_range=360.0)
            if target is not None:
                tx, ty = target["rect"].center
                state.bullet_mgr.spawn_player_bullet(
                    state,
                    ally["rect"].centerx,
                    ally["rect"].centery,
                    tx - ally["rect"].centerx,
                    ty - ally["rect"].centery,
                    16.0,
                    owner="security_officer",
                    effects=state.effects,
                )
                ally["last_action_ms"] = now
                state.play_sfx("plasma_shot", min_gap_ms=160)

        # 2. MEDICAL OFFICER: Tu dong hoi HP khi mau <= 75% (theo gioi han EASY_MODE_CONFIG)
        elif cid == "medical_officer":
            if state.player_hp <= int(state.player_max_hp * 0.75) and state.medic_heals_left > 0 and state.medic_cooldown_ms == 0:
                heal_amt = EASY_MODE_CONFIG["medic_ally_heal_hp"]
                max_h = EASY_MODE_CONFIG["medic_ally_max_heals"]
                if state.heal_player(heal_amt, label=f"DR. VEYRA +{heal_amt} HP!"):
                    state.medic_heals_left -= 1
                    state.medic_cooldown_ms = EASY_MODE_CONFIG["medic_ally_cooldown_ms"]
                    state.show_banner(
                        f"DR. VEYRA ĐÃ HỒI +{heal_amt} HP (Còn {state.medic_heals_left}/{max_h} lượt)!", GREEN, frames=90
                    )


def _update_terminals_and_prompts(state, dt_ms):
    smap = state.station_map
    if smap is None:
        return
    px, py = state.player.center
    has_engineer = "engineer" in state.rescued_crew
    reach = 82 if has_engineer else 68
    prompt = ""

    # 1. Tu dong mo cua khoa khi dung gan neu da du dieu kien + hien thi goi y
    for door in smap.doors:
        if not door["locked"]:
            continue
        dcx, dcy = smap.get_door_center(door)
        if math.hypot(dcx - px, dcy - py) <= reach + 24:
            if door.get("requires_item"):
                req_id, req_qty = door["requires_item"]
                iname = MISSION_ITEMS[req_id]["name"]
                if state.get_item_progress_count(req_id) >= req_qty:
                    prompt = f"[E] MỞ KHÓA {door['name'].upper()} (Dùng {iname})"
                else:
                    prompt = f"CỬA KHÓA — Cần {req_qty} {iname} (Tìm trong phòng hoặc quét AI [O])"
            elif door.get("requires_repair"):
                prompt = f"CỬA PHONG TỎA — Hãy khôi phục hệ thống trạm để mở khóa"

    # 2. Goi y thu thap vat pham tai phong (pham vi rong EASY_MODE_CONFIG["prompt_radius"])
    prompt_r = EASY_MODE_CONFIG["prompt_radius"]
    for wi in state.world_items:
        if wi["collected"]:
            continue
        if math.hypot(wi["rect"].centerx - px, wi["rect"].centery - py) <= prompt_r:
            spec = MISSION_ITEMS[wi["item_id"]]
            prompt = f"GẦN VẬT PHẨM! [TAY TRÁI 5 NGÓN / E] NHẶT {spec['name']} ({spec['vn_name']})"
            break

    # 3. Tien trinh sua chua / khoi phuc dien & lien lac tai Terminal (Engineer tang toc 2x!)
    for term in smap.terminals:
        if term["completed"]:
            continue
        tx, ty = term["pos"]
        if math.hypot(tx - px, ty - py) <= reach + 16:
            ready = all(state.get_item_progress_count(k) >= v for k, v in term["requires_items"].items())
            if ready:
                speed_mult = 2.0 if has_engineer else 1.0
                term["progress_ms"] = min(term["duration_ms"], term["progress_ms"] + dt_ms * speed_mult)
                pct = int(round((term["progress_ms"] / float(term["duration_ms"])) * 100))
                eng_note = " (ENGINEER x2 TỐC ĐỘ!)" if has_engineer else ""
                prompt = f"ĐANG KHÔI PHỤC {term['name']}: {pct}%{eng_note}"
                if term["progress_ms"] >= term["duration_ms"]:
                    term["completed"] = True
                    state.map_completed_repairs.add(term["id"])
                    unlocked_any = False
                    if term.get("unlocks_door"):
                        d_obj = smap.get_door_by_id(term["unlocks_door"])
                        if d_obj and d_obj["locked"]:
                            d_obj["locked"] = False
                            unlocked_any = True
                    msg = f"HOÀN TẤT: {term['name']}! CỬA CỨU HỘ ĐÃ MỞ!" if unlocked_any else f"HOÀN TẤT: {term['name']}!"
                    state.show_banner(msg, GOLD, frames=140)
                    state.play_sfx("recovery", min_gap_ms=100)
            else:
                missing = [
                    f"{v - state.get_item_progress_count(k)} {MISSION_ITEMS[k]['name']}"
                    for k, v in term["requires_items"].items()
                    if state.get_item_progress_count(k) < v
                ]
                prompt = f"{term['name']} — Thiếu: {', '.join(missing)}"

    # 4. Goi y giai cuu phi hanh doan (2 ngon tay trai)
    rescue_radius = EASY_MODE_CONFIG.get("rescue_radius", 118.0)
    for pod in smap.crew_pods:
        cid = pod["crew_id"]
        if pod.get("rescued") or cid in state.map_rescued_crew:
            continue
        cx, cy = pod["pos"]
        if math.hypot(cx - px, cy - py) <= max(rescue_radius, reach + 24):
            cname = CREW_SPECS[cid]["name"]
            dur = max(1.0, float(pod.get("duration_ms", 1500.0)))
            prog_pct = int(round((float(pod.get("progress_ms", 0.0)) / dur) * 100))
            if pod.get("rescuing"):
                prompt = f"ĐANG GIẢI CỨU {cname}: {prog_pct}% (GIỮ 2 NGÓN TAY TRÁI)"
            elif prog_pct > 0:
                prompt = f"TẠM DỪNG GIẢI CỨU {cname} ({prog_pct}%) — GIƠ 2 NGÓN TAY TRÁI [GIỮ E] TIẾP TỤC"
            else:
                prompt = f"[TAY TRÁI 2 NGÓN / GIỮ E] GIẢI CỨU {cname}!"
            break

    state.nearby_prompt = prompt


def update_gameplay(state, hand_data, now, hand_ctrl=None, sprites=None):
    if state.video_player.is_playing():
        active, frame = state.video_player.update_and_get_frame(now)
        state.cinematic_frame = frame
        if not active:
            state.finish_cinematic(now)
        return

    if state.last_play_tick <= 0:
        state.last_play_tick = now
    dt_ms = min(80, max(0, now - state.last_play_tick))
    state.last_play_tick = now
    if getattr(state, "slow_motion_ms", 0) > 0:
        state.slow_motion_ms = max(0, state.slow_motion_ms - dt_ms)
        dt_ms = max(4, int(dt_ms * getattr(state, "slow_motion_scale", 0.5)))

    state.leftHandState = hand_data.get("leftHandState") or {}
    state.rightHandState = hand_data.get("rightHandState") or {}
    state.left_hand_status = hand_data.get("left_status", "CHƯA THẤY TAY TRÁI (WASD)")
    state.right_hand_status = hand_data.get("right_status", "NGỪNG BẮN (KHÔNG THẤY TAY PHẢI)")
    state.scanner_summary = hand_data.get("object_scan") or {}
    state.hand_telemetry = hand_data
    if state.pickup_aura_ms > 0:
        state.pickup_aura_ms = max(0, state.pickup_aura_ms - dt_ms)
    state.update_dialogue(dt_ms)

    # Khi dang thoai Boss (Intro / Phase / Final): TAM DUNG TOAN BO TRAN DAU (AI, dan, sat thuong, hoi chieu, thoi gian)
    if getattr(state, "battle_state", "PLAYING") in ("BOSS_INTRO_DIALOGUE", "BOSS_PHASE_DIALOGUE", "BOSS_FINAL_DIALOGUE"):
        state.shift_cooldowns_on_freeze(dt_ms, now)
        state.update_boss_dialogue(dt_ms)
        state.update_camera()
        state.effects.update(dt_ms, sprites=sprites)
        state.update_particles()
        return

    # Khi che do AI Scanner dang mo: tam dung quai vat de nguoi choi quet & xac nhan vat the thoai mai
    if state.scanner_open:
        state.shift_cooldowns_on_freeze(dt_ms, now)
        state.update_particles()
        return

    if state.player_dead_timer_ms > 0:
        state.player_dead_timer_ms = max(0, state.player_dead_timer_ms - dt_ms)
        if state.player_anim is not None:
            state.player_anim.update(dt_ms)
        state.effects.update(dt_ms, sprites=sprites)
        state.update_particles()
        if state.player_dead_timer_ms == 0:
            state.save_now()
            state.game_state = "game_over"
        return

    if state.player_invuln_ms > 0:
        state.player_invuln_ms = max(0, state.player_invuln_ms - dt_ms)
    if getattr(state, "shoot_anim_ms", 0) > 0:
        state.shoot_anim_ms = max(0, state.shoot_anim_ms - dt_ms)
    if getattr(state, "dash_timer_ms", 0) > 0:
        state.dash_timer_ms = max(0, state.dash_timer_ms - dt_ms)
    elif getattr(state, "dash_finish_ms", 0) > 0:
        state.dash_finish_ms = max(0, state.dash_finish_ms - dt_ms)
    if getattr(state, "dash_cooldown_ms", 0) > 0:
        state.dash_cooldown_ms = max(0, state.dash_cooldown_ms - dt_ms)
    if getattr(state, "dodge_timer_ms", 0) > 0:
        state.dodge_timer_ms = max(0, state.dodge_timer_ms - dt_ms)
    if getattr(state, "dodge_cooldown_ms", 0) > 0:
        state.dodge_cooldown_ms = max(0, state.dodge_cooldown_ms - dt_ms)
    if state.screen_shake_ms > 0:
        state.screen_shake_ms = max(0, state.screen_shake_ms - dt_ms)
    if getattr(state, "screen_flash_ms", 0) > 0:
        state.screen_flash_ms = max(0, state.screen_flash_ms - dt_ms)
    if state.audio is not None and hasattr(state.audio, "update"):
        state.audio.update(dt_ms)

    # Hoat anh ket lieu Boss (Man 4 & Man 5)
    if state.finisher_cutscene is not None:
        update_boss_finisher(state, dt_ms)
        state.effects.update(dt_ms, sprites=sprites)
        state.update_particles()
        state.check_mission_completed()
        return

    if state.battle_state == "PLAYING" and getattr(state, "special_lock_remaining_ms", 0) > 0:
        state.special_lock_remaining_ms = max(0, state.special_lock_remaining_ms - dt_ms)

    keys = pygame.key.get_pressed()
    state.last_seal_debug = {
        "clone": float(hand_data.get("clone_seal_progress", 0.0)),
        "void": float(hand_data.get("void_seal_progress", 0.0)),
    }

    if state.play_mode == "ai":
        # CHE DO AI TU CHOI: tu tim duong BFS tranh tuong, ne dan, tim quai, ban va dung 5 ky nang (an toan, khong vang)
        state.no_hand_pause_ms = 0
        try:
            ai_cmd = compute_ai_actions(state, now)
        except Exception as exc:
            state.show_banner(f"LỖI AI: {exc} — Đã xử lý an toàn", RED, frames=120)
            ai_cmd = {"move_vec": (0.0, 0.0), "aim_vec": None, "shoot": False, "use_skill": 0, "pickup": False, "rescue": False}

        ai_hand = {
            "leftHandState": {"detected": True, "gesture": "index_move", "move_vec": ai_cmd["move_vec"]},
            "rightHandState": {"detected": True, "gesture": "fire_5" if ai_cmd["shoot"] else "less_than_5", "finger_count": 5 if ai_cmd["shoot"] else 0, "action_active": ai_cmd["shoot"]},
            "left_rescue_active": ai_cmd["rescue"],
        }
        _move_player(state, ai_hand, keys, dt_ms)
        if ai_cmd.get("aim_vec") is not None:
            state.player_facing = ai_cmd["aim_vec"]
        _update_crew_rescue(state, ai_hand, keys, dt_ms, now)
        if ai_cmd["pickup"]:
            _try_left_open5_pickup(state, now=now, announce_empty=False)
        _handle_normal_attack(state, ai_hand, keys, now)
        if ai_cmd["use_skill"] > 0 and state.is_special_skill_allowed(ai_cmd["use_skill"]):
            activate_skill(state, ai_cmd["use_skill"], now)
    else:
        # Khong tu dong tam dung khi mat tracking tay — game van chay binh thuong, chi dung thu cong bang ESC/P
        state.no_hand_pause_ms = 0

        # 1. Di chuyen nguoi choi (Tay trai 1 ngon / WASD) + va cham ban do
        _move_player(state, hand_data, keys, dt_ms)

        # 2. Tay trai 2 ngon -> Giai cuu phi hanh doan
        _update_crew_rescue(state, hand_data, keys, dt_ms, now)

        # 3. Tay trai 5 ngon -> Thu thap vat pham nhiem vu
        if hand_data.get("left_pickup_triggered"):
            _try_left_open5_pickup(state, now=now, announce_empty=True)
        elif hand_data.get("left_collect_active") and (now - state.last_pickup_try_ms >= 520):
            _try_left_open5_pickup(state, now=now, announce_empty=False)

        # 4. Tay phai 5 ngon -> Ban Plasma; 1/2/3 ngon -> KN thuong 1/2/3; 2 tay dong bo -> KN dac biet 1..5 (skill 4..8)
        _handle_normal_attack(state, hand_data, keys, now)
        sp_sk = int(hand_data.get("special_skill", 0))
        if sp_sk in (4, 5, 6, 7) and state.is_special_skill_allowed(sp_sk):
            activate_skill(state, sp_sk, now)
        else:
            r_sk = int(hand_data.get("right_skill", 0))
            if r_sk in (1, 2, 3):
                activate_skill(state, r_sk, now)
            c_trig = bool(hand_data.get("clone_seal_triggered"))
            v_trig = bool(hand_data.get("void_seal_triggered"))
            if c_trig and not getattr(state, "prev_clone_seal_triggered", False) and state.is_special_skill_allowed(4):
                activate_skill(state, 4, now)
            if v_trig and not getattr(state, "prev_void_seal_triggered", False) and state.is_special_skill_allowed(5):
                activate_skill(state, 5, now)
            state.prev_clone_seal_triggered = c_trig
            state.prev_void_seal_triggered = v_trig

    if state.player_anim is not None:
        state.player_anim.update(dt_ms, speed_scale=getattr(state, "player_anim_speed_scale", 1.0))

    # 5. Cap nhat dan, ky nang, Buff (Man 1-5), sinh quai, Boss Man 1-5, dong doi & camera
    update_skills_and_combat(state, dt_ms, now)
    update_world_buffs(state, dt_ms, now)
    state.update_monster_spawns(now)
    check_and_spawn_stage_boss(state, now)
    update_boss_ai(state, dt_ms, now)
    state.bullet_mgr.update(dt_ms, state, state.effects)
    _update_enemies(state, now, dt_ms)
    _update_allies(state, now, dt_ms)
    _update_terminals_and_prompts(state, dt_ms)
    state.update_camera()
    state.effects.update(dt_ms, sprites=sprites)
    state.update_particles()

    # 6. Kiem tra dieu kien hoan thanh nhiem vu
    state.check_mission_completed()
