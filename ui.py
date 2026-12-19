"""HUD и интерфейс — исправленный"""
import pygame
import math
from config import *


class UI:
    def __init__(self):
        self.font_large = None
        self.font_medium = None
        self.font_small = None
        self.font_tiny = None
        self.message = ""
        self.message_timer = 0
        self.message_color = WHITE
        self.show_station_menu = False
        self.station_menu_tab = 'main'
        self.notification_queue = []
        self.speedometer_angle = 0
        self.cargo_popup_timer = 0
        self.cargo_popup_text = ""

    def init_fonts(self):
        self.font_large = pygame.font.SysFont('Arial', 28, bold=True)
        self.font_medium = pygame.font.SysFont('Arial', 18, bold=True)
        self.font_small = pygame.font.SysFont('Arial', 14)
        self.font_tiny = pygame.font.SysFont('Arial', 11)

    def show_message(self, text, color=WHITE, duration=120):
        self.message = text
        self.message_timer = duration
        self.message_color = color

    def show_cargo_popup(self, text, duration=180):
        self.cargo_popup_text = text
        self.cargo_popup_timer = duration

    def add_notification(self, text, color=GREEN):
        self.notification_queue.append({'text': text, 'color': color, 'timer': 120})

    def update(self):
        if self.message_timer > 0:
            self.message_timer -= 1
        if self.cargo_popup_timer > 0:
            self.cargo_popup_timer -= 1
        new = []
        for n in self.notification_queue:
            n['timer'] -= 1
            if n['timer'] > 0:
                new.append(n)
        self.notification_queue = new[-5:]

    def draw_hud(self, surface, train, cargo_manager, route, frame_count, time_ratio, player_name):
        self._draw_top_panel(surface, train, cargo_manager, route, time_ratio, player_name)
        self._draw_gauges(surface, train)
        self._draw_speed_display(surface, train)
        self._draw_cargo_panel(surface, cargo_manager)
        self._draw_route_indicator(surface, train, route)
        self._draw_time_indicator(surface, time_ratio)
        self._draw_biome_temp_info(surface, train)
        self._draw_alerts(surface, train)
        self._draw_notifications(surface)
        self._draw_message(surface)
        self._draw_cargo_popup(surface)
        self._draw_controls_hint(surface)

    def _draw_top_panel(self, surface, train, cargo_manager, route, time_ratio, player_name):
        panel = pygame.Surface((SCREEN_WIDTH, 50), pygame.SRCALPHA)
        panel.fill((10, 15, 30, 200))
        surface.blit(panel, (0, 0))
        pygame.draw.line(surface, (60, 80, 140), (0, 50), (SCREEN_WIDTH, 50), 2)

        y = 6
        x = 15

        name_surf = self.font_small.render(f"{player_name}", True, LIGHT_GRAY)
        surface.blit(name_surf, (x, y))
        x += name_surf.get_width() + 20

        self._draw_icon_text(surface, x, y, "$", GOLD, f"{train.money}", self.font_medium, GOLD)
        x += 120

        km = train.distance_traveled / 100
        self._draw_icon_text(surface, x, y, "KM", LIGHT_GRAY, f"{km:.1f}", self.font_medium, WHITE)
        x += 130

        self._draw_icon_text(surface, x, y, "D", GREEN, f"{train.deliveries_done}", self.font_medium, GREEN)
        x += 70

        self._draw_icon_text(surface, x, y, "E", CYAN, f"{train.total_earned}$", self.font_medium, CYAN)
        x += 140

        biome_key = route.get_biome_at(train.x)
        biome_name = BIOMES[biome_key]['name']
        biome_colors_map = {
            'forest': GREEN, 'desert': ORANGE, 'winter': CYAN,
            'swamp': (100, 140, 80), 'mountains': LIGHT_GRAY
        }
        bc = biome_colors_map.get(biome_key, WHITE)
        self._draw_text(surface, biome_name, x, y, self.font_medium, bc)
        x += 100

        wagon_text = f"Вагоны: {train.num_wagons}"
        self._draw_text(surface, wagon_text, x, y, self.font_small, LIGHT_GRAY)

        # Второй ряд
        y2 = 28
        loop_num = int(train.x // route.loop_length) + 1
        self._draw_text(surface, f"Круг: {loop_num}", 15, y2, self.font_small, LIGHT_GRAY)

        next_st = route.get_next_station_ahead(train.x, train.direction)
        if next_st:
            dist = abs(next_st.x - train.x) / 100
            arrow = ">>>" if train.direction > 0 else "<<<"
            self._draw_text(surface, f"{arrow} {next_st.name} ({dist:.1f}км)",
                          130, y2, self.font_small, YELLOW)

    def _draw_gauges(self, surface, train):
        gauge_x = SCREEN_WIDTH - 240
        gauge_w = 220
        gauge_y = 58

        panel = pygame.Surface((gauge_w + 20, 110), pygame.SRCALPHA)
        panel.fill((10, 15, 30, 180))
        surface.blit(panel, (gauge_x - 10, gauge_y))
        pygame.draw.rect(surface, (50, 60, 90), (gauge_x - 10, gauge_y, gauge_w + 20, 110), 1)

        fuel_ratio = train.fuel / train.max_fuel
        fuel_color = GREEN if fuel_ratio > 0.3 else (ORANGE if fuel_ratio > 0.15 else RED)
        self._draw_gauge_bar(surface, gauge_x, gauge_y + 8, gauge_w, 22,
                           fuel_ratio, fuel_color,
                           f"Топливо: {train.fuel:.0f}/{train.max_fuel:.0f}",
                           show_segments=True)

        temp_ratio = train.engine_temp / train.max_engine_temp
        if temp_ratio > 0.85:
            temp_color = RED
        elif temp_ratio > 0.6:
            temp_color = ORANGE
        elif temp_ratio > 0.4:
            temp_color = YELLOW
        else:
            temp_color = GREEN
        self._draw_gauge_bar(surface, gauge_x, gauge_y + 38, gauge_w, 22,
                           temp_ratio, temp_color,
                           f"Двигатель: {train.engine_temp:.0f}C",
                           danger_zone=0.85)

        coolant_ratio = train.coolant / train.max_coolant
        coolant_color = CYAN if coolant_ratio > 0.2 else RED
        suffix = " [ON]" if train.using_coolant else ""
        self._draw_gauge_bar(surface, gauge_x, gauge_y + 68, gauge_w, 22,
                           coolant_ratio, coolant_color,
                           f"OZH: {train.coolant:.0f}/{train.max_coolant:.0f}{suffix}")

    def _draw_gauge_bar(self, surface, x, y, w, h, ratio, color, text,
                       show_segments=False, danger_zone=None):
        ratio = max(0, min(1, ratio))
        pygame.draw.rect(surface, (20, 25, 40), (x, y, w, h), border_radius=4)

        fill_w = int(w * ratio)
        if fill_w > 0:
            for i in range(fill_w):
                t = i / max(1, fill_w)
                r = int(color[0] * (0.7 + 0.3 * t))
                g = int(color[1] * (0.7 + 0.3 * t))
                b = int(color[2] * (0.7 + 0.3 * t))
                pygame.draw.line(surface, (min(255, r), min(255, g), min(255, b)),
                               (x + i, y + 2), (x + i, y + h - 2))

        if danger_zone is not None:
            dz_x = x + int(w * danger_zone)
            pygame.draw.line(surface, RED, (dz_x, y), (dz_x, y + h), 2)

        if show_segments:
            for s in range(4):
                sx = x + int(w * (s + 1) / 5)
                pygame.draw.line(surface, (40, 50, 70), (sx, y), (sx, y + h), 1)

        pygame.draw.rect(surface, (80, 90, 120), (x, y, w, h), 1, border_radius=4)
        text_surf = self.font_tiny.render(text, True, WHITE)
        surface.blit(text_surf, (x + 5, y + (h - text_surf.get_height()) // 2))

    def _draw_speed_display(self, surface, train):
        cx, cy = 80, 120
        radius = 55

        panel = pygame.Surface((radius * 2 + 30, radius * 2 + 30), pygame.SRCALPHA)
        panel.fill((10, 15, 30, 180))
        surface.blit(panel, (cx - radius - 15, cy - radius - 15))

        pygame.draw.circle(surface, (30, 35, 50), (cx, cy), radius)
        pygame.draw.circle(surface, (60, 70, 100), (cx, cy), radius, 2)

        max_spd = train.get_max_speed()
        speed = abs(train.speed)

        for i in range(11):
            angle = math.radians(225 - i * 27)
            inner_r = radius - 12
            outer_r = radius - 4
            x1 = cx + math.cos(angle) * inner_r
            y1 = cy - math.sin(angle) * inner_r
            x2 = cx + math.cos(angle) * outer_r
            y2 = cy - math.sin(angle) * outer_r
            tick_color = RED if i >= 8 else WHITE
            wid = 2 if i % 2 == 0 else 1
            pygame.draw.line(surface, tick_color, (int(x1), int(y1)), (int(x2), int(y2)), wid)

        speed_ratio = min(1.0, speed / max(0.1, max_spd))
        target = 225 - speed_ratio * 270
        self.speedometer_angle += (target - self.speedometer_angle) * 0.15

        ar = math.radians(self.speedometer_angle)
        nl = radius - 18
        nx = cx + math.cos(ar) * nl
        ny = cy - math.sin(ar) * nl
        pygame.draw.line(surface, RED, (cx, cy), (int(nx), int(ny)), 3)
        pygame.draw.circle(surface, (80, 80, 80), (cx, cy), 5)
        pygame.draw.circle(surface, RED, (cx, cy), 3)

        ss = self.font_medium.render(f"{speed:.1f}", True, WHITE)
        surface.blit(ss, (cx - ss.get_width() // 2, cy + 18))
        us = self.font_tiny.render("km/h", True, LIGHT_GRAY)
        surface.blit(us, (cx - us.get_width() // 2, cy + 36))

        if train.speed > 0.1:
            ds, dc = ">>>", GREEN
        elif train.speed < -0.1:
            ds, dc = "<<<", ORANGE
        else:
            ds, dc = "STOP", GRAY
        d_surf = self.font_small.render(ds, True, dc)
        surface.blit(d_surf, (cx - d_surf.get_width() // 2, cy - 35))

    def _draw_cargo_panel(self, surface, cargo_manager):
        if not cargo_manager.carried_cargos:
            return

        panel_w = 400
        panel_h = 25 + len(cargo_manager.carried_cargos) * 28
        px, py = 10, SCREEN_HEIGHT - 100 - panel_h

        panel = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        panel.fill((10, 15, 30, 200))
        surface.blit(panel, (px, py))
        pygame.draw.rect(surface, (50, 60, 90), (px, py, panel_w, panel_h), 1)

        header = f"Gruz [{len(cargo_manager.carried_cargos)}/{cargo_manager.max_cargo_slots}] Ves: {cargo_manager.total_weight:.1f}t"
        self._draw_text(surface, header, px + 8, py + 3, self.font_small, YELLOW)

        for i, cargo in enumerate(cargo_manager.carried_cargos):
            cy = py + 24 + i * 28
            pygame.draw.rect(surface, cargo.cargo_type['color'], (px + 8, cy + 2, 12, 12))
            pygame.draw.rect(surface, WHITE, (px + 8, cy + 2, 12, 12), 1)
            self._draw_text(surface, cargo.get_name(), px + 25, cy - 1, self.font_small, WHITE)
            dest_text = f"-> {cargo.dest_name} [st.{cargo.dest_index + 1}] +{cargo.reward}$"
            self._draw_text(surface, dest_text, px + 25, cy + 13, self.font_tiny, GOLD)

    def _draw_route_indicator(self, surface, train, route):
        mm_w, mm_h = 350, 24
        mm_x = SCREEN_WIDTH // 2 - mm_w // 2
        mm_y = SCREEN_HEIGHT - 78

        panel = pygame.Surface((mm_w + 70, mm_h + 16), pygame.SRCALPHA)
        panel.fill((10, 15, 30, 190))
        surface.blit(panel, (mm_x - 10, mm_y - 5))

        self._draw_text(surface, "Route:", mm_x - 5, mm_y - 3, self.font_tiny, LIGHT_GRAY)
        pygame.draw.rect(surface, (40, 45, 60), (mm_x, mm_y + 8, mm_w, mm_h - 4))

        for i, sd in enumerate(STATION_DEFINITIONS):
            ratio = i / len(STATION_DEFINITIONS)
            sx = mm_x + int(ratio * mm_w)
            bc = BIOMES[sd['biome']]['ground_color']
            seg_w = max(1, mm_w // len(STATION_DEFINITIONS))
            lighter = tuple(min(255, c + 40) for c in bc)
            pygame.draw.rect(surface, lighter, (sx, mm_y + 8, seg_w, mm_h - 4))
            cxx = sx + seg_w // 2
            cyy = mm_y + 8 + (mm_h - 4) // 2
            pygame.draw.circle(surface, WHITE, (cxx, cyy), 4)
            pygame.draw.circle(surface, bc, (cxx, cyy), 3)
            ns = self.font_tiny.render(str(i + 1), True, WHITE)
            surface.blit(ns, (cxx - ns.get_width() // 2, mm_y + mm_h + 2))

        _, local_x = route.get_loop_and_index(train.x)
        train_ratio = local_x / route.loop_length
        txx = mm_x + int(train_ratio * mm_w)
        pygame.draw.polygon(surface, RED, [(txx, mm_y + 4), (txx - 5, mm_y - 1), (txx + 5, mm_y - 1)])
        pygame.draw.rect(surface, (60, 70, 100), (mm_x, mm_y + 8, mm_w, mm_h - 4), 1)

        loop_num = int(train.x // route.loop_length) + 1
        ls = self.font_tiny.render(f"Loop {loop_num}", True, YELLOW)
        surface.blit(ls, (mm_x + mm_w + 5, mm_y + 8))

    def _draw_time_indicator(self, surface, time_ratio):
        tx, ty = SCREEN_WIDTH - 80, 175
        panel = pygame.Surface((70, 30), pygame.SRCALPHA)
        panel.fill((10, 15, 30, 180))
        surface.blit(panel, (tx - 5, ty - 5))

        hours = int(time_ratio * 24)
        minutes = int((time_ratio * 24 - hours) * 60)
        time_str = f"{hours:02d}:{minutes:02d}"

        from config import SUNRISE_START, SUNSET_END
        if SUNRISE_START <= time_ratio < SUNSET_END:
            icon, ic = "O", YELLOW
        else:
            icon, ic = "C", (200, 200, 255)

        self._draw_text(surface, f"{icon} {time_str}", tx, ty, self.font_small, ic)

    def _draw_biome_temp_info(self, surface, train):
        """Показать влияние биома на нагрев"""
        biome = train.current_biome
        heat_mult = BIOME_HEAT_MULTIPLIER.get(biome, 1.0)
        cool_mult = BIOME_COOL_MULTIPLIER.get(biome, 1.0)

        x, y = SCREEN_WIDTH - 230, 172

        if heat_mult > 1.1:
            text = f"Nagrev +{int((heat_mult - 1) * 100)}%"
            color = ORANGE
        elif heat_mult < 0.9:
            text = f"Nagrev -{int((1 - heat_mult) * 100)}%"
            color = CYAN
        else:
            text = "Nagrev: norma"
            color = GREEN

        panel = pygame.Surface((130, 20), pygame.SRCALPHA)
        panel.fill((10, 15, 30, 150))
        surface.blit(panel, (x - 5, y))
        self._draw_text(surface, text, x, y + 2, self.font_tiny, color)

    def _draw_alerts(self, surface, train):
        alerts = []

        if train.broken and not train.tow_truck.active:
            alerts.append(("DVIGATEL SLOMAN!", RED, "T - evakuator (pri < 5 km/h)"))
        elif train.overheated and not train.broken:
            alerts.append(("PEREGREV!", RED, "C - ohlazhdenie"))

        if train.fuel <= 0 and not train.broken and not train.tow_truck.active:
            alerts.append(("NET TOPLIVA!", ORANGE, "T - evakuator"))
        elif 0 < train.fuel < 15:
            alerts.append(("Malo topliva!", YELLOW, ""))

        # Статус эвакуатора
        if train.tow_truck.active:
            status = train.tow_truck.get_status_text()
            alerts.append((status, YELLOW, ""))

        if train.coolant <= 0 and train.engine_temp > 60:
            alerts.append(("Net OZH!", ORANGE, ""))

        for i, (text, color, subtext) in enumerate(alerts):
            ay = SCREEN_HEIGHT // 2 - 80 + i * 55
            ts = self.font_large.render(text, True, color)
            bg_w = ts.get_width() + 30
            bg = pygame.Surface((bg_w, 45), pygame.SRCALPHA)
            bg.fill((0, 0, 0, 180))
            surface.blit(bg, (SCREEN_WIDTH // 2 - bg_w // 2, ay - 5))
            surface.blit(ts, (SCREEN_WIDTH // 2 - ts.get_width() // 2, ay))
            if subtext:
                ss = self.font_small.render(subtext, True, LIGHT_GRAY)
                surface.blit(ss, (SCREEN_WIDTH // 2 - ss.get_width() // 2, ay + 30))

    def _draw_notifications(self, surface):
        for i, notif in enumerate(self.notification_queue):
            ny = 210 + i * 28
            alpha = min(255, notif['timer'] * 5)
            ns = self.font_small.render(notif['text'], True, notif['color'])
            bg = pygame.Surface((ns.get_width() + 16, ns.get_height() + 6), pygame.SRCALPHA)
            bg.fill((10, 15, 30, min(200, alpha)))
            nx = SCREEN_WIDTH - ns.get_width() - 25
            surface.blit(bg, (nx - 8, ny - 3))
            surface.blit(ns, (nx, ny))

    def _draw_message(self, surface):
        if self.message_timer <= 0:
            return
        alpha = min(255, self.message_timer * 5)
        ms = self.font_medium.render(self.message, True, self.message_color)
        bg = pygame.Surface((ms.get_width() + 30, ms.get_height() + 16), pygame.SRCALPHA)
        bg.fill((10, 15, 30, min(200, alpha)))
        x = SCREEN_WIDTH // 2 - ms.get_width() // 2
        y = SCREEN_HEIGHT - 180
        surface.blit(bg, (x - 15, y - 8))
        surface.blit(ms, (x, y))

    def _draw_cargo_popup(self, surface):
        if self.cargo_popup_timer <= 0:
            return
        alpha = min(230, self.cargo_popup_timer * 3)
        lines = self.cargo_popup_text.split('\n')
        rendered = []
        max_w = 0
        for line in lines:
            s = self.font_medium.render(line, True, WHITE)
            rendered.append(s)
            max_w = max(max_w, s.get_width())

        pw = max_w + 40
        ph = len(rendered) * 28 + 30
        px = SCREEN_WIDTH // 2 - pw // 2
        py = SCREEN_HEIGHT // 2 - 150

        bg = pygame.Surface((pw, ph), pygame.SRCALPHA)
        bg.fill((20, 40, 80, min(220, alpha)))
        surface.blit(bg, (px, py))
        pygame.draw.rect(surface, GOLD, (px, py, pw, ph), 2, border_radius=5)

        header = self.font_small.render("NOVIY GRUZ", True, GOLD)
        surface.blit(header, (px + pw // 2 - header.get_width() // 2, py + 5))

        for i, s in enumerate(rendered):
            surface.blit(s, (px + 20, py + 28 + i * 28))

    def _draw_controls_hint(self, surface):
        panel = pygame.Surface((SCREEN_WIDTH, 30), pygame.SRCALPHA)
        panel.fill((10, 15, 30, 180))
        surface.blit(panel, (0, SCREEN_HEIGHT - 30))
        hints = "Arrows: Gas | SPACE: Brake | C: Cooling | H: Horn | E: Station | T: Tow | F5: Save"
        self._draw_text(surface, hints, 15, SCREEN_HEIGHT - 25, self.font_tiny, (120, 130, 150))

    # ═══ МЕНЮ СТАНЦИИ ═══

    def draw_station_menu(self, surface, train, station, cargo_manager):
        if not self.show_station_menu:
            return

        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 100))
        surface.blit(overlay, (0, 0))

        menu_w, menu_h = 680, 500
        mx = SCREEN_WIDTH // 2 - menu_w // 2
        my = SCREEN_HEIGHT // 2 - menu_h // 2

        bg = pygame.Surface((menu_w, menu_h), pygame.SRCALPHA)
        bg.fill((15, 20, 40, 240))
        surface.blit(bg, (mx, my))
        pygame.draw.rect(surface, (70, 90, 150), (mx, my, menu_w, menu_h), 2, border_radius=5)

        # Header
        hh = 55
        hbg = pygame.Surface((menu_w, hh), pygame.SRCALPHA)
        hbg.fill((25, 35, 70, 255))
        surface.blit(hbg, (mx, my))

        num = station.get_display_number()
        self._draw_text(surface, f"[{num}] {station.name}", mx + 20, my + 8, self.font_large, GOLD)
        self._draw_text(surface, station.description, mx + 20, my + 35, self.font_small, LIGHT_GRAY)
        ms = self.font_large.render(f"${train.money}", True, GOLD)
        surface.blit(ms, (mx + menu_w - ms.get_width() - 20, my + 10))

        # Tabs
        tabs = [('main', 'Services'), ('upgrades', 'Upgrades'), ('cargo', 'Cargo'), ('save', 'Save')]
        tw = menu_w // len(tabs)
        for i, (key, name) in enumerate(tabs):
            ttx = mx + i * tw
            tty = my + hh
            tc = (40, 60, 120) if self.station_menu_tab == key else (25, 35, 60)
            txc = WHITE if self.station_menu_tab == key else GRAY
            pygame.draw.rect(surface, tc, (ttx, tty, tw, 32))
            pygame.draw.rect(surface, (60, 80, 130), (ttx, tty, tw, 32), 1)
            ts = self.font_medium.render(name, True, txc)
            surface.blit(ts, (ttx + tw // 2 - ts.get_width() // 2, tty + 7))

        cy = my + hh + 40

        if self.station_menu_tab == 'main':
            self._draw_services_tab(surface, mx, cy, menu_w, train, station)
        elif self.station_menu_tab == 'upgrades':
            self._draw_upgrades_tab(surface, mx, cy, menu_w, train, station)
        elif self.station_menu_tab == 'cargo':
            self._draw_cargo_tab(surface, mx, cy, menu_w, train, station, cargo_manager)
        elif self.station_menu_tab == 'save':
            self._draw_save_tab(surface, mx, cy, menu_w, train)

        self._draw_text(surface, "TAB - tab | ESC/E - close",
                       mx + menu_w // 2 - 100, my + menu_h - 28, self.font_small, (100, 110, 140))

    def _draw_services_tab(self, surface, mx, y, w, train, station):
        services = [
            {'key': '1', 'name': 'Refuel (+25)', 'price': f"{station.fuel_price}$",
             'info': f"Fuel: {train.fuel:.0f}/{train.max_fuel:.0f}",
             'color': GREEN, 'ratio': train.fuel / train.max_fuel},
            {'key': '2', 'name': 'Coolant (+25)', 'price': f"{station.coolant_price}$",
             'info': f"OZH: {train.coolant:.0f}/{train.max_coolant:.0f}",
             'color': CYAN, 'ratio': train.coolant / train.max_coolant},
            {'key': '3', 'name': 'Full refuel',
             'price': f"~{max(1, int((train.max_fuel - train.fuel) * station.fuel_price / 100))}$",
             'info': '', 'color': GREEN, 'ratio': None},
            {'key': '4', 'name': 'Full coolant',
             'price': f"~{max(1, int((train.max_coolant - train.coolant) * station.coolant_price / 100))}$",
             'info': '', 'color': CYAN, 'ratio': None},
        ]

        for i, svc in enumerate(services):
            sy = y + i * 55
            rbg = pygame.Surface((w - 40, 48), pygame.SRCALPHA)
            rbg.fill((25, 30, 50, 150))
            surface.blit(rbg, (mx + 20, sy))

            pygame.draw.rect(surface, svc['color'], (mx + 25, sy + 8, 30, 30), border_radius=5)
            ks = self.font_medium.render(svc['key'], True, BLACK)
            surface.blit(ks, (mx + 33, sy + 12))

            self._draw_text(surface, svc['name'], mx + 65, sy + 5, self.font_medium, WHITE)
            self._draw_text(surface, svc['price'], mx + 65, sy + 25, self.font_small, YELLOW)

            if svc['ratio'] is not None:
                self._draw_gauge_bar(surface, mx + 380, sy + 13, 200, 18,
                                   svc['ratio'], svc['color'], svc['info'])

    def _draw_upgrades_tab(self, surface, mx, y, w, train, station):
        if not station.has_upgrades:
            self._draw_text(surface, "No workshop here!", mx + w // 2 - 80, y + 50, self.font_medium, RED)
            return

        keys_list = list(UPGRADES.keys())
        for i, key in enumerate(keys_list):
            info = UPGRADES[key]
            lvl = train.upgrades[key]
            ml = info['levels']
            sy = y + i * 48

            rbg = pygame.Surface((w - 40, 42), pygame.SRCALPHA)
            rbg.fill((25, 30, 50, 150))
            surface.blit(rbg, (mx + 20, sy))

            if lvl < ml:
                price = int(info['base_price'] * (info['price_mult'] ** lvl))
                can = train.money >= price
                bc = GREEN if can else RED
                pt = f"{price}$"
            else:
                bc = GOLD
                pt = "MAX"

            pygame.draw.rect(surface, bc, (mx + 25, sy + 6, 30, 30), border_radius=5)
            ks = self.font_medium.render(str(i + 1), True, BLACK)
            surface.blit(ks, (mx + 33, sy + 10))

            self._draw_text(surface, info['name'], mx + 65, sy + 3, self.font_medium, WHITE)
            stars = "*" * lvl + "." * (ml - lvl)
            self._draw_text(surface, stars, mx + 65, sy + 22, self.font_small, GOLD)
            self._draw_text(surface, info['description'], mx + 280, sy + 5, self.font_small, LIGHT_GRAY)
            self._draw_text(surface, pt, mx + 280, sy + 22, self.font_small, GREEN if lvl < ml else GOLD)

    def _draw_cargo_tab(self, surface, mx, y, w, train, station, cargo_manager):
        self._draw_text(surface, "Available cargo (press number):", mx + 20, y, self.font_medium, YELLOW)

        available = cargo_manager.available_cargos.get(station.loop_index, [])
        for i, cargo in enumerate(available[:8]):
            cy = y + 28 + i * 26
            pygame.draw.rect(surface, cargo.cargo_type['color'], (mx + 25, cy + 2, 10, 10))

            self._draw_text(surface, f"[{i + 1}]", mx + 40, cy, self.font_small, ORANGE)
            self._draw_text(surface, cargo.get_name(), mx + 70, cy, self.font_small, WHITE)
            self._draw_text(surface, f"-> {cargo.dest_name} [st.{cargo.dest_index + 1}]",
                          mx + 220, cy, self.font_small, GOLD)
            self._draw_text(surface, f"+{cargo.reward}$ ({cargo.total_weight:.1f}t)",
                          mx + w - 140, cy, self.font_small, GREEN)

        if not available:
            self._draw_text(surface, "No cargo available", mx + 40, y + 28, self.font_small, GRAY)

        sep_y = y + 245
        pygame.draw.line(surface, (50, 60, 90), (mx + 20, sep_y), (mx + w - 20, sep_y), 1)

        self._draw_text(surface,
                       f"Your cargo [{len(cargo_manager.carried_cargos)}/{cargo_manager.max_cargo_slots}]:",
                       mx + 20, sep_y + 10, self.font_medium, CYAN)

        can_deliver = False
        for i, cargo in enumerate(cargo_manager.carried_cargos):
            cy = sep_y + 38 + i * 26
            is_dest = cargo.dest_index == station.loop_index
            mc = GREEN if is_dest else cargo.cargo_type['color']
            pygame.draw.rect(surface, mc, (mx + 25, cy + 2, 10, 10))
            self._draw_text(surface, cargo.get_name(), mx + 40, cy, self.font_small, WHITE)

            if is_dest:
                self._draw_text(surface, "DELIVER!", mx + 200, cy, self.font_medium, GREEN)
                can_deliver = True
            else:
                self._draw_text(surface, f"-> {cargo.dest_name} [st.{cargo.dest_index + 1}] +{cargo.reward}$",
                              mx + 200, cy, self.font_small, GOLD)

        if not cargo_manager.carried_cargos:
            self._draw_text(surface, "Empty - take cargo!", mx + 40, sep_y + 38, self.font_small, GRAY)

        if can_deliver:
            dy = sep_y + 110
            pygame.draw.rect(surface, GREEN, (mx + w // 2 - 80, dy, 160, 30), border_radius=5)
            self._draw_text(surface, "[D] Deliver!", mx + w // 2 - 40, dy + 6, self.font_medium, BLACK)

    def _draw_save_tab(self, surface, mx, y, w, train):
        self._draw_text(surface, "Save & Load", mx + 20, y, self.font_medium, YELLOW)
        self._draw_text(surface, "[F5] Save game", mx + 40, y + 40, self.font_medium, GREEN)
        self._draw_text(surface, "[F9] Load game", mx + 40, y + 70, self.font_medium, CYAN)
        self._draw_text(surface, "Save only at stations.", mx + 40, y + 120, self.font_small, LIGHT_GRAY)
        self._draw_text(surface, f"Money: {train.money}$", mx + 40, y + 160, self.font_small, GOLD)
        self._draw_text(surface, f"Deliveries: {train.deliveries_done}", mx + 40, y + 180, self.font_small, GREEN)
        self._draw_text(surface, f"Earned: {train.total_earned}$", mx + 40, y + 200, self.font_small, CYAN)
        self._draw_text(surface, f"Distance: {train.distance_traveled / 100:.1f} km",
                       mx + 40, y + 220, self.font_small, LIGHT_GRAY)

    def _draw_icon_text(self, surface, x, y, icon, ic, text, font, tc):
        is_ = self.font_small.render(icon, True, ic)
        surface.blit(is_, (x, y + 2))
        ts = font.render(text, True, tc)
        surface.blit(ts, (x + is_.get_width() + 5, y))

    def _draw_text(self, surface, text, x, y, font, color):
        if font:
            surface.blit(font.render(str(text), True, color), (x, y))