"""
Giao dien Huong Dan, Ho So Vat Pham, Ho So Nhan Vat & Quai Vat
va trinh chieu Cot Truyen cho KẺ SĂN ALIEN – DI SẢN HƯ VÔ.
"""

import math
import random
import pygame

from game.config import (
    CYAN,
    GOLD,
    GREEN,
    HEIGHT,
    INTRO_BACK_BUTTON,
    INTRO_ENEMIES_BTN,
    INTRO_HOW_TO_PLAY_BTN,
    INTRO_ITEMS_BTN,
    INTRO_MENU_BUTTON,
    INTRO_STORY_BTN,
    MUTED,
    ORANGE,
    PURPLE,
    RED,
    STORY_CONTINUE_BUTTON,
    STORY_SKIP_BUTTON,
    WHITE,
    WIDTH,
    YELLOW,
)
from game.character_data import CHARACTER_ORDER, CHARACTER_PROFILES
from game.items_data import CREW_ORDER, CREW_SPECS, MISSION_ITEM_ORDER, MISSION_ITEMS, MONSTER_SPECS
from game.story_data import STORY_CHAPTERS


def _wrap_text(font, text, max_width):
    lines = []
    for para in str(text).split("\n"):
        if para == "":
            lines.append("")
            continue
        words = para.split(" ")
        cur = ""
        for w in words:
            trial = w if not cur else f"{cur} {w}"
            if font.size(trial)[0] <= max_width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def _draw_header(renderer, title, mouse_pos, show_back=True):
    mp = mouse_pos or (-1, -1)
    bg = pygame.Surface((WIDTH, 78), pygame.SRCALPHA)
    bg.fill((10, 16, 34, 238))
    renderer.screen.blit(bg, (0, 0))
    pygame.draw.line(renderer.screen, CYAN, (0, 78), (WIDTH, 78), 2)
    if show_back:
        renderer.draw_button(INTRO_BACK_BUTTON, "QUAY LẠI", hovered=INTRO_BACK_BUTTON.collidepoint(mp))
    renderer.draw_button(INTRO_MENU_BUTTON, "VỀ MENU", hovered=INTRO_MENU_BUTTON.collidepoint(mp))
    renderer.draw_center(title, 40, CYAN, renderer.font)


def _draw_scrollbar(renderer, viewport, scroll_y, max_scroll):
    if max_scroll <= 0:
        return
    track = pygame.Rect(viewport.right - 10, viewport.y + 4, 8, viewport.height - 8)
    pygame.draw.rect(renderer.screen, (26, 36, 62), track, border_radius=4)
    total_h = viewport.height + max_scroll
    thumb_h = max(32, int(track.height * (viewport.height / total_h)))
    ratio = scroll_y / max_scroll
    thumb_y = track.y + int((track.height - thumb_h) * ratio)
    pygame.draw.rect(renderer.screen, CYAN, (track.x, thumb_y, track.width, thumb_h), border_radius=4)


def draw_intro_menu(renderer, state, mouse_pos=None):
    mp = mouse_pos or (-1, -1)
    _draw_header(renderer, "HỒ SƠ NHIỆM VỤ & NHÂN VẬT – DI SẢN HƯ VÔ", mp, show_back=False)
    renderer.draw_center(
        "Tra cứu điều khiển MediaPipe, 5 kỹ năng, vật phẩm, quái vật & hồ sơ nhân vật Di Sản Hư Vô",
        130,
        WHITE,
        renderer.small_font,
    )

    items = [
        (INTRO_HOW_TO_PLAY_BTN, "1. HƯỚNG DẪN CHƠI, MEDIAPIPE & AI SCANNER", "Di chuyển Tay Trái, Bắn thường, Mở Scanner [O] & Tương tác [E]", "alien_hunter", CYAN),
        (INTRO_ITEMS_BTN, "2. DANH SÁCH 7 VẬT PHẨM & LỚP AI HỖ TRỢ", "Access Card, Energy Cell, Repair Component, Data, Medkit, Comm, Nav Chip", "item_access_card", PURPLE),
        (INTRO_ENEMIES_BTN, "3. HỒ SƠ QUÁI VẬT, BOSS & NHÂN VẬT AEGIS", "Chiến binh KAEL, đồng đội AEGIS, Tập đoàn NOVA & 2 Boss Hư Vô", "st_alien_tank", ORANGE),
        (INTRO_STORY_BTN, "4. XEM LẠI CỐT TRUYỆN – DI SẢN HƯ VÔ", "Tập đoàn NOVA, cổng không gian & sứ mệnh của KAEL (AEGIS)", "crew_scientist", GOLD),
    ]

    for rect, title, sub, icon_key, accent in items:
        hov = rect.collidepoint(mp)
        card = rect.move(0, -3) if hov else rect
        pygame.draw.rect(renderer.screen, (24, 38, 72) if hov else (14, 22, 44), card, border_radius=12)
        pygame.draw.rect(renderer.screen, YELLOW if hov else accent, card, 3 if hov else 2, border_radius=12)
        renderer.draw_icon(icon_key, (card.x + 38, card.centery), max_size=42, fallback_color=accent)
        renderer.draw_text(title, card.x + 76, card.y + 12, YELLOW if hov else WHITE, renderer.small_bold)
        renderer.draw_text(sub, card.x + 76, card.y + 38, MUTED, renderer.tiny_font)


def draw_how_to_play(renderer, state, mouse_pos=None):
    _draw_header(renderer, "HƯỚNG DẪN ĐIỀU KHIỂN & CHẾ ĐỘ AI SCANNER", mouse_pos)
    vp = pygame.Rect(40, 96, WIDTH - 80, HEIGHT - 126)
    prev_clip = renderer.screen.get_clip()
    renderer.screen.set_clip(vp)

    sections = [
        ("1. ĐIỀU KHIỂN TAY TRÁI — 1 NGÓN DI CHUYỂN, 2 NGÓN GIẢI CỨU & 5 NGÓN THU THẬP", CYAN, [
            "• Tay Trái GIƠ 1 NGÓN TRỎ: Theo dõi đầu ngón trỏ để di chuyển nhân vật 8 hướng mượt mà, độ trễ thấp.",
            "• Tay Trái GIƠ 2 NGÓN (Trỏ + Giữa): Giải cứu phi hành đoàn khi ở gần (hiển thị thanh tiến trình; tạm dừng nếu rời đi hoặc đổi cử chỉ).",
            "• Tay Trái GIƠ ĐỦ 5 NGÓN: Thu thập vật phẩm nhiệm vụ ở gần (hiệu ứng thu thập rõ ràng, chống nhặt trùng).",
        ]),
        ("2. ĐIỀU KHIỂN TAY PHẢI — 5 NGÓN BẮN QUÁI VẬT & TỰ NGỪNG BẮN", GREEN, [
            "• Tay Phải GIƠ ĐỦ 5 NGÓN: Bắn súng Plasma tiêu diệt quái vật (có thể vừa điều khiển tay trái vừa bắn bằng tay phải).",
            "• Khi không nhận diện được cử chỉ bắn (< 5 ngón, nắm tay hoặc ra khỏi camera): Ngừng bắn ngay lập tức.",
            "• Hai bàn tay phân biệt chính xác với thời gian xác nhận cử chỉ chống nhận diện sai. Dự phòng: WASD + SPACE + Giữ E.",
        ]),
        ("3. AI SCANNER NHẬN DIỆN ĐỒ VẬT THỰC TẾ [O / TAB]", PURPLE, [
            "• Bước 1: Nhấn [O] (hoặc click MỞ SCANNER AI [O] ở cột bên trái) để mở chế độ AI Scanner.",
            "• Bước 2: Đưa đồ vật thật thuộc các lớp COCO của mô hình EfficientDet-Lite0 vào trước camera.",
            "• Bước 3: Nhấn [ENTER] / [C] hoặc click XÁC NHẬN THU THẬP để cộng vật phẩm hợp lệ vào kho đồ.",
            "• Lưu ý: Ngưỡng tin cậy >= 50%, cooldown 6s chống cộng lặp, KHÔNG tự cấp vật phẩm khi không nhận diện được!",
        ]),
        ("4. BỐ CỤC 3 KHU VỰC & TƯƠNG TÁC [E / F]", GOLD, [
            "• Bên trái: Minimap thời gian thực toàn bộ bản đồ + chú thích + trạng thái MediaPipe + nút Scanner & Medkit.",
            "• Ở giữa: Khu vực gameplay rộng thoáng, thanh HP gọn trên cùng, khung webcam MediaPipe gọn góc dưới phải.",
            "• Bên phải: Bảng nhiệm vụ, tiến độ hoàn thành màn, kho 7 vật phẩm & danh sách 4 phi hành đoàn hỗ trợ.",
            "• Phím [E]/[F]: Mở cửa khóa / Giải cứu đồng đội | [M]: Medkit | [H]: Dr. Veyra | [V]: Đổi góc cam | [F11]: Toàn màn hình.",
        ]),
    ]

    y = vp.y + 8 - state.info_scroll_y
    total_h = 16
    for title, col, lines in sections:
        box_h = 40 + len(lines) * 24 + 10
        rect = pygame.Rect(vp.x + 6, y, vp.width - 24, box_h)
        pygame.draw.rect(renderer.screen, (14, 22, 44), rect, border_radius=12)
        pygame.draw.rect(renderer.screen, col, rect, 2, border_radius=12)
        renderer.draw_text(title, rect.x + 16, rect.y + 10, col, renderer.small_bold)
        ly = rect.y + 38
        for ln in lines:
            renderer.draw_text(ln, rect.x + 18, ly, WHITE, renderer.tiny_font)
            ly += 24
        y += box_h + 14
        total_h += box_h + 14

    state.info_max_scroll = max(0, total_h - vp.height)
    renderer.screen.set_clip(prev_clip)
    _draw_scrollbar(renderer, vp, state.info_scroll_y, state.info_max_scroll)


def draw_items_info(renderer, state, mouse_pos=None):
    _draw_header(renderer, "7 VẬT PHẨM NHIỆM VỤ & ĐỒ VẬT AI SCANNER HỖ TRỢ", mouse_pos)
    vp = pygame.Rect(36, 94, WIDTH - 72, HEIGHT - 122)
    prev_clip = renderer.screen.get_clip()
    renderer.screen.set_clip(vp)

    y = vp.y + 6 - state.info_scroll_y
    total_h = 12
    for item_id in MISSION_ITEM_ORDER:
        spec = MISSION_ITEMS[item_id]
        card = pygame.Rect(vp.x + 6, y, vp.width - 24, 92)
        pygame.draw.rect(renderer.screen, (14, 22, 44), card, border_radius=12)
        pygame.draw.rect(renderer.screen, spec["color"], card, 2, border_radius=12)
        renderer.draw_icon(spec["icon_key"], (card.x + 48, card.centery), max_size=62, fallback_color=spec["color"])
        qty = state.inventory.get(item_id, 0)
        renderer.draw_text(f"{spec['name']} — {spec['vn_name']}   [Trong kho: {qty}]", card.x + 96, card.y + 10, spec["color"], renderer.small_bold)
        renderer.draw_text(spec["desc"], card.x + 96, card.y + 34, WHITE, renderer.tiny_font)
        renderer.draw_text(f"Công dụng: {spec['usage']}", card.x + 96, card.y + 52, CYAN, renderer.tiny_font)
        renderer.draw_text(f"Vật thể thật cho AI Scanner (COCO): {spec['scan_hint']}", card.x + 96, card.y + 70, GOLD, renderer.tiny_bold)
        y += 104
        total_h += 104

    state.info_max_scroll = max(0, total_h - vp.height)
    renderer.screen.set_clip(prev_clip)
    _draw_scrollbar(renderer, vp, state.info_scroll_y, state.info_max_scroll)


def draw_enemies_and_crew_info(renderer, state, mouse_pos=None):
    _draw_header(renderer, "HỒ SƠ 3 LOẠI QUÁI VẬT & 4 PHI HÀNH ĐOÀN", mouse_pos)
    vp = pygame.Rect(36, 94, WIDTH - 72, HEIGHT - 122)
    prev_clip = renderer.screen.get_clip()
    renderer.screen.set_clip(vp)

    y = vp.y + 6 - state.info_scroll_y
    total_h = 12

    renderer.draw_text("=== 3 LOẠI QUÁI VẬT NGOÀI HÀNH TINH ===", vp.x + 10, y, RED, renderer.small_bold)
    y += 28
    total_h += 28
    for mtype in ("alien_grunt", "alien_runner", "alien_tank"):
        spec = MONSTER_SPECS[mtype]
        card = pygame.Rect(vp.x + 6, y, vp.width - 24, 96)
        pygame.draw.rect(renderer.screen, (18, 20, 42), card, border_radius=12)
        pygame.draw.rect(renderer.screen, spec["color"], card, 2, border_radius=12)
        renderer.draw_icon(spec["sprite_key"], (card.x + 54, card.centery), max_size=74, fallback_color=spec["color"])
        renderer.draw_text(f"{spec['name']} ({spec['vn_name']})", card.x + 108, card.y + 10, spec["color"], renderer.small_bold)
        renderer.draw_text(f"HP: {int(spec['hp'])}  |  Tốc độ: {spec['speed']:.2f}  |  Sát thương: {spec['damage']}", card.x + 108, card.y + 34, YELLOW, renderer.tiny_bold)
        renderer.draw_text(spec["desc"], card.x + 108, card.y + 56, WHITE, renderer.tiny_font)
        y += 108
        total_h += 108

    y += 8
    total_h += 8
    renderer.draw_text("=== 4 NHÂN VẬT PHI HÀNH ĐOÀN HỖ TRỢ ===", vp.x + 10, y, CYAN, renderer.small_bold)
    y += 28
    total_h += 28
    for cid in CREW_ORDER:
        spec = CREW_SPECS[cid]
        rescued = cid in state.rescued_crew
        card = pygame.Rect(vp.x + 6, y, vp.width - 24, 96)
        pygame.draw.rect(renderer.screen, (14, 24, 48), card, border_radius=12)
        pygame.draw.rect(renderer.screen, GOLD if rescued else spec["color"], card, 2, border_radius=12)
        renderer.draw_icon(spec["icon_key"], (card.x + 54, card.centery), max_size=76, fallback_color=spec["color"])
        st_lbl = "[ĐÃ GIẢI CỨU]" if rescued else f"[MẮC KẸT TẠI MAP {spec['home_map']}]"
        renderer.draw_text(f"{spec['name']} ({spec['vn_name']})   {st_lbl}", card.x + 108, card.y + 10, GOLD if rescued else spec["color"], renderer.small_bold)
        renderer.draw_text(f"Vai trò: {spec['role']}", card.x + 108, card.y + 34, CYAN, renderer.tiny_bold)
        renderer.draw_text(spec["ability_desc"], card.x + 108, card.y + 56, WHITE, renderer.tiny_font)
        y += 108
        total_h += 108

    y += 10
    total_h += 10
    renderer.draw_text("=== HỒ SƠ NHÂN VẬT – DI SẢN HƯ VÔ ===", vp.x + 10, y, PURPLE, renderer.small_bold)
    y += 28
    total_h += 28
    for ch_id in CHARACTER_ORDER:
        prof = CHARACTER_PROFILES[ch_id]
        card = pygame.Rect(vp.x + 6, y, vp.width - 24, 108)
        pygame.draw.rect(renderer.screen, (14, 20, 42), card, border_radius=12)
        pygame.draw.rect(renderer.screen, prof["color"], card, 2, border_radius=12)
        renderer.draw_icon(prof["portrait"], (card.x + 54, card.centery), max_size=76, fallback_color=prof["color"])
        renderer.draw_text(f"{prof['name']} — {prof['faction']}", card.x + 108, card.y + 8, prof["color"], renderer.small_bold)
        renderer.draw_text(f"Vai trò: {prof['title']}", card.x + 108, card.y + 30, GOLD, renderer.tiny_bold)
        renderer.draw_text_fit(prof["past"], card.x + 108, card.y + 52, card.width - 122, WHITE, renderer.tiny_font)
        renderer.draw_text_fit(f"Động cơ: {prof['motive']}", card.x + 108, card.y + 74, card.width - 122, CYAN, renderer.tiny_font)
        y += 120
        total_h += 120

    state.info_max_scroll = max(0, total_h - vp.height)
    renderer.screen.set_clip(prev_clip)
    _draw_scrollbar(renderer, vp, state.info_scroll_y, state.info_max_scroll)


def draw_story(renderer, state, mouse_pos=None):
    mp = mouse_pos or (-1, -1)
    ticks = pygame.time.get_ticks()
    ch = STORY_CHAPTERS.get(state.story_chapter, STORY_CHAPTERS["prologue"])
    speaker, icon_key, full_text = state.get_current_story_slide()
    meta = state.get_current_story_meta() if hasattr(state, "get_current_story_meta") else {}
    shown_cnt = int(state.story_char_count)
    shown = full_text[:shown_cnt]
    typing_done = shown_cnt >= len(full_text)

    accent_map = {
        "cyan": CYAN,
        "red": RED,
        "purple": PURPLE,
        "green": GREEN,
        "gold": GOLD,
    }
    accent = accent_map.get(meta.get("accent", "cyan"), CYAN)
    is_glitch = bool(meta.get("glitch", False))
    is_alarm = bool(meta.get("alarm", False))

    # Lop phu toi Sci-Fi & scanlines Anime tren nen DI SAN HU VO
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((5, 9, 22, 192))
    if is_alarm:
        alarm_a = int(28 + 26 * abs(math.sin(ticks * 0.008)))
        pygame.draw.rect(overlay, (255, 42, 64, alarm_a), (0, 0, WIDTH, HEIGHT), 18)
    renderer.screen.blit(overlay, (0, 0))

    # Scanline nhe & hieu ung nhieu tin hieu khong gian
    for sy in range(0, HEIGHT, 6):
        pygame.draw.line(renderer.screen, (14, 24, 46), (0, sy), (WIDTH, sy), 1)

    glitch_dx = 0
    if is_glitch or (ticks % 2400 < 110):
        rng = random.Random((ticks // 90) + state.story_slide_idx * 31)
        burst = is_glitch and ((ticks // 140) % 5 in (0, 2))
        if burst:
            glitch_dx = rng.choice((-3, -2, 2, 3))
        bar_count = 7 if is_glitch else 2
        for _ in range(bar_count):
            gy = rng.randint(40, HEIGHT - 40)
            gx = rng.randint(40, WIDTH - 260)
            gw = rng.randint(80, 340)
            gcol = RED if is_alarm else rng.choice((CYAN, PURPLE, WHITE))
            pygame.draw.rect(renderer.screen, gcol, (gx, gy, gw, rng.randint(1, 3)))

    # Tieu de chuong cot truyen DI SAN HU VO
    if glitch_dx != 0:
        renderer.draw_center(ch["title"], 56, RED if is_alarm else PURPLE, renderer.title_font, center_x=WIDTH // 2 + glitch_dx)
    renderer.draw_center(ch["title"], 56, CYAN, renderer.title_font)
    renderer.draw_center(ch["subtitle"], 104, RED if is_alarm else GOLD, renderer.font)

    # Thanh tien trinh cac buoc cot truyen
    slides = ch["slides"]
    total_slides = len(slides)
    if total_slides > 1:
        step_w = min(180, (WIDTH - 240) // total_slides)
        start_sx = WIDTH // 2 - (total_slides * step_w) // 2
        for idx in range(total_slides):
            s_meta = slides[idx][3] if len(slides[idx]) >= 4 and isinstance(slides[idx][3], dict) else {}
            tag = s_meta.get("tag", f"BƯỚC {idx + 1}")
            sx = start_sx + idx * step_w + 4
            pill = pygame.Rect(sx, 128, step_w - 8, 22)
            active_pill = idx == state.story_slide_idx
            done_pill = idx < state.story_slide_idx
            pcol = accent if active_pill else (GREEN if done_pill else (52, 68, 98))
            pygame.draw.rect(renderer.screen, (16, 28, 52) if active_pill else (10, 16, 32), pill, border_radius=6)
            pygame.draw.rect(renderer.screen, pcol, pill, 2 if active_pill else 1, border_radius=6)
            renderer.draw_center(f"{idx + 1}. {tag}", pill.centery, WHITE if active_pill else (GREEN if done_pill else MUTED), renderer.tiny_bold, center_x=pill.centerx)

    # Chuyen canh muot ma (fade & truot nhe theo story_fade_ms)
    fade_ms = getattr(state, "story_fade_ms", 420)
    fade_t = max(0.0, min(1.0, fade_ms / 380.0))
    slide_off_y = int((1.0 - fade_t) * 14)

    panel = pygame.Rect(88, 166 + slide_off_y, WIDTH - 176, 444)
    pygame.draw.rect(renderer.screen, (12, 20, 42), panel, border_radius=16)
    pygame.draw.rect(renderer.screen, accent, panel, 2, border_radius=16)

    if is_alarm and (ticks // 350) % 2 == 0:
        badge = pygame.Rect(panel.right - 236, panel.y + 14, 212, 24)
        pygame.draw.rect(renderer.screen, (72, 14, 24), badge, border_radius=6)
        pygame.draw.rect(renderer.screen, RED, badge, 1, border_radius=6)
        renderer.draw_center("CẢNH BÁO TÍN HIỆU KHẨN", badge.centery, RED, renderer.tiny_bold, center_x=badge.centerx)

    portrait_box = pygame.Rect(panel.x + 28, panel.y + 38, 168, 196)
    pygame.draw.rect(renderer.screen, (18, 30, 58), portrait_box, border_radius=12)
    pygame.draw.rect(renderer.screen, accent, portrait_box, 2, border_radius=12)
    renderer.draw_icon(icon_key, portrait_box.center, max_size=136, fallback_color=accent)
    if meta.get("tag"):
        renderer.draw_center(meta["tag"], portrait_box.bottom + 18, accent, renderer.tiny_bold, center_x=portrait_box.centerx)

    renderer.draw_text(speaker, panel.x + 220 + (glitch_dx if is_glitch else 0), panel.y + 36, RED if is_alarm else GOLD, renderer.font)
    lines = _wrap_text(renderer.font, shown, panel.width - 252)
    if not typing_done and (ticks // 260) % 2 == 0:
        if lines:
            lines[-1] = lines[-1] + " _"
        else:
            lines = ["_"]

    ty = panel.y + 84
    for ln in lines:
        if ln == "":
            ty += 14
            continue
        renderer.draw_text(ln, panel.x + 220, ty, WHITE, renderer.font)
        ty += 30

    slide_info = f"TRANG {state.story_slide_idx + 1}/{total_slides}"
    renderer.draw_text(slide_info, panel.right - 120, panel.bottom - 36, MUTED, renderer.tiny_bold)

    if fade_t < 1.0:
        fade_surf = pygame.Surface((panel.width, panel.height), pygame.SRCALPHA)
        fade_surf.fill((8, 12, 26, int((1.0 - fade_t) * 180)))
        renderer.screen.blit(fade_surf, panel.topleft)

    is_last = state.story_slide_idx + 1 >= total_slides
    primary_lbl = ch.get("final_button_label", "BẮT ĐẦU NHIỆM VỤ [ENTER]") if (is_last and typing_done) else "TIẾP TỤC [ENTER]"
    primary_accent = GREEN if (is_last and typing_done) else CYAN
    renderer.draw_button(STORY_CONTINUE_BUTTON, primary_lbl, hovered=STORY_CONTINUE_BUTTON.collidepoint(mp), accent=primary_accent)
    renderer.draw_button(STORY_SKIP_BUTTON, "BỎ QUA CỐT TRUYỆN [ESC]", hovered=STORY_SKIP_BUTTON.collidepoint(mp), accent=ORANGE)
