"""Мосты и туннели"""
import pygame
import random
import math
from config import *


class Structure:
    def __init__(self, x, length, struct_type):
        self.x = x
        self.length = length
        self.type = struct_type  # 'bridge' or 'tunnel'
        self.end_x = x + length
    
    def contains(self, pos_x):
        return self.x <= pos_x <= self.end_x
    
    def draw(self, surface, camera_x, train_y, is_night, train_x):
        if self.type == 'bridge':
            self._draw_bridge(surface, camera_x, train_y, is_night)
        else:
            self._draw_tunnel(surface, camera_x, train_y, is_night, train_x)
    
    def _draw_bridge(self, surface, camera_x, train_y, is_night):
        start_sx = self.x - camera_x
        end_sx = self.end_x - camera_x
        
        if end_sx < -100 or start_sx > SCREEN_WIDTH + 100:
            return
        
        ground_y = train_y + 15
        water_y = ground_y + 40
        bridge_y = ground_y - 10
        
        brightness = 0.5 if is_night else 1.0
        
        # Вода под мостом
        water_color = tuple(int(c * brightness) for c in (60, 100, 150))
        water_rect = pygame.Rect(start_sx, water_y, end_sx - start_sx, 60)
        pygame.draw.rect(surface, water_color, water_rect)
        
        # Волны
        wave_color = tuple(int(c * brightness) for c in (80, 130, 180))
        for i in range(int(start_sx), int(end_sx), 30):
            wave_offset = math.sin((i + pygame.time.get_ticks() * 0.002)) * 3
            pygame.draw.arc(surface, wave_color, 
                          (i, water_y + 5 + wave_offset, 25, 10), 0, math.pi, 2)
        
        # Опоры моста
        pillar_color = tuple(int(c * brightness) for c in (100, 95, 85))
        pillar_width = 20
        num_pillars = max(2, int(self.length / 150))
        
        for i in range(num_pillars):
            px = start_sx + (end_sx - start_sx) * i / (num_pillars - 1) if num_pillars > 1 else start_sx + self.length / 2
            pygame.draw.rect(surface, pillar_color, 
                           (px - pillar_width // 2, bridge_y, pillar_width, water_y - bridge_y + 30))
            # Верхняя часть опоры
            cap_color = tuple(int(c * brightness) for c in (120, 115, 105))
            pygame.draw.rect(surface, cap_color,
                           (px - pillar_width // 2 - 5, bridge_y - 5, pillar_width + 10, 10))
        
        # Настил моста
        deck_color = tuple(int(c * brightness) for c in (80, 70, 55))
        pygame.draw.rect(surface, deck_color, (start_sx - 10, bridge_y - 15, end_sx - start_sx + 20, 20))
        
        # Перила
        rail_color = tuple(int(c * brightness) for c in (60, 55, 45))
        pygame.draw.rect(surface, rail_color, (start_sx - 10, bridge_y - 40, end_sx - start_sx + 20, 5))
        
        # Стойки перил
        for i in range(int(start_sx), int(end_sx), 40):
            pygame.draw.rect(surface, rail_color, (i, bridge_y - 40, 4, 25))
        
        # Рельсы на мосту
        rail_color = tuple(int(c * brightness) for c in (140, 140, 145))
        pygame.draw.rect(surface, rail_color, (start_sx, bridge_y - 8, end_sx - start_sx, 3))
        pygame.draw.rect(surface, rail_color, (start_sx, bridge_y - 2, end_sx - start_sx, 3))
        
        # Въезды
        self._draw_bridge_entrance(surface, start_sx - 30, bridge_y, ground_y, brightness, True)
        self._draw_bridge_entrance(surface, end_sx, bridge_y, ground_y, brightness, False)
    
    def _draw_bridge_entrance(self, surface, x, bridge_y, ground_y, brightness, is_start):
        color = tuple(int(c * brightness) for c in (90, 85, 75))
        points = [
            (x, ground_y),
            (x + 30 if is_start else x, bridge_y),
            (x + 30, bridge_y) if is_start else (x + 30, ground_y),
        ]
        if is_start:
            points = [(x, ground_y), (x + 30, bridge_y - 15), (x + 30, ground_y)]
        else:
            points = [(x, bridge_y - 15), (x + 30, ground_y), (x, ground_y)]
        pygame.draw.polygon(surface, color, points)
    
    def _draw_tunnel(self, surface, camera_x, train_y, is_night, train_x):
        start_sx = self.x - camera_x
        end_sx = self.end_x - camera_x
        
        if end_sx < -100 or start_sx > SCREEN_WIDTH + 100:
            return
        
        ground_y = train_y + 15
        tunnel_height = 120
        tunnel_top = ground_y - tunnel_height
        
        brightness = 0.6 if is_night else 1.0
        
        # Гора / холм над туннелем
        mountain_color = tuple(int(c * brightness) for c in (100, 95, 85))
        mountain_points = [
            (start_sx - 50, ground_y),
            (start_sx, tunnel_top + 20),
            ((start_sx + end_sx) / 2, tunnel_top - 60),
            (end_sx, tunnel_top + 20),
            (end_sx + 50, ground_y),
        ]
        pygame.draw.polygon(surface, mountain_color, mountain_points)
        
        # Снег на вершине (если достаточно высоко)
        snow_points = [
            ((start_sx + end_sx) / 2 - 40, tunnel_top - 30),
            ((start_sx + end_sx) / 2, tunnel_top - 60),
            ((start_sx + end_sx) / 2 + 40, tunnel_top - 30),
        ]
        pygame.draw.polygon(surface, (240, 245, 250), snow_points)
        
        # Тёмное нутро туннеля
        inner_color = (20, 18, 15)
        pygame.draw.rect(surface, inner_color, 
                        (start_sx + 15, ground_y - tunnel_height + 30, 
                         end_sx - start_sx - 30, tunnel_height - 15))
        
        # Порталы туннеля (арки)
        self._draw_tunnel_portal(surface, start_sx, ground_y, tunnel_height, brightness, True)
        self._draw_tunnel_portal(surface, end_sx, ground_y, tunnel_height, brightness, False)
        
        # Если поезд внутри туннеля - затемнение
        if self.contains(train_x):
            # Рисуем рельсы внутри
            rail_y = ground_y - 3
            rail_color = tuple(int(c * 0.3) for c in (140, 140, 145))
            pygame.draw.rect(surface, rail_color, (start_sx + 20, rail_y - 2, end_sx - start_sx - 40, 2))
            pygame.draw.rect(surface, rail_color, (start_sx + 20, rail_y + 4, end_sx - start_sx - 40, 2))
            
            # Огни в туннеле
            for i in range(int(start_sx + 50), int(end_sx - 50), 100):
                light_color = (255, 200, 100, 100)
                light_surf = pygame.Surface((30, 30), pygame.SRCALPHA)
                pygame.draw.circle(light_surf, light_color, (15, 15), 15)
                surface.blit(light_surf, (i - 15, ground_y - tunnel_height + 40))
                # Сам фонарь
                pygame.draw.circle(surface, (255, 220, 150), (i, ground_y - tunnel_height + 45), 5)
    
    def _draw_tunnel_portal(self, surface, x, ground_y, tunnel_height, brightness, is_start):
        portal_width = 30
        arch_color = tuple(int(c * brightness) for c in (80, 75, 65))
        stone_color = tuple(int(c * brightness) for c in (110, 105, 95))
        
        px = x if is_start else x - portal_width
        
        # Каменная арка
        pygame.draw.rect(surface, stone_color, (px - 5, ground_y - tunnel_height + 20, portal_width + 10, tunnel_height - 5))
        
        # Тёмный вход
        pygame.draw.rect(surface, (15, 12, 10), (px, ground_y - tunnel_height + 30, portal_width, tunnel_height - 20))
        
        # Арочный свод
        arch_rect = pygame.Rect(px - 5, ground_y - tunnel_height, portal_width + 10, 60)
        pygame.draw.arc(surface, arch_color, arch_rect, 0, math.pi, 8)
        
        # Декоративные камни
        for i in range(3):
            stone_x = px + i * 10
            stone_y = ground_y - tunnel_height + 25 + i * 5
            pygame.draw.rect(surface, arch_color, (stone_x, stone_y, 8, 6))


class StructureManager:
    def __init__(self, loop_length):
        self.loop_length = loop_length
        self.structures = []
        self._generate_structures()
    
    def _generate_structures(self):
        """Генерация мостов и туннелей для одного кольца"""
        x = 1500  # Начинаем после первой станции
        
        while x < self.loop_length - 2000:
            # Случайный выбор структуры
            if random.random() < 0.4:  # 40% шанс структуры
                struct_type = random.choice(['bridge', 'tunnel'])
                config = STRUCTURE_TYPES[struct_type]
                length = random.randint(config['min_length'], config['max_length'])
                
                self.structures.append(Structure(x, length, struct_type))
                x += length + random.randint(2000, 4000)  # Минимум 2км между структурами
            else:
                x += random.randint(1000, 2000)
    
    def get_structures_in_range(self, start_x, end_x, loop_num):
        """Получить структуры в диапазоне (с учётом кольца)"""
        result = []
        
        for struct in self.structures:
            world_x = loop_num * self.loop_length + struct.x
            world_end_x = loop_num * self.loop_length + struct.end_x
            
            if world_end_x >= start_x and world_x <= end_x:
                # Создаём копию с мировыми координатами
                world_struct = Structure(world_x, struct.length, struct.type)
                result.append(world_struct)
        
        return result
    
    def is_on_bridge(self, world_x):
        """Проверка, находится ли позиция на мосту"""
        local_x = world_x % self.loop_length
        for struct in self.structures:
            if struct.type == 'bridge' and struct.contains(local_x):
                return True
        return False
    
    def is_in_tunnel(self, world_x):
        """Проверка, находится ли позиция в туннеле"""
        local_x = world_x % self.loop_length
        for struct in self.structures:
            if struct.type == 'tunnel' and struct.contains(local_x):
                return True
        return False