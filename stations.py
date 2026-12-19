"""Станции и кольцевой маршрут."""
import math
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
        self.width = 210
        self.height = 150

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
        return abs(train_x - self.x) < 250

    # ────────────────────────────────────────────
    def _house_sprite(self):
        return {
            'forest': ('house1', 158),
            'desert': ('house2', 148),
            'winter': ('houseAlt1', 152),
            'swamp': ('houseSmall2', 116),
            'mountains': ('houseAlt2', 148),
        }.get(self.biome, ('house1', 158))

    # ── задний план станции ────────────────────
    def draw_back(self, surface, camera_x, time_ratio, lights=None, night=0.0):
        screen_x = self.x - camera_x
        if screen_x < -560 or screen_x > SCREEN_WIDTH + 560:
            return

        accent = BIOME_ACCENT.get(self.biome, (120, 150, 200))
        cx = int(screen_x)
        base = RAIL_Y - 12

        # здание
        spr_name, spr_h = self._house_sprite()
        bld = R.sprite(spr_name, spr_h)
        bx = cx - bld.get_width() // 2 - 168
        by = base - bld.get_height()
        sh = pygame.Surface((bld.get_width(), 18), pygame.SRCALPHA)
        pygame.draw.ellipse(sh, (0, 0, 0, 55), (0, 0, bld.get_width(), 18))
        surface.blit(sh, (bx, base - 8))
        surface.blit(bld, (bx, by))

        # окна светятся ночью
        if night > 0.1 and lights is not None:
            for i in range(2):
                wx = bx + bld.get_width() * (0.34 + i * 0.3)
                wy = by + bld.get_height() * 0.62
                lights.append((wx, wy, 96, (255, 208, 142), 0.75 * night))

        # навес над платформой
        can_y = RAIL_Y - 132
        can_w = 390
        can_x = cx - can_w // 2
        for post_x in (can_x + 26, can_x + can_w - 32):
            pygame.draw.rect(surface, (64, 70, 84), (post_x, can_y + 10, 7, 128))
            pygame.draw.rect(surface, (48, 54, 66), (post_x - 4, RAIL_Y - 12, 15, 8))
        pygame.draw.rect(surface, (84, 92, 108), (can_x, can_y, can_w, 10), border_radius=3)
        pygame.draw.rect(surface, (108, 118, 136), (can_x, can_y, can_w, 4), border_radius=2)
        pygame.draw.rect(surface, (56, 62, 76), (can_x, can_y + 10, can_w, 4))
        # фонарики под навесом
        for lx in (can_x + 90, can_x + can_w - 90):
            pygame.draw.rect(surface, (52, 56, 66), (lx - 7, can_y + 13, 14, 4), border_radius=2)
            warm = (255, 222, 160) if night > 0.12 else (206, 204, 194)
            pygame.draw.circle(surface, warm, (lx, can_y + 19), 4)
            if lights is not None and night > 0.06:
                lights.append((lx, can_y + 19, 80, (255, 214, 150), 0.6 * night))

        # вывеска
        name = self.name
        f_name = R.font(17, 'bold', 'display')
        f_num = R.font(14, 'extrabold', 'display')
        tw = max(126, R.text_width(name, f_name) + 66)
        sign_x = cx - tw // 2
        sign_y = by - 40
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
                         (sign_x + 8, by + 6), 2)
        pygame.draw.line(surface, (70, 78, 96), (sign_x + tw - 8, sign_y + 30),
                         (sign_x + tw - 8, by + 6), 2)

        # табличка «мастерская»
        if self.has_upgrades:
            w = 116
            wx = cx - w // 2
            wy = sign_y - 26
            R.rounded_panel(surface, (wx, wy, w, 21), (26, 40, 33), radius=6,
                            border=(68, 130, 90), alpha=235, shadow=False)
            R.text(surface, L.t('st_upgrades'), wx + w // 2, wy + 3, R.font(11, 'semibold'),
                   (146, 226, 168), align='center')

    # ── платформа на переднем плане ────────────
    def draw_front(self, surface, camera_x, lights=None, night=0.0):
        screen_x = self.x - camera_x
        if screen_x < -560 or screen_x > SCREEN_WIDTH + 560:
            return
        cx = int(screen_x)
        plat_w = 486
        top = RAIL_Y + 2
        h = 26

        x0 = cx - plat_w // 2
        # тень
        pygame.draw.rect(surface, (30, 34, 42), (x0 + 4, top + h - 4, plat_w, 10),
                         border_radius=4)
        # настил
        pygame.draw.rect(surface, (150, 148, 142), (x0, top, plat_w, h), border_radius=3)
        pygame.draw.rect(surface, (170, 168, 162), (x0, top, plat_w, 6), border_radius=3)
        pygame.draw.rect(surface, (112, 110, 106), (x0, top + h - 5, plat_w, 5),
                         border_radius=2)
        # жёлтая линия безопасности
        pygame.draw.rect(surface, (234, 196, 86), (x0 + 10, top + 6, plat_w - 20, 3))
        # стыки плит
        for sx in range(x0 + 40, x0 + plat_w - 20, 80):
            pygame.draw.line(surface, (132, 130, 124), (sx, top + 10), (sx, top + h - 6), 1)

        # фонари на платформе
        for side in (-1, 1):
            lx = cx + side * (plat_w // 2 - 26)
            pygame.draw.rect(surface, (58, 64, 78), (lx - 2, top - 96, 5, 96))
            pygame.draw.rect(surface, (74, 80, 96), (lx - 9, top - 100, 19, 5), border_radius=2)
            lit = night > 0.12
            pygame.draw.circle(surface, (255, 226, 160) if lit else (208, 206, 196),
                               (lx, top - 94), 5)
            if lights is not None and night > 0.05:
                lights.append((lx, top - 94, 150, (255, 214, 150), 0.9 * night))
                pool = R.glow_surface(54, (255, 210, 140), int(34 * night))
                surface.blit(pool, (lx - 54, top - 20), special_flags=pygame.BLEND_RGB_ADD)

        # скамейка
        bx = cx + 120
        pygame.draw.rect(surface, (128, 92, 58), (bx, top - 12, 46, 5), border_radius=2)
        pygame.draw.rect(surface, (100, 72, 44), (bx + 15, top - 12, 16, 4))
        pygame.draw.rect(surface, (96, 68, 42), (bx + 3, top - 7, 4, 8))
        pygame.draw.rect(surface, (96, 68, 42), (bx + 39, top - 7, 4, 8))

        # ящики
        for dx, sz in ((-152, 16), (-136, 12), (168, 14)):
            col = (156, 120, 72)
            pygame.draw.rect(surface, col, (cx + dx, top - sz, sz, sz), border_radius=2)
            pygame.draw.rect(surface, R.shade(col, 0.75), (cx + dx, top - sz, sz, sz), 1,
                             border_radius=2)
            pygame.draw.line(surface, R.shade(col, 0.82), (cx + dx, top - sz / 2),
                             (cx + dx + sz, top - sz / 2), 1)

        # ступеньки по краям
        for side in (-1, 1):
            stx = cx + side * (plat_w // 2 + (0 if side > 0 else -26))
            pygame.draw.rect(surface, (128, 126, 120), (stx, top + 8, 26, 14),
                             border_radius=2)
            pygame.draw.rect(surface, (156, 154, 148), (stx, top + 8, 26, 4))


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
        if world_x >= 0:
            loop_num = int(world_x // self.loop_length)
            local_x = world_x % self.loop_length
        else:
            loop_num = int(world_x // self.loop_length) - 1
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
