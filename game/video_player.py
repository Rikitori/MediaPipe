"""
Non-blocking 16:9 cinematic MP4 + synchronized WAV player for Pygame.
- Plays skill_thunder_clones (5s), skill_void_domain (6s), boss_finisher (6s).
- Never blocks the Pygame event loop or duplicates audio playback.
"""

import os
import cv2
import pygame

from game.config import HEIGHT, WIDTH

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIDEOS_DIR = os.path.join(BASE_DIR, "assets", "videos")

VIDEO_PATHS = {
    "skill_thunder_clones": (
        os.path.join(VIDEOS_DIR, "skill_thunder_clones.mp4"),
        os.path.join(VIDEOS_DIR, "skill_thunder_clones.wav"),
    ),
    "skill_void_domain": (
        os.path.join(VIDEOS_DIR, "skill_void_domain.mp4"),
        os.path.join(VIDEOS_DIR, "skill_void_domain.wav"),
    ),
    "skill_crimson_shrine": (
        os.path.join(VIDEOS_DIR, "skill_crimson_shrine.mp4"),
        os.path.join(VIDEOS_DIR, "skill_crimson_shrine.wav"),
    ),
    "skill_dark_moon": (
        os.path.join(VIDEOS_DIR, "skill_dark_moon.mp4"),
        os.path.join(VIDEOS_DIR, "skill_dark_moon.wav"),
    ),
    "skill_twin_meteors": (
        os.path.join(VIDEOS_DIR, "skill_twin_meteors.mp4"),
        os.path.join(VIDEOS_DIR, "skill_twin_meteors.wav"),
    ),
    "boss_finisher": (
        os.path.join(VIDEOS_DIR, "boss_finisher.mp4"),
        os.path.join(VIDEOS_DIR, "boss_finisher.wav"),
    ),
}


class CinematicVideoPlayer:
    """Streams MP4 frames in sync with a one-shot WAV track without blocking FPS."""

    def __init__(self, target_size=(1350, HEIGHT)):
        self.target_size = target_size
        self.active_key = None
        self.cap = None
        self.fps = 30.0
        self.total_frames = 0
        self.started_ms = 0
        self.current_frame_idx = -1
        self.current_surface = None
        self.sound_channel = None
        self.sounds = {}
        self.on_complete_action = None

    def _get_sound(self, wav_path):
        if wav_path in self.sounds:
            return self.sounds[wav_path]
        if not pygame.mixer.get_init() or not os.path.exists(wav_path):
            return None
        try:
            snd = pygame.mixer.Sound(wav_path)
            self.sounds[wav_path] = snd
            return snd
        except pygame.error:
            return None

    def start(self, key, now_ms, audio=None, on_complete=None):
        self.stop()
        paths = VIDEO_PATHS.get(key)
        if not paths:
            return False
        mp4_path, wav_path = paths
        if not os.path.exists(mp4_path):
            return False
        cap = cv2.VideoCapture(mp4_path)
        if not cap.isOpened():
            return False

        self.cap = cap
        self.active_key = key
        self.fps = max(1.0, float(cap.get(cv2.CAP_PROP_FPS) or 30.0))
        self.total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or int(self.fps * 5))
        self.started_ms = int(now_ms)
        self.current_frame_idx = -1
        self.current_surface = None
        self.on_complete_action = on_complete

        # Play audio exactly once on start
        snd = self._get_sound(wav_path)
        if snd is not None and (audio is None or not getattr(audio, "muted", False)):
            vol = getattr(audio, "volume", 0.75) if audio is not None else 0.75
            snd.set_volume(max(0.0, min(1.0, float(vol))))
            self.sound_channel = snd.play(loops=0)
        return True

    def is_playing(self):
        return self.active_key is not None and self.cap is not None

    def update_and_get_frame(self, now_ms):
        if not self.is_playing():
            return False, None
        elapsed_ms = max(0, int(now_ms) - self.started_ms)
        target_idx = int((elapsed_ms / 1000.0) * self.fps)
        if target_idx >= self.total_frames:
            return False, self.current_surface

        while self.current_frame_idx < target_idx:
            ok, bgr = self.cap.read()
            if not ok:
                return False, self.current_surface
            self.current_frame_idx += 1
            if self.current_frame_idx == target_idx:
                rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                if (rgb.shape[1], rgb.shape[0]) != self.target_size:
                    rgb = cv2.resize(rgb, self.target_size, interpolation=cv2.INTER_LINEAR)
                self.current_surface = pygame.image.frombuffer(
                    rgb.tobytes(), self.target_size, "RGB"
                )
        return True, self.current_surface

    def stop(self):
        if self.cap is not None:
            try:
                self.cap.release()
            except Exception:
                pass
            self.cap = None
        if self.sound_channel is not None:
            try:
                self.sound_channel.stop()
            except Exception:
                pass
            self.sound_channel = None
        self.active_key = None
        self.current_frame_idx = -1
        self.current_surface = None
        cb = self.on_complete_action
        self.on_complete_action = None
        return cb
