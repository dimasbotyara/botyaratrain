"""Интерфейс: HUD, меню станции, пауза. Всё кликается мышью."""
import math
import pygame

from config import *
import resources as R
import localization as L


def _arc_points(cx, cy, radius, a0, a1, steps=48):
    pts = []
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        pts.append((cx + math.cos(a) * radius, cy - math.sin(a) * radius))
    return pts


def _draw_arc(surface, cx, cy, radius, a0, a1, color, width=3, steps=48):
    pts = _arc_points(cx, cy, radius, a0, a1, steps)
    if len(pts) > 1:
        pygame.draw.lines(surface, color, False, [(int(x), int(y)) for x, y in pts], width)


class UI:
    def __init__(self):
        self.message = ""
        self.message_timer = 0
        self.message_color = WHITE
        self.show_station_menu = False
        self.station_menu_tab = 'main'
        self.notifications = []
        self.cargo_popup_text = ""
        self.cargo_popup_timer = 0
        self.speedometer_angle = 225.0

        self.clickables = []
        self.hovered = None
        self.mouse_pos = (0, 0)
        self.hover_anim = {}

    # ══════════════════════════════════════════
    #  Сервис
    # ══════════════════════════════════════════
    def init_fonts(self):
        pass

    def begin_frame(self, mouse_pos):
        self.mouse_pos = mouse_pos
        self.hovered = None
        self._new_clickables = []

    def end_frame(self):
        self.clickables = self._new_clickables

    def handle_click(self, pos):
        for rect, action in reversed(self.clickables):
            if rect.collidepoint(pos):
                return action
        return None

    def show_message(self, text, color=WHITE, duration=120):
        self.message = text
        self.message_timer = duration
        self.message_color = color

    def show_cargo_popup(self, text, duration=200):
        self.cargo_popup_text = text
        self.cargo_popup_timer = duration

    def add_notification(self, text, color=GREEN, duration=260):
        self.notifications.append({'text': text, 'color': color, 'timer': duration})
        self.notifications = self.notifications[-4:]

    def update(self):
        if self.message_timer > 0:
            self.message_timer -= 1
        if self.cargo_popup_timer > 0:
            self.cargo_popup_timer -= 1
        for n in self.notifications:
            n['timer'] -= 1
        self.notifications = [n for n in self.notifications if n['timer'] > 0]

    # ══════════════════════════════════════════
    #  Кнопка
    # ══════════════════════════════════════════
    def button(self, surface, rect, label, action, enabled=True, accent=UI_ACCENT,
               sub=None, icon=None, danger=False, small=False, align='center'):
        rect = pygame.Rect(rect)
        hover = rect.collidepoint(self.mouse_pos) and enabled
        if hover:
            self.hovered = action
        if enabled:
            self._new_clickables.append((rect, action))

        base_col = (36, 46, 68) if not danger else (58, 34, 40)
        if hover:
            base_col = R.lerp_color(base_col, accent, 0.28) if enabled else base_col
        if not enabled:
            base_col = (26, 30, 42)
            accent = (72, 80, 96)

        R.rounded_panel(surface, rect, base_col, radius=9,
                        border=R.shade(accent, 0.85) if enabled else (48, 54, 68),
                        alpha=245, shadow=False)
        if hover and enabled:
            hl = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
            pygame.draw.rect(hl, R.with_alpha(accent, 26), (0, 0, rect.w, rect.h),
                             border_radius=9)
            surface.blit(hl, rect.topleft)
            pygame.draw.rect(surface, accent, rect, 1, border_radius=9)

        f = R.font(14 if small else 16, 'semibold')
        text_col = UI_TEXT if enabled else (110, 118, 136)
        if align == 'center':
            txt = R.text_width(label, f)
            R.text(surface, label, rect.centerx - txt / 2,
                   rect.centery - 10 - (4 if sub else 0), f, text_col)
            if sub:
                f2 = R.font(11)
                R.text(surface, sub, rect.centerx - R.text_width(sub, f2) / 2,
                       rect.centery + 6, f2, UI_TEXT_DIM)
        else:
            R.text(surface, label, rect.x + 14, rect.centery - 10, f, text_col)
            if sub:
                R.text(surface, sub, rect.x + 14, rect.centery + 6, R.font(11),
                       UI_TEXT_DIM)
        if icon:
            icon(surface, (rect.right - 22, rect.centery), 8, accent if enabled else base_col)
        return rect

    # ══════════════════════════════════════════
    #  HUD
    # ══════════════════════════════════════════
    def draw_hud(self, surface, game):
        train = game.train
        cargo = game.cargo_manager
        route = game.route

        self._draw_top_bar(surface, game)
        self._draw_speedometer(surface, train)
        self._draw_gauges(surface, game)
        self._draw_cargo_panel(surface, cargo, route)
        self._draw_route_strip(surface, game)
        self._draw_alerts(surface, game)
        modal = self.show_station_menu or getattr(game, 'paused', False)
        if not modal:
            self._draw_notifications(surface)
            self._draw_message(surface)
            self._draw_cargo_popup(surface)
        self._draw_controls(surface)

    # ── верхняя панель ─────────────────────────
    def _draw_top_bar(self, surface, game):
        train = game.train
        route = game.route
        h = 52
        bar = pygame.Surface((SCREEN_WIDTH, h), pygame.SRCALPHA)
        for i in range(h):
            a = int(228 - i * 1.4)
            pygame.draw.line(bar, (10, 14, 24, a), (0, i), (SCREEN_WIDTH, i))
        surface.blit(bar, (0, 0))
        pygame.draw.line(surface, (54, 68, 96), (0, h), (SCREEN_WIDTH, h), 1)
        pygame.draw.line(surface, (90, 118, 168), (0, h + 1), (SCREEN_WIDTH, h + 1), 1)

        # логотип
        f_logo = R.font(19, 'extrabold', 'display')
        R.text(surface, GAME_TITLE, 18, 6, f_logo, UI_TEXT)
        R.text(surface, "v" + VERSION, 18 + R.text_width(GAME_TITLE, f_logo) + 6, 13,
               R.font(11, 'semibold'), UI_ACCENT)

        # имя игрока и вагоны
        f_small = R.font(11)
        f_val = R.font(15, 'bold', 'display')
        y1, y2 = 5, 24
        x = 215
        R.text(surface, game.player_name, x, y1, R.font(12, 'semibold'), UI_TEXT_DIM)
        R.text(surface, f"{train.num_wagons} " + L.t('hud_wagons'), x, y2 + 2, f_small,
               (118, 132, 156))

        x = 360
        stats = [
            (R.icon_coin, f"{train.money}", L.t('hud_money'), UI_ACCENT),
            (R.icon_star, f"{train.deliveries_done}", L.t('hud_deliveries'), UI_OK),
            (lambda s, c, r=8, col=0: R.icon_heat(s, c, r, (110, 220, 200)),
             f"{train.total_earned}", L.t('hud_earned'), (110, 220, 200)),
            (R.icon_train, f"{train.distance_km():.1f}", L.t('hud_distance'), UI_TEXT),
        ]
        for icon, value, label, color in stats:
            icon(surface, (x + 9, y2 + 8), 8, color)
            R.text(surface, value, x + 24, y2 - 4, f_val, color)
            R.text(surface, label, x, y1 + 1, f_small, UI_TEXT_DIM)
            x += max(96, R.text_width(value, f_val) + 58)

        # круг
        loop_num = int(train.x // route.loop_length) + 1
        R.text(surface, f"{L.t('hud_loop')} {loop_num}", x, y2 - 2, R.font(13, 'semibold'),
               UI_TEXT_DIM)

        # правый блок: время/погода/биом
        right = SCREEN_WIDTH - 18
        clock = game.world.clock_text(game.time_ratio)
        f_clock = R.font(20, 'bold', 'display')
        R.text(surface, clock, right, 4, f_clock, UI_TEXT, align='right')
        w_icons = R.text_width(clock, f_clock)
        is_night = game.world.day_factor(game.time_ratio) < 0.5
        if is_night:
            pygame.draw.circle(surface, (228, 232, 250), (right - w_icons - 16, 15), 8)
            pygame.draw.circle(surface, (18, 22, 36), (right - w_icons - 20, 13), 7)
        else:
            pygame.draw.circle(surface, (255, 214, 120), (right - w_icons - 16, 15), 7)
            R.draw_glow(surface, (right - w_icons - 16, 15), 18, (255, 214, 120), 70)

        biome_key = route.get_biome_at(train.x)
        biome_name = L.pick(BIOMES[biome_key]['name'])
        weather_kind = BIOMES[biome_key]['weather']
        wx = right - w_icons - 40
        self._weather_icon(surface, (wx, 15), weather_kind)
        R.text(surface, biome_name, right, 28, R.font(12, 'semibold'), (150, 168, 196),
               align='right')

        # индикатор нагревa биома
        heat_mult = BIOME_HEAT_MULTIPLIER.get(biome_key, 1.0)
        if heat_mult > 1.08:
            txt = L.t('hud_heat_high', pct=int((heat_mult - 1) * 100))
            col = UI_WARN
        elif heat_mult < 0.92:
            txt = L.t('hud_heat_low', pct=int((1 - heat_mult) * 100))
            col = (140, 220, 250)
        else:
            txt = L.t('hud_heat_normal')
            col = UI_OK
        R.text(surface, txt, right - 110, 28, R.font(11), col, align='right')

    def _weather_icon(self, surface, pos, kind):
        x, y = pos
        if kind == 'snow':
            for i in range(3):
                a = i * math.pi / 3
                pygame.draw.line(surface, (200, 226, 250),
                                 (x - math.cos(a) * 6, y - math.sin(a) * 6),
                                 (x + math.cos(a) * 6, y + math.sin(a) * 6), 2)
        elif kind == 'rain':
            pygame.draw.ellipse(surface, (170, 190, 216), (x - 8, y - 7, 16, 9))
            for i in (-4, 0, 4):
                pygame.draw.line(surface, (140, 190, 240), (x + i, y + 4), (x + i - 2, y + 9), 2)
        else:
            pygame.draw.circle(surface, (232, 208, 148), (x, y), 6)

    # ── спидометр ──────────────────────────────
    def _draw_speedometer(self, surface, train):
        cx, cy, radius = 104, 566, 74
        R.glass_panel(surface, (cx - radius - 18, cy - radius - 18,
                                radius * 2 + 36, radius * 2 + 36),
                      tint=(16, 21, 33), alpha=228, radius=16)

        # фоновая шкала
        _draw_arc(surface, cx, cy, radius - 6, 150, 30, (44, 54, 76), 10, 60)
        max_kmh = train.get_max_speed_kmh()
        kmh = train.speed_kmh()
        ratio = min(1.0, kmh / max(1.0, max_kmh))
        col = (110, 220, 150) if ratio < 0.6 else (255, 200, 90) if ratio < 0.85 \
            else (240, 110, 100)
        if ratio > 0.002:
            _draw_arc(surface, cx, cy, radius - 6, 150, 150 - 240 * ratio, col, 10, 60)

        # деления
        for i in range(0, 11):
            frac = i / 10.0
            ang = 150 - 240 * frac
            a = math.radians(ang)
            r1, r2 = radius - 16, radius - 24
            tick_col = (206, 214, 232) if i % 2 == 0 else (96, 108, 132)
            pygame.draw.line(surface, tick_col,
                             (cx + math.cos(a) * r1, cy - math.sin(a) * r1),
                             (cx + math.cos(a) * r2, cy - math.sin(a) * r2),
                             2 if i % 2 == 0 else 1)
            if i % 2 == 0:
                v = int(max_kmh * frac)
                fx = cx + math.cos(a) * (radius - 36)
                fy = cy - math.sin(a) * (radius - 36)
                R.text(surface, str(v), fx, fy - 6, R.font(9, 'medium'),
                       (128, 140, 162), align='center')

        target = 150 - 240 * ratio
        self.speedometer_angle += (target - self.speedometer_angle) * 0.18
        a = math.radians(self.speedometer_angle)
        nx = cx + math.cos(a) * (radius - 26)
        ny = cy - math.sin(a) * (radius - 26)
        pygame.draw.line(surface, (255, 120, 100), (cx, cy), (nx, ny), 4)
        pygame.draw.circle(surface, (226, 230, 240), (cx, cy), 7)
        pygame.draw.circle(surface, (60, 68, 88), (cx, cy), 4)

        f_big = R.font(30, 'bold', 'display')
        R.text(surface, f"{kmh:.0f}", cx, cy + radius - 44, f_big, UI_TEXT, align='center')
        R.text(surface, L.t('unit_kmh'), cx, cy + radius - 14, R.font(11), UI_TEXT_DIM,
               align='center')

        # направление
        if train.speed > 1:
            d_txt, d_col = L.t('hud_forward'), (110, 220, 150)
        elif train.speed < -1:
            d_txt, d_col = L.t('hud_backward'), (255, 176, 96)
        else:
            d_txt, d_col = L.t('hud_stop'), UI_TEXT_DIM
        R.text(surface, d_txt, cx, cy - radius + 12, R.font(13, 'bold', 'display'), d_col,
               align='center')

        # индикаторы тяги/тормоза
        y = cy + radius + 10
        th = 0.0
        if train.accelerating and not train.braking:
            th = 0.7 + 0.3 * math.sin(pygame.time.get_ticks() * 0.006)
        R.draw_progress_bar(surface, (cx - 78, y, 70, 7), th, (255, 196, 90))
        R.text(surface, L.t('hud_throttle'), cx - 78, y + 9, R.font(9), UI_TEXT_DIM)
        br = 1.0 if train.braking else 0.0
        R.draw_progress_bar(surface, (cx + 8, y, 70, 7), br, (240, 110, 100))
        R.text(surface, L.t('hud_brake'), cx + 8, y + 9, R.font(9), UI_TEXT_DIM)

    # ── приборы справа ─────────────────────────
    def _draw_gauges(self, surface, game):
        train = game.train
        x = SCREEN_WIDTH - 262
        y = 66
        w = 244
        h = 150
        R.glass_panel(surface, (x, y, w, h), tint=(16, 21, 33), alpha=224, radius=14)

        rows = [
            (L.t('hud_fuel'), train.fuel, train.max_fuel, (110, 210, 140),
             f"{train.fuel:.0f}"),
            (L.t('hud_engine'), train.engine_temp, train.max_engine_temp, None,
             f"{train.engine_temp:.0f}°"),
            (L.t('hud_coolant'), train.coolant, train.max_coolant, (110, 200, 240),
             f"{train.coolant:.0f}"),
        ]
        for i, (label, value, maximum, col, valtxt) in enumerate(rows):
            ry = y + 12 + i * 44
            ratio = max(0.0, min(1.0, value / max(0.001, maximum)))
            if col is None:
                if ratio > 0.85:
                    col = (240, 100, 96)
                elif ratio > 0.65:
                    col = (255, 176, 96)
                else:
                    col = (110, 210, 160)
            if i == 2 and train.using_coolant:
                label = label + " · " + L.t('on')
            R.text(surface, label, x + 14, ry, R.font(11, 'medium'), (156, 170, 196))
            R.text(surface, valtxt, x + w - 14, ry - 2, R.font(13, 'bold', 'display'),
                   col, align='right')
            R.draw_progress_bar(surface, (x + 14, ry + 18, w - 28, 9), ratio, col)
            if i == 1:
                dz = x + 14 + int((w - 28) * (OVERHEAT_TEMP / MAX_ENGINE_TEMP))
                pygame.draw.line(surface, (226, 96, 92), (dz, ry + 16), (dz, ry + 29), 2)

    # ── груз ───────────────────────────────────
    def _draw_cargo_panel(self, surface, cargo, route):
        if not cargo.carried_cargos:
            return
        x, y = 14, 78
        w = 300
        row_h = 42
        h = 34 + row_h * len(cargo.carried_cargos)
        R.glass_panel(surface, (x, y, w, h), tint=(16, 21, 33), alpha=220, radius=12)
        R.text(surface, f"{L.t('hud_cargo')}  {len(cargo.carried_cargos)}/"
               f"{cargo.max_cargo_slots}", x + 12, y + 8, R.font(12, 'bold', 'display'),
               UI_ACCENT)
        R.text(surface, f"{cargo.total_weight:.1f} {L.t('hud_tons')}", x + w - 12, y + 9,
               R.font(11), UI_TEXT_DIM, align='right')

        for i, c in enumerate(cargo.carried_cargos):
            ry = y + 30 + i * row_h
            col = c.cargo_type['color']
            pygame.draw.rect(surface, col, (x + 12, ry + 4, 12, 24), border_radius=3)
            pygame.draw.rect(surface, R.shade(col, 1.35), (x + 12, ry + 4, 12, 24), 1,
                             border_radius=3)
            R.text(surface, L.pick(c.cargo_type['name']), x + 32, ry + 2,
                   R.font(12, 'semibold'), UI_TEXT)
            dest = L.pick(STATION_DEFINITIONS[c.dest_index]['name'])
            route_txt = f"→ {c.dest_index + 1}. {dest}"
            R.text(surface, route_txt, x + 32, ry + 18, R.font(10), (150, 166, 192))
            R.text(surface, f"+{c.reward}$", x + w - 12, ry + 8, R.font(12, 'bold'),
                   UI_ACCENT, align='right')

    # ── маршрут ────────────────────────────────
    def _draw_route_strip(self, surface, game):
        train = game.train
        route = game.route
        w, h = 520, 62
        x = SCREEN_WIDTH // 2 - w // 2 + 60
        y = SCREEN_HEIGHT - h - 32
        R.glass_panel(surface, (x, y, w, h), tint=(16, 21, 33), alpha=222, radius=12)

        R.text(surface, L.t('hud_route'), x + 12, y + 7, R.font(10, 'semibold'),
               UI_TEXT_DIM)

        strip_x = x + 18
        strip_w = w - 36
        sy = y + 30

        # линейное отображение мировых координат на полосу (с небольшими полями,
        # чтобы крайние точки не обрезались)
        pad = 10
        span = strip_w - pad * 2

        def map_px(world_x):
            return strip_x + pad + (world_x % route.loop_length) / route.loop_length * span

        # фон: сегменты между реальными позициями станций
        n = route.num_stations
        positions = route.station_positions
        cols = [R.shade(BIOMES[sd['biome']]['ground_color'], 0.9)
                for sd in STATION_DEFINITIONS]

        def seg_bg(px0, px1, c0, c1):
            if px1 - px0 < 1:
                return
            pygame.draw.rect(surface, c0, (px0, sy - 3, px1 - px0, 7))
            if c0 != c1:
                # плавный переход в середине сегмента
                mid = (px0 + px1) / 2
                half = min(36, (px1 - px0) / 2 - 1)
                slices = 8
                for k in range(slices):
                    t = k / slices
                    cc = R.lerp_color(c0, c1, t)
                    sl = 2 * half / slices
                    pygame.draw.rect(surface, cc, (mid - half + k * sl, sy - 3,
                                                   max(1, sl), 7))

        # хвост кольца (от последней станции до конца полосы + начало до первой)
        seg_bg(strip_x, map_px(positions[0]), cols[0], cols[0])
        for i in range(n - 1):
            seg_bg(map_px(positions[i]), map_px(positions[i + 1]), cols[i], cols[i + 1])
        seg_bg(map_px(positions[-1]), strip_x + strip_w, cols[-1], cols[0])

        # точки — ровно в позициях остановок
        for i, sd in enumerate(STATION_DEFINITIONS):
            px = map_px(positions[i])
            pygame.draw.circle(surface, (16, 21, 33), (int(px), sy), 9)
            pygame.draw.circle(surface, (222, 228, 240), (int(px), sy), 8)
            pygame.draw.circle(surface, cols[i], (int(px), sy), 5)
            R.text(surface, str(i + 1), px, sy + 10, R.font(9, 'semibold'),
                   UI_TEXT_DIM, align='center')

        # маркер поезда
        _, local_x = route.get_loop_and_index(train.x)
        tx = map_px(local_x)
        pygame.draw.polygon(surface, (255, 120, 100),
                            [(tx, sy - 16), (tx - 6, sy - 25), (tx + 6, sy - 25)])
        pygame.draw.circle(surface, (255, 120, 100), (int(tx), sy), 4)
        R.draw_glow(surface, (int(tx), sy - 18), 16, (255, 140, 110), 80)

        # следующая станция
        nxt = route.get_next_station_ahead(train.x, train.direction)
        if nxt:
            dist_m = abs(nxt.x - train.x) / PIXELS_PER_METER
            arrow = "→" if train.direction > 0 else "←"
            txt = f"{arrow} {nxt.loop_index + 1}. {nxt.name} · {dist_m:.0f} м"
            R.text(surface, txt, x + w - 12, y + 7, R.font(11, 'semibold'),
                   UI_ACCENT, align='right')

    # ── тревоги ────────────────────────────────
    def _draw_alerts(self, surface, game):
        train = game.train
        alerts = []
        if train.broken and not train.tow_truck.active:
            alerts.append((L.t('alert_broken'), UI_DANGER, L.t('hint_broken'), True))
        elif train.overheated:
            alerts.append((L.t('alert_overheat'), UI_DANGER, L.t('hint_overheat'), True))
        if train.fuel <= 0 and not train.tow_truck.active:
            alerts.append((L.t('alert_no_fuel'), UI_WARN, L.t('hint_fuel'), True))
        elif 0 < train.fuel < 14 and not train.broken:
            alerts.append((L.t('alert_low_fuel'), UI_WARN, "", False))
        if train.coolant <= 0 and train.engine_temp > 70 and not train.broken:
            alerts.append((L.t('alert_no_coolant'), UI_WARN, "", False))
        if train.tow_truck.active:
            alerts.append((train.tow_truck.get_status_text(), (255, 214, 120), "", False))

        y = 100
        for text, color, hint, blink in alerts:
            if blink and (pygame.time.get_ticks() // 400) % 2 == 0:
                continue
            f = R.font(17, 'bold', 'display')
            tw = R.text_width(text, f)
            bw = max(tw + 130, 300)
            bx = SCREEN_WIDTH // 2 - bw // 2
            R.rounded_panel(surface, (bx, y, bw, 40), (40, 20, 26), radius=10,
                            border=color, alpha=232, shadow=False)
            pygame.draw.circle(surface, color, (bx + 18, y + 20), 6)
            R.text(surface, text, bx + 32, y + 10, f, color)
            if hint:
                R.text(surface, hint, bx + bw - 12, y + 13, R.font(11), UI_TEXT_DIM,
                       align='right')
            y += 46

        # прогресс ремонта
        if train.tow_truck.active and train.tow_truck.state == 'repairing':
            prog = train.tow_truck.get_repair_progress()
            R.draw_progress_bar(surface, (SCREEN_WIDTH // 2 - 140, y, 280, 8), prog,
                                (110, 220, 150))

    # ── уведомления ────────────────────────────
    def _draw_notifications(self, surface):
        y = 232
        for n in self.notifications:
            alpha = min(1.0, n['timer'] / 40.0)
            f = R.font(12, 'semibold')
            tw = R.text_width(n['text'], f)
            bx = SCREEN_WIDTH - tw - 44
            surf = pygame.Surface((tw + 30, 28), pygame.SRCALPHA)
            pygame.draw.rect(surf, (14, 19, 30, int(225 * alpha)), (0, 0, tw + 30, 28),
                             border_radius=8)
            pygame.draw.rect(surf, R.with_alpha(n['color'], int(150 * alpha)),
                             (0, 0, tw + 30, 28), 1, border_radius=8)
            pygame.draw.circle(surf, R.with_alpha(n['color'], int(255 * alpha)), (14, 14), 4)
            txt = f.render(n['text'], True, n['color'])
            txt.set_alpha(int(255 * alpha))
            surf.blit(txt, (24, 6))
            surface.blit(surf, (bx, y))
            y += 33

    def _draw_message(self, surface):
        if self.message_timer <= 0 or not self.message:
            return
        alpha = min(1.0, self.message_timer / 30.0)
        f = R.font(14, 'semibold')
        tw = R.text_width(self.message, f)
        bw, bh = tw + 48, 34
        bx = SCREEN_WIDTH // 2 - bw // 2
        by = 56
        surf = pygame.Surface((bw, bh), pygame.SRCALPHA)
        pygame.draw.rect(surf, (14, 19, 30, int(230 * alpha)), (0, 0, bw, bh), border_radius=10)
        pygame.draw.rect(surf, R.with_alpha(self.message_color, int(180 * alpha)),
                         (0, 0, bw, bh), 1, border_radius=10)
        txt = f.render(self.message, True, self.message_color)
        txt.set_alpha(int(255 * alpha))
        surf.blit(txt, (bw // 2 - tw // 2, 9))
        surface.blit(surf, (bx, by))

    def _draw_cargo_popup(self, surface):
        if self.cargo_popup_timer <= 0:
            return
        lines = self.cargo_popup_text.split('\n')
        f = R.font(15, 'semibold')
        f2 = R.font(12)
        w = max(R.text_width(l, f) for l in lines) + 60
        h = 54 + len(lines) * 24
        x = SCREEN_WIDTH // 2 - w // 2
        y = 280
        R.glass_panel(surface, (x, y, w, h), tint=(18, 26, 42), alpha=238, radius=14,
                      border=UI_ACCENT)
        R.text(surface, L.t('hud_cargo').upper(), x + w / 2, y + 10,
               R.font(11, 'bold'), UI_ACCENT, align='center')
        for i, line in enumerate(lines):
            fnt = f if i == 0 else f2
            col = UI_TEXT if i == 0 else (168, 182, 206) if i < len(lines) - 1 else UI_ACCENT
            R.text(surface, line, x + w / 2, y + 32 + i * 24, fnt, col, align='center')

    # ── подсказки управления ───────────────────
    def _draw_controls(self, surface):
        bar = pygame.Surface((SCREEN_WIDTH, 26), pygame.SRCALPHA)
        bar.fill((10, 14, 24, 210))
        surface.blit(bar, (0, SCREEN_HEIGHT - 26))
        pygame.draw.line(surface, (44, 56, 80), (0, SCREEN_HEIGHT - 26),
                         (SCREEN_WIDTH, SCREEN_HEIGHT - 26), 1)
        hints = [L.t('ctrl_gas'), L.t('ctrl_brake'), L.t('ctrl_cooling'), L.t('ctrl_horn'),
                 L.t('ctrl_station'), L.t('ctrl_tow'), L.t('ctrl_save'), L.t('ctrl_pause')]
        f = R.font(10)
        x = 16
        for hint in hints:
            R.text(surface, hint, x, SCREEN_HEIGHT - 19, f, (120, 132, 156))
            x += R.text_width(hint, f) + 22
            pygame.draw.circle(surface, (70, 82, 108), (x - 11, SCREEN_HEIGHT - 14), 2)

    # ══════════════════════════════════════════
    #  МЕНЮ СТАНЦИИ
    # ══════════════════════════════════════════
    def draw_station_menu(self, surface, game, station):
        R.draw_backdrop(surface, 132, (8, 12, 22))

        menu_w, menu_h = 900, 540
        mx = SCREEN_WIDTH // 2 - menu_w // 2
        my = SCREEN_HEIGHT // 2 - menu_h // 2 - 10
        R.glass_panel(surface, (mx, my, menu_w, menu_h), tint=(15, 20, 32), alpha=246,
                      radius=16, border=(74, 92, 130))

        # ── шапка ──────────────────────────────
        head_h = 74
        hdr = pygame.Surface((menu_w, head_h), pygame.SRCALPHA)
        pygame.draw.rect(hdr, (26, 34, 52, 255), (0, 0, menu_w, head_h),
                         border_top_left_radius=16, border_top_right_radius=16)
        surface.blit(hdr, (mx, my))
        pygame.draw.line(surface, (74, 92, 130), (mx, my + head_h), (mx + menu_w, my + head_h))

        accent = {'forest': (110, 206, 130), 'desert': (232, 186, 96),
                  'winter': (140, 196, 246), 'swamp': (150, 178, 116),
                  'mountains': (176, 182, 196)}.get(station.biome, UI_ACCENT)
        pygame.draw.circle(surface, accent, (mx + 44, my + 37), 22)
        pygame.draw.circle(surface, (16, 22, 34), (mx + 44, my + 37), 19)
        R.text(surface, str(station.get_display_number()), mx + 44, my + 24,
               R.font(22, 'extrabold', 'display'), accent, align='center')

        R.text(surface, station.name, mx + 78, my + 12, R.font(24, 'bold', 'display'),
               UI_TEXT)
        R.text(surface, station.description, mx + 79, my + 44, R.font(12), UI_TEXT_DIM)

        # деньги
        R.text(surface, str(game.train.money), mx + menu_w - 148, my + 17,
               R.font(22, 'bold', 'display'), UI_ACCENT, align='right')
        R.icon_coin(surface, (mx + menu_w - 128, my + 30), 9, UI_ACCENT)
        R.text(surface, L.t('hud_money'), mx + menu_w - 148, my + 47, R.font(10),
               UI_TEXT_DIM, align='right')

        # ── вкладки (слева) ────────────────────
        tabs = [('main', L.t('st_services'), 'services'),
                ('upgrades', L.t('st_upgrades'), 'upgrades'),
                ('cargo', L.t('st_cargo'), 'cargo'),
                ('save', L.t('st_system'), 'save')]
        tab_x = mx + 16
        tab_w = 168
        tab_y = my + head_h + 16
        for key, label, icon in tabs:
            active = self.station_menu_tab == key
            rect = pygame.Rect(tab_x, tab_y, tab_w, 46)
            hover = rect.collidepoint(self.mouse_pos)
            self._new_clickables.append((rect, ('tab', key)))
            if active:
                bgcol = (52, 72, 112)
            elif hover:
                bgcol = (38, 48, 70)
            else:
                bgcol = (24, 31, 46)
            R.rounded_panel(surface, rect, bgcol, radius=9,
                            border=(96, 122, 168) if active else (48, 58, 80),
                            alpha=255, shadow=False)
            if active:
                pygame.draw.rect(surface, UI_ACCENT, (rect.x + 3, rect.y + 10, 3, 26),
                                 border_radius=2)
            col = UI_TEXT if active else (166, 178, 200)
            R.text(surface, label, tab_x + 40, tab_y + 14, R.font(14, 'semibold'), col)
            self._tab_icon(surface, (tab_x + 22, tab_y + 23), icon, col)
            tab_y += 54

        # ── контент ────────────────────────────
        content_x = mx + 200
        content_y = my + head_h + 16
        content_w = menu_w - 216

        if self.station_menu_tab == 'main':
            self._tab_services(surface, content_x, content_y, content_w, game, station)
        elif self.station_menu_tab == 'upgrades':
            self._tab_upgrades(surface, content_x, content_y, content_w, game, station)
        elif self.station_menu_tab == 'cargo':
            self._tab_cargo(surface, content_x, content_y, content_w, game, station)
        else:
            self._tab_system(surface, content_x, content_y, content_w, game, station)

        # ── футер ──────────────────────────────
        R.text(surface, L.t('st_close_hint'), mx + menu_w // 2, my + menu_h - 24,
               R.font(10), (110, 122, 148), align='center')
        # кнопка закрытия
        close = pygame.Rect(mx + menu_w - 46, my + 14, 30, 30)
        self._new_clickables.append((close, ('close_menu', None)))
        hov = close.collidepoint(self.mouse_pos)
        pygame.draw.circle(surface, (58, 40, 46) if hov else (34, 42, 58),
                           close.center, 15)
        pygame.draw.line(surface, (210, 140, 140) if hov else (150, 162, 186),
                         (close.centerx - 5, close.centery - 5),
                         (close.centerx + 5, close.centery + 5), 2)
        pygame.draw.line(surface, (210, 140, 140) if hov else (150, 162, 186),
                         (close.centerx + 5, close.centery - 5),
                         (close.centerx - 5, close.centery + 5), 2)

    def _tab_icon(self, surface, center, kind, color):
        x, y = center
        if kind == 'services':
            pygame.draw.rect(surface, color, (x - 7, y - 5, 14, 12), 2, border_radius=3)
            pygame.draw.line(surface, color, (x, y + 4), (x, y + 8), 2)
        elif kind == 'upgrades':
            pts = [(x, y - 8), (x + 7, y + 6), (x - 7, y + 6)]
            pygame.draw.polygon(surface, color, pts, 2)
        elif kind == 'cargo':
            pygame.draw.rect(surface, color, (x - 8, y - 6, 16, 13), 2, border_radius=2)
            pygame.draw.line(surface, color, (x, y - 6), (x, y + 7), 1)
        else:
            pygame.draw.circle(surface, color, (x, y), 7, 2)
            pygame.draw.circle(surface, color, (x, y), 2)

    # ── услуги ────────────────────────────────
    def _tab_services(self, surface, x, y, w, game, station):
        train = game.train
        rows = [
            ('refuel25', L.t('st_refuel'),
             max(1, int(25 * station.fuel_price / 100)), train.fuel, train.max_fuel,
             (110, 210, 140)),
            ('coolant25', L.t('st_coolant'),
             max(1, int(25 * station.coolant_price / 100)), train.coolant,
             train.max_coolant, (110, 200, 240)),
            ('refuel_full', L.t('st_refuel_full'),
             max(1, int((train.max_fuel - train.fuel) * station.fuel_price / 100)),
             train.fuel, train.max_fuel, (110, 210, 140)),
            ('coolant_full', L.t('st_coolant_full'),
             max(1, int((train.max_coolant - train.coolant) * station.coolant_price / 100)),
             train.coolant, train.max_coolant, (110, 200, 240)),
        ]
        for i, (action_key, label, price, value, maximum, col) in enumerate(rows):
            ry = y + i * 68
            full = value >= maximum - 0.6
            can = train.money >= price and not full
            rect = pygame.Rect(x, ry, w, 58)
            hover = rect.collidepoint(self.mouse_pos) and can
            self._new_clickables.append((rect, ('service', action_key)))
            R.rounded_panel(surface, rect, (32, 42, 62) if hover else (26, 33, 48),
                            radius=10, border=(66, 84, 118) if not hover else col,
                            alpha=250, shadow=False)
            # иконка
            if i < 2:
                R.icon_drop(surface, (x + 28, ry + 29), 9, col)
            else:
                R.icon_drop(surface, (x + 28, ry + 29), 12, col)
            R.text(surface, label, x + 50, ry + 10, R.font(14, 'semibold'), UI_TEXT)
            R.draw_progress_bar(surface, (x + 50, ry + 36, 200, 9),
                                value / max(0.001, maximum), col)
            R.text(surface, f"{value:.0f}/{maximum:.0f}", x + 258, ry + 33, R.font(10),
                   UI_TEXT_DIM)
            price_txt = f"{price}$"
            pcol = UI_ACCENT if can else (120, 128, 148)
            R.text(surface, price_txt, x + w - 16, ry + 18, R.font(16, 'bold', 'display'),
                   pcol, align='right')
            if full:
                R.text(surface, L.t('st_max'), x + w - 16, ry + 38, R.font(9),
                       (120, 128, 148), align='right')

        # эвакуатор
        ry = y + 4 * 68
        rect = pygame.Rect(x, ry, w, 48)
        can = train.money >= station.tow_price and (train.broken or train.fuel <= 0)
        hover = rect.collidepoint(self.mouse_pos) and can
        self._new_clickables.append((rect, ('tow', None)))
        R.rounded_panel(surface, rect, (44, 36, 34) if hover else (30, 30, 42), radius=10,
                        border=(196, 140, 90) if hover else (64, 72, 96), alpha=250,
                        shadow=False)
        py = rect.centery - 9
        pygame.draw.rect(surface, (238, 186, 62), (x + 18, py + 2, 26, 12), border_radius=3)
        pygame.draw.circle(surface, (32, 34, 40), (x + 24, py + 16), 4)
        pygame.draw.circle(surface, (32, 34, 40), (x + 38, py + 16), 4)
        R.text(surface, L.t('ctrl_tow').split('—')[-1].strip().capitalize(), x + 56,
               rect.centery - 9, R.font(14, 'semibold'), UI_TEXT)
        R.text(surface, f"{station.tow_price}$", x + w - 16, rect.centery - 10,
               R.font(14, 'bold', 'display'), UI_ACCENT if can else (120, 128, 148),
               align='right')

    # ── улучшения ────────────────────────────
    def _tab_upgrades(self, surface, x, y, w, game, station):
        train = game.train
        if not station.has_upgrades:
            R.text(surface, L.t('st_no_workshop'), x + w // 2, y + 120,
                   R.font(16, 'semibold'), (200, 130, 120), align='center')
            return

        keys = list(UPGRADES.keys())
        for i, key in enumerate(keys):
            info = UPGRADES[key]
            lvl = train.upgrades[key]
            maxed = lvl >= info['levels']
            price = train.upgrade_price(key) if not maxed else 0
            can = (not maxed) and train.money >= price
            ry = y + i * 66
            rect = pygame.Rect(x, ry, w, 58)
            hover = rect.collidepoint(self.mouse_pos)
            self._new_clickables.append((rect, ('upgrade', key)))
            bg = (38, 50, 74) if hover and can else (32, 42, 62) if hover else (26, 33, 48)
            R.rounded_panel(surface, rect, bg, radius=10,
                            border=(96, 122, 168) if hover else (52, 64, 92), alpha=250,
                            shadow=False)

            # иконка уровня
            pygame.draw.circle(surface, (44, 56, 80), (x + 30, ry + 29), 18)
            R.text(surface, str(lvl), x + 30, ry + 18, R.font(16, 'bold', 'display'),
                   UI_ACCENT if lvl > 0 else (110, 122, 146), align='center')

            R.text(surface, L.pick(info['name']), x + 58, ry + 8,
                   R.font(14, 'semibold'), UI_TEXT)
            R.text(surface, L.pick(info['description']), x + 58, ry + 30, R.font(10),
                   (150, 166, 192))

            # звёзды уровня
            for s in range(info['levels']):
                cx = x + w - 210 + s * 18
                filled = s < lvl
                R.icon_star(surface, (cx, ry + 20), 6,
                            UI_ACCENT if filled else (62, 72, 96))

            if maxed:
                R.text(surface, L.t('st_max'), x + w - 16, ry + 20,
                       R.font(15, 'bold', 'display'), UI_OK, align='right')
            else:
                R.text(surface, f"{price}$", x + w - 16, ry + 12,
                       R.font(16, 'bold', 'display'),
                       UI_ACCENT if can else (150, 120, 120), align='right')
                if not can:
                    R.text(surface, L.t('msg_upgrade_money', price=price)[:0] or "—",
                           x + w - 16, ry + 34, R.font(10), (120, 128, 148), align='right')

    # ── груз ──────────────────────────────────
    def _tab_cargo(self, surface, x, y, w, game, station):
        cargo = game.cargo_manager
        available = cargo.available_cargos.get(station.loop_index, [])

        R.text(surface, L.t('st_available'), x, y, R.font(12, 'bold', 'display'),
               UI_ACCENT)
        R.text(surface, L.t('st_click_hint'), x + w, y + 2, R.font(10), UI_TEXT_DIM,
               align='right')

        if not available:
            R.text(surface, L.t('st_no_cargo'), x, y + 26, R.font(12), (140, 152, 176))
        for i, c in enumerate(available[:5]):
            ry = y + 24 + i * 40
            rect = pygame.Rect(x, ry, w, 34)
            hover = rect.collidepoint(self.mouse_pos)
            self._new_clickables.append((rect, ('pick', i)))
            R.rounded_panel(surface, rect, (34, 46, 66) if hover else (24, 31, 46),
                            radius=8, border=(78, 100, 140) if hover else (44, 54, 74),
                            alpha=248, shadow=False)
            col = c.cargo_type['color']
            pygame.draw.rect(surface, col, (x + 10, ry + 9, 11, 16), border_radius=2)
            R.text(surface, f"{i + 1}", x + 28, ry + 9, R.font(11, 'semibold'),
                   (150, 166, 192))
            R.text(surface, f"{L.pick(c.cargo_type['name'])} ×{c.quantity}", x + 44,
                   ry + 8, R.font(13, 'semibold'), UI_TEXT)
            dest = L.pick(STATION_DEFINITIONS[c.dest_index]['name'])
            R.text(surface, f"→ {c.dest_index + 1}. {dest}", x + 220, ry + 9,
                   R.font(11), (156, 176, 206))
            R.text(surface, f"{c.total_weight:.1f} {L.t('hud_tons')}", x + w - 118,
                   ry + 9, R.font(11), (140, 152, 176), align='right')
            R.text(surface, f"+{c.reward}$", x + w - 10, ry + 8,
                   R.font(13, 'bold', 'display'), UI_ACCENT, align='right')

        sep = y + 234
        pygame.draw.line(surface, (54, 66, 92), (x, sep), (x + w, sep), 1)
        R.text(surface, f"{L.t('st_your_cargo')}  {len(cargo.carried_cargos)}/"
               f"{cargo.max_cargo_slots}", x, sep + 10, R.font(12, 'bold', 'display'),
               (110, 200, 240))

        if not cargo.carried_cargos:
            R.text(surface, L.t('st_empty'), x, sep + 34, R.font(11), (140, 152, 176))
        deliverable = [c for c in cargo.carried_cargos if c.dest_index == station.loop_index]
        for i, c in enumerate(cargo.carried_cargos[:4]):
            ry = sep + 32 + i * 32
            here = c.dest_index == station.loop_index
            col = (110, 210, 150) if here else c.cargo_type['color']
            pygame.draw.rect(surface, col, (x + 2, ry + 8, 10, 14), border_radius=2)
            R.text(surface, f"{L.pick(c.cargo_type['name'])} ×{c.quantity}", x + 18,
                   ry + 7, R.font(12, 'semibold'), UI_TEXT)
            if here:
                R.text(surface, L.t('st_deliver_here'), x + 250, ry + 7,
                       R.font(11, 'bold'), (110, 210, 150))
            else:
                dest = L.pick(STATION_DEFINITIONS[c.dest_index]['name'])
                R.text(surface, f"→ {c.dest_index + 1}. {dest}", x + 250, ry + 7,
                       R.font(11), (156, 176, 206))
            R.text(surface, f"+{c.reward}$", x + w - 10, ry + 7, R.font(12, 'bold'),
                   UI_ACCENT, align='right')

        if deliverable:
            btn = pygame.Rect(x, sep + 168, 240, 40)
            self.button(surface, btn, L.t('st_deliver'), ('deliver', None),
                        accent=(110, 210, 150))
        elif cargo.carried_cargos:
            R.text(surface, L.t('msg_cargo_left', names=", ".join(
                L.pick(c.cargo_type['name']) for c in cargo.carried_cargos[:2])),
                x, sep + 168, R.font(10), (146, 158, 182))

    # ── система / сохранение ──────────────────
    def _tab_system(self, surface, x, y, w, game, station):
        train = game.train
        self.button(surface, (x, y, 260, 44), L.t('st_save_game'), ('save', None),
                    accent=(110, 210, 150))
        self.button(surface, (x + 274, y, 260, 44), L.t('pause_language'),
                    ('language', None), accent=(150, 176, 230))
        R.text(surface, L.t('st_save_hint'), x, y + 54, R.font(11), UI_TEXT_DIM)

        stats = [
            (L.t('hud_money'), f"{train.money}$", UI_ACCENT),
            (L.t('hud_deliveries'), str(train.deliveries_done), (110, 220, 150)),
            (L.t('hud_earned'), f"{train.total_earned}$", (110, 220, 200)),
            (L.t('hud_distance'), f"{train.distance_km():.2f} {L.t('unit_km')}", UI_TEXT),
            (L.t('hud_wagons'), str(train.num_wagons), (150, 176, 230)),
            (L.t('hud_cargo'), f"{len(game.cargo_manager.carried_cargos)}/"
                              f"{game.cargo_manager.max_cargo_slots}", UI_ACCENT_2),
        ]
        for i, (label, value, col) in enumerate(stats):
            ry = y + 96 + i * 42
            R.rounded_panel(surface, (x, ry, w, 36), (24, 31, 46), radius=8,
                            border=(44, 54, 74), alpha=246, shadow=False)
            R.text(surface, label, x + 14, ry + 11, R.font(11), (146, 158, 182))
            R.text(surface, value, x + w - 14, ry + 8, R.font(15, 'bold', 'display'), col,
                   align='right')

    # ══════════════════════════════════════════
    #  ПАУЗА
    # ══════════════════════════════════════════
    def draw_pause_menu(self, surface, game):
        R.draw_backdrop(surface, 132, (8, 12, 22))
        w, h = 460, 400
        x = SCREEN_WIDTH // 2 - w // 2
        y = SCREEN_HEIGHT // 2 - h // 2
        R.glass_panel(surface, (x, y, w, h), tint=(15, 20, 32), alpha=248, radius=18,
                      border=(80, 100, 140))

        R.text(surface, L.t('pause_title'), x + w // 2, y + 26, R.font(30, 'extrabold',
               'display'), UI_TEXT, align='center')
        R.text(surface, f"{GAME_TITLE} · v{VERSION}", x + w // 2, y + 68,
               R.font(11), UI_TEXT_DIM, align='center')

        buttons = [
            (L.t('pause_resume'), ('resume', None), (110, 210, 150)),
            (L.t('pause_save'), ('save', None), (255, 196, 90)),
            (L.t('pause_language'), ('language', None), (150, 176, 230)),
            (L.t('pause_quit'), ('quit', None), (226, 120, 120)),
        ]
        for i, (label, action, col) in enumerate(buttons):
            self.button(surface, (x + 60, y + 110 + i * 60, w - 120, 46), label, action,
                        accent=col)
        R.text(surface, L.t('pause_hint'), x + w // 2, y + h - 30, R.font(10),
               (110, 122, 148), align='center')
