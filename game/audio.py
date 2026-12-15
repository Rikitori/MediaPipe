"""
He thong am thanh cho game KE SAN ALIEN (ALIEN HUNTER):
- Hieu ung am thanh (SFX) cho 5 ky nang, vat pham, Alien, Boss.
- Nhac nen (BGM) rieng cho tung man va nhac dau Boss kich tinh.
- Ho tro bat/tat am thanh (Mute) va dieu chinh am luong (0% - 100%).
"""

import os
import pygame


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO_DIR = os.path.join(BASE_DIR, "assets", "audio")

SFX_FILES = {
    "plasma_shot": "sfx_plasma_shot.wav",
    "energy_shield": "sfx_energy_shield.wav",
    "plasma_bomb": "sfx_plasma_bomb.wav",
    "laser_storm": "sfx_laser_storm.wav",
    "recovery": "sfx_recovery.wav",
    "item_pickup": "sfx_item_pickup.wav",
    "alien_attack": "sfx_alien_attack.wav",
    "grunt_attack": "sfx_grunt_attack.wav",
    "runner_attack": "sfx_runner_attack.wav",
    "tank_attack": "sfx_tank_attack.wav",
    "buff_pickup": "sfx_buff_pickup.wav",
    "alien_death": "sfx_alien_death.wav",
    "boss_appear": "sfx_boss_appear.wav",
    "boss_attack": "sfx_boss_attack.wav",
    "thunder_clones": "sfx_thunder_clones.wav",
    "void_domain": "sfx_void_domain.wav",
    "crimson_shrine": "sfx_crimson_shrine.wav",
    "dark_moon_slash": "../skills/skill_04_hac_nguyet_chung_cuc/audio/impact.wav",
    "meteor_impact": "../skills/skill_05_thien_thach_diet_gioi/audio/impact.wav",
    "finisher_explosion": "sfx_finisher_explosion.wav",
    "footstep": "sfx_footstep.wav",
    "dash": "sfx_dash.wav",
    "bullet_hit": "sfx_bullet_hit.wav",
    "player_hurt": "sfx_player_hurt.wav",
    "boss_phase": "sfx_boss_phase.wav",
    # Am thanh 4 pha (charge, cast, impact, finish) rieng cho tung ky nang 4..8
    "s4_charge": "../skills/skill_01_phan_than_thien_loi/audio/charge.wav",
    "s4_cast": "../skills/skill_01_phan_than_thien_loi/audio/cast.wav",
    "s4_impact": "../skills/skill_01_phan_than_thien_loi/audio/impact.wav",
    "s4_finish": "../skills/skill_01_phan_than_thien_loi/audio/finish.wav",
    "s5_charge": "../skills/skill_02_vo_luong_khong_xu/audio/charge.wav",
    "s5_cast": "../skills/skill_02_vo_luong_khong_xu/audio/cast.wav",
    "s5_impact": "../skills/skill_02_vo_luong_khong_xu/audio/impact.wav",
    "s5_finish": "../skills/skill_02_vo_luong_khong_xu/audio/finish.wav",
    "s6_charge": "../skills/skill_03_ma_dien_huyet_nguc/audio/charge.wav",
    "s6_cast": "../skills/skill_03_ma_dien_huyet_nguc/audio/cast.wav",
    "s6_impact": "../skills/skill_03_ma_dien_huyet_nguc/audio/impact.wav",
    "s6_finish": "../skills/skill_03_ma_dien_huyet_nguc/audio/finish.wav",
    "s7_charge": "../skills/skill_04_hac_nguyet_chung_cuc/audio/charge.wav",
    "s7_cast": "../skills/skill_04_hac_nguyet_chung_cuc/audio/cast.wav",
    "s7_impact": "../skills/skill_04_hac_nguyet_chung_cuc/audio/impact.wav",
    "s7_finish": "../skills/skill_04_hac_nguyet_chung_cuc/audio/finish.wav",
    "s8_charge": "../skills/skill_05_thien_thach_diet_gioi/audio/charge.wav",
    "s8_cast": "../skills/skill_05_thien_thach_diet_gioi/audio/cast.wav",
    "s8_impact": "../skills/skill_05_thien_thach_diet_gioi/audio/impact.wav",
    "s8_finish": "../skills/skill_05_thien_thach_diet_gioi/audio/finish.wav",
}

SOUNDS_DIR = os.path.join(BASE_DIR, "assets", "sounds")
MUSIC_DIR = os.path.join(BASE_DIR, "assets", "music")

BGM_FILES = {
    "stage1": "bgm_stage1.wav",
    "stage2": "bgm_stage2.wav",
    "stage3": "bgm_stage3.wav",
    "stage4": "bgm_stage4.wav",
    "stage5": "bgm_stage5.wav",
    "stage6": "bgm_training.wav",
    "boss": "bgm_boss.wav",
    "boss_void": "bgm_boss_void.wav",
}


class AudioManager:
    """Quan ly phat SFX va nhac nen BGM co chong chong cheo & dieu chinh am luong."""

    def __init__(self):
        self.enabled = False
        self.muted = False
        self.volume = 0.70
        self.sounds = {}
        self.current_bgm = None
        self._last_play_ms = {}
        self._duck_ms = 0
        self._duck_factor = 1.0

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            self.enabled = True
        except pygame.error:
            self.enabled = False
            return

        for name, fname in SFX_FILES.items():
            path = os.path.join(SOUNDS_DIR, fname)
            if not os.path.exists(path):
                path = os.path.join(AUDIO_DIR, fname)
            if os.path.exists(path):
                try:
                    snd = pygame.mixer.Sound(path)
                    snd.set_volume(self.volume)
                    self.sounds[name] = snd
                except pygame.error:
                    pass

    def _apply_volume(self):
        if not self.enabled:
            return
        eff = 0.0 if self.muted else self.volume
        for snd in self.sounds.values():
            snd.set_volume(eff)
        try:
            pygame.mixer.music.set_volume(eff * 0.55 * self._duck_factor)
        except pygame.error:
            pass

    def duck_bgm(self, duration_ms=2200, factor=0.28):
        self._duck_ms = max(self._duck_ms, int(duration_ms))
        self._duck_factor = max(0.1, min(1.0, float(factor)))
        self._apply_volume()

    def update(self, dt_ms):
        if self._duck_ms > 0:
            self._duck_ms = max(0, self._duck_ms - int(dt_ms))
            if self._duck_ms == 0:
                self._duck_factor = 1.0
                self._apply_volume()

    def toggle_mute(self):
        self.muted = not self.muted
        self._apply_volume()
        return self.muted

    def change_volume(self, delta):
        self.volume = max(0.0, min(1.0, round(self.volume + delta, 2)))
        if self.volume > 0.0 and self.muted:
            self.muted = False
        self._apply_volume()
        return self.volume

    def play_sfx(self, name, min_gap_ms=50):
        """Phat hieu ung am thanh co gioi han tan suat tranh re loa."""
        if not self.enabled or self.muted:
            return
        snd = self.sounds.get(name)
        if snd is None:
            return
        now = pygame.time.get_ticks()
        last = self._last_play_ms.get(name, -9999)
        if now - last < min_gap_ms:
            return
        self._last_play_ms[name] = now
        try:
            snd.play()
        except pygame.error:
            pass

    def play_bgm(self, track_key):
        """Chuyen nhac nen vong lap theo man choi hoac Boss (khong load lai neu dang phat)."""
        if not self.enabled:
            return
        if track_key == self.current_bgm:
            return
        fname = BGM_FILES.get(track_key)
        if not fname:
            return
        path = os.path.join(MUSIC_DIR, fname)
        if not os.path.exists(path):
            path = os.path.join(AUDIO_DIR, fname)
        if not os.path.exists(path):
            return
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(0.0 if self.muted else self.volume * 0.55)
            pygame.mixer.music.play(-1)
            self.current_bgm = track_key
        except pygame.error:
            pass

    def stop_bgm(self):
        if not self.enabled:
            return
        try:
            pygame.mixer.music.stop()
        except pygame.error:
            pass
        self.current_bgm = None

    def get_status_label(self):
        if not self.enabled:
            return "ÂM THANH: LỖI"
        if self.muted or self.volume <= 0.0:
            return "ÂM THANH: TẮT [M]"
        return f"ÂM THANH: {int(round(self.volume * 100))}% [M / [ ]]"
