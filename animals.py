"""Животные: спрайты Kenney + процедурные для тех, кого нет в наборе."""
import math
import random
import pygame

from config import *
import resources as R


SPRITE_ANIMALS = {
    'rabbit': 30, 'parrot': 26, 'pig': 34, 'snake': 22, 'penguin': 34,
    'panda': 52, 'monkey': 40, 'hippo': 62, 'giraffe': 104, 'elephant': 88,
}

# процедурные размеры (ширина, высота)
PROC_ANIMALS = {
    'deer': (46, 40), 'fox': (34, 24), 'bird': (18, 14), 'camel': (58, 50),
    'scorpion': (16, 10), 'lizard': (18, 10), 'polar_bear': (56, 46),
    'owl': (22, 24), 'wolf': (40, 32), 'frog': (16, 14), 'heron': (28, 44),
    'eagle': (44, 28), 'goat': (36, 34), 'bear': (50, 44),
}

FLYING = {'bird', 'owl', 'eagle', 'heron', 'parrot'}

ANIMAL_SIZE = dict(PROC_ANIMALS)
for _k, _v in SPRITE_ANIMALS.items():
    ANIMAL_SIZE[_k] = (_v * 0.66, _v)


class Animal:
    def __init__(self, x, y, animal_type, biome):
        self.x = x
        self.y = y
        self.type = animal_type
        self.biome = biome
        self.facing_right = random.choice([True, False])
        self.vx = random.uniform(-24, 24) * WORLD_SCALE
        self.state = 'idle'
        self.frame = random.randint(0, 200)
        self.state_timer = random.randint(60, 220)
        self.scared = False
        self.flying = animal_type in FLYING
        w, h = ANIMAL_SIZE.get(animal_type, (20, 20))
        self.width, self.height = w, h
        self.base_y = y
        if self.flying:
            self.base_y = y - random.randint(60, 170)
            self.y = self.base_y
            self.phase = random.uniform(0, math.tau)

    def update(self, train_x):
        self.frame += 1
        self.state_timer -= 1
        dist = abs(self.x - train_x)

        # дистанции и скорости масштабируются вместе с миром:
        # зверь убегает со скоростью ~12–22 м/с, а поезд на 150 км/ч (~42 м/с)
        # всё равно быстро его обгоняет
        if dist < 430 * WORLD_SCALE and not self.scared:
            self.scared = True
            self.state = 'run'
            self.state_timer = 200
            self.facing_right = self.x > train_x
            self.vx = (1 if self.facing_right else -1) * \
                random.uniform(70, 130) * WORLD_SCALE

        if self.state_timer <= 0 and not self.scared:
            if random.random() < 0.45:
                self.state = 'walk'
                self.facing_right = random.choice([True, False])
                self.vx = (1 if self.facing_right else -1) * \
                    random.uniform(12, 34) * WORLD_SCALE
            else:
                self.state = 'idle'
                self.vx = 0
            self.state_timer = random.randint(70, 260)

        if self.scared and dist > 720 * WORLD_SCALE:
            self.scared = False
            self.state = 'idle'
            self.vx = 0

        self.x += self.vx / FPS * 1.0
        if not self.scared:
            self.vx *= 0.97

        if self.flying:
            self.y = self.base_y + math.sin(self.frame * 0.035 + self.phase) * 12

    # ────────────────────────────────────────────
    def draw(self, surface, camera_x, ground_y, night=0.0):
        sx = self.x - camera_x
        if sx < -160 or sx > SCREEN_WIDTH + 160:
            return
        if self.type in SPRITE_ANIMALS:
            self._draw_sprite(surface, sx)
        else:
            self._draw_procedural(surface, sx, ground_y)

    def _draw_sprite(self, surface, sx):
        h = self.height
        moving = abs(self.vx) > 3 or self.scared
        bob = 0
        if moving and not self.flying:
            bob = -abs(math.sin(self.frame * 0.25)) * 3
        if self.flying:
            bob = math.sin(self.frame * 0.09) * 4
        img = R.sprite('animal_' + self.type, h, flip=not self.facing_right)
        y = (self.y if self.flying else GROUND_Y + 4) + bob
        # тень
        if not self.flying:
            sw = max(10, int(img.get_width() * 0.7))
            sh = pygame.Surface((sw, 8), pygame.SRCALPHA)
            pygame.draw.ellipse(sh, (0, 0, 0, 44), (0, 0, sw, 8))
            surface.blit(sh, (sx - sw / 2, GROUND_Y + 2))
        surface.blit(img, (sx - img.get_width() / 2, y - img.get_height()))

    # ────────────────────────────────────────────
    def _draw_procedural(self, surface, x, ground_y):
        sprite_type = self.type
        y = (self.y if self.flying else ground_y) - self.height
        br = 1.0
        fn = getattr(self, '_p_' + sprite_type, None)
        if fn is None:
            pygame.draw.ellipse(surface, (150, 150, 150),
                                (x - self.width / 2, y, self.width, self.height))
            return
        fn(surface, x, y, br)

    # ── процедурные звери ───────────────────────
    def _p_deer(self, s, x, y, br):
        body = (166, 126, 86)
        pygame.draw.ellipse(s, body, (x - 18, y + 12, 38, 21))
        hx = x + 13 if self.facing_right else x - 13
        pygame.draw.ellipse(s, body, (hx - 6, y + 2, 12, 18))
        pygame.draw.ellipse(s, body, (hx - 5, y - 6, 11, 12))
        antler = (118, 92, 62)
        pygame.draw.line(s, antler, (hx, y - 6), (hx + 5, y - 19), 2)
        pygame.draw.line(s, antler, (hx + 5, y - 19), (hx + 11, y - 15), 2)
        if self.state in ('walk', 'run'):
            off = math.sin(self.frame * 0.35) * 4
        else:
            off = 0
        leg = (140, 104, 70)
        pygame.draw.line(s, leg, (x - 9, y + 28), (x - 9 + off, y + 38), 3)
        pygame.draw.line(s, leg, (x + 8, y + 28), (x + 8 - off, y + 38), 3)

    def _p_fox(self, s, x, y, br):
        body = (214, 132, 62)
        light = (246, 232, 216)
        pygame.draw.ellipse(s, body, (x - 16, y + 6, 32, 15))
        tx = x - 19 if self.facing_right else x + 19
        pygame.draw.ellipse(s, body, (tx - 9, y + 3, 18, 10))
        pygame.draw.ellipse(s, light, (tx - (11 if self.facing_right else 5), y + 6, 6, 5))
        hx = x + 13 if self.facing_right else x - 13
        pygame.draw.ellipse(s, body, (hx - 7, y + 1, 15, 12))
        pygame.draw.polygon(s, body, [(hx - 5, y + 2), (hx - 7, y - 7), (hx + 1, y + 2)])
        pygame.draw.ellipse(s, light, (hx - 3, y + 5, 9, 6))
        pygame.draw.circle(s, (30, 30, 30), (int(hx + (6 if self.facing_right else -6)),
                                             int(y + 4)), 2)

    def _p_bird(self, s, x, y, br):
        body = (86, 126, 186)
        pygame.draw.ellipse(s, body, (x - 8, y + 3, 16, 10))
        pygame.draw.circle(s, body, (int(x + (5 if self.facing_right else -5)), int(y + 4)), 5)
        wing = math.sin(self.frame * 0.35) * 7
        pygame.draw.ellipse(s, body, (x - 11, y - 3 + wing, 22, 6))
        bx = x + 10 if self.facing_right else x - 10
        pygame.draw.polygon(s, (255, 200, 60),
                            [(bx, y + 4), (bx + (5 if self.facing_right else -5), y + 5),
                             (bx, y + 6)])

    def _p_camel(self, s, x, y, br):
        body = (196, 166, 116)
        pygame.draw.ellipse(s, body, (x - 26, y + 18, 52, 24))
        pygame.draw.ellipse(s, body, (x - 16, y + 6, 20, 20))
        pygame.draw.ellipse(s, body, (x + 4, y + 9, 17, 17))
        hx = x + 22 if self.facing_right else x - 22
        pygame.draw.ellipse(s, body, (hx - 6, y - 2, 12, 26))
        pygame.draw.ellipse(s, body, (hx - 6, y - 11, 13, 12))
        leg = (172, 144, 98)
        for lx in (-16, -6, 6, 16):
            pygame.draw.line(s, leg, (x + lx, y + 40), (x + lx, y + 52), 3)

    def _p_polar_bear(self, s, x, y, br):
        body = (244, 248, 252)
        pygame.draw.ellipse(s, body, (x - 26, y + 12, 52, 30))
        hx = x + 21 if self.facing_right else x - 21
        pygame.draw.ellipse(s, body, (hx - 13, y + 5, 26, 22))
        pygame.draw.circle(s, (34, 34, 34), (int(hx + (9 if self.facing_right else -9)),
                                             int(y + 16)), 3)
        pygame.draw.circle(s, (34, 34, 34), (int(hx + (4 if self.facing_right else -4)),
                                             int(y + 10)), 2)
        for lx in (-18, -8, 8, 18):
            pygame.draw.ellipse(s, body, (x + lx - 5, y + 38, 11, 8))

    def _p_wolf(self, s, x, y, br):
        body = (108, 108, 120)
        light = (158, 158, 170)
        pygame.draw.ellipse(s, body, (x - 18, y + 9, 36, 19))
        pygame.draw.ellipse(s, light, (x - 16, y + 13, 21, 11))
        hx = x + 16 if self.facing_right else x - 16
        pygame.draw.ellipse(s, body, (hx - 9, y + 3, 19, 14))
        d = 1 if self.facing_right else -1
        pygame.draw.polygon(s, body, [(hx - 3 * d, y + 3), (hx - 6 * d, y - 7),
                                      (hx + 2 * d, y + 3)])
        tx = x - 21 if self.facing_right else x + 21
        pygame.draw.ellipse(s, body, (tx - 5, y + 6, 16, 8))

    def _p_eagle(self, s, x, y, br):
        body = (86, 66, 44)
        pygame.draw.ellipse(s, body, (x - 13, y + 6, 26, 16))
        hx = x + 11 if self.facing_right else x - 11
        pygame.draw.ellipse(s, (244, 244, 244), (hx - 7, y + 1, 15, 13))
        pygame.draw.polygon(s, (255, 200, 60),
                            [(hx + 6 * (1 if self.facing_right else -1), y + 6),
                             (hx + 14 * (1 if self.facing_right else -1), y + 7),
                             (hx + 6 * (1 if self.facing_right else -1), y + 10)])
        wing = math.sin(self.frame * 0.12) * 10
        pygame.draw.ellipse(s, body, (x - 22, y - 4 + wing, 44, 11))

    def _p_owl(self, s, x, y, br):
        body = (128, 106, 76)
        pygame.draw.ellipse(s, body, (x - 10, y + 6, 20, 19))
        pygame.draw.ellipse(s, body, (x - 11, y - 5, 22, 19))
        for dx in (-4, 4):
            pygame.draw.circle(s, (252, 252, 244), (x + dx, int(y + 3)), 5)
            pygame.draw.circle(s, (30, 30, 30), (x + dx, int(y + 3)), 2)
        pygame.draw.polygon(s, body, [(x - 9, y - 5), (x - 11, y - 15), (x - 3, y - 5)])
        pygame.draw.polygon(s, body, [(x + 9, y - 5), (x + 11, y - 15), (x + 3, y - 5)])

    def _p_frog(self, s, x, y, br):
        body = (74, 150, 70)
        pygame.draw.ellipse(s, body, (x - 8, y + 4, 16, 11))
        pygame.draw.ellipse(s, body, (x - 6, y - 2, 12, 9))
        for dx in (-2, 2):
            pygame.draw.circle(s, (214, 214, 90), (x + dx, int(y - 2)), 3)
            pygame.draw.circle(s, (30, 30, 30), (x + dx, int(y - 2)), 1)

    def _p_goat(self, s, x, y, br):
        body = (188, 182, 172)
        pygame.draw.ellipse(s, body, (x - 17, y + 10, 34, 21))
        hx = x + 15 if self.facing_right else x - 15
        pygame.draw.ellipse(s, body, (hx - 7, y + 3, 15, 15))
        horn = (120, 108, 84)
        pygame.draw.arc(s, horn, (hx - 9, y - 9, 11, 16), 0, 3.14, 2)
        pygame.draw.arc(s, horn, (hx, y - 9, 11, 16), 0, 3.14, 2)
        leg = (156, 150, 140)
        for lx in (-11, -3, 3, 11):
            pygame.draw.line(s, leg, (x + lx, y + 28), (x + lx, y + 36), 3)

    def _p_bear(self, s, x, y, br):
        body = (104, 74, 52)
        pygame.draw.ellipse(s, body, (x - 24, y + 12, 48, 30))
        hx = x + 19 if self.facing_right else x - 19
        pygame.draw.ellipse(s, body, (hx - 13, y + 5, 26, 24))
        pygame.draw.circle(s, body, (hx - 9, int(y + 3)), 5)
        pygame.draw.circle(s, body, (hx + 9, int(y + 3)), 5)
        light = (146, 114, 84)
        pygame.draw.ellipse(s, light, (hx - 4, y + 14, 11, 9))
        pygame.draw.circle(s, (28, 28, 28), (int(hx), int(y + 16)), 3)
        for lx in (-16, -6, 6, 16):
            pygame.draw.ellipse(s, body, (x + lx - 5, y + 38, 11, 8))

    def _p_lizard(self, s, x, y, br):
        body = (116, 154, 82)
        pygame.draw.ellipse(s, body, (x - 9, y + 4, 18, 7))
        pygame.draw.circle(s, body, (int(x + (9 if self.facing_right else -9)),
                                     int(y + 6)), 4)
        tail = math.sin(self.frame * 0.3) * 4
        pygame.draw.line(s, body, (x - (9 if self.facing_right else -9), y + 7),
                         (x - (20 if self.facing_right else -20), y + 7 + tail), 3)

    def _p_scorpion(self, s, x, y, br):
        body = (150, 110, 60)
        pygame.draw.ellipse(s, body, (x - 7, y + 4, 14, 7))
        pygame.draw.circle(s, body, (int(x + (6 if self.facing_right else -6)), y + 7), 3)
        pygame.draw.line(s, body, (x - 7, y + 7), (x - 13, y + 1), 2)

    def _p_heron(self, s, x, y, br):
        body = (176, 186, 196)
        pygame.draw.ellipse(s, body, (x - 10, y + 18, 22, 14))
        pygame.draw.line(s, (226, 190, 90), (x - 8, y + 30), (x - 8, y + 44), 2)
        pygame.draw.line(s, (226, 190, 90), (x + 4, y + 30), (x + 4, y + 44), 2)
        hx = x + 10 if self.facing_right else x - 10
        pygame.draw.line(s, body, (x, y + 20), (hx, y + 4), 4)
        pygame.draw.circle(s, body, (int(hx), int(y + 3)), 5)
        pygame.draw.polygon(s, (232, 180, 70),
                            [(hx + 5 * (1 if self.facing_right else -1), y + 3),
                             (hx + 16 * (1 if self.facing_right else -1), y + 5),
                             (hx + 5 * (1 if self.facing_right else -1), y + 7)])


class AnimalManager:
    def __init__(self, route):
        self.route = route
        self.animals = []
        self.spawn_timer = 0
        self.max_animals = 16

    def update(self, camera_x, train_x):
        self.spawn_timer += 1
        if self.spawn_timer >= 45 and len(self.animals) < self.max_animals:
            self.spawn_timer = 0
            self._try_spawn(camera_x)
        for a in self.animals:
            a.update(train_x)
        self.animals = [a for a in self.animals
                        if -SCREEN_WIDTH < a.x - camera_x < SCREEN_WIDTH * 2]

    def _try_spawn(self, camera_x):
        side = random.choice([-1, 1])
        spawn_x = camera_x + SCREEN_WIDTH / 2 + side * random.uniform(SCREEN_WIDTH * 0.6,
                                                                     SCREEN_WIDTH * 0.95)
        biome = self.route.get_biome_at(spawn_x)
        pool = BIOMES.get(biome, {}).get('animals', [])
        if not pool:
            return
        kind = random.choice(pool)
        # не спавним прямо на путях животных, которые бегают по земле слишком высоко
        self.animals.append(Animal(spawn_x, GROUND_Y, kind, biome))

    def draw(self, surface, camera_x, ground_y, night=0.0):
        for a in self.animals:
            a.draw(surface, camera_x, ground_y, night)
