"""Мир: небо, параллакс, земля, декорации, фонари."""
import bisect
import math
import random
import pygame

from config import *
import resources as R
import localization as L


# ──────────────────────────────────────────────
#  Наборы спрайтов по биомам
# ──────────────────────────────────────────────
TREES = {
    'forest': ['treePine', 'treeLong', 'treeSmall_green1', 'treeSmall_green2',
               'treeSmall_green3', 'treeOrange', 'treeLongOrange'],
    'winter': ['treePineSnow', 'treeSnow', 'treeLongSnow', 'treePineFrozen', 'treeFrozen'],
    'desert': ['cactus1', 'cactus2', 'cactus3', 'treePalm', 'treeSmall_orange2'],
    'swamp': ['treeDead', 'treeDead', 'treeLongOrange', 'treeSmall_orange1'],
    'mountains': ['treePine', 'treeSmall_green1', 'treePine', 'treeSmall_green2'],
}
BUSHES = {
    'forest': ['bush1', 'bush2', 'bushAlt1', 'bushAlt2', 'bush3'],
    'winter': ['bushAlt1', 'bushAlt2', 'bush3'],
    'desert': ['bushOrange1', 'bushOrange2', 'bushOrange3'],
    'swamp': ['bush2', 'bushAlt3', 'bush4'],
    'mountains': ['bushAlt1', 'bush3'],
}
HOUSES = {
    'forest': ['house1', 'houseSmall1', 'houseSmall2'],
    'winter': ['houseAlt1', 'houseSmallAlt2'],
    'desert': ['house2', 'houseSmallAlt1'],
    'swamp': ['houseSmallAlt2', 'houseSmall1'],
    'mountains': ['houseAlt2', 'towerSmall'],
}
TREE_HEIGHTS = {
    'forest': (120, 210),
    'winter': (110, 195),
    'desert': (90, 165),
    'swamp': (95, 175),
    'mountains': (100, 185),
}

_tinted_cache = {}
_gradient_cache = {}


def tinted(name, color, height=None, alpha=255):
    key = (name, tuple(color), height, alpha)
    img = _tinted_cache.get(key)
    if img is None:
        base = R.sprite(name, height).copy()
        base.fill((255, 255, 255), special_flags=pygame.BLEND_RGB_MAX)
        base.fill(tuple(color), special_flags=pygame.BLEND_RGB_MULT)
        if alpha < 255:
            base.set_alpha(alpha)
        _tinted_cache[key] = base
        img = base
    return img


def _gradient_surface(height, top, bottom, key):
    """Кэшированный вертикальный градиент (по 6-битным цветам)."""
    gkey = (height, key)
    surf = _gradient_cache.get(gkey)
    if surf is None:
        surf = pygame.Surface((8, height))
        for y in range(height):
            t = y / max(1, height - 1)
            surf.set_at((0, y), R.lerp_color(top, bottom, t))
            pygame.draw.line(surf, R.lerp_color(top, bottom, t), (0, y), (8, y))
        if len(_gradient_cache) > 96:
            _gradient_cache.clear()
        _gradient_cache[gkey] = surf
    return surf


class World:
    def __init__(self, route):
        self.route = route
        self.loop_length = route.loop_length
        self.time = 0.0
        self.objects = []
        self.objects_far = []
        self.objects_near = []
        self._object_xs = {'far': [], 'near': []}
        self.foreground = []
        self.lamps = []
        self.clouds = []
        self.stars = []
        self.blocked = []
        pad = int(110 * WORLD_SCALE)
        for gap, kind, offset, length in STRUCTURE_LAYOUT:
            start = 500 + gap * STATION_SPACING + offset
            self.blocked.append((start - pad, start + length + pad))
        self._generate()

    def _blocked(self, x):
        lx = x % self.loop_length
        for a, b in self.blocked:
            if a <= lx <= b:
                return True
        # не застраиваем платформы станций
        clear = int(250 * WORLD_SCALE)
        for st in self.route.station_positions:
            if abs(lx - st) < clear:
                return True
        return False

    # ══════════════════════════════════════════
    #  Генерация (детерминированная)
    # ══════════════════════════════════════════
    def _generate(self):
        rnd = random.Random(20240117)
        x = 0
        while x < self.loop_length:
            biome = self.route.get_biome_at(x)
            density = BIOMES[biome]['tree_density']
            r = rnd.random()
            if self._blocked(x):
                x += rnd.uniform(55, 110)
                continue

            if r < density * 3.4:
                sprite_name = rnd.choice(TREES[biome])
                hmin, hmax = TREE_HEIGHTS[biome]
                height = rnd.uniform(hmin, hmax)
                self.objects.append({
                    'kind': 'tree', 'sprite': sprite_name, 'x': x, 'height': height,
                    'y': GROUND_Y + rnd.uniform(-2, 3), 'flip': rnd.random() < 0.35,
                    'far': rnd.random() < 0.30,
                })
            elif r < density * 3.4 + 0.05:
                self.objects.append({
                    'kind': 'bush', 'sprite': rnd.choice(BUSHES[biome]), 'x': x,
                    'height': rnd.uniform(26, 52), 'y': GROUND_Y + rnd.uniform(2, 12),
                    'flip': rnd.random() < 0.5, 'far': False,
                })
            elif r < density * 3.4 + 0.062:
                self.objects.append({
                    'kind': 'house', 'sprite': rnd.choice(HOUSES[biome]), 'x': x,
                    'height': rnd.uniform(100, 165), 'y': GROUND_Y + rnd.uniform(0, 6),
                    'flip': rnd.random() < 0.5, 'far': rnd.random() < 0.55,
                })
            elif r < density * 3.4 + 0.072:
                self.objects.append({
                    'kind': 'prop', 'sprite': rnd.choice(['fence', 'fenceIron']),
                    'x': x, 'height': rnd.uniform(34, 52), 'y': GROUND_Y + rnd.uniform(1, 6),
                    'flip': rnd.random() < 0.5, 'far': False,
                })
            if biome == 'desert' and rnd.random() < 0.0009:
                self.objects.append({'kind': 'house', 'sprite': 'pyramid', 'x': x,
                                     'height': rnd.uniform(140, 200), 'y': GROUND_Y + 4,
                                     'flip': False, 'far': True})

            x += rnd.uniform(55, 130)

        # деревья вокруг станций (ансамбли)
        for st_x in self.route.station_positions:
            for _ in range(8):
                dx = rnd.choice([-1, 1]) * rnd.uniform(330, 1150)
                lx = (st_x + dx) % self.loop_length
                if self._blocked(lx):
                    continue
                biome = self.route.get_biome_at(lx)
                self.objects.append({
                    'kind': 'tree', 'sprite': rnd.choice(TREES[biome]),
                    'x': lx, 'height': rnd.uniform(120, 190), 'y': GROUND_Y + 2,
                    'flip': rnd.random() < 0.5, 'far': False})

        # передний план (чаще мелькает мимо на высокой скорости)
        x = 0
        while x < self.loop_length:
            biome = self.route.get_biome_at(x)
            if rnd.random() < 0.55 and not self._blocked(x):
                self.foreground.append({
                    'sprite': rnd.choice(BUSHES[biome]), 'x': x,
                    'height': rnd.uniform(46, 92), 'flip': rnd.random() < 0.5})
            x += rnd.uniform(420, 1150)

        # отсортированные списки для быстрого поиска видимых объектов
        self.objects.sort(key=lambda o: o['x'])
        for far, key in ((True, 'far'), (False, 'near')):
            arr = [o for o in self.objects if o['far'] == far]
            if far:
                self.objects_far = arr
            else:
                self.objects_near = arr
            self._object_xs[key] = [o['x'] for o in arr]
        self.foreground.sort(key=lambda o: o['x'])
        self._foreground_xs = [o['x'] for o in self.foreground]

        # фонари возле станций
        for i, st_x in enumerate(self.route.station_positions):
            k = 0
            for direction in (-1, 1):
                pos = int(140 * WORLD_SCALE)      # за пределами платформы (~23 м)
                while pos < LAMP_ZONE:
                    lx = (st_x + direction * pos) % self.loop_length
                    self.lamps.append({
                        'x': lx, 'broken': (k + i) % 7 == 3,
                        'flicker': rnd.random() * math.tau,
                        'index': len(self.lamps),
                    })
                    pos += LAMP_SPACING
                    k += 1

        # облака (широкий слой)
        for i in range(22):
            self.clouds.append({
                'x': rnd.uniform(0, 3600), 'y': rnd.uniform(30, 210),
                'h': rnd.uniform(55, 130), 'speed': rnd.uniform(3, 11),
                'sprite': 'cloud%d' % rnd.randint(1, 8), 'parallax': rnd.uniform(0.05, 0.14),
            })

        for _ in range(120):
            self.stars.append({
                'x': rnd.uniform(0, SCREEN_WIDTH),
                'y': rnd.uniform(8, GROUND_Y - 260),
                'r': rnd.choice([1, 1, 1, 2]),
                'phase': rnd.uniform(0, math.tau),
            })

    def update(self, dt=1.0):
        self.time += dt

    # ══════════════════════════════════════════
    #  Время суток
    # ══════════════════════════════════════════
    def day_factor(self, t):
        """1 — день, 0 — глубокая ночь. Плавные переходы."""
        t = t % 1.0
        if t < SUNRISE_START or t >= SUNSET_END:
            return 0.0
        if t < SUNRISE_END:
            x = (t - SUNRISE_START) / (SUNRISE_END - SUNRISE_START)
            return x * x * (3 - 2 * x)
        if t < SUNSET_START:
            return 1.0
        x = (t - SUNSET_START) / (SUNSET_END - SUNSET_START)
        return 1.0 - x * x * (3 - 2 * x)

    def night_factor(self, t):
        return 1.0 - self.day_factor(t)

    def twilight_factor(self, t):
        """Тёплый оттенок на рассвете/закате (0..1)."""
        t = t % 1.0
        d = self.day_factor(t)
        if d <= 0.02 or d >= 0.98:
            return 0.0
        return math.sin(d * math.pi) * 0.9

    def is_night(self, t):
        return self.day_factor(t) < 0.5

    def clock_text(self, t):
        total_minutes = int((t % 1.0) * 24 * 60)
        return "%02d:%02d" % (total_minutes // 60, total_minutes % 60)

    def sky_colors(self, t, camera_x):
        day = self.day_factor(t)
        top = self.route.blend_color(camera_x + SCREEN_WIDTH / 2, 'sky_top')
        bottom = self.route.blend_color(camera_x + SCREEN_WIDTH / 2, 'sky_color')

        # ночь — общий синий тон для всех биомов
        night_top = (6, 10, 24)
        night_bottom = (16, 24, 46)

        # рассвет/закат — тёплые оттенки
        warm = self.twilight_factor(t)
        c_top = R.lerp_color(night_top, top, day)
        c_bottom = R.lerp_color(night_bottom, bottom, day)
        if warm > 0:
            c_top = R.lerp_color(c_top, (196, 118, 92), warm * 0.19)
            c_bottom = R.lerp_color(c_bottom, (255, 176, 118), warm * 0.34)
        return c_top, c_bottom

    # ══════════════════════════════════════════
    #  Фон
    # ══════════════════════════════════════════
    def draw_background(self, surface, camera_x, t):
        day = self.day_factor(t)
        night = 1.0 - day
        top, bottom = self.sky_colors(t, camera_x)
        key = (int(top[0]) >> 2, int(top[1]) >> 2, int(top[2]) >> 2,
               int(bottom[0]) >> 2, int(bottom[1]) >> 2, int(bottom[2]) >> 2)
        grad = _gradient_surface(GROUND_Y + 20, top, bottom, str(key))
        surface.blit(pygame.transform.scale(grad, (SCREEN_WIDTH, GROUND_Y + 20)), (0, 0))

        # звёзды
        if night > 0.04:
            self._draw_stars(surface, night, t)

        # солнце / луна
        self._draw_celestial(surface, t, camera_x, day)

        # облака
        self._draw_clouds(surface, camera_x, t, day)

        # горы / холмы (параллакс, спрайты Kenney)
        biome = self.route.get_biome_at(camera_x + SCREEN_WIDTH / 2)
        fog = R.lerp_color(bottom, (255, 255, 255), 0.16)
        far_col = R.lerp_color(R.mix(bottom, (168, 178, 196)), (30, 40, 70), night * 0.72)
        mid_col = R.lerp_color(R.mix(bottom, BIOMES[biome]['ground_color2']),
                               (22, 30, 54), night * 0.66)
        near_col = R.lerp_color(BIOMES[biome]['ground_color2'], (16, 22, 40), night * 0.55)

        self._draw_layer(surface, 'bg_mountains', camera_x * 0.05, GROUND_Y - 42,
                         int(300 * (1.0 + 0.05 * math.sin(camera_x * 0.0002))), far_col)
        self._draw_layer(surface, 'bg_hills', camera_x * 0.11, GROUND_Y - 8, 210, mid_col)
        self._draw_layer(surface, 'bg_hillsLarge', camera_x * 0.2, GROUND_Y + 6, 150, near_col)

        # легкая дымка у горизонта
        haze = pygame.Surface((SCREEN_WIDTH, 60), pygame.SRCALPHA)
        for i in range(60):
            a = int(52 * (1 - i / 60))
            pygame.draw.line(haze, R.with_alpha(fog, a), (0, i), (SCREEN_WIDTH, i))
        surface.blit(haze, (0, GROUND_Y - 58))

    def _draw_layer(self, surface, name, offset, base_y, height, color):
        img = tinted(name, color, height)
        w = img.get_width()
        start = -int(offset) % w - w
        x = start
        while x < SCREEN_WIDTH + w:
            surface.blit(img, (x, base_y - img.get_height()))
            x += w

    def _draw_stars(self, surface, night, t):
        for st in self.stars:
            tw = 0.6 + 0.4 * math.sin(self.time * 0.03 + st['phase'])
            v = int(238 * night * tw)
            if v <= 8:
                continue
            col = (v, v, min(255, v + 18))
            pygame.draw.circle(surface, col, (int(st['x']), int(st['y'])), st['r'])
            if st['r'] > 1 and v > 60:
                R.draw_glow(surface, (int(st['x']), int(st['y'])), 4,
                            (200, 210, 255), int(v * 0.5))

    def _draw_celestial(self, surface, t, camera_x, day, which='both'):
        t = t % 1.0
        if which != 'moon' and SUNRISE_START - 0.03 <= t <= SUNSET_END + 0.03:
            p = (t - SUNRISE_START) / (SUNSET_END - SUNRISE_START)
            p = max(0.0, min(1.0, p))
            x = SCREEN_WIDTH * 0.12 + p * SCREEN_WIDTH * 0.76
            y = GROUND_Y - 150 - math.sin(p * math.pi) * 220
            tint = R.lerp_color((255, 214, 140), (255, 246, 206), math.sin(p * math.pi))
            R.draw_glow(surface, (int(x), int(y)), 130, tint, 90)
            img = tinted('sun', tint, 96)
            surface.blit(img, (x - img.get_width() / 2, y - img.get_height() / 2))
        if which != 'sun' and (t >= SUNSET_START or t <= SUNRISE_START):
            if t >= SUNSET_START:
                p = (t - SUNSET_START) / (1.0 - SUNSET_START + SUNRISE_START)
            else:
                p = (t + 1.0 - SUNSET_START) / (1.0 - SUNSET_START + SUNRISE_START)
            p = max(0.0, min(1.0, p))
            x = SCREEN_WIDTH * 0.14 + p * SCREEN_WIDTH * 0.72
            y = GROUND_Y - 210 - math.sin(p * math.pi) * 190
            mx, my = int(x), int(y)
            R.draw_glow(surface, (mx, my), 120, (150, 172, 224), 34)
            R.draw_glow(surface, (mx, my), 60, (206, 218, 250), 30)
            pygame.draw.circle(surface, (246, 249, 255), (mx, my), 27)
            pygame.draw.circle(surface, (222, 229, 244), (mx, my), 27, 2)
            for dx_, dy_, r_ in ((-9, -8, 6), (8, -3, 4), (-4, 9, 7), (12, 10, 3), (2, -13, 3)):
                pygame.draw.circle(surface, (214, 222, 240), (mx + dx_, my + dy_), r_)
            pygame.draw.circle(surface, (251, 253, 255), (mx - 10, my - 12), 7)

    def draw_night_sky(self, surface, t):
        """Звёзды и луна поверх ночного затемнения — чтобы не тускнели."""
        day = self.day_factor(t)
        night = 1.0 - day
        if night <= 0.04:
            return
        self._draw_stars(surface, night, t)
        self._draw_celestial(surface, t, 0.0, day, which='moon')

    def _draw_clouds(self, surface, camera_x, t, day):
        period = 3600.0
        for c in self.clouds:
            x = (c['x'] - camera_x * c['parallax'] + self.time * c['speed'] * 0.12) % period
            if x > SCREEN_WIDTH + 300:
                continue
            img = R.sprite(c['sprite'], c['h'])
            col = (255, 255, 255) if day > 0.4 else (150, 158, 182)
            if day < 0.98:
                img = tinted(c['sprite'], R.lerp_color((120, 132, 164), (255, 255, 255), day),
                             c['h'])
            surface.blit(img, (x, c['y']))

    # ══════════════════════════════════════════
    #  Земля и рельсы
    # ══════════════════════════════════════════
    def draw_ground(self, surface, camera_x, t, structures, night=0.0):
        centre = camera_x + SCREEN_WIDTH / 2
        ground_c = self.route.blend_color(centre, 'ground_color')
        ground_c2 = self.route.blend_color(centre, 'ground_color2')
        biome = self.route.get_biome_at(centre)

        # вода под мостами
        spans = []
        for s in structures:
            if s.type == 'bridge':
                spans.append(s)
                s.draw_water(surface, camera_x, self.time, 1.0 - night * 0.45)

        # полосы земли, исключая пролёты мостов
        rects = []
        last = 0
        for s in sorted(spans, key=lambda s: s.x):
            x0 = int(s.x - camera_x)
            x1 = int(s.end_x - camera_x)
            if x0 > last:
                rects.append((last, x0))
            last = max(last, x1)
        if last < SCREEN_WIDTH:
            rects.append((last, SCREEN_WIDTH))

        for (x0, x1) in rects:
            if x1 <= x0:
                continue
            w = x1 - x0
            pygame.draw.rect(surface, ground_c, (x0, GROUND_Y, w, SCREEN_HEIGHT - GROUND_Y))
            pygame.draw.rect(surface, ground_c2, (x0, GROUND_Y + 26, w,
                                                  SCREEN_HEIGHT - GROUND_Y - 26))
            # кромка
            pygame.draw.rect(surface, R.shade(ground_c, 1.14), (x0, GROUND_Y, w, 4))
            # текстура
            self._ground_texture(surface, x0, x1, biome, ground_c, ground_c2)
            # склон/насыпь под рельсами
            pygame.draw.rect(surface, R.shade(ground_c2, 0.82), (x0, GROUND_Y + 4, w, 8))

        # глубина: затемнение к низу экрана
        depth = pygame.Surface((SCREEN_WIDTH, 90), pygame.SRCALPHA)
        for i in range(90):
            a = int(70 * (i / 90) ** 1.6)
            pygame.draw.line(depth, (10, 16, 12, a), (0, i), (SCREEN_WIDTH, i))
        surface.blit(depth, (0, SCREEN_HEIGHT - 90))

        self._draw_rails(surface, camera_x, spans)

    def _ground_texture(self, surface, x0, x1, biome, c1, c2):
        step = 46
        start = (x0 // step) * step
        for gx in range(start, x1 + step, step):
            if gx < x0:
                continue
            seed = (gx * 2654435761) & 0xffff
            rnd = random.Random(seed)
            if biome == 'winter':
                for _ in range(2):
                    dx = rnd.randint(0, step)
                    dy = rnd.randint(6, 100)
                    pygame.draw.circle(surface, (250, 253, 255),
                                       (gx + dx, GROUND_Y + dy), rnd.choice([1, 1, 2]))
            elif biome == 'desert':
                pygame.draw.arc(surface, R.shade(c2, 1.1),
                                (gx, GROUND_Y + 18 + rnd.randint(0, 50), step, 15),
                                math.pi * 0.15, math.pi * 0.85, 2)
            elif biome == 'swamp':
                pygame.draw.ellipse(surface, R.shade(c2, 0.78),
                                    (gx + rnd.randint(0, 20), GROUND_Y + 40 + rnd.randint(0, 40),
                                     rnd.randint(24, 50), 10))
            else:
                for _ in range(3):
                    dx = rnd.randint(0, step)
                    dy = rnd.randint(8, 120)
                    col = R.shade(c1, rnd.uniform(0.85, 1.12))
                    pygame.draw.line(surface, col, (gx + dx, GROUND_Y + dy),
                                     (gx + dx + rnd.randint(-3, 3), GROUND_Y + dy - rnd.randint(2, 6)), 2)

    def _draw_rails(self, surface, camera_x, bridges):
        # балласт
        ballast = (108, 104, 100)
        top = RAIL_Y - 6
        pygame.draw.rect(surface, ballast, (0, top, SCREEN_WIDTH, 22))
        pygame.draw.rect(surface, R.shade(ballast, 1.12), (0, top, SCREEN_WIDTH, 3))
        pygame.draw.rect(surface, R.shade(ballast, 0.85), (0, top + 19, SCREEN_WIDTH, 3))

        # шпалы (~1 м друг от друга — важный ориентир скорости; на мостах свои балки)
        span_ranges = [(int(s.x - camera_x), int(s.end_x - camera_x)) for s in bridges]
        start = int(camera_x // TIE_SPACING) * TIE_SPACING
        for wx in range(start, start + SCREEN_WIDTH + TIE_SPACING * 2, TIE_SPACING):
            sx = wx - camera_x
            if any(a - 6 <= sx <= b + 6 for a, b in span_ranges):
                continue
            pygame.draw.rect(surface, (86, 62, 44), (sx, top + 5, 12, 12), border_radius=2)
            pygame.draw.rect(surface, (104, 76, 54), (sx, top + 5, 12, 3), border_radius=2)

        # рельсы
        for (y, col) in ((RAIL_Y, (188, 190, 196)), (RAIL_Y + 9, (146, 148, 156))):
            pygame.draw.rect(surface, col, (0, y, SCREEN_WIDTH, 4))
            pygame.draw.rect(surface, R.shade(col, 1.16), (0, y, SCREEN_WIDTH, 1))
        pygame.draw.rect(surface, (96, 98, 106), (0, RAIL_Y + 4, SCREEN_WIDTH, 2))

    # ══════════════════════════════════════════
    #  Декорации
    # ══════════════════════════════════════════
    def _visible_window(self, arr, xs, camera_x, margin):
        """Индексы объектов в локальном окне [camera_x-margin, camera_x+W+margin]."""
        lo = (camera_x - margin) % self.loop_length
        hi = (camera_x + SCREEN_WIDTH + margin) % self.loop_length
        if lo <= hi:
            return range(bisect.bisect_left(xs, lo), bisect.bisect_right(xs, hi))
        # окно пересекает границу кольца
        return list(range(bisect.bisect_left(xs, lo), len(arr))) + \
            list(range(0, bisect.bisect_right(xs, hi)))

    def draw_scenery(self, surface, camera_x, night, far=False):
        key = 'far' if far else 'near'
        arr = self.objects_far if far else self.objects_near
        xs = self._object_xs[key]
        loop_num = int(camera_x // self.loop_length)
        idxs = self._visible_window(arr, xs, camera_x, 260)
        for lo in (-1, 0, 1):
            base = (loop_num + lo) * self.loop_length
            for i in idxs:
                obj = arr[i]
                sx = base + obj['x'] - camera_x
                if sx < -260 or sx > SCREEN_WIDTH + 260:
                    continue
                img = R.sprite(obj['sprite'], obj['height'], obj['flip'])
                if obj['far']:
                    img = img.copy()
                    img.set_alpha(215)
                y = obj['y'] if not far else obj['y'] - 6
                if obj['kind'] == 'house':
                    img = R.sprite(obj['sprite'], obj['height'], obj['flip'])
                    y = obj['y'] + (10 if far else 3)
                # тень
                if not far and obj['kind'] in ('tree', 'bush', 'house', 'prop'):
                    w = img.get_width() * 0.6
                    sh = pygame.Surface((int(w), 10), pygame.SRCALPHA)
                    pygame.draw.ellipse(sh, (0, 0, 0, 46), (0, 0, int(w), 10))
                    surface.blit(sh, (sx - w / 2, y - 4))
                surface.blit(img, (sx - img.get_width() / 2, y - img.get_height()))

    def draw_foreground(self, surface, camera_x, night):
        idxs = self._visible_window(self.foreground, self._foreground_xs, camera_x, 240)
        loop_num = int(camera_x // self.loop_length)
        for lo in (-1, 0, 1):
            base = (loop_num + lo) * self.loop_length
            for i in idxs:
                obj = self.foreground[i]
                sx = base + obj['x'] - camera_x
                if sx < -240 or sx > SCREEN_WIDTH + 240:
                    continue
                img = R.sprite(obj['sprite'], obj['height'], obj['flip'], alpha=238)
                surface.blit(img, (sx - img.get_width() / 2,
                                   SCREEN_HEIGHT - img.get_height() + 18))

    # ══════════════════════════════════════════
    #  Фонари и провода
    # ══════════════════════════════════════════
    def draw_lamps(self, surface, camera_x, night, lights):
        loop_num = int(camera_x // self.loop_length)
        pole_top = GROUND_Y - 158
        visible = []
        for lo in (-1, 0, 1):
            base = (loop_num + lo) * self.loop_length
            for lamp in self.lamps:
                sx = base + lamp['x'] - camera_x
                if -120 < sx < SCREEN_WIDTH + 120:
                    visible.append((sx, lamp))
        visible.sort(key=lambda p: p[0])

        # провода между соседними столбами
        for i in range(len(visible) - 1):
            x1, l1 = visible[i]
            x2, l2 = visible[i + 1]
            span = x2 - x1
            if span <= 1 or span > LAMP_SPACING * 2.2:
                continue
            broken = l1['broken'] or l2['broken']
            self._draw_wire(surface, x1, x2, pole_top, broken)

        for sx, lamp in visible:
            self._draw_lamp(surface, sx, lamp, night, lights)

    def _draw_wire(self, surface, x1, x2, y, broken):
        span = x2 - x1
        sag = 10 + span * 0.035
        steps = max(6, int(span / 12))
        pts = []
        for i in range(steps + 1):
            t = i / steps
            x = x1 + span * t
            yy = y + 6 + math.sin(t * math.pi) * sag
            pts.append((x, yy))
        col = (44, 48, 58)
        if broken:
            cut = 0.55
            n = int(len(pts) * cut)
            pygame.draw.lines(surface, col, False, pts[:n], 2)
            # оборванный конец свисает
            ex, ey = pts[n - 1]
            pygame.draw.line(surface, col, (ex, ey), (ex + 3, ey + 26), 2)
            pygame.draw.line(surface, col, (pts[-1][0], pts[-1][1]),
                             (pts[-1][0] - 3, pts[-1][1] + 20), 2)
        else:
            pygame.draw.lines(surface, col, False, pts, 2)

    def _draw_lamp(self, surface, sx, lamp, night, lights):
        x = int(sx)
        top = GROUND_Y - 158
        # столб
        pygame.draw.rect(surface, (62, 68, 80), (x - 3, top, 6, 158))
        pygame.draw.rect(surface, (82, 88, 102), (x - 3, top, 2, 158))
        pygame.draw.rect(surface, (44, 48, 58), (x - 9, GROUND_Y - 8, 18, 8), border_radius=3)
        # кронштейн
        arm_y = top + 12
        pygame.draw.rect(surface, (62, 68, 80), (x, arm_y, 26, 4))
        pygame.draw.line(surface, (62, 68, 80), (x + 4, arm_y + 4), (x + 18, arm_y + 14), 3)
        # плафон
        lx = x + 28
        pygame.draw.polygon(surface, (48, 54, 66),
                            [(lx - 9, arm_y + 3), (lx + 9, arm_y + 3),
                             (lx + 6, arm_y + 13), (lx - 6, arm_y + 13)])
        on = (not lamp['broken']) and night > 0.12
        if lamp['broken']:
            bulb = (92, 88, 78)
        elif on:
            flick = 1.0
            if (int(lamp['index']) % 5) == 1:
                flick = 0.72 + 0.28 * math.sin(self.time * 0.5 + lamp['flicker'] * 4)
            bulb = R.lerp_color((210, 200, 160), (255, 232, 168), flick)
        else:
            bulb = (206, 202, 186)
        pygame.draw.circle(surface, bulb, (lx, arm_y + 15), 5)
        if on:
            strength = 0.85 * night
            if (int(lamp['index']) % 5) == 1:
                strength *= 0.8 + 0.2 * math.sin(self.time * 0.4 + lamp['flicker'] * 3)
            lights.append((lx, arm_y + 15, 165, (255, 214, 150), strength))
            # световое пятно на земле
            pool = R.glow_surface(46, (255, 214, 150), int(46 * night))
            surface.blit(pool, (lx - 46, GROUND_Y - 30), special_flags=pygame.BLEND_RGB_ADD)
