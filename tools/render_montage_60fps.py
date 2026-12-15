"""
Render video montage 60 FPS (1280x720, 20 giay = 1200 frames) cho 5 ky nang toi thuong
truc tiep tu engine Pygame cua game KE SAN ALIEN (GameState + Renderer + SpriteManager).
Xuat ra:
  - assets/videos/skills_montage_60fps.mp4
  - assets/videos/skills_montage_60fps.wav
"""

import os
import wave
import cv2
import numpy as np

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import sys
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

import pygame
from game.config import WIDTH, HEIGHT, PLAY_VIEWPORT
from game.state import GameState
from game.renderer import Renderer
from game.skills_and_bosses import activate_skill, update_skills_and_combat, update_boss_ai

OUT_MP4 = os.path.join(BASE_DIR, "assets", "videos", "skills_montage_60fps.mp4")
OUT_WAV = os.path.join(BASE_DIR, "assets", "videos", "skills_montage_60fps.wav")
FPS = 60
TOTAL_SEC = 20.0
TOTAL_FRAMES = int(FPS * TOTAL_SEC)
DT_MS = 16.6667


def _build_montage_wav():
    sr = 22050
    total_samples = int(sr * TOTAL_SEC)
    mix = np.zeros(total_samples, dtype=np.float32)

    skill_folders = {
        4: "skill_01_phan_than_thien_loi",
        5: "skill_02_vo_luong_khong_xu",
        6: "skill_03_ma_dien_huyet_nguc",
        7: "skill_04_hac_nguyet_chung_cuc",
        8: "skill_05_thien_thach_diet_gioi",
    }
    phase_offsets = [("charge.wav", 0.05), ("cast.wav", 0.55), ("impact.wav", 1.55), ("finish.wav", 3.25)]

    for idx, sid in enumerate((4, 5, 6, 7, 8)):
        t_start = idx * 4.0
        for fname, off in phase_offsets:
            p = os.path.join(BASE_DIR, "assets", "skills", skill_folders[sid], "audio", fname)
            if not os.path.exists(p):
                continue
            try:
                with wave.open(p, "rb") as wf:
                    ch = wf.getnchannels()
                    sw = wf.getsampwidth()
                    fr = wf.getframerate()
                    raw = wf.readframes(wf.getnframes())
                if sw != 2:
                    continue
                arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32767.0
                if ch == 2:
                    arr = arr.reshape(-1, 2).mean(axis=1)
                if fr != sr:
                    new_len = max(1, int(len(arr) * (sr / float(fr))))
                    arr = np.interp(np.linspace(0, len(arr) - 1, new_len), np.arange(len(arr)), arr)
                pos = int((t_start + off) * sr)
                end = min(total_samples, pos + len(arr))
                if end > pos:
                    mix[pos:end] += arr[: end - pos] * 0.75
            except Exception:
                pass

    mix = np.clip(mix, -1.0, 1.0)
    pcm = (mix * 32767.0).astype(np.int16)
    stereo = np.column_stack((pcm, pcm))
    with wave.open(OUT_WAV, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())
    print("Saved WAV:", OUT_WAV)


def main():
    os.makedirs(os.path.dirname(OUT_MP4), exist_ok=True)
    _build_montage_wav()

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    renderer = Renderer(screen)
    state = GameState(load_save=False)
    state.attach_sprites(renderer.sprites)

    # Setup Stage 4 Shadow Realm + Boss Hac Anh Thong Linh in center view
    state.start_map(4)
    state.battle_state = "PLAYING"
    state.boss_dialogue_active = None
    boss = state.active_boss
    if boss is not None:
        boss["met_notified"] = True
        boss["hp"] = boss["max_hp"]
        state.player.center = (boss["rect"].centerx - 220, boss["rect"].centery + 20)
    state.update_camera(instant=True)

    hand = type("H", (), {
        "left_found": False, "right_found": False, "left_fingers": 0, "right_fingers": 0,
        "left_gesture_label": "IDLE", "right_gesture_label": "IDLE",
        "left_action_label": "-", "right_action_label": "-", "low_light_boost": False,
        "frame_rgb": None, "left_move_vec": (0.0, 0.0),
    })()

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(OUT_MP4, fourcc, float(FPS), (WIDTH, HEIGHT))

    # Schedule 5 ultimate skills at t = 0s, 4s, 8s, 12s, 16s
    triggers = {0: 4, 240: 5, 480: 6, 720: 7, 960: 8}
    sim_now = 10000

    for f_idx in range(TOTAL_FRAMES):
        dt_i = 17 if (f_idx % 3 != 0) else 16
        sim_now += dt_i

        if f_idx in triggers:
            sid = triggers[f_idx]
            state.skill_cooldowns[sid] = 0
            state.special_lock_remaining_ms = 0
            state.void_domain_ms = 0
            state.crimson_shrine_ms = 0
            state.dark_moon_slash = None
            state.twin_meteors.clear()
            state.human_clones.clear()
            if boss is not None:
                boss["hp"] = boss["max_hp"]
                boss["defeated_locked"] = False
            activate_skill(state, sid, sim_now)
            state.video_player.stop()  # Keep live engine rendering uninterrupted
            # Showcase enhancement: 5 clones for Electric Clone Blitz
            if sid == 4 and len(state.human_clones) == 3:
                px, py = state.player.center
                for extra_i, (ox, oy) in enumerate(((-120, 48), (120, 48)), start=4):
                    state.human_clones.append({
                        "idx": extra_i,
                        "x": float(px + ox),
                        "y": float(py + oy),
                        "offset": (ox, oy),
                        "spawn_delay_ms": (extra_i - 1) * 75,
                        "life_ms": 3600,
                        "last_shot_ms": sim_now - 200,
                        "moving": True,
                        "facing_left": False,
                        "trail": [],
                        "dash_phase": extra_i * 1.4,
                    })

        # Keep skill durations tuned to the 4s montage slot
        if f_idx in (220, 460, 700):
            state.void_domain_ms = min(state.void_domain_ms, 280)
            state.crimson_shrine_ms = min(state.crimson_shrine_ms, 280)
            for cl in state.human_clones:
                cl["life_ms"] = min(cl["life_ms"], 150)

        if state.player_anim is not None:
            state.player_anim.update(dt_i, speed_scale=getattr(state, "player_anim_speed_scale", 1.0))
        update_skills_and_combat(state, dt_i, sim_now)
        update_boss_ai(state, dt_i, sim_now)
        state.bullet_mgr.update(dt_i, state, state.effects)
        state.update_camera()
        state.effects.update(dt_i, sprites=renderer.sprites)
        state.update_particles()
        state.update_dialogue(dt_i)

        renderer.draw_playing(state, hand)
        rgb = pygame.surfarray.array3d(screen)
        bgr = cv2.cvtColor(np.transpose(rgb, (1, 0, 2)), cv2.COLOR_RGB2BGR)
        writer.write(bgr)

    writer.release()
    pygame.quit()
    print("Saved MP4:", OUT_MP4, f"({TOTAL_FRAMES} frames @ {FPS}fps)")


if __name__ == "__main__":
    main()
