"""Поезд с эвакуатором и плавной поломкой"""
import pygame
import math
from config import *


class TowTruck:
    """Эвакуатор — приезжает к поезду, потом везёт на станцию"""

    def __init__(self):
        self.active = False
        self.state = 'idle'  # idle, traveling_to_train, repairing, carrying_to_station
        self.x = 0
        self.target_station = None
        self.repair_timer = 0
        self.width = 100
        self.height = 50

    def start(self, station, train_x):
        """Начать эвакуацию — эвакуатор выезжает со станции"""
        self.active = True
        self.state = 'traveling_to_train'
        self.x = station.x  # Стартуем со станции
        self.target_station = station
        self.target_train_x = train_x

    def update(self, train):
        if not self.active:
            return

        if self.state == 'traveling_to_train':
            # Едем к поезду
            diff = train.x - self.x
            if abs(diff) < 15:
                self.x = train.x
                self.state = 'repairing'
                self.repair_timer = TOW_REPAIR_TIME
            else:
                speed = TOW_TRAVEL_SPEED * (1 if diff > 0 else -1)
                self.x += speed

        elif self.state == 'repairing':
            # Идёт починка
            self.repair_timer -= 1
            if self.repair_timer <= 0:
                self.state = 'carrying_to_station'
                train.broken = False
                train.overheated = False
                train.engine_temp = 30
                train.fuel = max(train.fuel, 15)  # Немного топлива для начала

        elif self.state == 'carrying_to_station':
            # Везём на станцию
            target_x = self.target_station.x
            diff = target_x - self.x
            if abs(diff) < 10:
                self.x = target_x
                train.x = target_x
                train.speed = 0
                self.active = False
                self.state = 'idle'
            else:
                speed = TOW_CARRY_SPEED * (1 if diff > 0 else -1)
                self.x += speed
                train.x = self.x  # Поезд едет с эвакуатором
                train.speed = speed
                train.wheel_angle += speed * 3

    def get_repair_progress(self):
        if self.state != 'repairing':
            return 1.0
        return 1.0 - (self.repair_timer / TOW_REPAIR_TIME)

    def get_status_text(self):
        if self.state == 'traveling_to_train':
            return "🚛 Эвакуатор едет к вам..."
        elif self.state == 'repairing':
            secs = self.repair_timer // 60
            return f"🔧 Ремонт... {secs}с"
        elif self.state == 'carrying_to_station':
            return f"🚛 Буксировка → {self.target_station.name}"
        return ""

    def draw(self, surface, camera_x, train_y, is_night):
        if not self.active:
            return

        screen_x = self.x - camera_x
        if screen_x < -200 or screen_x > SCREEN_WIDTH + 200:
            return

        brightness = 0.6 if is_night else 1.0

        def apply_br(color):
            return tuple(int(c * brightness) for c in color)

        ty = train_y - self.height + 15
        tx = screen_x - self.width // 2

        if self.state == 'traveling_to_train':
            # Рисуем эвакуатор отдельно (едет к поезду)
            # Кузов
            pygame.draw.rect(surface, apply_br((200, 160, 50)), (tx, ty, self.width, self.height), border_radius=5)
            pygame.draw.rect(surface, apply_br((170, 130, 30)), (tx, ty, self.width, self.height), 2, border_radius=5)
            # Кабина
            pygame.draw.rect(surface, apply_br((180, 140, 40)), (tx, ty - 15, 40, 15 + self.height), border_radius=4)
            # Окно
            pygame.draw.rect(surface, apply_br((150, 200, 240)), (tx + 5, ty - 10, 30, 20), border_radius=2)
            # Надпись
            font = pygame.font.SysFont('Arial', 12, bold=True)
            text = font.render("TOW", True, apply_br(BLACK))
            surface.blit(text, (tx + self.width // 2 - text.get_width() // 2, ty + 15))
            # Мигалка
            if pygame.time.get_ticks() % 500 < 250:
                pygame.draw.circle(surface, (255, 100, 0), (tx + 20, ty - 18), 6)
            else:
                pygame.draw.circle(surface, (0, 100, 255), (tx + 20, ty - 18), 6)
            # Колёса
            for wx in [tx + 15, tx + self.width - 15]:
                pygame.draw.circle(surface, apply_br((40, 40, 40)), (int(wx), train_y + 8), 12)

        elif self.state == 'repairing':
            # Рисуем эвакуатор рядом с поездом + искры ремонта
            tx_offset = tx + self.width + 20
            pygame.draw.rect(surface, apply_br((200, 160, 50)),
                           (tx_offset, ty, self.width, self.height), border_radius=5)
            pygame.draw.rect(surface, apply_br((170, 130, 30)),
                           (tx_offset, ty, self.width, self.height), 2, border_radius=5)

            font = pygame.font.SysFont('Arial', 12, bold=True)
            text = font.render("РЕМОНТ", True, apply_br(RED))
            surface.blit(text, (tx_offset + self.width // 2 - text.get_width() // 2, ty + 15))

            # Мигалка
            if pygame.time.get_ticks() % 300 < 150:
                pygame.draw.circle(surface, (255, 200, 0), (tx_offset + 20, ty - 10), 6)

            # Искры ремонта
            for wx in [tx_offset + 15, tx_offset + self.width - 15]:
                pygame.draw.circle(surface, apply_br((40, 40, 40)), (int(wx), train_y + 8), 12)

            # Полоса прогресса
            prog = self.get_repair_progress()
            bar_w = 80
            bar_h = 10
            bar_x = screen_x - bar_w // 2
            bar_y = ty - 25
            pygame.draw.rect(surface, (40, 40, 40), (bar_x, bar_y, bar_w, bar_h))
            pygame.draw.rect(surface, GREEN, (bar_x, bar_y, int(bar_w * prog), bar_h))
            pygame.draw.rect(surface, WHITE, (bar_x, bar_y, bar_w, bar_h), 1)


class Train:
    def __init__(self, x):
        self.x = x
        self.speed = 0
        self.direction = 1

        self.fuel = MAX_FUEL
        self.max_fuel = MAX_FUEL

        self.engine_temp = 20.0
        self.max_engine_temp = MAX_ENGINE_TEMP
        self.overheated = False
        self.broken = False

        self.coolant = MAX_COOLANT
        self.max_coolant = MAX_COOLANT
        self.using_coolant = False

        self.money = 300

        self.upgrades = {k: 0 for k in UPGRADES}

        self.accelerating = False
        self.braking = False
        self.horn_timer = 0
        self.wheel_angle = 0

        # Эвакуатор
        self.tow_truck = TowTruck()

        self.distance_traveled = 0
        self.deliveries_done = 0
        self.total_earned = 0

        self.num_wagons = 1
        self.wagon_positions = []
        self._init_wagons()

        self.current_biome = 'forest'

    def _init_wagons(self):
        self.wagon_positions = []
        for i in range(self.num_wagons):
            offset = -(TRAIN_WIDTH + WAGON_GAP + (WAGON_WIDTH + WAGON_GAP) * i)
            self.wagon_positions.append({'offset': offset, 'wheel_angle': 0})

    def add_wagon(self):
        if self.num_wagons < 5:
            self.num_wagons += 1
            offset = -(TRAIN_WIDTH + WAGON_GAP + (WAGON_WIDTH + WAGON_GAP) * (self.num_wagons - 1))
            self.wagon_positions.append({'offset': offset, 'wheel_angle': 0})

    def get_y(self):
        return SCREEN_HEIGHT - TRAIN_Y_OFFSET

    def get_max_speed(self):
        base = MAX_SPEED * (1.0 + self.upgrades['engine'] * 0.15)
        wagon_penalty = 1.0 - (self.num_wagons - 1) * 0.05
        return base * wagon_penalty

    def get_brake_force(self):
        return BRAKE_FORCE * (1.0 + self.upgrades['brakes'] * 0.2)

    def get_fuel_capacity(self):
        return MAX_FUEL * (1.0 + self.upgrades['fuel_tank'] * 0.2)

    def get_coolant_capacity(self):
        return MAX_COOLANT * (1.0 + self.upgrades['coolant_tank'] * 0.2)

    def get_heat_multiplier(self):
        return 1.0 - self.upgrades['heat_shield'] * 0.15

    def update(self, cargo_speed_penalty=1.0, biome='forest'):
        self.current_biome = biome

        # Эвакуатор обновляется первым
        if self.tow_truck.active:
            self.tow_truck.update(self)
            self._update_wheels()
            return

        # === ПОЛОМКА: плавное торможение ===
        if self.broken:
            if abs(self.speed) > 0.01:
                brake = BROKEN_BRAKE_FORCE
                if self.speed > 0:
                    self.speed = max(0, self.speed - brake)
                else:
                    self.speed = min(0, self.speed + brake)
            else:
                self.speed = 0

            self.x += self.speed
            self.distance_traveled += abs(self.speed)
            self._update_cooling_passive(biome)
            self._update_wheels()
            return

        max_spd = self.get_max_speed() * cargo_speed_penalty

        # Ускорение
        if self.accelerating and self.fuel > 0 and not self.overheated:
            self.speed += ACCELERATION * self.direction
            fuel_mult = 1.0 + (self.num_wagons - 1) * 0.1
            self.fuel -= FUEL_CONSUMPTION * (1 + abs(self.speed) * 0.05) * fuel_mult

            # Нагрев с учётом БИОМА
            heat_mult = self.get_heat_multiplier()
            biome_heat = BIOME_HEAT_MULTIPLIER.get(biome, 1.0)
            self.engine_temp += TEMP_INCREASE_RATE * (1 + abs(self.speed) * 0.1) * heat_mult * biome_heat

        # Торможение
        if self.braking:
            brake = self.get_brake_force()
            if self.speed > 0:
                self.speed = max(0, self.speed - brake)
            elif self.speed < 0:
                self.speed = min(0, self.speed + brake)

        self.speed = max(-max_spd * 0.5, min(max_spd, self.speed))

        # Трение
        if not self.accelerating:
            if abs(self.speed) > 0.01:
                self.speed -= FRICTION * (1 if self.speed > 0 else -1)
            else:
                self.speed = 0

        # Охлаждение с учётом БИОМА
        self._update_cooling(biome)

        # Перегрев
        if self.engine_temp >= self.max_engine_temp:
            self.overheated = True
            self.engine_temp = self.max_engine_temp
            if not self.using_coolant:
                self.broken = True
        elif self.engine_temp < OVERHEAT_TEMP:
            self.overheated = False

        if self.fuel <= 0:
            self.fuel = 0

        self.max_fuel = self.get_fuel_capacity()
        self.max_coolant = self.get_coolant_capacity()
        self.fuel = min(self.fuel, self.max_fuel)
        self.coolant = min(self.coolant, self.max_coolant)

        self.x += self.speed
        if self.x < 0:
            self.x = 0
            self.speed = 0
        self.distance_traveled += abs(self.speed)
        self._update_wheels()

        if self.horn_timer > 0:
            self.horn_timer -= 1

    def _update_cooling(self, biome):
        biome_cool = BIOME_COOL_MULTIPLIER.get(biome, 1.0)

        if not self.accelerating or abs(self.speed) < 0.1:
            self.engine_temp = max(20, self.engine_temp - TEMP_DECREASE_RATE * 2 * biome_cool)
        else:
            if self.engine_temp > 25:
                self.engine_temp -= TEMP_DECREASE_RATE * 0.3 * biome_cool

        if self.using_coolant and self.coolant > 0:
            self.coolant -= 0.15
            self.engine_temp = max(20, self.engine_temp - COOLANT_EFFECT * biome_cool)
            if self.coolant <= 0:
                self.coolant = 0
                self.using_coolant = False

    def _update_cooling_passive(self, biome):
        """Пассивное охлаждение при поломке"""
        biome_cool = BIOME_COOL_MULTIPLIER.get(biome, 1.0)
        self.engine_temp = max(20, self.engine_temp - TEMP_DECREASE_RATE * 1.5 * biome_cool)

    def _update_wheels(self):
        self.wheel_angle += self.speed * 3
        for wagon in self.wagon_positions:
            wagon['wheel_angle'] += self.speed * 3

    def can_call_tow(self):
        """Можно ли вызвать эвакуатор"""
        if self.tow_truck.active:
            return False, "Эвакуатор уже в пути!"
        if abs(self.speed) > TOW_MAX_SPEED_TO_CALL:
            return False, f"Скорость должна быть < {TOW_MAX_SPEED_TO_CALL:.0f} км/ч!"
        if not (self.broken or self.fuel <= 0):
            return False, "Поезд в порядке!"
        return True, "OK"

    def request_tow(self, station):
        if self.money >= station.tow_price:
            self.money -= station.tow_price
            self.tow_truck.start(station, self.x)
            return True
        return False

    def refuel(self, amount, price_per_unit):
        needed = self.max_fuel - self.fuel
        amount = min(amount, needed)
        if amount <= 0:
            return False, 0
        cost = max(1, int(amount * price_per_unit / 100))
        if self.money >= cost:
            self.money -= cost
            self.fuel = min(self.max_fuel, self.fuel + amount)
            return True, cost
        return False, 0

    def buy_coolant(self, amount, price_per_unit):
        needed = self.max_coolant - self.coolant
        amount = min(amount, needed)
        if amount <= 0:
            return False, 0
        cost = max(1, int(amount * price_per_unit / 100))
        if self.money >= cost:
            self.money -= cost
            self.coolant = min(self.max_coolant, self.coolant + amount)
            return True, cost
        return False, 0

    def buy_upgrade(self, upgrade_key):
        if upgrade_key not in UPGRADES:
            return False, "?"
        info = UPGRADES[upgrade_key]
        lvl = self.upgrades[upgrade_key]
        if lvl >= info['levels']:
            return False, "Макс уровень!"
        price = int(info['base_price'] * (info['price_mult'] ** lvl))
        if self.money >= price:
            self.money -= price
            self.upgrades[upgrade_key] = lvl + 1
            return True, f"{info['name']} → ур.{lvl + 1} (-{price}$)"
        return False, f"Нужно {price}$"

    def draw(self, surface, camera_x, is_night=False, in_tunnel=False):
        train_y = self.get_y()
        brightness = 0.3 if in_tunnel else (0.6 if is_night else 1.0)

        # Вагоны
        for i, wagon in enumerate(self.wagon_positions):
            wagon_x = self.x + wagon['offset']
            self._draw_wagon(surface, wagon_x, train_y, camera_x,
                           wagon['wheel_angle'], brightness, i)

        # Локомотив
        self._draw_locomotive(surface, train_y, camera_x, brightness, is_night, in_tunnel)

        # Эвакуатор
        self.tow_truck.draw(surface, camera_x, train_y, is_night)

    def _draw_wagon(self, surface, wagon_x, train_y, camera_x, wheel_angle, brightness, idx):
        screen_x = wagon_x - camera_x
        wx = screen_x - WAGON_WIDTH // 2
        wy = train_y - WAGON_HEIGHT + 10

        if screen_x < -WAGON_WIDTH - 50 or screen_x > SCREEN_WIDTH + WAGON_WIDTH + 50:
            return

        def br(c):
            return tuple(int(v * brightness) for v in c)

        shadow = pygame.Surface((WAGON_WIDTH + 10, 10), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, int(50 * brightness)), (0, 0, WAGON_WIDTH + 10, 10))
        surface.blit(shadow, (wx - 5, train_y + 15))

        colors = [(140, 90, 60), (100, 110, 130), (130, 100, 80), (80, 100, 80), (120, 80, 80)]
        base = colors[idx % len(colors)]

        pygame.draw.rect(surface, br(base), (wx, wy, WAGON_WIDTH, WAGON_HEIGHT), border_radius=5)
        pygame.draw.rect(surface, br(tuple(max(0, c - 30) for c in base)),
                        (wx, wy, WAGON_WIDTH, WAGON_HEIGHT), 2, border_radius=5)

        for i in range(5):
            px = wx + 15 + i * 25
            pygame.draw.line(surface, br(tuple(max(0, c - 15) for c in base)),
                           (px, wy + 5), (px, wy + WAGON_HEIGHT - 5), 2)

        pygame.draw.rect(surface, br((80, 70, 50)), (wx + 10, wy - 12, WAGON_WIDTH - 20, 17), border_radius=3)

        for wheel_x_off in [25, WAGON_WIDTH - 25]:
            wwx = wx + wheel_x_off
            wwy = train_y + 8
            pygame.draw.circle(surface, br((40, 40, 40)), (int(wwx), int(wwy)), 14)
            pygame.draw.circle(surface, br((60, 60, 60)), (int(wwx), int(wwy)), 11)
            for s in range(4):
                a = math.radians(wheel_angle + s * 90)
                pygame.draw.line(surface, br((35, 35, 35)),
                               (int(wwx), int(wwy)),
                               (int(wwx + math.cos(a) * 8), int(wwy + math.sin(a) * 8)), 2)

        coup_x = wx + WAGON_WIDTH
        pygame.draw.rect(surface, br((60, 60, 60)), (coup_x, train_y - 5, 15, 10))

    def _draw_locomotive(self, surface, train_y, camera_x, brightness, is_night, in_tunnel):
        screen_x = self.x - camera_x
        tx = screen_x - TRAIN_WIDTH // 2
        ty = train_y - TRAIN_HEIGHT

        def br(c):
            return tuple(int(v * brightness) for v in c)

        # Тень
        shadow = pygame.Surface((TRAIN_WIDTH + 20, 12), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, int(50 * brightness)), (0, 0, TRAIN_WIDTH + 20, 12))
        surface.blit(shadow, (tx - 10, train_y + 12))

        # Цвет корпуса
        if self.broken:
            body_c = (110, 60, 60)
        elif self.overheated:
            body_c = (150, 70, 65)
        else:
            body_c = (60, 85, 145)

        body_c = br(body_c)
        outline_c = br(tuple(max(0, c - 25) for c in body_c))

        # Корпус
        pygame.draw.rect(surface, body_c, (tx, ty, TRAIN_WIDTH, TRAIN_HEIGHT), border_radius=8)
        pygame.draw.rect(surface, outline_c, (tx, ty, TRAIN_WIDTH, TRAIN_HEIGHT), 3, border_radius=8)

        # Полоса
        pygame.draw.rect(surface, br((200, 180, 50)), (tx + 5, ty + TRAIN_HEIGHT // 2 - 4, TRAIN_WIDTH - 10, 7))

        # Кабина (сзади — слева)
        cab_x = tx
        cab_w = 60
        cab_h = TRAIN_HEIGHT + 28
        cab_y = ty - 28
        pygame.draw.rect(surface, br(tuple(c - 10 for c in body_c)),
                        (cab_x, cab_y, cab_w, cab_h), border_radius=5)
        pygame.draw.rect(surface, outline_c, (cab_x, cab_y, cab_w, cab_h), 2, border_radius=5)

        # Окно кабины
        win = pygame.Rect(cab_x + 8, cab_y + 8, cab_w - 16, 32)
        pygame.draw.rect(surface, br((170, 210, 245)), win, border_radius=3)
        pygame.draw.rect(surface, br((40, 50, 80)), win, 2, border_radius=3)

        # Машинист
        pygame.draw.circle(surface, br((50, 50, 50)), (cab_x + cab_w // 2, cab_y + 20), 8)
        pygame.draw.rect(surface, br((50, 50, 50)), (cab_x + cab_w // 2 - 5, cab_y + 27, 10, 10))

        # Труба (спереди — справа)
        ch_x = tx + TRAIN_WIDTH - 50
        ch_y = ty - 32
        pygame.draw.rect(surface, br((55, 55, 55)), (ch_x, ch_y, 22, 37))
        pygame.draw.rect(surface, br((75, 75, 75)), (ch_x - 4, ch_y, 30, 9), border_radius=3)

        # Котёл
        pygame.draw.rect(surface, br(tuple(min(255, c + 15) for c in body_c)),
                        (tx + 60, ty + 12, TRAIN_WIDTH - 70, TRAIN_HEIGHT - 28), border_radius=12)

        # Заклёпки
        for i in range(6):
            rx = tx + 75 + i * 18
            pygame.draw.circle(surface, br(tuple(min(255, c + 30) for c in body_c)), (rx, ty + 14), 3)

        # Бампер (справа)
        bumper = [
            (tx + TRAIN_WIDTH + 8, train_y + 5),
            (tx + TRAIN_WIDTH + 18, train_y + 8),
            (tx + TRAIN_WIDTH + 18, train_y - 8),
            (tx + TRAIN_WIDTH, ty + TRAIN_HEIGHT),
        ]
        pygame.draw.polygon(surface, br((55, 55, 55)), bumper)

        # Колёса
        wheel_xs = [tx + 35, tx + 80, tx + 125, tx + TRAIN_WIDTH - 35]
        for wwx in wheel_xs:
            wwy = train_y + 8
            pygame.draw.circle(surface, br((45, 45, 45)), (int(wwx), int(wwy)), WHEEL_RADIUS)
            pygame.draw.circle(surface, br((65, 65, 65)), (int(wwx), int(wwy)), WHEEL_RADIUS - 3)
            pygame.draw.circle(surface, br((45, 45, 45)), (int(wwx), int(wwy)), WHEEL_RADIUS, 3)
            for s in range(6):
                a = math.radians(self.wheel_angle + s * 60)
                sx = wwx + math.cos(a) * (WHEEL_RADIUS - 5)
                sy = wwy + math.sin(a) * (WHEEL_RADIUS - 5)
                pygame.draw.line(surface, br((35, 35, 35)), (int(wwx), int(wwy)), (int(sx), int(sy)), 2)
            pygame.draw.circle(surface, br((85, 85, 85)), (int(wwx), int(wwy)), 5)

        # Шатуны
        for i in range(len(wheel_xs) - 2):
            pygame.draw.line(surface, br((75, 75, 75)),
                           (int(wheel_xs[i]), train_y + 18),
                           (int(wheel_xs[i + 1]), train_y + 18), 3)

        # Фара (справа)
        light_on = abs(self.speed) > 0.1 or is_night
        lc = (255, 245, 200) if light_on else (100, 100, 90)
        lx = tx + TRAIN_WIDTH + 12
        ly = ty + 22
        pygame.draw.circle(surface, br(lc), (int(lx), int(ly)), 8)
        pygame.draw.circle(surface, br((40, 40, 40)), (int(lx), int(ly)), 8, 2)

        if light_on:
            beam = pygame.Surface((120, 60), pygame.SRCALPHA)
            ba = 50 if is_night else 25
            pygame.draw.polygon(beam, (255, 255, 200, ba), [(0, 25), (120, 0), (120, 60)])
            if self.speed >= 0:
                surface.blit(beam, (lx, ly - 30))
            else:
                flipped = pygame.transform.flip(beam, True, False)
                surface.blit(flipped, (tx - 120, ly - 30))

        # Задний фонарь
        pygame.draw.circle(surface, br(RED), (int(tx - 5), ty + TRAIN_HEIGHT - 15), 5)

        # Сцепка
        if self.num_wagons > 0:
            pygame.draw.rect(surface, br((60, 60, 60)), (tx - 20, train_y - 5, 15, 10))

        # Гудок
        if self.horn_timer > 0:
            font = pygame.font.SysFont('Arial', 20, bold=True)
            h_surf = font.render("♪ ТУ-ТУ!", True, YELLOW)
            surface.blit(h_surf, (screen_x - h_surf.get_width() // 2, ty - 55))

        # Перегрев
        if self.overheated and brightness > 0.3:
            heat = pygame.Surface((TRAIN_WIDTH, TRAIN_HEIGHT), pygame.SRCALPHA)
            heat.fill((255, 50, 0, 15))
            surface.blit(heat, (tx, ty))

    def get_chimney_world_pos(self):
        return self.x + TRAIN_WIDTH // 2 - 40, self.get_y() - TRAIN_HEIGHT - 32

    def get_wheel_world_pos(self):
        return self.x - TRAIN_WIDTH // 2 + 35, self.get_y() + 8