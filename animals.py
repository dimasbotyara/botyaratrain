"""Система животных"""
import pygame
import random
import math
from config import *


class Animal:
    def __init__(self, x, y, animal_type, biome):
        self.x = x
        self.y = y
        self.type = animal_type
        self.biome = biome
        self.vx = random.uniform(-0.5, 0.5)
        self.vy = 0
        self.state = 'idle'  # idle, walking, running, flying
        self.frame = 0
        self.facing_right = random.choice([True, False])
        self.state_timer = random.randint(60, 180)
        self.scared = False
        self.ground_y = y
        
        # Размеры по типу
        self.sizes = {
            'deer': (40, 35),
            'rabbit': (18, 15),
            'fox': (30, 20),
            'bird': (15, 12),
            'camel': (50, 45),
            'scorpion': (12, 8),
            'lizard': (16, 8),
            'polar_bear': (50, 40),
            'owl': (18, 20),
            'wolf': (35, 28),
            'frog': (14, 12),
            'heron': (25, 40),
            'snake': (30, 8),
            'eagle': (40, 25),
            'goat': (32, 30),
            'bear': (45, 40),
        }
        
        self.width, self.height = self.sizes.get(animal_type, (20, 20))
        
        # Летающие животные
        self.flying = animal_type in ['bird', 'owl', 'eagle', 'heron']
        if self.flying:
            self.y = y - random.randint(50, 150)
            self.ground_y = self.y
            self.vy = random.uniform(-0.3, 0.3)
    
    def update(self, train_x):
        self.frame += 1
        self.state_timer -= 1
        
        # Проверка испуга от поезда
        dist_to_train = abs(self.x - train_x)
        if dist_to_train < 400 and not self.scared:
            self.scared = True
            self.state = 'running'
            # Убегаем от поезда
            if self.x < train_x:
                self.vx = -random.uniform(2, 4)
                self.facing_right = False
            else:
                self.vx = random.uniform(2, 4)
                self.facing_right = True
            self.state_timer = 180
        
        # Смена состояния
        if self.state_timer <= 0 and not self.scared:
            self.state = random.choice(['idle', 'walking', 'idle', 'walking'])
            self.state_timer = random.randint(60, 240)
            
            if self.state == 'walking':
                self.vx = random.uniform(-1, 1)
                self.facing_right = self.vx > 0
            else:
                self.vx = 0
        
        # Успокоение
        if self.scared and dist_to_train > 600:
            self.scared = False
            self.state = 'idle'
            self.vx = 0
        
        # Движение
        self.x += self.vx
        
        if self.flying:
            self.y += self.vy
            # Покачивание в воздухе
            self.y += math.sin(self.frame * 0.05) * 0.3
            if abs(self.y - self.ground_y) > 30:
                self.vy *= -0.8
        
        # Трение
        if not self.scared:
            self.vx *= 0.98
    
    def draw(self, surface, camera_x, ground_y, is_night):
        screen_x = self.x - camera_x
        
        if screen_x < -100 or screen_x > SCREEN_WIDTH + 100:
            return
        
        screen_y = ground_y - self.height if not self.flying else self.y
        
        # Определяем яркость (ночью темнее)
        brightness = 0.4 if is_night else 1.0
        
        # Рисуем животное в зависимости от типа
        if self.type == 'deer':
            self._draw_deer(surface, screen_x, screen_y, brightness)
        elif self.type == 'rabbit':
            self._draw_rabbit(surface, screen_x, screen_y, brightness)
        elif self.type == 'fox':
            self._draw_fox(surface, screen_x, screen_y, brightness)
        elif self.type == 'bird':
            self._draw_bird(surface, screen_x, screen_y, brightness)
        elif self.type == 'camel':
            self._draw_camel(surface, screen_x, screen_y, brightness)
        elif self.type == 'polar_bear':
            self._draw_polar_bear(surface, screen_x, screen_y, brightness)
        elif self.type == 'wolf':
            self._draw_wolf(surface, screen_x, screen_y, brightness)
        elif self.type == 'eagle':
            self._draw_eagle(surface, screen_x, screen_y, brightness)
        elif self.type == 'owl':
            self._draw_owl(surface, screen_x, screen_y, brightness)
        elif self.type == 'frog':
            self._draw_frog(surface, screen_x, screen_y, brightness)
        elif self.type == 'goat':
            self._draw_goat(surface, screen_x, screen_y, brightness)
        elif self.type == 'bear':
            self._draw_bear(surface, screen_x, screen_y, brightness)
        else:
            # Базовое животное (для остальных)
            self._draw_generic(surface, screen_x, screen_y, brightness)
    
    def _apply_brightness(self, color, brightness):
        return tuple(int(c * brightness) for c in color)
    
    def _draw_deer(self, surface, x, y, br):
        color = self._apply_brightness((160, 120, 80), br)
        # Тело
        body_w = 35 if self.facing_right else -35
        pygame.draw.ellipse(surface, color, (x - 17, y + 10, 35, 20))
        # Шея и голова
        neck_x = x + 12 if self.facing_right else x - 12
        pygame.draw.ellipse(surface, color, (neck_x - 5, y - 5, 12, 20))
        pygame.draw.ellipse(surface, color, (neck_x - 3, y - 12, 10, 12))
        # Рога
        antler_color = self._apply_brightness((100, 80, 50), br)
        pygame.draw.line(surface, antler_color, (neck_x, y - 12), (neck_x + 5, y - 25), 2)
        pygame.draw.line(surface, antler_color, (neck_x + 5, y - 25), (neck_x + 10, y - 20), 2)
        # Ноги
        leg_color = self._apply_brightness((140, 100, 60), br)
        offset = math.sin(self.frame * 0.2) * 3 if self.state == 'walking' or self.scared else 0
        pygame.draw.line(surface, leg_color, (x - 8, y + 25), (x - 8 + offset, y + 35), 3)
        pygame.draw.line(surface, leg_color, (x + 8, y + 25), (x + 8 - offset, y + 35), 3)
    
    def _draw_rabbit(self, surface, x, y, br):
        color = self._apply_brightness((200, 190, 180), br)
        # Тело
        pygame.draw.ellipse(surface, color, (x - 9, y + 2, 18, 13))
        # Голова
        head_x = x + 6 if self.facing_right else x - 6
        pygame.draw.ellipse(surface, color, (head_x - 5, y - 3, 10, 10))
        # Уши
        ear_color = self._apply_brightness((220, 180, 180), br)
        pygame.draw.ellipse(surface, ear_color, (head_x - 2, y - 14, 4, 12))
        pygame.draw.ellipse(surface, ear_color, (head_x + 2, y - 12, 4, 10))
    
    def _draw_fox(self, surface, x, y, br):
        color = self._apply_brightness((220, 130, 50), br)
        white = self._apply_brightness((240, 230, 220), br)
        # Тело
        pygame.draw.ellipse(surface, color, (x - 15, y + 5, 30, 15))
        # Хвост
        tail_x = x - 18 if self.facing_right else x + 18
        pygame.draw.ellipse(surface, color, (tail_x - 8, y + 2, 18, 10))
        pygame.draw.ellipse(surface, white, (tail_x - 10 if self.facing_right else tail_x + 2, y + 4, 6, 6))
        # Голова
        head_x = x + 12 if self.facing_right else x - 12
        pygame.draw.ellipse(surface, color, (head_x - 6, y, 14, 12))
        # Мордочка
        pygame.draw.ellipse(surface, white, (head_x - 3, y + 4, 8, 6))
    
    def _draw_bird(self, surface, x, y, br):
        color = self._apply_brightness((80, 120, 180), br)
        # Тело
        pygame.draw.ellipse(surface, color, (x - 7, y + 2, 14, 10))
        # Голова
        pygame.draw.circle(surface, color, (x + 5 if self.facing_right else x - 5, int(y + 3)), 5)
        # Крылья (анимация)
        wing_offset = math.sin(self.frame * 0.3) * 8
        wing_y = y - 2 + wing_offset
        pygame.draw.ellipse(surface, color, (x - 10, wing_y, 20, 6))
        # Клюв
        beak_color = self._apply_brightness((255, 200, 50), br)
        beak_x = x + 9 if self.facing_right else x - 9
        pygame.draw.polygon(surface, beak_color, [
            (beak_x, y + 3),
            (beak_x + (5 if self.facing_right else -5), y + 4),
            (beak_x, y + 5)
        ])
    
    def _draw_camel(self, surface, x, y, br):
        color = self._apply_brightness((180, 150, 100), br)
        # Тело с горбами
        pygame.draw.ellipse(surface, color, (x - 25, y + 15, 50, 25))
        # Горбы
        pygame.draw.ellipse(surface, color, (x - 15, y + 5, 18, 18))
        pygame.draw.ellipse(surface, color, (x + 5, y + 8, 15, 15))
        # Шея и голова
        neck_x = x + 20 if self.facing_right else x - 20
        pygame.draw.ellipse(surface, color, (neck_x - 5, y - 5, 10, 25))
        pygame.draw.ellipse(surface, color, (neck_x - 4, y - 12, 12, 10))
        # Ноги
        leg_color = self._apply_brightness((160, 130, 80), br)
        for lx in [-15, -5, 5, 15]:
            pygame.draw.line(surface, leg_color, (x + lx, y + 35), (x + lx, y + 45), 3)
    
    def _draw_polar_bear(self, surface, x, y, br):
        color = self._apply_brightness((240, 245, 250), br)
        # Тело
        pygame.draw.ellipse(surface, color, (x - 25, y + 10, 50, 30))
        # Голова
        head_x = x + 20 if self.facing_right else x - 20
        pygame.draw.ellipse(surface, color, (head_x - 12, y + 5, 25, 20))
        # Нос
        pygame.draw.circle(surface, (30, 30, 30), (head_x + (8 if self.facing_right else -8), int(y + 15)), 3)
        # Глаза
        pygame.draw.circle(surface, (30, 30, 30), (head_x + (3 if self.facing_right else -3), int(y + 10)), 2)
        # Ноги
        for lx in [-18, -8, 8, 18]:
            pygame.draw.ellipse(surface, color, (x + lx - 5, y + 35, 10, 8))
    
    def _draw_wolf(self, surface, x, y, br):
        color = self._apply_brightness((100, 100, 110), br)
        light = self._apply_brightness((150, 150, 160), br)
        # Тело
        pygame.draw.ellipse(surface, color, (x - 17, y + 8, 35, 18))
        pygame.draw.ellipse(surface, light, (x - 15, y + 12, 20, 10))
        # Голова
        head_x = x + 15 if self.facing_right else x - 15
        pygame.draw.ellipse(surface, color, (head_x - 8, y + 2, 18, 14))
        # Уши
        ear_dir = 1 if self.facing_right else -1
        pygame.draw.polygon(surface, color, [
            (head_x - 3 * ear_dir, y + 2),
            (head_x - 6 * ear_dir, y - 8),
            (head_x + 2 * ear_dir, y + 2)
        ])
        # Хвост
        tail_x = x - 20 if self.facing_right else x + 20
        pygame.draw.ellipse(surface, color, (tail_x - 5, y + 5, 15, 8))
    
    def _draw_eagle(self, surface, x, y, br):
        color = self._apply_brightness((80, 60, 40), br)
        white = self._apply_brightness((240, 240, 240), br)
        # Тело
        pygame.draw.ellipse(surface, color, (x - 12, y + 5, 25, 15))
        # Голова (белая)
        head_x = x + 10 if self.facing_right else x - 10
        pygame.draw.ellipse(surface, white, (head_x - 6, y, 14, 12))
        # Клюв
        beak_x = head_x + 6 if self.facing_right else head_x - 6
        pygame.draw.polygon(surface, (255, 200, 50), [
            (beak_x, y + 5),
            (beak_x + (8 if self.facing_right else -8), y + 6),
            (beak_x, y + 9)
        ])
        # Крылья
        wing_offset = math.sin(self.frame * 0.15) * 15
        pygame.draw.ellipse(surface, color, (x - 20, y - 5 + wing_offset, 40, 12))
    
    def _draw_owl(self, surface, x, y, br):
        color = self._apply_brightness((120, 100, 70), br)
        white = self._apply_brightness((250, 250, 240), br)
        # Тело
        pygame.draw.ellipse(surface, color, (x - 9, y + 5, 18, 18))
        # Голова
        pygame.draw.ellipse(surface, color, (x - 10, y - 5, 20, 18))
        # Глаза (большие)
        pygame.draw.circle(surface, white, (x - 4, int(y + 2)), 5)
        pygame.draw.circle(surface, white, (x + 4, int(y + 2)), 5)
        pygame.draw.circle(surface, (30, 30, 30), (x - 4, int(y + 2)), 2)
        pygame.draw.circle(surface, (30, 30, 30), (x + 4, int(y + 2)), 2)
        # Ушки
        pygame.draw.polygon(surface, color, [(x - 8, y - 5), (x - 10, y - 15), (x - 2, y - 5)])
        pygame.draw.polygon(surface, color, [(x + 8, y - 5), (x + 10, y - 15), (x + 2, y - 5)])
    
    def _draw_frog(self, surface, x, y, br):
        color = self._apply_brightness((60, 140, 60), br)
        # Тело
        pygame.draw.ellipse(surface, color, (x - 7, y + 3, 14, 10))
        # Голова
        pygame.draw.ellipse(surface, color, (x - 5, y - 2, 10, 8))
        # Глаза
        pygame.draw.circle(surface, (200, 200, 50), (x - 2, int(y - 2)), 3)
        pygame.draw.circle(surface, (200, 200, 50), (x + 2, int(y - 2)), 3)
        pygame.draw.circle(surface, (30, 30, 30), (x - 2, int(y - 2)), 1)
        pygame.draw.circle(surface, (30, 30, 30), (x + 2, int(y - 2)), 1)
    
    def _draw_goat(self, surface, x, y, br):
        color = self._apply_brightness((180, 175, 165), br)
        # Тело
        pygame.draw.ellipse(surface, color, (x - 16, y + 8, 32, 20))
        # Голова
        head_x = x + 14 if self.facing_right else x - 14
        pygame.draw.ellipse(surface, color, (head_x - 7, y + 2, 14, 14))
        # Рога
        horn_color = self._apply_brightness((100, 90, 70), br)
        horn_dir = 1 if self.facing_right else -1
        pygame.draw.arc(surface, horn_color, (head_x - 8, y - 10, 10, 15), 0, 3.14, 2)
        pygame.draw.arc(surface, horn_color, (head_x, y - 10, 10, 15), 0, 3.14, 2)
        # Ноги
        leg_color = self._apply_brightness((150, 145, 135), br)
        for lx in [-10, -3, 3, 10]:
            pygame.draw.line(surface, leg_color, (x + lx, y + 25), (x + lx, y + 32), 3)
    
    def _draw_bear(self, surface, x, y, br):
        color = self._apply_brightness((100, 70, 50), br)
        # Тело
        pygame.draw.ellipse(surface, color, (x - 22, y + 10, 45, 28))
        # Голова
        head_x = x + 18 if self.facing_right else x - 18
        pygame.draw.ellipse(surface, color, (head_x - 12, y + 5, 24, 22))
        # Уши
        pygame.draw.circle(surface, color, (head_x - 8, int(y + 3)), 5)
        pygame.draw.circle(surface, color, (head_x + 8, int(y + 3)), 5)
        # Морда
        light = self._apply_brightness((140, 110, 80), br)
        pygame.draw.ellipse(surface, light, (head_x - 4, y + 12, 10, 8))
        pygame.draw.circle(surface, (30, 30, 30), (head_x, int(y + 14)), 3)
        # Ноги
        for lx in [-15, -5, 5, 15]:
            pygame.draw.ellipse(surface, color, (x + lx - 5, y + 33, 10, 8))
    
    def _draw_generic(self, surface, x, y, br):
        color = self._apply_brightness((150, 150, 150), br)
        pygame.draw.ellipse(surface, color, (x - self.width // 2, y, self.width, self.height))


class AnimalManager:
    def __init__(self, route):
        self.route = route
        self.animals = []
        self.spawn_timer = 0
        self.max_animals = 30
    
    def update(self, camera_x, train_x):
        self.spawn_timer += 1
        
        # Спавн новых животных
        if self.spawn_timer >= 120 and len(self.animals) < self.max_animals:
            self.spawn_timer = 0
            self._try_spawn(camera_x)
        
        # Обновление животных
        for animal in self.animals:
            animal.update(train_x)
        
        # Удаление далёких животных
        self.animals = [a for a in self.animals if abs(a.x - camera_x) < SCREEN_WIDTH * 2]
    
    def _try_spawn(self, camera_x):
        # Случайная позиция рядом с камерой
        spawn_x = camera_x + random.choice([-1, 1]) * random.randint(SCREEN_WIDTH, SCREEN_WIDTH + 500)
        
        biome = self.route.get_biome_at(spawn_x)
        biome_data = BIOMES.get(biome)
        
        if biome_data and 'animals' in biome_data and biome_data['animals']:
            animal_type = random.choice(biome_data['animals'])
            ground_y = SCREEN_HEIGHT - TRAIN_Y_OFFSET + 15
            
            animal = Animal(spawn_x, ground_y, animal_type, biome)
            self.animals.append(animal)
    
    def draw(self, surface, camera_x, ground_y, is_night):
        for animal in self.animals:
            animal.draw(surface, camera_x, ground_y, is_night)