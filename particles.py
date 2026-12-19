"""Система частиц"""
import pygame
import random
import math
from config import *


class Particle:
    def __init__(self, x, y, vx, vy, color, size, lifetime,
                 gravity=0, fade=True, shrink=True):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = list(color)
        self.original_color = list(color)
        self.size = size
        self.original_size = size
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.gravity = gravity
        self.fade = fade
        self.shrink = shrink
        self.alive = True

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        self.lifetime -= 1

        if self.lifetime <= 0:
            self.alive = False
            return

        ratio = self.lifetime / self.max_lifetime
        if self.fade:
            self.color = [max(0, int(c * ratio)) for c in self.original_color]
        if self.shrink:
            self.size = max(1, self.original_size * ratio)

    def draw(self, surface, camera_x):
        if not self.alive:
            return
        screen_x = self.x - camera_x
        if -20 < screen_x < SCREEN_WIDTH + 20:
            color = [max(0, min(255, c)) for c in self.color]
            pos = (int(screen_x), int(self.y))
            sz = max(1, int(self.size))
            pygame.draw.circle(surface, color, pos, sz)


class ParticleSystem:
    def __init__(self):
        self.particles = []

    def update(self):
        self.particles = [p for p in self.particles if p.alive]
        for p in self.particles:
            p.update()

    def draw(self, surface, camera_x):
        for p in self.particles:
            p.draw(surface, camera_x)

    def emit_smoke(self, x, y, speed, engine_temp, is_night=False):
        """Дым из трубы"""
        intensity = max(1, int(speed * 0.4 + engine_temp * 0.04))
        for _ in range(min(intensity, 5)):
            if engine_temp > OVERHEAT_TEMP:
                base = (50, 50, 50)
            elif engine_temp > 60:
                base = (90, 90, 90)
            else:
                base = (150, 150, 150) if not is_night else (100, 100, 100)

            v = random.randint(-15, 15)
            color = tuple(max(0, min(255, c + v)) for c in base)

            self.particles.append(Particle(
                x + random.uniform(-5, 5), y + random.uniform(-3, 3),
                random.uniform(-0.5, 0.5) - speed * 0.06,
                random.uniform(-2.0, -0.5),
                color, random.uniform(3, 9), random.randint(45, 90),
                gravity=-0.02, fade=True, shrink=True
            ))

    def emit_sparks(self, x, y):
        """Искры торможения"""
        for _ in range(3):
            self.particles.append(Particle(
                x + random.uniform(-5, 5), y,
                random.uniform(-3, 1), random.uniform(-3, 0),
                (255, random.randint(150, 255), 0),
                random.uniform(2, 4), random.randint(10, 25),
                gravity=0.1, fade=True, shrink=True
            ))

    def emit_steam(self, x, y):
        """Пар от охлаждения"""
        for _ in range(4):
            self.particles.append(Particle(
                x + random.uniform(-8, 8), y + random.uniform(-3, 3),
                random.uniform(-0.8, 0.8), random.uniform(-2.5, -1),
                (200, 220, 255),
                random.uniform(4, 9), random.randint(30, 60),
                gravity=-0.03, fade=True, shrink=False
            ))

    def emit_snow(self, camera_x):
        """Снег"""
        for _ in range(3):
            self.particles.append(Particle(
                camera_x + random.uniform(-50, SCREEN_WIDTH + 50),
                random.uniform(-10, 0),
                random.uniform(-0.3, 0.3), random.uniform(1.0, 2.5),
                (235, 240, 250),
                random.uniform(2, 5), random.randint(200, 400),
                gravity=0.005, fade=False, shrink=False
            ))

    def emit_sand(self, camera_x):
        """Песок"""
        for _ in range(2):
            self.particles.append(Particle(
                camera_x + random.uniform(0, SCREEN_WIDTH),
                SCREEN_HEIGHT - 150 + random.uniform(-40, 0),
                random.uniform(0.5, 2.5), random.uniform(-1, 0.5),
                (200, 180, 130),
                random.uniform(1, 3), random.randint(60, 120),
                gravity=0.02, fade=True, shrink=True
            ))

    def emit_rain(self, camera_x):
        """Дождь"""
        for _ in range(6):
            self.particles.append(Particle(
                camera_x + random.uniform(-50, SCREEN_WIDTH + 50),
                random.uniform(-20, 0),
                random.uniform(-0.2, 0.2), random.uniform(5, 9),
                (90, 120, 170),
                random.uniform(1, 2), random.randint(80, 140),
                gravity=0.04, fade=True, shrink=False
            ))

    def emit_exhaust_fire(self, x, y):
        """Огонь при перегреве"""
        for _ in range(3):
            self.particles.append(Particle(
                x + random.uniform(-3, 3), y + random.uniform(-3, 3),
                random.uniform(-0.8, 0.8), random.uniform(-2.5, -0.5),
                (255, random.randint(50, 150), 0),
                random.uniform(3, 6), random.randint(12, 25),
                gravity=-0.04, fade=True, shrink=True
            ))

    def emit_tunnel_dust(self, camera_x, train_y):
        """Пыль в туннеле"""
        for _ in range(2):
            self.particles.append(Particle(
                camera_x + random.uniform(0, SCREEN_WIDTH),
                train_y + random.uniform(-80, -20),
                random.uniform(-0.3, 0.3), random.uniform(-0.2, 0.2),
                (80, 75, 65),
                random.uniform(2, 5), random.randint(40, 80),
                gravity=0.01, fade=True, shrink=False
            ))

    def emit_water_splash(self, x, y):
        """Брызги воды на мосту"""
        for _ in range(2):
            self.particles.append(Particle(
                x + random.uniform(-20, 20), y + random.uniform(30, 50),
                random.uniform(-1, 1), random.uniform(-2, -0.5),
                (100, 150, 200),
                random.uniform(2, 4), random.randint(20, 40),
                gravity=0.08, fade=True, shrink=True
            ))

    def emit_fireflies(self, camera_x, train_y):
        """Светлячки ночью в лесу/болоте"""
        for _ in range(1):
            self.particles.append(Particle(
                camera_x + random.uniform(0, SCREEN_WIDTH),
                train_y + random.uniform(-120, -20),
                random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3),
                (200, 255, 100),
                random.uniform(2, 4), random.randint(60, 150),
                gravity=0, fade=True, shrink=False
            ))

    def emit_night_stars_ground(self, camera_x, train_y):
        """Мерцание снега ночью"""
        for _ in range(1):
            self.particles.append(Particle(
                camera_x + random.uniform(0, SCREEN_WIDTH),
                train_y + random.uniform(10, 40),
                0, 0,
                (220, 230, 255),
                random.uniform(1, 2), random.randint(15, 30),
                gravity=0, fade=True, shrink=True
            ))

    def clear_far(self, camera_x):
        self.particles = [
            p for p in self.particles
            if abs(p.x - camera_x) < SCREEN_WIDTH * 1.5
        ]