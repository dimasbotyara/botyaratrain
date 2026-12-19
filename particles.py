"""Система частиц: дым, пар, искры, погода (в экранных координатах)."""
import pygame
import random
import math

from config import *
from resources import with_alpha, shade

_circle_cache = {}


def _circle(size, color, alpha):
    """Круглый мягкий спрайт частицы (сглаженный, кэшируется)."""
    size = max(1, int(size))
    key = (size, color[0], color[1], color[2], int(alpha) // 8)
    surf = _circle_cache.get(key)
    if surf is None:
        a = min(255, (int(alpha) // 8) * 8)
        ss = 4
        big = pygame.Surface((size * 2 * ss, size * 2 * ss), pygame.SRCALPHA)
        pygame.draw.circle(big, with_alpha(color, a),
                           (size * ss, size * ss), size * ss - ss // 2)
        surf = pygame.transform.smoothscale(big, (size * 2, size * 2))
        _circle_cache[key] = surf
        if len(_circle_cache) > 900:
            _circle_cache.clear()
    return surf


class Particle:
    __slots__ = ('x', 'y', 'vx', 'vy', 'size', 'color', 'life', 'max_life',
                 'gravity', 'drag', 'kind', 'alpha', 'screen_space', 'spin')

    def __init__(self, x, y, vx, vy, size, color, life,
                 gravity=0.0, drag=0.0, kind='dot', alpha=255, screen_space=False):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.size = size
        self.color = color
        self.life = life
        self.max_life = float(life)
        self.gravity = gravity
        self.drag = drag
        self.kind = kind
        self.alpha = alpha
        self.screen_space = screen_space
        self.spin = random.uniform(0, math.tau)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        if self.drag:
            self.vx *= (1 - self.drag)
            self.vy *= (1 - self.drag)
        self.life -= 1
        return self.life > 0

    @property
    def t(self):
        return max(0.0, min(1.0, self.life / self.max_life))


class ParticleSystem:
    def __init__(self):
        self.particles = []       # мировые частицы (дым, искры, светлячки)
        self.weather = []         # экранные частицы (дождь, снег, песок)
        self.splashes = []        # экранные брызги/рябь
        self.dim = 1.0            # затемнение осадков ночью
        self._weather_kind = None
        self._wind = 0.0

    # ────────────────────────────────────────────
    #  Обновление
    # ────────────────────────────────────────────
    def update(self, train_speed=0.0):
        alive = []
        for p in self.particles:
            if p.update():
                alive.append(p)
        self.particles = alive

        drift = -train_speed / FPS * 0.25
        alive = []
        for p in self.weather:
            p.vx += (drift + self._wind - p.vx) * 0.03
            if not p.update():
                continue
            if p.x < -80:
                p.x += SCREEN_WIDTH + 160
            elif p.x > SCREEN_WIDTH + 80:
                p.x -= SCREEN_WIDTH + 160
            alive.append(p)
        self.weather = alive

        alive = []
        for s in self.splashes:
            if s.update():
                alive.append(s)
        self.splashes = alive

    def clear_world(self, camera_x):
        self.particles = [p for p in self.particles
                          if abs(p.x - camera_x - SCREEN_WIDTH / 2) < SCREEN_WIDTH * 1.6]

    # ────────────────────────────────────────────
    #  Погода
    # ────────────────────────────────────────────
    def set_weather(self, kind, intensity=1.0, wind=0.0):
        """kind: 'snow' | 'rain' | 'sand' | None"""
        self._wind = wind
        if kind != self._weather_kind:
            self._weather_kind = kind
            self.weather = []
        if kind is None:
            self.weather = []
            return

        target = {'snow': int(320 * intensity),
                  'rain': int(380 * intensity),
                  'sand': int(120 * intensity)}.get(kind, 0)

        # добираем частицы порциями, чтобы не было рывка
        add = target - len(self.weather)
        if add <= 0:
            return
        add = min(add, 16)
        for _ in range(add):
            x = random.uniform(-40, SCREEN_WIDTH + 40)
            y = random.uniform(-60, SCREEN_HEIGHT - 100)
            if kind == 'snow':
                flake = random.uniform(1.8, 4.2)
                self.weather.append(Particle(
                    x, y, random.uniform(-0.3, 0.3), random.uniform(0.6, 1.5),
                    flake, (244, 248, 255), random.randint(400, 900),
                    gravity=0, drag=0.001, kind='snow',
                    alpha=random.randint(130, 235), screen_space=True))
            elif kind == 'rain':
                self.weather.append(Particle(
                    x, y, random.uniform(-0.2, 0.2), random.uniform(9, 16),
                    2, (200, 224, 250), random.randint(60, 160),
                    gravity=0.25, drag=0, kind='rain',
                    alpha=random.randint(90, 170), screen_space=True))
            else:  # sand
                self.weather.append(Particle(
                    x, y, random.uniform(1.0, 2.6), random.uniform(-0.3, 0.3),
                    random.uniform(1, 2.4), (238, 216, 176), random.randint(110, 235),
                    gravity=0, drag=0.0, kind='sand',
                    alpha=random.randint(40, 110), screen_space=True))

    def _floor_at(self, x, floors):
        floor = None
        for x0, x1, y in floors:
            if x0 <= x <= x1:
                floor = y
                break
        return floor if floor is not None else GROUND_Y + 6

    def weather_update(self, floors, snow_accum=0.0):
        """Довести частицы до земли/моста и создать брызги."""
        keep = []
        for p in self.weather:
            floor = self._floor_at(p.x, floors)
            if p.y >= floor:
                if p.kind == 'rain' and random.random() < 0.4:
                    self.splashes.append(Particle(
                        p.x, floor - 1, random.uniform(-0.5, 0.5), -random.uniform(0.5, 1.4),
                        random.uniform(1.2, 2.2), (208, 228, 248), random.randint(12, 22),
                        gravity=0.12, kind='drop', alpha=150, screen_space=True))
                # частица продолжает жить, но переносится наверх
                p.life -= 12
                if p.life <= 0:
                    continue
                p.y = -random.uniform(10, 80)
                p.x = random.uniform(-40, SCREEN_WIDTH + 40)
            keep.append(p)
        self.weather = keep

    # ────────────────────────────────────────────
    #  Дым / пар / искры
    # ────────────────────────────────────────────
    def emit_smoke(self, x, y, speed_kmh, engine_temp, is_night=False):
        intensity = 1 + int(min(2, speed_kmh / 55))
        hot = engine_temp > OVERHEAT_TEMP
        if hot:
            base = (58, 54, 54)
        elif engine_temp > 62:
            base = (104, 104, 110)
        elif engine_temp > 40:
            base = (150, 152, 160)
        else:
            base = (186, 190, 200) if not is_night else (128, 132, 145)

        for _ in range(intensity):
            col = shade(base, random.uniform(0.9, 1.08))
            self.particles.append(Particle(
                x + random.uniform(-5, 5), y + random.uniform(-3, 3),
                random.uniform(-0.35, 0.35) - speed_kmh * 0.012,
                random.uniform(-1.25, -0.5),
                random.uniform(3.5, 9), col, random.randint(45, 95),
                gravity=-0.012, drag=0.012, kind='smoke',
                alpha=random.randint(90, 165)))

    def emit_steam(self, x, y):
        for _ in range(3):
            self.particles.append(Particle(
                x + random.uniform(-9, 9), y + random.uniform(-4, 4),
                random.uniform(-0.45, 0.45), random.uniform(-1.7, -0.9),
                random.uniform(4, 9), (226, 240, 255), random.randint(26, 55),
                gravity=-0.02, drag=0.02, kind='smoke', alpha=random.randint(110, 200)))

    def emit_sparks(self, x, y):
        for _ in range(3):
            self.particles.append(Particle(
                x + random.uniform(-7, 7), y + random.uniform(-2, 2),
                random.uniform(-2.0, 0.9), random.uniform(-2.2, -0.6),
                random.uniform(1.2, 2.6), (255, random.randint(170, 240), 90),
                random.randint(12, 26), gravity=0.18, drag=0.01, kind='spark',
                alpha=235))

    def emit_exhaust_fire(self, x, y):
        for _ in range(2):
            self.particles.append(Particle(
                x + random.uniform(-4, 4), y + random.uniform(-3, 3),
                random.uniform(-0.4, 0.4), random.uniform(-1.6, -0.7),
                random.uniform(3, 6.5), (255, random.randint(60, 150), 40),
                random.randint(12, 26), gravity=-0.02, drag=0.02, kind='fire',
                alpha=220))

    def emit_tunnel_dust(self, camera_x, train_y):
        if random.random() > 0.5:
            return
        self.particles.append(Particle(
            camera_x + random.uniform(0, SCREEN_WIDTH),
            train_y + random.uniform(-70, -10),
            random.uniform(-0.3, 0.3), random.uniform(-0.15, 0.15),
            random.uniform(2, 5), (96, 88, 78), random.randint(30, 70),
            gravity=0.01, drag=0.01, kind='smoke', alpha=70))

    def emit_splash(self, x, y):
        for _ in range(2):
            self.particles.append(Particle(
                x + random.uniform(-22, 22), y + random.uniform(28, 48),
                random.uniform(-0.6, 0.6), random.uniform(-1.5, -0.4),
                random.uniform(1.6, 3.2), (176, 214, 244), random.randint(14, 26),
                gravity=0.12, kind='drop', alpha=190))

    def emit_fireflies(self, camera_x, train_y):
        self.particles.append(Particle(
            camera_x + random.uniform(-40, SCREEN_WIDTH + 40),
            train_y + random.uniform(-170, -30),
            random.uniform(-0.25, 0.25), random.uniform(-0.25, 0.25),
            random.uniform(1.4, 2.6), (216, 255, 140), random.randint(90, 210),
            gravity=0, drag=0.01, kind='firefly', alpha=210))

    def emit_leaves(self, x, y):
        self.particles.append(Particle(
            x + random.uniform(-30, 30), y + random.uniform(-40, 0),
            random.uniform(-0.7, -0.15), random.uniform(-0.2, 0.4),
            random.uniform(2, 3.4), (150, 190, 120), random.randint(60, 140),
            gravity=0.01, drag=0.005, kind='leaf', alpha=190))

    # ────────────────────────────────────────────
    #  Отрисовка
    # ────────────────────────────────────────────
    def draw_world(self, surface, camera_x):
        for p in self.particles:
            sx = p.x - camera_x
            if -40 < sx < SCREEN_WIDTH + 40:
                self._draw_one(surface, p, sx, p.y)

    def draw_weather(self, surface):
        """Осадки — в экранных координатах, поверх света."""
        # брызги снизу, капли/снег сверху
        for s in self.splashes:
            self._draw_one(surface, s, s.x, s.y)
        for p in self.weather:
            if p.kind == 'rain':
                sp = math.hypot(p.vx, p.vy) or 1.0
                ln = 12.0 + p.vy * 1.1
                x2 = p.x - p.vx / sp * ln
                y2 = p.y - p.vy / sp * ln
                k = p.alpha / 200.0 * self.dim
                col = (min(255, int(206 * k)), min(255, int(226 * k)),
                       min(255, int(252 * k)))
                pygame.draw.line(surface, col, (p.x, p.y), (x2, y2), 2)
            elif p.kind == 'snow':
                self._draw_one(surface, p, p.x, p.y)
            else:
                k = p.alpha / 160.0 * self.dim
                col = (min(255, int(238 * k)), min(255, int(216 * k)),
                       min(255, int(176 * k)))
                ln = 6.0 + abs(p.vx) * 5.0
                pygame.draw.line(surface, col, (p.x, p.y), (p.x - ln, p.y), 2)

    def _draw_one(self, surface, p, x, y):
        x, y = int(x), int(y)
        if p.kind == 'rain':
            return
        r = max(1, int(p.size))
        alpha = p.alpha * p.t if p.kind in ('smoke', 'fire', 'spark') else p.alpha
        col = p.color
        if p.kind == 'fire':
            col = (255, int(120 * p.t + 40), 30)
        elif p.kind == 'spark':
            col = (255, int(240 * p.t), int(120 * p.t))
        if alpha >= 250:
            pygame.draw.circle(surface, col, (x, y), r)
        else:
            surface.blit(_circle(r, col, alpha), (x - r, y - r))
        if p.kind == 'firefly':
            surface.blit(_circle(r * 3, (190, 240, 120), 40), (x - r * 3, y - r * 3))
