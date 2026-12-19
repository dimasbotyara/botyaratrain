"""Станции с обратным движением"""
import pygame
from config import *


class Station:
    def __init__(self, world_x, loop_index, station_def):
        self.x = world_x
        self.loop_index = loop_index
        self.name = station_def['name']
        self.biome = station_def['biome']
        self.has_upgrades = station_def['has_upgrades']
        self.fuel_price = station_def['fuel_price']
        self.coolant_price = station_def['coolant_price']
        self.tow_price = station_def['tow_price']
        self.description = station_def['description']
        self.has_fuel = True
        self.has_coolant = True
        self.has_tow = True
        self.width = 200
        self.height = 130

    def get_display_number(self):
        return self.loop_index + 1

    def is_train_at_station(self, train_x):
        return abs(train_x - self.x) < 250

    def draw(self, surface, camera_x, train_y, is_night=False):
        screen_x = self.x - camera_x
        if screen_x < -400 or screen_x > SCREEN_WIDTH + 400:
            return

        brightness = 0.6 if is_night else 1.0
        base_y = train_y + 10
        bx = screen_x - self.width // 2
        by = base_y - self.height

        def br(c):
            return tuple(int(v * brightness) for v in c)

        # Платформа
        pygame.draw.rect(surface, br((100, 95, 85)),
                        (bx - 60, base_y - 15, self.width + 120, 18))
        pygame.draw.rect(surface, br((130, 125, 110)),
                        (bx - 60, base_y - 15, self.width + 120, 4))

        wall_colors = {'forest': (180, 160, 140), 'desert': (220, 200, 170),
                       'winter': (200, 210, 220), 'swamp': (150, 145, 130), 'mountains': (170, 165, 155)}
        wall_c = wall_colors.get(self.biome, (180, 160, 140))
        pygame.draw.rect(surface, br(wall_c), (bx, by, self.width, self.height))
        pygame.draw.rect(surface, br(tuple(max(0, c - 40) for c in wall_c)),
                        (bx, by, self.width, self.height), 3)

        roof_colors = {'forest': (160, 60, 60), 'desert': (190, 150, 80),
                       'winter': (80, 100, 140), 'swamp': (90, 100, 70), 'mountains': (120, 110, 100)}
        roof_c = roof_colors.get(self.biome, (160, 60, 60))
        roof_pts = [(bx - 15, by), (bx + self.width // 2, by - 45), (bx + self.width + 15, by)]
        pygame.draw.polygon(surface, br(roof_c), roof_pts)

        for i in range(3):
            wx = bx + 25 + i * 60
            wy = by + 30
            win_c = (255, 220, 150) if is_night else (180, 220, 255)
            if is_night:
                glow = pygame.Surface((45, 45), pygame.SRCALPHA)
                pygame.draw.rect(glow, (255, 220, 150, 30), (0, 0, 45, 45))
                surface.blit(glow, (wx - 7, wy - 7))
            pygame.draw.rect(surface, br((100, 80, 60)), (wx - 2, wy - 2, 34, 34))
            pygame.draw.rect(surface, win_c, (wx, wy, 30, 30))
            pygame.draw.line(surface, br((100, 80, 60)), (wx + 15, wy), (wx + 15, wy + 30), 2)
            pygame.draw.line(surface, br((100, 80, 60)), (wx, wy + 15), (wx + 30, wy + 15), 2)

        # Дверь
        dx = bx + self.width // 2 - 18
        dy = by + self.height - 60
        pygame.draw.rect(surface, br((100, 70, 40)), (dx, dy, 36, 60))
        pygame.draw.rect(surface, br((70, 50, 25)), (dx, dy, 36, 60), 2)
        pygame.draw.circle(surface, br(GOLD), (dx + 28, dy + 32), 3)

        # Номер
        font_num = pygame.font.SysFont('Arial', 22, bold=True)
        font_name = pygame.font.SysFont('Arial', 17, bold=True)
        num = self.get_display_number()
        circle_c = {'forest': (40, 120, 40), 'desert': (180, 140, 50), 'winter': (60, 100, 180),
                    'swamp': (80, 100, 50), 'mountains': (120, 100, 80)}.get(self.biome, (60, 80, 130))
        num_x, num_y = screen_x, by - 70
        pygame.draw.circle(surface, circle_c, (int(num_x), int(num_y)), 18)
        pygame.draw.circle(surface, WHITE, (int(num_x), int(num_y)), 18, 2)
        ns = font_num.render(str(num), True, WHITE)
        surface.blit(ns, (num_x - ns.get_width() // 2, num_y - ns.get_height() // 2))

        # Табличка
        nms = font_name.render(self.name, True, WHITE)
        tw = nms.get_width() + 20
        tab_x = screen_x - tw // 2
        tab_y = by - 45
        tab_bg = pygame.Surface((tw, 26), pygame.SRCALPHA)
        tab_bg.fill((30, 45, 80, 220))
        surface.blit(tab_bg, (tab_x, tab_y))
        pygame.draw.rect(surface, (80, 120, 200), (tab_x, tab_y, tw, 26), 2)
        surface.blit(nms, (tab_x + 10, tab_y + 4))

        # Фонари
        for lx_off in [-70, self.width // 2 + 70]:
            lxx = bx + self.width // 2 + lx_off
            pygame.draw.rect(surface, br((80, 80, 80)), (int(lxx) - 2, base_y - 80, 4, 80))
            lc = (255, 240, 150) if is_night else (200, 190, 150)
            pygame.draw.circle(surface, lc, (int(lxx), base_y - 82), 8)
            if is_night:
                glow = pygame.Surface((50, 50), pygame.SRCALPHA)
                pygame.draw.circle(glow, (255, 240, 150, 50), (25, 25), 25)
                surface.blit(glow, (int(lxx) - 25, base_y - 107))


class LoopRoute:
    """Кольцевой маршрут — работает В ОБЕ СТОРОНЫ"""

    def __init__(self):
        self.station_defs = STATION_DEFINITIONS
        self.num_stations = len(self.station_defs)
        self.station_positions = [500 + i * STATION_SPACING for i in range(self.num_stations)]
        self.loop_length = self.station_positions[-1] + STATION_SPACING

    def get_loop_and_index(self, world_x):
        """Работает и для отрицательных координат (обратное направление)"""
        if world_x >= 0:
            loop_num = int(world_x // self.loop_length)
            local_x = world_x % self.loop_length
        else:
            # Обратное направление
            loop_num = int(world_x // self.loop_length) - 1
            local_x = world_x - loop_num * self.loop_length
        return loop_num, local_x

    def get_all_visible_stations(self, camera_x, screen_width):
        stations = []
        margin = 500
        left = camera_x - margin
        right = camera_x + screen_width + margin

        loop_start = int(left // self.loop_length) - 1
        loop_end = int(right // self.loop_length) + 1

        for loop in range(loop_start, loop_end + 1):
            for i, local_x in enumerate(self.station_positions):
                world_x = loop * self.loop_length + local_x
                if left <= world_x <= right:
                    stations.append(Station(world_x, i, self.station_defs[i]))

        return stations

    def get_nearest_station(self, world_x):
        loop_num = int(world_x // self.loop_length) if world_x >= 0 else int(world_x // self.loop_length) - 1

        best_station = None
        best_dist = float('inf')

        for lo in [-1, 0, 1]:
            loop = loop_num + lo
            for i, sx in enumerate(self.station_positions):
                station_world_x = loop * self.loop_length + sx
                dist = abs(world_x - station_world_x)
                if dist < best_dist:
                    best_dist = dist
                    best_station = Station(station_world_x, i, self.station_defs[i])

        return best_station, best_dist

    def get_next_station_ahead(self, world_x, direction=1):
        loop_num = int(world_x // self.loop_length) if world_x >= 0 else int(world_x // self.loop_length) - 1

        if direction > 0:
            for lo in [0, 1]:
                loop = loop_num + lo
                for i, sx in enumerate(self.station_positions):
                    swx = loop * self.loop_length + sx
                    if swx > world_x + 50:
                        return Station(swx, i, self.station_defs[i])
            sx = self.station_positions[0]
            return Station((loop_num + 2) * self.loop_length + sx, 0, self.station_defs[0])
        else:
            for lo in [0, -1]:
                loop = loop_num + lo
                for i in range(len(self.station_positions) - 1, -1, -1):
                    swx = loop * self.loop_length + self.station_positions[i]
                    if swx < world_x - 50:
                        return Station(swx, i, self.station_defs[i])
            sx = self.station_positions[-1]
            return Station((loop_num - 1) * self.loop_length + sx,
                          len(self.station_positions) - 1, self.station_defs[-1])

    def get_biome_at(self, world_x):
        _, local_x = self.get_loop_and_index(world_x)
        best_idx = 0
        best_dist = float('inf')
        for i, sx in enumerate(self.station_positions):
            d = abs(local_x - sx)
            if d < best_dist:
                best_dist = d
                best_idx = i
        return self.station_defs[best_idx]['biome']

    def get_biome_blend(self, world_x):
        """Получить плавную смесь биомов для данной точки"""
        _, local_x = self.get_loop_and_index(world_x)

        # Находим две ближайшие станции
        sorted_stations = sorted(enumerate(self.station_positions), key=lambda p: abs(local_x - p[1]))
        idx1, sx1 = sorted_stations[0]
        idx2, sx2 = sorted_stations[1]

        biome1 = self.station_defs[idx1]['biome']
        biome2 = self.station_defs[idx2]['biome']

        if biome1 == biome2:
            return biome1, biome2, 0.0

        d1 = abs(local_x - sx1)
        d2 = abs(local_x - sx2)
        total = d1 + d2

        if total == 0:
            return biome1, biome2, 0.0

        # t = 0 -> полностью biome1, t = 1 -> полностью biome2
        t = d1 / total

        # Применяем переходную зону
        if d1 < BIOME_TRANSITION_ZONE:
            t = max(0, t)
        else:
            t = min(1, t)

        return biome1, biome2, t

    def get_biome_data(self, world_x):
        return BIOMES[self.get_biome_at(world_x)]