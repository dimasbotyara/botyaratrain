"""Мосты и туннели. Все сооружения стоят на фиксированных местах."""
import math
import random
import pygame

from config import *
import resources as R

_mountain_cache = {}


class Structure:
    def __init__(self, x, length, struct_type):
        self.local_x = x
        self.x = x
        self.length = length
        self.type = struct_type
        self.end_x = x + length
        self._seed = (int(x) * 7919 + int(length) * 104729 +
                      (1 if struct_type == 'bridge' else 2)) & 0x7fffffff
        self._rocks = self._make_rocks() if struct_type == 'tunnel' else []

    # ────────────────────────────────────────────
    def _make_rocks(self):
        rnd = random.Random(self._seed)
        rocks = []
        n = max(6, int(self.length / 90))
        for i in range(n):
            t = i / max(1, n - 1)
            rocks.append({'t': t + rnd.uniform(-0.03, 0.03),
                          'h': rnd.uniform(0.55, 1.0),
                          'w': rnd.uniform(0.5, 1.1)})
        return rocks

    def contains(self, pos_x):
        return self.x <= pos_x <= self.end_x

    def copy_at(self, world_x):
        s = Structure(world_x, self.length, self.type)
        s.local_x = self.local_x
        return s

    # ────────────────────────────────────────────
    #  МОСТ
    # ────────────────────────────────────────────
    def water_rect(self, camera_x):
        return pygame.Rect(int(self.x - camera_x) - 30, GROUND_Y + 30,
                           int(self.length) + 60, SCREEN_HEIGHT - GROUND_Y)

    def draw_water(self, surface, camera_x, t, light=1.0):
        sx = self.x - camera_x
        ex = self.end_x - camera_x
        if ex < -120 or sx > SCREEN_WIDTH + 120:
            return
        water_top = GROUND_Y + 30
        w = int(ex - sx)
        x0 = int(sx)

        # русло реки (глубина у берегов)
        pygame.draw.rect(surface, (34, 60, 84), (x0 - 24, water_top - 2,
                                                 w + 48, SCREEN_HEIGHT - water_top + 2))
        # вода — слои с плавной анимацией
        base = (52, 108, 148)
        pygame.draw.rect(surface, R.shade(base, light), (x0 - 24, water_top, w + 48,
                                                         SCREEN_HEIGHT - water_top))
        # мягкие горизонтальные полосы
        step = int(14 * WORLD_SCALE)
        for i in range(6):
            y = water_top + 8 + i * 14
            amp = 2.2 + i * 0.5
            col = R.lerp_color(R.shade(base, light), (120, 186, 220), 0.12 + i * 0.05)
            pts = []
            for xx in range(-24, w + 26, step):
                yy = y + math.sin((xx + t * 38 + i * 40) * 0.035) * amp
                pts.append((x0 + xx, yy))
            if len(pts) > 1:
                pygame.draw.lines(surface, col, False, pts, 2)

        # блики
        for i in range(max(2, w // int(110 * WORLD_SCALE))):
            bx = x0 + (i * 97 + int(t * 22)) % max(1, w - 20) + 10
            by = water_top + 12 + (i * 37) % 54
            a = 60 + 40 * math.sin(t * 3 + i)
            gl = R.glow_surface(10, (186, 228, 250), int(max(20, a)))
            surface.blit(gl, (bx - 10, by - 10), special_flags=pygame.BLEND_RGB_ADD)

        # берега
        for side in (x0 - 34, x0 + w + 10):
            pygame.draw.rect(surface, (86, 78, 62), (side, water_top - 4, 24, 10),
                             border_radius=3)

    def draw_bridge(self, surface, camera_x, t, lights=None, night=0.0):
        sx = self.x - camera_x
        ex = self.end_x - camera_x
        if ex < -160 or sx > SCREEN_WIDTH + 160:
            return

        x0 = int(sx)
        w = int(ex - sx)
        deck_top = GROUND_Y - 12
        water_top = GROUND_Y + 30

        # опоры
        n_pillars = max(2, int(self.length / (190 * WORLD_SCALE)) + 1)
        for i in range(n_pillars):
            px = x0 + int(w * i / (n_pillars - 1)) if n_pillars > 1 else x0 + w // 2
            pw = 26
            # каменная опора
            pygame.draw.rect(surface, (128, 124, 116), (px - pw // 2, deck_top,
                                                        pw, water_top - deck_top + 16))
            pygame.draw.rect(surface, (104, 100, 94), (px - pw // 2, deck_top,
                                                       pw, water_top - deck_top + 16), 2)
            pygame.draw.rect(surface, (150, 146, 138), (px - pw // 2 - 6, deck_top - 6,
                                                        pw + 12, 10), border_radius=3)
            # отражение
            refl = pygame.Surface((pw, 22), pygame.SRCALPHA)
            pygame.draw.rect(refl, (18, 26, 34, 70), (0, 0, pw, 22))
            surface.blit(refl, (px - pw // 2, water_top + 16))

        # деревянный настил
        pygame.draw.rect(surface, (96, 74, 52), (x0 - 16, deck_top - 16, w + 32, 18),
                         border_radius=3)
        pygame.draw.rect(surface, (78, 60, 42), (x0 - 16, deck_top - 16, w + 32, 18), 2,
                         border_radius=3)
        # поперечные балки
        beam_step = int(26 * WORLD_SCALE)
        for bx in range(x0 - 6, x0 + w + 6, beam_step):
            pygame.draw.line(surface, (70, 54, 38), (bx, deck_top - 15),
                             (bx, deck_top + 1), 2)
        # продольные фермы
        pygame.draw.rect(surface, (86, 66, 46), (x0 - 12, deck_top + 2, w + 24, 8),
                         border_radius=2)

        # рельсы поверх настила
        pygame.draw.rect(surface, (188, 190, 196), (x0, RAIL_Y, w, 4))
        pygame.draw.rect(surface, (220, 222, 228), (x0, RAIL_Y, w, 1))
        pygame.draw.rect(surface, (146, 148, 156), (x0, RAIL_Y + 9, w, 4))
        pygame.draw.rect(surface, (96, 98, 106), (x0, RAIL_Y + 4, w, 2))

        # перила
        top = deck_top - 52
        rail_step = int(44 * WORLD_SCALE)
        for bx in range(x0 - 12, x0 + w + 12, rail_step):
            pygame.draw.rect(surface, (110, 84, 58), (bx, top, 6, deck_top - top - 14))
            # диагональная раскосица
            pygame.draw.line(surface, (92, 70, 48), (bx + 6, top + 6),
                             (bx + rail_step, deck_top - 16), 2)
        pygame.draw.rect(surface, (126, 96, 66), (x0 - 14, top, w + 28, 6), border_radius=3)
        pygame.draw.rect(surface, (100, 76, 52), (x0 - 14, top + 16, w + 28, 4))

        # фонари на въездах
        for fx in (x0 - 26, x0 + w + 26):
            pygame.draw.rect(surface, (70, 76, 88), (fx - 2, top - 56, 5, 56))
            pygame.draw.rect(surface, (70, 76, 88), (fx - 8, top - 58, 18, 5), border_radius=2)
            lit = night > 0.12
            pygame.draw.circle(surface, (255, 224, 156) if lit else (198, 196, 188),
                               (fx, top - 52), 5)
            if lights is not None and night > 0.05:
                lights.append((fx, top - 52, 130, (255, 216, 150), 0.9 * night))

    # ────────────────────────────────────────────
    #  ТУННЕЛЬ
    # ────────────────────────────────────────────
    def _tunnel_geometry(self):
        sx = self.x
        ex = self.end_x
        top = GROUND_Y - 150
        return sx, ex, top

    def _mountain_surface(self, w, biome):
        """Кэшированная гора над туннелем."""
        key = (int(w), biome, int(self.local_x))
        surf = _mountain_cache.get(key)
        if surf is not None:
            return surf

        width = int(w) + 160
        height = 400
        surf = pygame.Surface((width, height), pygame.SRCALPHA)
        rnd = random.Random(self._seed)

        n = max(22, int(w / 13))
        prof = []
        for i in range(n + 1):
            t = i / n
            arch = math.sin(math.pi * t) ** 0.72
            h = 62 + 250 * arch
            h += math.sin(t * 6.4 + (self._seed % 19)) * 16
            h += math.sin(t * 17.0 + 1.7) * 7
            h += math.sin(t * 39.0) * 2.6
            if 0 < i < n:
                h += rnd.uniform(-7, 7)
            prof.append((80 + t * w, height - h))
        pts = [(0, height)] + prof + [(width, height)]

        rock_col = {'mountains': (128, 126, 124), 'winter': (136, 142, 152),
                    'desert': (150, 128, 102), 'swamp': (104, 110, 92)}.get(
            biome, (120, 114, 106))
        pygame.draw.polygon(surf, rock_col, [(int(a), int(b)) for a, b in pts])

        # объём: градиент от светлого верха к тёмному низу
        grad = pygame.Surface((width, height), pygame.SRCALPHA)
        for i in range(height):
            t = i / height
            k = int(255 - 86 * max(0.0, (t - 0.32)) ** 1.4 * 1.7)
            k = max(96, min(255, k))
            pygame.draw.line(grad, (k, k, k, 255), (0, i), (width, i))
        surf.blit(grad, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

        # боковая тень: свет падает слева
        side = pygame.Surface((width, height), pygame.SRCALPHA)
        for x in range(width):
            t = x / max(1, width - 1)
            v = int(255 - 74 * max(0.0, (t - 0.46)) ** 1.2)
            pygame.draw.line(side, (v, v, min(255, v + 6), 255), (x, 0), (x, height))
        surf.blit(side, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

        # светлая кромка хребта
        pygame.draw.lines(surf, R.shade(rock_col, 1.2), False,
                          [(int(a), int(b)) for a, b in prof], 4)
        pygame.draw.lines(surf, R.shade(rock_col, 1.42), False,
                          [(int(a), int(b)) for a, b in prof], 2)

        # снежная шапка
        if biome in ('winter', 'mountains'):
            cap = [(a, b) for a, b in prof if height - b > 205]
            if len(cap) > 2:
                cap_pts = [(a, b) for a, b in cap] + \
                          [(a, b + 30 + 8 * math.sin(a * 0.12)) for a, b in reversed(cap)]
                pygame.draw.polygon(surf, (240, 246, 254),
                                    [(int(a), int(b)) for a, b in cap_pts])

        # каменная фактура: короткие штрихи под линией хребта
        def ridge_y(x):
            for (ax, ay), (bx, by) in zip(prof, prof[1:]):
                if ax <= x <= bx:
                    k = (x - ax) / max(1.0, bx - ax)
                    return ay + (by - ay) * k
            return height - 250

        for i in range(120):
            rx = 80 + rnd.uniform(0.02, 0.98) * w
            top = ridge_y(rx) + rnd.uniform(16, 38)
            if top >= height - 40:
                continue
            ry = rnd.uniform(top, height - 24)
            ln = rnd.uniform(7, 26)
            sl = rnd.uniform(-0.5, 0.5)
            shade = rnd.uniform(0.86, 1.06)
            col = R.shade(rock_col, shade)
            pygame.draw.line(surf, col, (int(rx), int(ry)),
                             (int(rx + ln), int(ry + ln * sl)), 2)
        # крупные расщелины
        for i in range(6):
            rx = 90 + rnd.uniform(0.08, 0.9) * w
            ry = ridge_y(rx) + rnd.uniform(26, 110)
            ln = rnd.uniform(30, 78)
            pygame.draw.lines(surf, R.shade(rock_col, 0.72), False,
                              [(int(rx), int(ry)),
                               (int(rx + ln * 0.4), int(ry + ln * 0.55)),
                               (int(rx + ln * 0.1), int(ry + ln))], 2)

        # валуны у подножия
        for i in range(5):
            bx = 70 + w * rnd.uniform(0.04, 0.96)
            by = height - rnd.uniform(4, 44)
            rr = rnd.uniform(9, 20)
            pygame.draw.circle(surf, R.shade(rock_col, 0.82), (int(bx), int(by)), int(rr))
            pygame.draw.circle(surf, R.shade(rock_col, 1.05), (int(bx - rr * 0.25),
                                                               int(by - rr * 0.25)),
                               max(2, int(rr * 0.6)))

        if len(_mountain_cache) > 12:
            _mountain_cache.clear()
        _mountain_cache[key] = surf
        return surf

    def draw_back(self, surface, camera_x, lights=None, night=0.0, biome='forest'):
        sx = self.x - camera_x
        ex = self.end_x - camera_x
        if ex < -400 or sx > SCREEN_WIDTH + 400:
            return
        x0, x1 = int(sx), int(ex)
        w = max(1, x1 - x0)

        mountain = self._mountain_surface(w, biome)
        surface.blit(mountain, (x0 - 80, GROUND_Y - 400))

        # ── внутренность туннеля ───────────────
        inner_top = GROUND_Y - 118
        pygame.draw.rect(surface, (30, 26, 26), (x0 + 26, inner_top, w - 52, 118))
        pygame.draw.rect(surface, (22, 20, 22), (x0 + 26, RAIL_Y - 26, w - 52, 34))
        for i in range(10):
            a = int(110 * (1 - i / 10))
            band = pygame.Surface((max(1, w - 52), 8), pygame.SRCALPHA)
            pygame.draw.rect(band, (10, 10, 12, a), (0, 0, max(1, w - 52), 8))
            surface.blit(band, (x0 + 26, inner_top + i * 6))
        # каменная перемычка над проёмом
        lint = pygame.Rect(x0 + 26, inner_top - 12, w - 52, 14)
        pygame.draw.rect(surface, (96, 92, 88), lint)
        pygame.draw.rect(surface, (70, 68, 66), (lint.x, lint.bottom - 4, lint.w, 4))
        step = 26
        for i, bx in enumerate(range(lint.x + 2, lint.right - 6, step)):
            col = (108, 104, 99) if i % 2 else (88, 84, 80)
            pygame.draw.rect(surface, col, (bx, lint.y + 1, min(step - 3, lint.right - bx - 2), 9),
                             border_radius=2)
        # рельсы внутри
        pygame.draw.rect(surface, (74, 74, 78), (x0 + 26, RAIL_Y, w - 52, 2))
        pygame.draw.rect(surface, (58, 58, 60), (x0 + 26, RAIL_Y + 7, w - 52, 2))
        # огни внутри
        for i in range(x0 + 80, x0 + w - 60, int(130 * WORLD_SCALE)):
            pygame.draw.rect(surface, (52, 48, 44), (i - 4, inner_top + 10, 9, 5),
                             border_radius=2)
            pygame.draw.circle(surface, (255, 206, 128), (i, inner_top + 18), 4)
            if lights is not None and night > 0.05:
                lights.append((i, inner_top + 18, 100, (255, 198, 126), 0.65 * night))

        for px, is_start in ((x0, True), (x1, False)):
            self._draw_portal(surface, px, is_start, back=True)

    def draw_front(self, surface, camera_x, night=0.0):
        sx = self.x - camera_x
        ex = self.end_x - camera_x
        if ex < -400 or sx > SCREEN_WIDTH + 400:
            return
        x0, x1 = int(sx), int(ex)
        # мягкая тень в верхней части проёма
        w = max(1, x1 - x0)
        shade = pygame.Surface((w, 70), pygame.SRCALPHA)
        for i in range(70):
            a = int(130 * (1 - i / 70) ** 1.5)
            pygame.draw.line(shade, (8, 8, 10, a), (0, i), (w, i))
        surface.blit(shade, (x0, GROUND_Y - 118))
        for px, is_start in ((x0, True), (x1, False)):
            self._draw_portal(surface, px, is_start, back=False)

    def _draw_portal(self, surface, px, is_start, back=True):
        portal_w = 54
        h = 132
        top = GROUND_Y - h
        x = px - portal_w + 12 if not is_start else px - 12
        stone = (156, 148, 134) if back else (142, 134, 122)
        edge = (108, 102, 92)

        # каменная рама
        pygame.draw.rect(surface, stone, (x, top + 10, portal_w, h - 10), border_radius=4)
        pygame.draw.rect(surface, edge, (x, top + 10, portal_w, h - 10), 2, border_radius=4)
        # арка
        arc_rect = pygame.Rect(x + 4, top - 16, portal_w - 8, 56)
        pygame.draw.arc(surface, stone, arc_rect, 0, math.pi, 16)
        pygame.draw.arc(surface, edge, arc_rect, 0, math.pi, 2)
        # клинчатые камни
        cx = x + portal_w // 2
        for i in range(-3, 4):
            ax = cx + i * 7
            ay = top + 6 - int(math.cos(i / 3.4 * math.pi / 2) * 14)
            pygame.draw.rect(surface, edge, (ax - 3, ay, 6, 5))
        # тёмный проём
        pygame.draw.rect(surface, (12, 11, 12), (x + 10, top + 22, portal_w - 20, h - 22),
                         border_radius=3)
        # зубцы
        for i in range(4):
            yy = top + 34 + i * 22
            pygame.draw.rect(surface, edge, (x + portal_w - 11, yy, 6, 11))
        # табличка с номером
        pygame.draw.circle(surface, (52, 58, 70), (cx, top - 22), 10)
        pygame.draw.circle(surface, (156, 160, 170), (cx, top - 22), 10, 2)


class StructureManager:
    def __init__(self, loop_length, route=None):
        self.loop_length = loop_length
        self.route = route
        self.structures = []
        self._generate()

    def _generate(self):
        for gap, kind, offset, length in STRUCTURE_LAYOUT:
            base = 500 + gap * STATION_SPACING
            self.structures.append(Structure(base + offset, length, kind))

    def get_structures_in_range(self, start_x, end_x, loop_num):
        result = []
        for s in self.structures:
            wx = loop_num * self.loop_length + s.x
            if wx + s.length >= start_x and wx <= end_x:
                copy = s.copy_at(wx)
                result.append(copy)
        return result

    def visible(self, camera_x, margin=200):
        loop_centre = int((camera_x + SCREEN_WIDTH / 2) // self.loop_length)
        out = []
        for lo in (-1, 0, 1):
            out.extend(self.get_structures_in_range(camera_x - margin,
                                                    camera_x + SCREEN_WIDTH + margin,
                                                    loop_centre + lo))
        return out

    def _local(self, world_x):
        return world_x % self.loop_length

    def is_on_bridge(self, world_x):
        lx = self._local(world_x)
        return any(s.type == 'bridge' and s.contains(lx) for s in self.structures)

    def is_in_tunnel(self, world_x):
        lx = self._local(world_x)
        return any(s.type == 'tunnel' and s.contains(lx) for s in self.structures)

    def bridges(self):
        return [s for s in self.structures if s.type == 'bridge']

    def weather_floors(self, camera_x):
        """Пол для осадков в экранных координатах: (x0, x1, y)."""
        floors = []
        for s in self.visible(camera_x):
            if s.type == 'bridge':
                x0 = s.x - camera_x
                floors.append((x0, x0 + s.length, GROUND_Y - 14))
        return floors
