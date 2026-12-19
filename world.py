"""Мир с поддержкой дня/ночи, мостов и туннелей"""
import pygame
import random
import math
from config import *


class WorldObject:
    def __init__(self, local_x, obj_type, biome, variant=0):
        self.local_x = local_x
        self.type = obj_type
        self.biome = biome
        self.variant = variant
        self.y_offset = random.uniform(-5, 5)


class World:
    def __init__(self, loop_route):
        self.route = loop_route
        self.objects = []
        self.clouds = []
        self.mountains_bg = []
        self.stars = []
        self.loop_length = loop_route.loop_length
        self.generate()
    
    def generate(self):
        """Генерация объектов для одного кольца"""
        x = 0
        while x < self.loop_length:
            biome = self.route.get_biome_at(x)
            
            if biome == 'desert':
                if random.random() < 0.025:
                    self.objects.append(WorldObject(x, 'cactus', biome, random.randint(0, 2)))
            elif biome == 'swamp':
                if random.random() < 0.06:
                    self.objects.append(WorldObject(x, 'tree', biome, random.randint(0, 1)))
                if random.random() < 0.04:
                    self.objects.append(WorldObject(x, 'bush', biome))
            else:
                if random.random() < 0.05:
                    self.objects.append(WorldObject(x, 'tree', biome, random.randint(0, 2)))
                if random.random() < 0.03:
                    self.objects.append(WorldObject(x, 'bush', biome))
            
            if random.random() < 0.015:
                self.objects.append(WorldObject(x, 'rock', biome, random.randint(0, 1)))
            if random.random() < 0.01:
                self.objects.append(WorldObject(x, 'pole', biome))
            if random.random() < 0.004:
                self.objects.append(WorldObject(x, 'house', biome))
            
            x += random.randint(40, 100)
        
        # Облака
        for _ in range(200):
            self.clouds.append({
                'x': random.uniform(-500, SCREEN_WIDTH + 500),
                'y': random.uniform(30, 150),
                'w': random.uniform(80, 200),
                'h': random.uniform(25, 50),
                'speed': random.uniform(0.03, 0.12),
            })
        
        # Горы
        for i in range(400):
            self.mountains_bg.append({
                'x': i * 200 + random.uniform(-50, 50),
                'height': random.uniform(80, 200),
                'width': random.uniform(150, 350),
            })
        
        # Звёзды (для ночи)
        for _ in range(150):
            self.stars.append({
                'x': random.uniform(0, SCREEN_WIDTH),
                'y': random.uniform(10, 250),
                'size': random.uniform(1, 3),
                'twinkle_offset': random.uniform(0, math.pi * 2),
            })
    
    def update(self):
        for cloud in self.clouds:
            cloud['x'] += cloud['speed']
            if cloud['x'] > SCREEN_WIDTH + 300:
                cloud['x'] = -300
    
    def get_biome_at(self, world_x):
        return self.route.get_biome_at(world_x)
    
    def get_biome_data(self, world_x):
        return self.route.get_biome_data(world_x)
    
    def get_sky_color(self, biome_data, time_ratio):
        """Получить цвет неба в зависимости от времени суток"""
        day_color = biome_data['sky_color']
        night_color = biome_data.get('sky_night', (15, 20, 40))
        
        # Определяем фазу дня
        if SUNRISE_START <= time_ratio < SUNRISE_END:
            # Рассвет
            t = (time_ratio - SUNRISE_START) / (SUNRISE_END - SUNRISE_START)
            sunrise_color = (255, 180, 120)
            if t < 0.5:
                return self._lerp_color(night_color, sunrise_color, t * 2)
            else:
                return self._lerp_color(sunrise_color, day_color, (t - 0.5) * 2)
        elif SUNRISE_END <= time_ratio < SUNSET_START:
            # День
            return day_color
        elif SUNSET_START <= time_ratio < SUNSET_END:
            # Закат
            t = (time_ratio - SUNSET_START) / (SUNSET_END - SUNSET_START)
            sunset_color = (255, 140, 80)
            if t < 0.5:
                return self._lerp_color(day_color, sunset_color, t * 2)
            else:
                return self._lerp_color(sunset_color, night_color, (t - 0.5) * 2)
        else:
            # Ночь
            return night_color
    
    def _lerp_color(self, c1, c2, t):
        """Линейная интерполяция между цветами"""
        return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    
    def is_night(self, time_ratio):
        """Проверка, ночь ли сейчас"""
        return time_ratio < SUNRISE_START or time_ratio >= SUNSET_END
    
    def draw_background(self, surface, camera_x, time_ratio):
        center_x = camera_x + SCREEN_WIDTH // 2
        biome = self.get_biome_data(center_x)
        train_y = SCREEN_HEIGHT - TRAIN_Y_OFFSET
        
        is_night = self.is_night(time_ratio)
        sky_color = self.get_sky_color(biome, time_ratio)
        
        # === Градиентное небо ===
        sky_bottom = tuple(min(255, c + 30) for c in sky_color)
        for y in range(0, train_y + 10):
            ratio = y / (train_y + 10)
            color = self._lerp_color(sky_color, sky_bottom, ratio)
            pygame.draw.line(surface, color, (0, y), (SCREEN_WIDTH, y))
        
        # === Звёзды (ночью) ===
        if is_night:
            self._draw_stars(surface, time_ratio)
        
        # === Луна или Солнце ===
        self._draw_celestial_body(surface, time_ratio, biome)
        
        # === Горы ===
        self._draw_mountains(surface, camera_x, biome, train_y, time_ratio)
        
        # === Облака ===
        if not is_night or time_ratio > SUNSET_END - 0.05:
            self._draw_clouds(surface, camera_x, self.get_biome_at(center_x), time_ratio)
    
    def _draw_stars(self, surface, time_ratio):
        # Яркость звёзд
        if time_ratio < SUNRISE_START:
            alpha = 1.0
        elif time_ratio < SUNRISE_END:
            alpha = 1.0 - (time_ratio - SUNRISE_START) / (SUNRISE_END - SUNRISE_START)
        elif time_ratio >= SUNSET_END:
            alpha = 1.0
        elif time_ratio >= SUNSET_START:
            alpha = (time_ratio - SUNSET_START) / (SUNSET_END - SUNSET_START)
        else:
            alpha = 0
        
        if alpha <= 0:
            return
        
        frame = pygame.time.get_ticks() / 1000
        
        for star in self.stars:
            # Мерцание
            twinkle = 0.5 + 0.5 * math.sin(frame * 2 + star['twinkle_offset'])
            brightness = int(255 * alpha * twinkle)
            
            color = (brightness, brightness, min(255, brightness + 30))
            pygame.draw.circle(surface, color, 
                             (int(star['x']), int(star['y'])), 
                             max(1, int(star['size'] * twinkle)))
    
    def _draw_celestial_body(self, surface, time_ratio, biome):
        # Позиция солнца/луны по дуге
        if SUNRISE_START <= time_ratio < SUNSET_END:
            # Солнце
            t = (time_ratio - SUNRISE_START) / (SUNSET_END - SUNRISE_START)
            x = SCREEN_WIDTH * 0.1 + t * SCREEN_WIDTH * 0.8
            y = 250 - math.sin(t * math.pi) * 200
            
            # Цвет солнца
            if time_ratio < SUNRISE_END:
                sun_color = (255, 180, 100)
            elif time_ratio > SUNSET_START:
                sun_color = (255, 140, 80)
            else:
                sun_color = (255, 240, 180)
            
            # Свечение
            for r in range(60, 0, -5):
                alpha = max(5, 40 - r // 2)
                glow = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
                pygame.draw.circle(glow, (*sun_color, alpha), (r, r), r)
                surface.blit(glow, (int(x) - r, int(y) - r))
            
            pygame.draw.circle(surface, sun_color, (int(x), int(y)), 35)
        else:
            # Луна
            if time_ratio >= SUNSET_END:
                t = (time_ratio - SUNSET_END) / (1.0 - SUNSET_END + SUNRISE_START)
            else:
                t = (time_ratio + 1.0 - SUNSET_END) / (1.0 - SUNSET_END + SUNRISE_START)
            
            x = SCREEN_WIDTH * 0.1 + t * SCREEN_WIDTH * 0.8
            y = 200 - math.sin(t * math.pi) * 150
            
            # Луна с кратерами
            moon_color = (230, 230, 220)
            pygame.draw.circle(surface, moon_color, (int(x), int(y)), 30)
            
            # Кратеры
            crater_color = (200, 200, 190)
            pygame.draw.circle(surface, crater_color, (int(x) - 8, int(y) - 5), 6)
            pygame.draw.circle(surface, crater_color, (int(x) + 10, int(y) + 8), 4)
            pygame.draw.circle(surface, crater_color, (int(x) + 5, int(y) - 10), 3)
            
            # Свечение луны
            glow = pygame.Surface((80, 80), pygame.SRCALPHA)
            pygame.draw.circle(glow, (200, 200, 255, 20), (40, 40), 40)
            surface.blit(glow, (int(x) - 40, int(y) - 40))
    
    def _draw_mountains(self, surface, camera_x, biome, base_y, time_ratio):
        parallax = 0.12
        is_night = self.is_night(time_ratio)
        brightness = 0.4 if is_night else 1.0
        
        for mt in self.mountains_bg:
            sx = mt['x'] - camera_x * parallax
            sx = sx % (SCREEN_WIDTH * 4) - SCREEN_WIDTH
            
            if sx < -mt['width'] or sx > SCREEN_WIDTH + mt['width']:
                continue
            
            base_color = biome['ground_color']
            color = tuple(int(min(255, (c + 50) * brightness)) for c in base_color)
            
            points = [
                (sx, base_y),
                (sx + mt['width'] * 0.5, base_y - mt['height']),
                (sx + mt['width'], base_y),
            ]
            pygame.draw.polygon(surface, color, [(int(p[0]), int(p[1])) for p in points])
            
            if mt['height'] > 130:
                peak = (sx + mt['width'] * 0.5, base_y - mt['height'])
                snow_pts = [
                    peak,
                    (peak[0] - mt['width'] * 0.07, peak[1] + mt['height'] * 0.18),
                    (peak[0] + mt['width'] * 0.07, peak[1] + mt['height'] * 0.18),
                ]
                snow_color = (235, 240, 250) if not is_night else (180, 185, 200)
                pygame.draw.polygon(surface, snow_color,
                                  [(int(p[0]), int(p[1])) for p in snow_pts])
    
    def _draw_clouds(self, surface, camera_x, biome_key, time_ratio):
        is_night = self.is_night(time_ratio)
        
        for cloud in self.clouds:
            sx = cloud['x']
            if sx < -cloud['w'] or sx > SCREEN_WIDTH + cloud['w']:
                continue
            
            if is_night:
                alpha = 60
                cloud_color = (100, 105, 120, alpha)
            elif time_ratio < SUNRISE_END or time_ratio > SUNSET_START:
                alpha = 180
                cloud_color = (255, 200, 180, alpha)
            else:
                alpha = 180
                if biome_key == 'swamp':
                    cloud_color = (180, 185, 175, alpha)
                else:
                    cloud_color = (255, 255, 255, alpha)
            
            cloud_surf = pygame.Surface((int(cloud['w'] + 40), int(cloud['h'] * 2 + 20)), pygame.SRCALPHA)
            cx = (cloud['w'] + 40) / 2
            cy = cloud['h'] + 10
            
            for dx, dy, r in [(-20, 0, cloud['h'] * 0.7), (0, -5, cloud['h'] * 0.9),
                              (25, 0, cloud['h'] * 0.6), (10, 5, cloud['h'] * 0.5),
                              (-10, 3, cloud['h'] * 0.55)]:
                pygame.draw.circle(cloud_surf, cloud_color,
                                 (int(cx + dx), int(cy + dy)), int(max(5, r)))
            surface.blit(cloud_surf, (int(sx), int(cloud['y'])))
    
    def draw_ground(self, surface, camera_x, train_y, time_ratio, structures=None):
        center_x = camera_x + SCREEN_WIDTH // 2
        biome = self.get_biome_data(center_x)
        ground_y = train_y + 15
        is_night = self.is_night(time_ratio)
        brightness = 0.5 if is_night else 1.0
        
        def apply_br(color):
            return tuple(int(c * brightness) for c in color)
        
        # Проверяем, есть ли мост в видимой области
        on_bridge_areas = []
        if structures:
            for struct in structures:
                if struct.type == 'bridge':
                    start_sx = struct.x - camera_x
                    end_sx = struct.end_x - camera_x
                    on_bridge_areas.append((start_sx, end_sx))
        
        # Основная земля (с пропусками для мостов)
        if on_bridge_areas:
            # Рисуем землю с пропусками
            last_x = 0
            for start_sx, end_sx in sorted(on_bridge_areas):
                if start_sx > last_x:
                    pygame.draw.rect(surface, apply_br(biome['ground_color']),
                                   (last_x, ground_y, start_sx - last_x, SCREEN_HEIGHT - ground_y))
                    pygame.draw.rect(surface, apply_br(biome['ground_color2']),
                                   (last_x, ground_y + 25, start_sx - last_x, SCREEN_HEIGHT - ground_y - 25))
                last_x = end_sx
            if last_x < SCREEN_WIDTH:
                pygame.draw.rect(surface, apply_br(biome['ground_color']),
                               (last_x, ground_y, SCREEN_WIDTH - last_x, SCREEN_HEIGHT - ground_y))
                pygame.draw.rect(surface, apply_br(biome['ground_color2']),
                               (last_x, ground_y + 25, SCREEN_WIDTH - last_x, SCREEN_HEIGHT - ground_y - 25))
        else:
            pygame.draw.rect(surface, apply_br(biome['ground_color']),
                           (0, ground_y, SCREEN_WIDTH, SCREEN_HEIGHT - ground_y))
            pygame.draw.rect(surface, apply_br(biome['ground_color2']),
                           (0, ground_y + 25, SCREEN_WIDTH, SCREEN_HEIGHT - ground_y - 25))
        
        # Рельсы
        self._draw_rails(surface, camera_x, ground_y, brightness, on_bridge_areas)
        
        # Текстура поверхности
        biome_key = self.get_biome_at(center_x)
        if biome_key in ['forest', 'swamp']:
            for i in range(0, SCREEN_WIDTH, 15):
                # Пропускаем мосты
                skip = False
                for start_sx, end_sx in on_bridge_areas:
                    if start_sx - 20 <= i <= end_sx + 20:
                        skip = True
                        break
                if skip:
                    continue
                
                h = 4 + math.sin((camera_x + i) * 0.15) * 3
                gc = tuple(max(0, min(255, int(c * brightness) + random.randint(-8, 8))) 
                          for c in biome['ground_color'])
                pygame.draw.line(surface, gc, (i, ground_y), (i + 2, ground_y - int(h)), 2)
    
    def _draw_rails(self, surface, camera_x, ground_y, brightness, skip_areas=None):
        if skip_areas is None:
            skip_areas = []
        
        rail_y = ground_y - 3
        
        def apply_br(color):
            return tuple(int(c * brightness) for c in color)
        
        # Гравийная насыпь
        for i in range(0, SCREEN_WIDTH, 5):
            skip = False
            for start_sx, end_sx in skip_areas:
                if start_sx <= i <= end_sx:
                    skip = True
                    break
            if not skip:
                pygame.draw.rect(surface, apply_br((140, 130, 120)), (i, rail_y - 6, 5, 14))
        
        # Шпалы
        start_x = int(camera_x // 30) * 30
        for wx in range(start_x, start_x + SCREEN_WIDTH + 60, 30):
            sx = wx - camera_x
            
            skip = False
            for start_sx, end_sx in skip_areas:
                if start_sx <= sx <= end_sx:
                    skip = True
                    break
            if not skip:
                pygame.draw.rect(surface, apply_br(DARK_BROWN), (int(sx) - 2, rail_y - 4, 22, 10))
        
        # Рельсы (рисуем везде, включая мосты)
        pygame.draw.rect(surface, apply_br((140, 140, 145)), (0, rail_y - 5, SCREEN_WIDTH, 3))
        pygame.draw.rect(surface, apply_br((140, 140, 145)), (0, rail_y + 3, SCREEN_WIDTH, 3))
        pygame.draw.rect(surface, apply_br((170, 170, 180)), (0, rail_y - 5, SCREEN_WIDTH, 1))
        pygame.draw.rect(surface, apply_br((170, 170, 180)), (0, rail_y + 3, SCREEN_WIDTH, 1))
    
    def draw_objects(self, surface, camera_x, train_y, time_ratio):
        ground_y = train_y + 15
        loop_num = int(camera_x // self.loop_length)
        is_night = self.is_night(time_ratio)
        brightness = 0.5 if is_night else 1.0
        
        for obj in self.objects:
            for loop_offset in [-1, 0, 1]:
                world_x = (loop_num + loop_offset) * self.loop_length + obj.local_x
                sx = world_x - camera_x
                
                if sx < -100 or sx > SCREEN_WIDTH + 100:
                    continue
                
                if obj.type == 'tree':
                    self._draw_tree(surface, sx, ground_y, obj, brightness)
                elif obj.type == 'bush':
                    self._draw_bush(surface, sx, ground_y, obj, brightness)
                elif obj.type == 'rock':
                    self._draw_rock(surface, sx, ground_y, obj, brightness)
                elif obj.type == 'cactus':
                    self._draw_cactus(surface, sx, ground_y, obj, brightness)
                elif obj.type == 'pole':
                    self._draw_pole(surface, sx, ground_y, obj, brightness, is_night)
                elif obj.type == 'house':
                    self._draw_house(surface, sx, ground_y, obj, brightness, is_night)
                break
    
    def _draw_tree(self, surface, x, ground_y, obj, brightness):
        biome_data = BIOMES.get(obj.biome, BIOMES['forest'])
        trunk_h = 50 + obj.variant * 15
        trunk_w = 12
        ix = int(x)
        
        def apply_br(color):
            return tuple(int(c * brightness) for c in color)
        
        pygame.draw.rect(surface, apply_br((100, 70, 40)),
                        (ix - trunk_w // 2, ground_y - trunk_h, trunk_w, trunk_h))
        
        colors = biome_data['tree_colors']
        color = colors[obj.variant % len(colors)]
        
        if obj.biome == 'winter':
            for i in range(3):
                size = 35 - i * 8
                py = ground_y - trunk_h - i * 20 + 10
                pts = [(ix, py - size), (ix - size, py + 10), (ix + size, py + 10)]
                pygame.draw.polygon(surface, apply_br((20, 80, 20)), pts)
                snow_pts = [(ix, py - size),
                           (ix - size * 0.6, py - size * 0.3),
                           (ix + size * 0.6, py - size * 0.3)]
                pygame.draw.polygon(surface, apply_br((230, 240, 250)),
                                  [(int(p[0]), int(p[1])) for p in snow_pts])
        elif obj.biome == 'swamp':
            pygame.draw.circle(surface, apply_br(color), (ix + 5, ground_y - trunk_h - 15), 22)
            pygame.draw.circle(surface, apply_br(color), (ix - 8, ground_y - trunk_h - 5), 18)
            pygame.draw.circle(surface, apply_br((60, 90, 40)), (ix - 3, ground_y - trunk_h // 2), 5)
        else:
            pygame.draw.circle(surface, apply_br(color), (ix, ground_y - trunk_h - 15), 28)
            darker = tuple(max(0, c - 25) for c in color)
            pygame.draw.circle(surface, apply_br(darker), (ix - 10, ground_y - trunk_h - 8), 20)
    
    def _draw_bush(self, surface, x, ground_y, obj, brightness):
        biome_data = BIOMES.get(obj.biome, BIOMES['forest'])
        color = biome_data['tree_colors'][0]
        
        def apply_br(c):
            return tuple(int(v * brightness) for v in c)
        
        pygame.draw.circle(surface, apply_br(color), (int(x), ground_y - 12), 15)
        darker = tuple(max(0, c - 20) for c in color)
        pygame.draw.circle(surface, apply_br(darker), (int(x) + 8, ground_y - 8), 12)
    
    def _draw_rock(self, surface, x, ground_y, obj, brightness):
        size = 15 + obj.variant * 10
        ix = int(x)
        color = (130, 130, 120)
        if obj.biome == 'winter':
            color = (180, 185, 190)
        elif obj.biome == 'desert':
            color = (180, 160, 130)
        
        def apply_br(c):
            return tuple(int(v * brightness) for v in c)
        
        points = [
            (ix - size, ground_y),
            (ix - int(size * 0.7), ground_y - int(size * 0.8)),
            (ix + int(size * 0.3), ground_y - size),
            (ix + size, ground_y - int(size * 0.3)),
            (ix + int(size * 0.8), ground_y),
        ]
        pygame.draw.polygon(surface, apply_br(color), points)
    
    def _draw_cactus(self, surface, x, ground_y, obj, brightness):
        trunk_h = 40 + obj.variant * 10
        color = (34, 120, 34)
        ix = int(x)
        
        def apply_br(c):
            return tuple(int(v * brightness) for v in c)
        
        pygame.draw.rect(surface, apply_br(color), (ix - 6, ground_y - trunk_h, 12, trunk_h))
        if obj.variant > 0:
            pygame.draw.rect(surface, apply_br(color), (ix - 20, ground_y - trunk_h + 15, 14, 8))
            pygame.draw.rect(surface, apply_br(color), (ix - 20, ground_y - trunk_h, 8, 20))
        if obj.variant > 1:
            pygame.draw.rect(surface, apply_br(color), (ix + 6, ground_y - trunk_h + 20, 14, 8))
            pygame.draw.rect(surface, apply_br(color), (ix + 14, ground_y - trunk_h + 5, 8, 20))
    
    def _draw_pole(self, surface, x, ground_y, obj, brightness, is_night):
        ix = int(x)
        
        def apply_br(c):
            return tuple(int(v * brightness) for v in c)
        
        pygame.draw.rect(surface, apply_br((80, 60, 40)), (ix - 3, ground_y - 100, 6, 100))
        pygame.draw.rect(surface, apply_br((80, 60, 40)), (ix - 20, ground_y - 95, 40, 4))
        pygame.draw.line(surface, apply_br((60, 60, 60)), (ix - 20, ground_y - 93),
                        (ix - 150, ground_y - 85), 1)
        pygame.draw.line(surface, apply_br((60, 60, 60)), (ix + 20, ground_y - 93),
                        (ix + 150, ground_y - 85), 1)
        
        # Фонарь на столбе (светится ночью)
        if is_night:
            light_color = (255, 220, 150)
            pygame.draw.circle(surface, light_color, (ix, ground_y - 100), 5)
            glow = pygame.Surface((40, 40), pygame.SRCALPHA)
            pygame.draw.circle(glow, (255, 220, 150, 30), (20, 20), 20)
            surface.blit(glow, (ix - 20, ground_y - 120))
    
    def _draw_house(self, surface, x, ground_y, obj, brightness, is_night):
        w, h = 60, 45
        ix = int(x)
        
        def apply_br(c):
            return tuple(int(v * brightness) for v in c)
        
        biome_colors = {
            'forest': (200, 180, 160),
            'desert': (220, 200, 170),
            'winter': (190, 200, 210),
            'swamp': (160, 150, 130),
            'mountains': (180, 170, 155),
        }
        wall_color = biome_colors.get(obj.biome, (200, 180, 160))
        
        pygame.draw.rect(surface, apply_br(wall_color), (ix - w // 2, ground_y - h, w, h))
        
        roof_pts = [(ix - w // 2 - 5, ground_y - h),
                   (ix, ground_y - h - 25),
                   (ix + w // 2 + 5, ground_y - h)]
        pygame.draw.polygon(surface, apply_br((180, 80, 80)), roof_pts)
        
        # Окно (светится ночью)
        if is_night:
            window_color = (255, 220, 150)
        else:
            window_color = (180, 220, 255)
        pygame.draw.rect(surface, window_color, (ix - 8, ground_y - h + 10, 16, 16))
        pygame.draw.rect(surface, apply_br((100, 80, 60)), (ix - 8, ground_y - h + 10, 16, 16), 2)
        pygame.draw.rect(surface, apply_br((120, 80, 50)), (ix - 6, ground_y - 22, 12, 22))
        
        # Свечение окна ночью
        if is_night:
            glow = pygame.Surface((40, 40), pygame.SRCALPHA)
            pygame.draw.rect(glow, (255, 220, 150, 20), (5, 5, 30, 30))
            surface.blit(glow, (ix - 20, ground_y - h))