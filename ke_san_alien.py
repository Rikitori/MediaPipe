"""
File khoi chay chinh cua game ALIEN HUNTER - ABANDONED SPACE STATION.
Chay bang lenh: python ke_san_alien.py
"""

import os
import subprocess
import sys

os.environ.setdefault("GLOG_minloglevel", "2")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")


def _ensure_venv_python():
    """Tu dong chuyen sang .venv311 neu nguoi dung chay bang Python he thong thieu thu vien."""
    if os.environ.get("GAME_VENV_RELAUNCHED") == "1":
        return
    try:
        import pygame  # noqa: F401
        import cv2  # noqa: F401
        import mediapipe  # noqa: F401
        return
    except ModuleNotFoundError:
        pass

    base_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(base_dir, ".venv311", "Scripts", "python.exe"),
        os.path.join(base_dir, ".venv", "Scripts", "python.exe"),
        os.path.join(base_dir, ".venv311", "bin", "python"),
        os.path.join(base_dir, ".venv", "bin", "python"),
    ]
    current_exe = os.path.normcase(os.path.abspath(sys.executable))
    for py_exe in candidates:
        if os.path.exists(py_exe) and os.path.normcase(os.path.abspath(py_exe)) != current_exe:
            env = os.environ.copy()
            env["GAME_VENV_RELAUNCHED"] = "1"
            raise SystemExit(subprocess.call([py_exe, os.path.abspath(__file__), *sys.argv[1:]], env=env))

    print(
        "Thieu thu vien (pygame, opencv-python, mediapipe). "
        "Hay cai dat: pip install -r requirements.txt (khuyen nghi Python 3.11)."
    )
    raise SystemExit(1)




_ensure_venv_python()

import pygame

from game.audio import AudioManager
from game.config import FPS
from game.display import DisplayManager
from game.gameplay import handle_events, update_gameplay
from game.hand_controller import HandController, nhan_dien_hai_tay
from game.renderer import Renderer
from game.state import GameState


def main():
    pygame.init()
    display = DisplayManager()
    clock = pygame.time.Clock()

    audio = AudioManager()
    hand_ctrl = HandController()
    state = GameState(audio=audio)
    state.sync_bgm()
    renderer = Renderer(display.canvas)
    state.attach_sprites(renderer.sprites)

    running = True
    try:
        while running:
            clock.tick(FPS)
            now = pygame.time.get_ticks()
            state.game_fps = clock.get_fps() or float(FPS)

            try:
                hand_data = nhan_dien_hai_tay(hand_ctrl, now) if state.play_mode != "ai" else {}
            except Exception as exc:
                hand_data = {}
                state.show_banner(f"CẢNH BÁO CAMERA: {exc}", (255, 156, 56), frames=120)

            running = handle_events(state, pygame.event.get(), display, hand_ctrl=hand_ctrl)

            state.update_stars()
            try:
                if state.game_state == "playing":
                    update_gameplay(
                        state,
                        hand_data,
                        now,
                        hand_ctrl=hand_ctrl,
                        sprites=renderer.sprites,
                    )
                elif state.game_state == "story":
                    state.update_story(now)
                elif state.game_state == "mission_completed":
                    state.update_ai_mission_transition(now)
            except Exception as exc:
                state.show_banner(f"LỖI AN TOÀN ({state.play_mode.upper()}): {exc}", (255, 64, 88), frames=180)
                if state.play_mode == "ai":
                    from game.ai_autopilot import reset_ai_navigator
                    reset_ai_navigator()

            mouse_canvas_pos = display.window_to_canvas(pygame.mouse.get_pos())
            renderer.render(state, hand_ctrl, mouse_pos=mouse_canvas_pos)
            display.present()
    finally:
        state.save_now()
        audio.stop_bgm()
        hand_ctrl.close()
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    main()
