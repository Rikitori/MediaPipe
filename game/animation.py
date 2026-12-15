"""
Lop Animation & AnimationController chay hoat anh nhieu khung hinh PNG muot ma
cho nhan vat chinh Alien Hunter (11 trang thai), 5 loai Alien va toan bo hieu ung.
"""


class Animation:
    """Quan ly 1 chuoi khung hinh PNG voi toc do fps va che do lap / chay 1 lan."""

    def __init__(self, frames, fps=10.0, loop=True):
        self.frames = list(frames) if frames else []
        self.fps = max(1.0, float(fps))
        self.frame_duration_ms = 1000.0 / self.fps
        self.loop = bool(loop)
        self.index = 0
        self.elapsed_ms = 0.0
        self.finished = False

    def reset(self):
        self.index = 0
        self.elapsed_ms = 0.0
        self.finished = False

    def update(self, dt_ms):
        if not self.frames or self.finished or dt_ms <= 0:
            return
        self.elapsed_ms += dt_ms
        while self.elapsed_ms >= self.frame_duration_ms:
            self.elapsed_ms -= self.frame_duration_ms
            self.index += 1
            if self.index >= len(self.frames):
                if self.loop:
                    self.index = 0
                else:
                    self.index = len(self.frames) - 1
                    self.finished = True
                    break

    def get_frame(self):
        if not self.frames:
            return None
        idx = max(0, min(len(self.frames) - 1, self.index))
        return self.frames[idx]


class AnimationController:
    """
    Bo dieu khien trang thai hoat anh cho nhan vat / quai vat / Boss:
    - Ho tro chuyen trang thai lien tuc (idle, move_left, move_right, move_up, move_down, rage...).
    - Ho tro hoat anh uu tien chay 1 lan (shoot, shield, throw_bomb, laser_storm, hit, death, attack, appear).
    """

    def __init__(self, state_frame_map, default_state="idle", fps_map=None, one_shot_states=None):
        self.default_state = default_state
        self.one_shot_states = set(one_shot_states or ())
        self.fps_map = dict(fps_map or {})
        self.animations = {}
        for st, frames in state_frame_map.items():
            fps = self.fps_map.get(st, 10.0)
            loop = st not in self.one_shot_states
            self.animations[st] = Animation(frames, fps=fps, loop=loop)

        self.current_state = default_state if default_state in self.animations else next(iter(self.animations), "")
        self.locked_one_shot = False

    def set_state(self, state_name, force_restart=False):
        if state_name not in self.animations:
            return
        # Khong cat ngang hoat anh 1-lan quan trong (tru khi force hoac chuyen sang death/hit)
        if self.locked_one_shot and not force_restart:
            cur_anim = self.animations.get(self.current_state)
            if cur_anim and not cur_anim.finished:
                if state_name not in ("death", "hit"):
                    return

        if state_name != self.current_state or force_restart:
            prev_anim = self.animations.get(self.current_state)
            loco_prefixes = ("walk", "run", "attack_move")
            keep_phase = (
                not force_restart
                and prev_anim is not None
                and self.current_state.startswith(loco_prefixes)
                and state_name.startswith(loco_prefixes)
                and prev_anim.frames
            )
            prev_idx = prev_anim.index if keep_phase else 0
            prev_el = prev_anim.elapsed_ms if keep_phase else 0.0
            self.current_state = state_name
            new_anim = self.animations[state_name]
            new_anim.reset()
            if keep_phase and new_anim.frames:
                new_anim.index = prev_idx % len(new_anim.frames)
                new_anim.elapsed_ms = prev_el % new_anim.frame_duration_ms
            self.locked_one_shot = state_name in self.one_shot_states

    def play_once(self, state_name):
        if state_name not in self.animations:
            return
        self.current_state = state_name
        anim = self.animations[state_name]
        anim.loop = False
        anim.reset()
        self.locked_one_shot = True

    def update(self, dt_ms, speed_scale=1.0):
        anim = self.animations.get(self.current_state)
        if anim is None:
            return
        eff_dt = dt_ms * speed_scale if self.current_state.startswith(("walk", "run", "attack_move")) else dt_ms
        anim.update(eff_dt)
        if self.locked_one_shot and anim.finished:
            # Giu khung cuoi cho trang thai death; cac trang thai khac tro ve default_state
            if self.current_state != "death":
                self.locked_one_shot = False
                if self.default_state in self.animations:
                    self.current_state = self.default_state
                    self.animations[self.current_state].reset()

    def get_frame(self):
        anim = self.animations.get(self.current_state)
        return anim.get_frame() if anim is not None else None
