"""Станции и кольцевой маршрут."""
import math
import random
import pygame

from config import *
import localization as L
import resources as R


BIOME_ACCENT = {
    'forest': (86, 178, 104),
    'desert': (226, 172, 84),
    'winter': (134, 196, 246),
    'swamp': (128, 158, 96),
    'mountains': (176, 182, 196),
}

# каждый стиль рисуется кодом — станции реально выглядят по-разному;
# на каждый биом — два разных дизайна (чётная/нечётная станция биома)
STYLE_FOR_BIOME = {
    'forest': ('classic', 'depot'),
    'desert': ('pavilion', 'modern'),
    'winter': ('lodge', 'classic'),
    'swamp': ('depot', 'classic'),
    'mountains': ('modern', 'lodge'),
}

PLATFORM_W = int(61 * PIXELS_PER_METER)      # платформа ~61 м
PLATFORM_H = 34                              # высота платформы, px


class Station:
    def __init__(self, world_x, loop_index, station_def):
        self.x = world_x
        self.loop_index = loop_index
        self.defn = station_def
        self.biome = station_def['biome']
        self.has_upgrades = station_def['has_upgrades']
        self.fuel_price = station_def['fuel_price']
        self.coolant_price = station_def['coolant_price']
        self.tow_price = station_def['tow_price']
        pair = STYLE_FOR_BIOME.get(self.biome, ('classic', 'depot'))
        self.style = pair[loop_index % 2]
        self.width = PLATFORM_W
        self.height = 320

    @property
    def name(self):
        # имя берётся из словаря на момент вызова — переключение языка работает на лету
        return L.pick(self.defn['name'])

    @property
    def description(self):
        return L.pick(self.defn['description'])

    def get_display_number(self):
        return self.loop_index + 1

    def is_train_at_station(self, train_x):
        return abs(train_x - self.x) < STATION_STOP_RADIUS

    # ────────────────────────────────────────────
    #  общие помощники отрисовки
    # ────────────────────────────────────────────
    def _arch_window(self, surface, x, y, w, h, col, frame):
        """Окно с полукруглым верхом."""
        pygame.draw.rect(surface, col, (x, y + w // 2, w, h - w // 2))
        pygame.draw.ellipse(surface, col, (x, y, w, w))
        pygame.draw.rect(surface, frame, (x, y + w // 2, w, h - w // 2), 1,
                         border_radius=1)
        pygame.draw.ellipse(surface, frame, (x, y, w, w), 1)

    def _windows_grid(self, surface, x, y, cols, rows, w, h, gx, gy,
                      night, seed, warm=(255, 206, 138)):
        """Сетка окон; часть светится ночью. Возвращает точки свечения."""
        rng = random.Random(seed)
        pts = []
        lit_chance = 0.62 if night > 0.2 else 0.10
        for r in range(rows):
            for c in range(cols):
                wx = x + c * (w + gx)
                wy = y + r * (h + gy)
                lit = rng.random() < lit_chance
                col = warm if lit else (40, 48, 64)
                pygame.draw.rect(surface, col, (wx, wy, w, h), border_radius=2)
                pygame.draw.rect(surface, R.shade(col, 1.3), (wx, wy, w, max(1, h // 3)),
                                 border_radius=2)
                pygame.draw.rect(surface, (52, 58, 72), (wx, wy, w, h), 1,
                                 border_radius=2)
                if lit and night > 0.12:
                    pts.append((wx + w / 2, wy + h / 2, int(w * 3.2)))
        return pts

    def _clock(self, surface, cx, cy, r, time_ratio):
        """Часы вокзала: сутки = 1 оборот минутной стрелки."""
        pygame.draw.circle(surface, (234, 236, 242), (cx, cy), r)
        pygame.draw.circle(surface, (44, 50, 62), (cx, cy), r, max(2, r // 5))
        for rr, turns, wd, col in ((r * 0.80, 1, 2, (66, 72, 86)),
                                   (r * 0.52, 12, 3, (32, 36, 46))):
            a = -math.pi / 2 + math.tau * ((time_ratio * turns) % 1.0)
            pygame.draw.line(surface, col, (cx, cy),
                             (cx + math.cos(a) * rr, cy + math.sin(a) * rr), wd)
        pygame.draw.circle(surface, (32, 36, 46), (cx, cy), 2)

    def _building_shadow(self, surface, bcx, base, w):
        sh = pygame.Surface((int(w), 18), pygame.SRCALPHA)
        pygame.draw.ellipse(sh, (0, 0, 0, 60), (0, 0, int(w), 18))
        surface.blit(sh, (bcx - w / 2, base - 9))

    # ────────────────────────────────────────────
    #  стили зданий (кодом, без спрайтов)
    # ────────────────────────────────────────────
    def _building_classic(self, surface, bcx, base, night, lights, time_ratio):
        """Краснокирпичный вокзал с часовой башней."""
        rng = random.Random(101 + self.loop_index)
        w, h = 344, 236
        body = (150, 82, 64)
        x0, y0 = bcx - w // 2, base - h
        pygame.draw.rect(surface, body, (x0, y0, w, h))
        # кирпичная кладка
        for ry in range(y0 + 12, base - 18, 12):
            off = 14 if (ry // 12) % 2 else 0
            for rx in range(x0 - off, x0 + w, 28):
                pygame.draw.line(surface, R.shade(body, 0.86), (rx, ry),
                                 (min(rx + 28, x0 + w), ry), 1)
        # цоколь и карниз
        pygame.draw.rect(surface, (98, 58, 48), (x0, base - 20, w, 20))
        pygame.draw.rect(surface, (222, 214, 198), (x0 - 8, y0, w + 16, 13),
                         border_radius=2)
        pygame.draw.rect(surface, (172, 164, 152), (x0 - 8, y0 + 13, w + 16, 4))
        # крыша
        roof_y = y0 - 26
        pygame.draw.polygon(surface, (54, 58, 70), [
            (x0 - 16, roof_y + 26), (x0 + w + 16, roof_y + 26),
            (x0 + w - 6, roof_y), (x0 + 6, roof_y)])
        pygame.draw.rect(surface, (66, 70, 82), (x0 + 6, roof_y, w - 12, 4))
        # окна с арками + дверь
        pts = []
        for i in range(4):
            wx = x0 + 34 + i * 62
            if abs(wx + 14 - bcx) < 44:
                continue
            self._arch_window(surface, wx, y0 + 46, 26, 42, (58, 66, 84),
                              (216, 208, 192))
            if rng.random() < (0.7 if night > 0.2 else 0.15):
                pygame.draw.rect(surface, (255, 208, 140), (wx + 3, y0 + 56, 20, 30))
                pts.append((wx + 14, y0 + 66, 74))
        self._arch_window(surface, bcx - 24, base - 82, 48, 62, (74, 56, 46),
                          (216, 208, 192))
        pygame.draw.rect(surface, (74, 56, 46), (bcx - 24, base - 82, 48, 62), 2,
                         border_radius=20)
        pygame.draw.line(surface, (216, 208, 192), (bcx, base - 82),
                         (bcx, base - 20), 2)
        # часовая башня
        tw = 58
        tx = bcx - tw // 2
        t_top = y0 - 118
        pygame.draw.rect(surface, body, (tx, t_top + 26, tw, y0 - t_top))
        for ry in range(t_top + 30, y0, 12):
            pygame.draw.line(surface, R.shade(body, 0.86), (tx, ry), (tx + tw, ry), 1)
        pygame.draw.rect(surface, (222, 214, 198), (tx - 6, y0 - 14, tw + 12, 8))
        self._clock(surface, bcx, t_top + 50, 17, time_ratio)
        # шатёр башни
        pygame.draw.polygon(surface, (48, 52, 64), [
            (tx - 10, t_top + 28), (tx + tw + 10, t_top + 28),
            (bcx + 2, t_top - 22), (bcx - 2, t_top - 22)])
        pygame.draw.rect(surface, (226, 178, 96), (bcx - 2, t_top - 30, 4, 10),
                         border_radius=2)
        self._building_shadow(surface, bcx, base, w + 30)
        return pts

    def _building_pavilion(self, surface, bcx, base, night, lights):
        """Пустынный павильон: адобе, купол, навесы-маркизы."""
        rng = random.Random(211 + self.loop_index)
        w, h = 330, 190
        body = (216, 178, 128)
        x0, y0 = bcx - w // 2, base - h
        pygame.draw.rect(surface, body, (x0, y0, w, h))
        pygame.draw.rect(surface, R.shade(body, 0.9), (x0, y0, w // 2, h))
        # парапет с деревянными балками
        pygame.draw.rect(surface, (190, 148, 104), (x0 - 6, y0 - 14, w + 12, 18),
                         border_radius=3)
        for i in range(int(w / 34)):
            bx = x0 + 12 + i * 34
            pygame.draw.rect(surface, (122, 88, 56), (bx, y0 - 22, 8, 10),
                             border_radius=2)
        # купол на барабане
        dx, dw, dh = bcx - 84, 128, 54
        pygame.draw.rect(surface, (198, 158, 112), (dx - 34, y0 - 52, 68, 44))
        pygame.draw.ellipse(surface, (188, 96, 74), (dx - dw // 2, y0 - 94, dw, dh))
        pygame.draw.ellipse(surface, R.shade((188, 96, 74), 1.2),
                            (dx - dw // 2 + 8, y0 - 94, dw // 2 + 8, dh // 2))
        pygame.draw.rect(surface, (226, 178, 96), (dx - 2, y0 - 104, 4, 12),
                         border_radius=2)
        pygame.draw.circle(surface, (255, 216, 140), (dx, y0 - 106), 4)
        # арка входа
        ax = bcx + 66
        pygame.draw.rect(surface, (96, 66, 46), (ax - 30, base - 78, 60, 78))
        pygame.draw.ellipse(surface, (58, 44, 34), (ax - 30, base - 100, 60, 52))
        pygame.draw.rect(surface, (198, 158, 112), (ax - 34, base - 100, 68, 8))
        # окна-решётки
        pts = []
        for i in range(3):
            wx = x0 + 26 + i * 44
            if wx > ax - 60:
                break
            pygame.draw.rect(surface, (58, 66, 84), (wx, y0 + 40, 26, 26))
            pygame.draw.line(surface, (198, 158, 112), (wx, y0 + 52),
                             (wx + 26, y0 + 52), 1)
            pygame.draw.line(surface, (198, 158, 112), (wx + 13, y0 + 40),
                             (wx + 13, y0 + 66), 1)
            if rng.random() < (0.65 if night > 0.2 else 0.1):
                pygame.draw.rect(surface, (255, 202, 130), (wx + 2, y0 + 42, 22, 22))
                pts.append((wx + 13, y0 + 52, 66))
        # полосатая маркиза
        aw_x, aw_y, aw_w = bcx + 30, base - 74, 120
        for k in range(int(aw_w / 15)):
            col = (206, 92, 74) if k % 2 == 0 else (232, 220, 198)
            pygame.draw.rect(surface, col, (aw_x + k * 15, aw_y, 15, 8))
            pygame.draw.rect(surface, R.shade(col, 0.8), (aw_x + k * 15, aw_y + 8, 15, 8))
        self._building_shadow(surface, bcx, base, w + 20)
        return pts

    def _building_lodge(self, surface, bcx, base, night, lights):
        """Зимний бревенчатый домик с крутой заснеженной крышей."""
        rng = random.Random(311 + self.loop_index)
        w, h = 316, 180
        body = (118, 84, 56)
        x0, y0 = bcx - w // 2, base - h
        pygame.draw.rect(surface, body, (x0, y0, w, h))
        for ry in range(y0 + 10, base, 14):
            pygame.draw.line(surface, R.shade(body, 0.84), (x0, ry), (x0 + w, ry), 2)
            pygame.draw.line(surface, R.shade(body, 1.14), (x0, ry - 5), (x0 + w, ry - 5), 1)
        # крутая двускатная крыша со снегом
        ridge = y0 - 84
        pygame.draw.polygon(surface, (88, 62, 44), [
            (x0 - 22, y0 + 2), (x0 + w + 22, y0 + 2), (bcx, ridge)])
        pygame.draw.polygon(surface, (224, 230, 244), [
            (x0 - 22, y0), (x0 + w + 22, y0), (bcx + 2, ridge),
            (bcx - 2, ridge)])
        pygame.draw.polygon(surface, (246, 250, 255), [
            (x0 - 22, y0), (bcx - 6, ridge + 44), (bcx, ridge),
            (bcx - 2, ridge), (bcx + 2, ridge), (x0 - 2, y0 - 2)])
        # труба
        chx = bcx + 66
        pygame.draw.rect(surface, (128, 124, 118), (chx, ridge + 6, 22, 52))
        pygame.draw.rect(surface, (96, 92, 88), (chx - 3, ridge + 2, 28, 8))
        pygame.draw.rect(surface, (206, 210, 220), (chx - 3, ridge - 2, 28, 6))
        # фронтоны
        pygame.draw.polygon(surface, R.shade(body, 1.08), [
            (bcx - 40, ridge + 82), (bcx + 40, ridge + 82), (bcx, ridge)])
        # большие тёплые окна
        pts = []
        for wx in (x0 + 28, x0 + w - 88):
            pygame.draw.rect(surface, (214, 168, 96), (wx, y0 + 44, 58, 40))
            pygame.draw.rect(surface, (72, 52, 36), (wx, y0 + 44, 58, 40), 3)
            pygame.draw.line(surface, (72, 52, 36), (wx + 29, y0 + 44),
                             (wx + 29, y0 + 84), 2)
            pts.append((wx + 29, y0 + 62, 92))
        # дверь
        pygame.draw.rect(surface, (84, 60, 40), (bcx - 18, base - 56, 36, 56),
                         border_radius=4)
        pygame.draw.rect(surface, (52, 38, 26), (bcx - 18, base - 56, 36, 56), 2,
                         border_radius=4)
        pygame.draw.circle(surface, (226, 178, 96), (bcx + 10, base - 30), 2)
        # сосульки
        for i in range(int(w / 18)):
            ix = x0 - 18 + i * 18
            ln = 6 + (i * 13) % 10
            pygame.draw.polygon(surface, (226, 236, 250), [
                (ix, y0 + 4), (ix + 6, y0 + 4), (ix + 3, y0 + 4 + ln)])
        self._building_shadow(surface, bcx, base, w + 30)
        return pts

    def _building_depot(self, surface, bcx, base, night, lights):
        """Болотный товарный дебаркадер: доски, широкая крыша, ворота."""
        rng = random.Random(411 + self.loop_index)
        w, h = 356, 150
        body = (110, 96, 72)
        x0, y0 = bcx - w // 2, base - h
        pygame.draw.rect(surface, body, (x0, y0, w, h))
        for ry in range(y0 + 8, base, 16):
            pygame.draw.line(surface, R.shade(body, 0.82), (x0, ry), (x0 + w, ry), 2)
            pygame.draw.rect(surface, R.shade(body, 0.9), (x0 + (ry // 16 % 2) * 40,
                             ry - 16, 3, 16))
        # широкая пологая крыша с мхом
        ry0 = y0 - 34
        pygame.draw.rect(surface, (86, 92, 74), (x0 - 26, ry0, w + 52, 18),
                         border_radius=3)
        pygame.draw.rect(surface, (98, 108, 84), (x0 - 26, ry0, w + 52, 7),
                         border_radius=3)
        pygame.draw.rect(surface, (64, 68, 56), (x0 - 26, ry0 + 18, w + 52, 5))
        # стропила
        for i in range(int((w + 40) / 30)):
            rx = x0 - 20 + i * 30
            pygame.draw.rect(surface, (62, 68, 52), (rx, ry0 + 23, 7, 9))
        # большие ворота с раскосами
        gx, gw, gh = bcx - 56, 104, 104
        pygame.draw.rect(surface, (88, 76, 56), (gx, base - gh, gw, gh))
        pygame.draw.rect(surface, (64, 56, 42), (gx, base - gh, gw, gh), 3)
        pygame.draw.line(surface, (64, 56, 42), (gx + 4, base - gh + 4),
                         (gx + gw - 4, base - 4), 4)
        pygame.draw.line(surface, (64, 56, 42), (gx + gw - 4, base - gh + 4),
                         (gx + 4, base - 4), 4)
        # маленькие окна-иллюминаторы
        pts = []
        for i in range(2):
            wx = x0 + 16 + i * 44
            pygame.draw.circle(surface, (58, 66, 84), (wx + 11, y0 + 34), 11)
            pygame.draw.circle(surface, (72, 80, 92), (wx + 11, y0 + 34), 11, 2)
            if rng.random() < (0.7 if night > 0.2 else 0.12):
                pygame.draw.circle(surface, (255, 198, 126), (wx + 11, y0 + 34), 9)
                pts.append((wx + 11, y0 + 34, 60))
        # фонарь на кронштейне
        lx = x0 + w - 14
        pygame.draw.line(surface, (54, 58, 48), (lx, ry0 + 23), (lx, ry0 + 44), 3)
        pygame.draw.circle(surface, (255, 214, 150) if night > 0.12 else (204, 202, 192),
                           (lx, ry0 + 48), 5)
        if night > 0.12:
            pts.append((lx, ry0 + 48, 84))
        self._building_shadow(surface, bcx, base, w + 40)
        return pts

    def _building_modern(self, surface, bcx, base, night, lights):
        """Горно-альпийский модерн: бетон, стекло, консольная крыша."""
        rng = random.Random(511 + self.loop_index)
        w, h = 336, 208
        x0, y0 = bcx - w // 2, base - h
        # стеклянный зал
        glass = (154, 192, 212)
        pygame.draw.rect(surface, glass, (x0, y0, w, h - 44))
        pts = []
        for r in range(3):
            for c in range(6):
                px = x0 + c * (w // 6)
                py = y0 + r * ((h - 44) // 3)
                if rng.random() < 0.4:
                    pygame.draw.rect(surface, (176, 208, 226), (px + 2, py + 2,
                                     w // 6 - 4, (h - 44) // 3 - 4))
                elif night > 0.2 and rng.random() < 0.5:
                    pygame.draw.rect(surface, (240, 206, 140), (px + 2, py + 2,
                                     w // 6 - 4, (h - 44) // 3 - 4))
                    pts.append((px + w // 12, py + (h - 44) // 6, 72))
        # переплёт
        for c in range(7):
            mx = x0 + c * (w // 6) - 2
            pygame.draw.rect(surface, (70, 78, 92), (mx, y0, 5, h - 44))
        for r in range(4):
            my = y0 + r * ((h - 44) // 3) - 2
            pygame.draw.rect(surface, (70, 78, 92), (x0, my, w, 5))
        # диагональные блики
        for i in range(3):
            sx = x0 + 30 + i * 110
            pygame.draw.line(surface, (196, 224, 238), (sx, y0 + 8),
                             (sx + 60, y0 + h - 60), 5)
        # бетонный цоколь
        pygame.draw.rect(surface, (156, 158, 162), (x0, base - 44, w, 44))
        for ry in range(base - 40, base, 9):
            pygame.draw.line(surface, R.shade((156, 158, 162), 0.9), (x0, ry),
                             (x0 + w, ry), 1)
        pygame.draw.rect(surface, (90, 66, 56), (bcx - 26, base - 56, 52, 56),
                         border_radius=2)
        # консольная крыша с красной полосой
        pygame.draw.rect(surface, (58, 64, 76), (x0 - 20, y0 - 22, w + 40, 16),
                         border_radius=3)
        pygame.draw.rect(surface, (196, 84, 70), (x0 - 20, y0 - 6, w + 40, 7))
        # вертикальные ламели
        for i in range(5):
            fx = x0 - 12 + i * (w + 24) // 4
            pygame.draw.rect(surface, (96, 104, 118), (fx, y0 - 22, 7, 30),
                             border_radius=2)
        self._building_shadow(surface, bcx, base, w + 26)
        return pts

    # ────────────────────────────────────────────
    #  задний план станции
    # ────────────────────────────────────────────
    def draw_back(self, surface, camera_x, time_ratio, lights=None, night=0.0):
        screen_x = self.x - camera_x
        if screen_x < -900 or screen_x > SCREEN_WIDTH + 900:
            return

        accent = BIOME_ACCENT.get(self.biome, (120, 150, 200))
        cx = int(screen_x)
        base = RAIL_Y - 12
        bcx = cx - 330                       # здание смещено влево от центра

        pts = []
        if self.style == 'classic':
            pts = self._building_classic(surface, bcx, base, night, lights, time_ratio)
        elif self.style == 'pavilion':
            pts = self._building_pavilion(surface, bcx, base, night, lights)
        elif self.style == 'lodge':
            pts = self._building_lodge(surface, bcx, base, night, lights)
        elif self.style == 'depot':
            pts = self._building_depot(surface, bcx, base, night, lights)
        else:
            pts = self._building_modern(surface, bcx, base, night, lights)

        for lx, ly, lr in pts:
            if lights is not None:
                lights.append((lx, ly, lr, (255, 206, 138), 0.5 * night))

        # ── навес над дальним краем ────────────────
        can_w = PLATFORM_W - 40
        can_x = cx - can_w // 2
        can_y = RAIL_Y - 168
        post_col = (58, 64, 78)
        for post_x in (can_x + 22, cx + can_w // 2 - 120, cx - 120):
            pygame.draw.rect(surface, post_col, (post_x, can_y + 12, 9, RAIL_Y - can_y - 14))
            pygame.draw.rect(surface, (44, 50, 62), (post_x - 5, RAIL_Y - 14, 19, 9),
                             border_radius=2)
            pygame.draw.rect(surface, R.shade(post_col, 1.25), (post_x, can_y + 12, 3,
                             RAIL_Y - can_y - 14))
        # крыша навеса с рёбрами
        pygame.draw.rect(surface, (66, 74, 92), (can_x, can_y, can_w, 14),
                         border_radius=4)
        pygame.draw.rect(surface, (92, 102, 124), (can_x, can_y, can_w, 5),
                         border_radius=3)
        for rx in range(can_x + 8, can_x + can_w - 4, 46):
            pygame.draw.line(surface, (52, 58, 74), (rx, can_y + 14),
                             (rx + 10, can_y + 20), 3)
        pygame.draw.rect(surface, accent, (can_x, can_y + 14, can_w, 5))
        pygame.draw.rect(surface, (52, 58, 72), (can_x, can_y + 19, can_w, 4))
        # фонарики под навесом
        for lx in range(can_x + 110, can_x + can_w - 60, 260):
            pygame.draw.rect(surface, (52, 56, 66), (lx - 8, can_y + 23, 16, 4),
                             border_radius=2)
            warm = (255, 222, 160) if night > 0.12 else (206, 204, 194)
            pygame.draw.circle(surface, warm, (lx, can_y + 29), 5)
            if lights is not None and night > 0.06:
                lights.append((lx, can_y + 29, 96, (255, 214, 150), 0.6 * night))
        # часы под навесом
        self._clock(surface, can_x + can_w - 64, can_y + 40, 15, time_ratio)

        # ── вывеска с названием ────────────────────
        name = self.name
        f_name = R.font(17, 'bold', 'display')
        f_num = R.font(14, 'extrabold', 'display')
        tw = max(126, R.text_width(name, f_name) + 66)
        sign_x = cx - tw // 2 - 60
        sign_y = can_y - 34
        R.rounded_panel(surface, (sign_x, sign_y, tw, 30), (22, 30, 48), radius=8,
                        border=(88, 108, 152), alpha=242, shadow=False)
        pygame.draw.circle(surface, accent, (sign_x + 19, sign_y + 15), 10)
        pygame.draw.circle(surface, (240, 244, 252), (sign_x + 19, sign_y + 15), 10, 1)
        num_img = f_num.render(str(self.get_display_number()), True, (16, 20, 28))
        surface.blit(num_img, (sign_x + 19 - num_img.get_width() // 2,
                               sign_y + 15 - num_img.get_height() // 2))
        R.text(surface, name, sign_x + 34, sign_y + 6, f_name, (240, 244, 252))
        # держатели вывески
        pygame.draw.line(surface, (70, 78, 96), (sign_x + 8, sign_y + 30),
                         (sign_x + 8, can_y + 2), 2)
        pygame.draw.line(surface, (70, 78, 96), (sign_x + tw - 8, sign_y + 30),
                         (sign_x + tw - 8, can_y + 2), 2)

        # табличка «мастерская»
        if self.has_upgrades:
            w = 116
            wx = sign_x + tw // 2 - w // 2
            wy = sign_y - 26
            R.rounded_panel(surface, (wx, wy, w, 21), (26, 40, 33), radius=6,
                            border=(68, 130, 90), alpha=235, shadow=False)
            R.text(surface, L.t('st_upgrades'), wx + w // 2, wy + 3, R.font(11, 'semibold'),
                   (146, 226, 168), align='center')

    # ────────────────────────────────────────────
    #  платформа на переднем плане
    # ────────────────────────────────────────────
    def draw_front(self, surface, camera_x, lights=None, night=0.0):
        screen_x = self.x - camera_x
        if screen_x < -PLATFORM_W // 2 - 80 or screen_x > SCREEN_WIDTH + PLATFORM_W // 2 + 80:
            return
        cx = int(screen_x)
        plat_w = PLATFORM_W
        top = RAIL_Y + 2
        h = PLATFORM_H
        x0 = cx - plat_w // 2

        rng = random.Random(77 + self.loop_index)

        # тень под платформой
        pygame.draw.rect(surface, (26, 30, 38), (x0 + 6, top + h - 2, plat_w, 12),
                         border_radius=4)
        # настил из плит
        pygame.draw.rect(surface, (152, 150, 144), (x0, top, plat_w, h), border_radius=3)
        pygame.draw.rect(surface, (176, 174, 168), (x0, top, plat_w, 7), border_radius=3)
        pygame.draw.rect(surface, (108, 106, 102), (x0, top + h - 6, plat_w, 6),
                         border_radius=2)
        # стыки плит и ливнёвки
        for sx in range(x0 + 52, x0 + plat_w - 20, 118):
            pygame.draw.line(surface, (130, 128, 122), (sx, top + 9), (sx, top + h - 7), 1)
        for gx in (x0 + 190, x0 + plat_w - 260):
            pygame.draw.rect(surface, (96, 96, 96), (gx, top + 8, 34, 7))
            for k in range(5):
                pygame.draw.line(surface, (70, 70, 70), (gx + 4 + k * 7, top + 8),
                                 (gx + 4 + k * 7, top + 14), 1)

        # жёлтая тактильная полоса
        pygame.draw.rect(surface, (236, 198, 88), (x0 + 14, top + 8, plat_w - 28, 4))
        # сигнальная кромка: жёлто-чёрные диагонали
        edge_y = top + 13
        for ex in range(x0 + 12, x0 + plat_w - 12, 24):
            pygame.draw.polygon(surface, (232, 196, 84), [
                (ex, edge_y), (ex + 12, edge_y), (ex + 12 - 6, edge_y + 8),
                (ex - 6, edge_y + 8)])
            pygame.draw.polygon(surface, (40, 42, 46), [
                (ex + 12, edge_y), (ex + 24, edge_y), (ex + 18, edge_y + 8),
                (ex + 6, edge_y + 8)])
        pygame.draw.rect(surface, (188, 186, 180), (x0 + 12, edge_y, plat_w - 24, 2))

        # ступеньки по краям
        for side in (-1, 1):
            stx = cx + side * (plat_w // 2 + (0 if side > 0 else -26))
            for step_i in range(2):
                sy = top + 8 + step_i * 11
                pygame.draw.rect(surface, (128, 126, 120), (stx, sy, 26, 14),
                                 border_radius=2)
                pygame.draw.rect(surface, (156, 154, 148), (stx, sy, 26, 4))

        # фонари на платформе
        for side in (-1, 1):
            lx = cx + side * (plat_w // 2 - 34)
            pygame.draw.rect(surface, (58, 64, 78), (lx - 3, top - 112, 6, 112))
            pygame.draw.rect(surface, (74, 80, 96), (lx - 14, top - 118, 28, 6),
                             border_radius=2)
            pygame.draw.rect(surface, (66, 72, 88), (lx - 3, top - 114, 6, 10),
                             border_radius=2)
            lit = night > 0.12
            pygame.draw.ellipse(surface, (255, 226, 160) if lit else (208, 206, 196),
                                (lx - 10, top - 130, 20, 14))
            if lights is not None and night > 0.05:
                lights.append((lx, top - 120, 190, (255, 214, 150), 0.9 * night))
                pool = R.glow_surface(64, (255, 210, 140), int(40 * night))
                surface.blit(pool, (lx - 64, top - 24), special_flags=pygame.BLEND_RGB_ADD)

        # скамейки (низкие — не перекрывают поезд)
        for bx in (cx + 150, cx + 320):
            pygame.draw.rect(surface, (128, 92, 58), (bx, top - 13, 52, 6), border_radius=2)
            pygame.draw.rect(surface, (100, 72, 44), (bx + 17, top - 13, 18, 4))
            pygame.draw.rect(surface, (96, 68, 42), (bx + 4, top - 7, 4, 9))
            pygame.draw.rect(surface, (96, 68, 42), (bx + 44, top - 7, 4, 9))
        # ящики
        for dx, sz in ((-190, 18), (-170, 13), (250, 15)):
            col = (156, 120, 72)
            pygame.draw.rect(surface, col, (cx + dx, top - sz, sz, sz), border_radius=2)
            pygame.draw.rect(surface, R.shade(col, 0.75), (cx + dx, top - sz, sz, sz), 1,
                             border_radius=2)
            pygame.draw.line(surface, R.shade(col, 0.82), (cx + dx, top - sz / 2),
                             (cx + dx + sz, top - sz / 2), 1)
        # урна
        tx = cx - 290
        pygame.draw.rect(surface, (88, 96, 104), (tx, top - 20, 18, 20), border_radius=3)
        pygame.draw.rect(surface, (116, 124, 132), (tx - 2, top - 23, 22, 5),
                         border_radius=2)
        # стойка с расписанием
        bx = cx + 430
        pygame.draw.rect(surface, (62, 70, 86), (bx, top - 46, 5, 46))
        pygame.draw.rect(surface, (26, 32, 44), (bx - 22, top - 62, 50, 22),
                         border_radius=3)
        pygame.draw.rect(surface, (88, 108, 152), (bx - 22, top - 62, 50, 22), 1,
                         border_radius=3)
        for i in range(3):
            pygame.draw.line(surface, (110, 128, 156), (bx - 15, top - 56 + i * 6),
                             (bx + 20, top - 56 + i * 6), 2)


class LoopRoute:
    """Кольцевой маршрут — работает в обе стороны."""

    def __init__(self):
        self.station_defs = STATION_DEFINITIONS
        self.num_stations = len(self.station_defs)
        self.station_positions = [500 + i * STATION_SPACING for i in range(self.num_stations)]
        self.loop_length = self.station_positions[-1] + STATION_SPACING
        self._station_cache = {}

    # ── координаты ──────────────────────────────
    def get_loop_and_index(self, world_x):
        loop_num = int(world_x // self.loop_length)
        local_x = world_x - loop_num * self.loop_length
        return loop_num, local_x

    def wrap(self, world_x):
        return world_x % self.loop_length

    def station(self, loop, index):
        key = (loop, index)
        st = self._station_cache.get(key)
        if st is None:
            st = Station(loop * self.loop_length + self.station_positions[index],
                         index, self.station_defs[index])
            if len(self._station_cache) > 120:
                self._station_cache.clear()
            self._station_cache[key] = st
        return st

    def get_all_visible_stations(self, camera_x, screen_width=None, margin=520):
        if screen_width is None:
            screen_width = SCREEN_WIDTH
        left = camera_x - margin
        right = camera_x + screen_width + margin
        loop_start = int(left // self.loop_length) - 1
        loop_end = int(right // self.loop_length) + 1
        result = []
        for loop in range(loop_start, loop_end + 1):
            for i in range(self.num_stations):
                wx = loop * self.loop_length + self.station_positions[i]
                if left <= wx <= right:
                    result.append(self.station(loop, i))
        return result

    def get_nearest_station(self, world_x):
        loop_num, local_x = self.get_loop_and_index(world_x)
        best = None
        best_dist = float('inf')
        best_i = 0
        for lo in (-1, 0, 1):
            loop = loop_num + lo
            for i, sx in enumerate(self.station_positions):
                dist = abs(world_x - (loop * self.loop_length + sx))
                if dist < best_dist:
                    best_dist = dist
                    best_i = i
                    best_loop = loop
        best = self.station(best_loop, best_i)
        return best, best_dist

    def get_next_station_ahead(self, world_x, direction=1):
        loop_num, local_x = self.get_loop_and_index(world_x)
        if direction > 0:
            for i in range(self.num_stations):
                if self.station_positions[i] > local_x + 60:
                    return self.station(loop_num, i)
            return self.station(loop_num + 1, 0)
        else:
            for i in range(self.num_stations - 1, -1, -1):
                if self.station_positions[i] < local_x - 60:
                    return self.station(loop_num, i)
            return self.station(loop_num - 1, self.num_stations - 1)

    def distance_ahead(self, world_x, direction=1):
        st = self.get_next_station_ahead(world_x, direction)
        return abs(st.x - world_x)

    # ── биомы ───────────────────────────────────
    def biome_weights(self, world_x):
        """Возвращает список (biome, weight) — плавная смесь на границах."""
        _, local_x = self.get_loop_and_index(world_x)
        positions = self.station_positions
        n = self.num_stations
        # находим ближайшую станцию слева и справа по кругу
        for i in range(n):
            left_x = positions[i]
            right_x = positions[(i + 1) % n] if i < n - 1 else positions[0] + self.loop_length
            x = local_x if i < n - 1 else (local_x if local_x >= positions[-1] else local_x + self.loop_length)
            if left_x <= x <= right_x:
                span = right_x - left_x
                mid = (left_x + right_x) / 2.0
                half_band = BIOME_TRANSITION_ZONE / 2.0
                if abs(x - mid) <= half_band:
                    t = (x - (mid - half_band)) / (2 * half_band)
                    t = t * t * (3 - 2 * t)          # smoothstep
                    b1 = self.station_defs[i]['biome']
                    b2 = self.station_defs[(i + 1) % n]['biome']
                    if b1 == b2:
                        return [(b1, 1.0)]
                    return [(b1, 1.0 - t), (b2, t)]
                b = self.station_defs[i]['biome'] if x < mid else \
                    self.station_defs[(i + 1) % n]['biome']
                return [(b, 1.0)]
        return [(self.station_defs[0]['biome'], 1.0)]

    def get_biome_at(self, world_x):
        """Доминирующий биом — для игровой логики."""
        weights = self.biome_weights(world_x)
        return max(weights, key=lambda p: p[1])[0]

    def get_biome_blend(self, world_x):
        weights = self.biome_weights(world_x)
        if len(weights) == 1:
            return weights[0][0], weights[0][0], 0.0
        return weights[0][0], weights[1][0], weights[1][1]

    def get_biome_data(self, world_x):
        return BIOMES[self.get_biome_at(world_x)]

    def blend_color(self, world_x, key):
        """Цвет с учётом плавного перехода между биомами."""
        weights = self.biome_weights(world_x)
        r = g = b = 0.0
        for biome, w in weights:
            c = BIOMES[biome][key]
            r += c[0] * w
            g += c[1] * w
            b += c[2] * w
        return (int(r), int(g), int(b))

    def biome_name(self, world_x):
        return L.pick(BIOMES[self.get_biome_at(world_x)]['name'])
