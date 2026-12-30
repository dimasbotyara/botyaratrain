"""Поезд: физика в реальных единицах и детальная графика."""
import math
import pygame

from config import *
import resources as R
import localization as L

# типы вагонов: у каждого свой силуэт и своя окраска
WAGON_KINDS = ('boxcar', 'flatcar', 'tanker', 'hopper', 'reefer')
WAGON_LIVERIES = {
    'boxcar': [(158, 106, 66), (104, 126, 150), (142, 104, 84)],
    'flatcar': [(96, 102, 114), (122, 96, 72)],
    'tanker': [(136, 140, 146), (114, 126, 134), (152, 142, 126)],
    'hopper': [(112, 116, 124), (130, 112, 98)],
    'reefer': [(208, 212, 218), (198, 206, 214)],
}

# ── палитра локомотива ─────────────────────────
C_BODY = (46, 82, 142)
C_BODY_DARK = (34, 62, 112)
C_BOILER = (54, 62, 78)
C_BOILER_HI = (78, 88, 108)
C_BRASS = (228, 180, 84)
C_RED = (152, 54, 52)
C_DARK = (30, 34, 42)
C_METAL = (128, 136, 148)
C_WHEEL = (58, 60, 66)
C_WHEEL_HUB = (176, 148, 92)

_beam_cache = {}


def _beam_surface(length, height, color, max_alpha):
    """Конус света фары: RGB уже умножен на яркость (для аддитивного бленда)."""
    key = (length, height, color, max_alpha)
    surf = _beam_cache.get(key)
    if surf is not None:
        return surf
    w, h = max(2, length // 2), max(2, height // 2)
    small = pygame.Surface((w, h))
    small.fill((0, 0, 0))
    a0 = max_alpha / 255.0
    for x in range(w):
        t = x / max(1, w - 1)
        a = (1 - t) ** 0.85 * a0
        if a <= 0.004:
            continue
        half = (0.22 + 0.78 * t) * (h / 2)
        cy = h / 2 + x * 0.11          # конус слегка наклонён к путям
        y0 = int(max(0, cy - half))
        y1 = int(min(h, cy + half))
        for y in range(y0, y1):
            dy = min(1.0, abs(y - cy) / max(1.0, half))
            aa = a * (1 - dy) ** 1.35
            if aa <= 0.004:
                continue
            small.set_at((x, y), (min(255, int(color[0] * aa)),
                                  min(255, int(color[1] * aa)),
                                  min(255, int(color[2] * aa))))
    surf = pygame.transform.smoothscale(small, (length, height))
    _beam_cache[key] = surf
    return surf


class TowTruck:
    def __init__(self):
        self.active = False
        self.state = 'idle'
        self.x = 0
        self.target_station = None
        self.target_train_x = 0
        self.repair_timer = 0

    def start(self, station, train_x):
        self.active = True
        self.state = 'traveling_to_train'
        self.x = station.x
        self.target_station = station
        self.target_train_x = train_x

    def update(self, train, dt):
        if not self.active:
            return
        if self.state == 'traveling_to_train':
            diff = train.x - self.x
            if abs(diff) < 20:
                self.x = train.x
                self.state = 'repairing'
                self.repair_timer = TOW_REPAIR_TIME
            else:
                self.x += math.copysign(TOW_TRAVEL_SPEED * dt, diff)
        elif self.state == 'repairing':
            self.repair_timer -= 1
            if self.repair_timer <= 0:
                self.state = 'carrying_to_station'
                train.broken = False
                train.overheated = False
                train.engine_temp = 34
                train.fuel = max(train.fuel, 18)
        elif self.state == 'carrying_to_station':
            target_x = self.target_station.x
            diff = target_x - self.x
            if abs(diff) < 12:
                self.x = target_x
                train.x = target_x
                train.speed = 0
                self.active = False
                self.state = 'idle'
            else:
                step = math.copysign(TOW_CARRY_SPEED * dt, diff)
                self.x += step
                train.x = self.x
                train.speed = step * FPS
                train._update_wheels(dt)

    def get_repair_progress(self):
        if self.state != 'repairing':
            return 1.0
        return 1.0 - (self.repair_timer / TOW_REPAIR_TIME)

    def get_status_text(self):
        if self.state == 'traveling_to_train':
            return L.t('tow_to_train')
        if self.state == 'repairing':
            return L.t('tow_repairing', sec=max(0, self.repair_timer // FPS))
        if self.state == 'carrying_to_station':
            return L.t('tow_carrying', station=self.target_station.name)
        return ""

    def draw(self, surface, camera_x, night):
        if not self.active:
            return
        sx = self.x - camera_x
        if sx < -260 or sx > SCREEN_WIDTH + 260:
            return
        x = int(sx)
        base = RAIL_Y + 4
        body_y = base - 46

        # мигалка
        beat = (pygame.time.get_ticks() // 250) % 2
        beacon = (255, 132, 64) if beat == 0 else (86, 168, 255)

        if self.state == 'traveling_to_train':
            draw_x = x
        else:
            draw_x = x + 190

        # кузов
        pygame.draw.rect(surface, (238, 186, 62), (draw_x - 62, body_y, 124, 34),
                         border_radius=6)
        pygame.draw.rect(surface, (200, 150, 44), (draw_x - 62, body_y + 22, 124, 12),
                         border_radius=4)
        # кабина
        pygame.draw.rect(surface, (250, 214, 96), (draw_x + 24, body_y - 22, 40, 56),
                         border_radius=6)
        pygame.draw.rect(surface, (120, 168, 210), (draw_x + 31, body_y - 16, 26, 22),
                         border_radius=3)
        # надпись
        f = R.font(12, 'bold')
        R.text(surface, L.t('tow_label'), draw_x - 56, body_y + 8, f, (52, 40, 18))
        # маячок
        pygame.draw.rect(surface, (60, 64, 74), (draw_x + 36, body_y - 30, 16, 8),
                         border_radius=2)
        pygame.draw.circle(surface, beacon, (draw_x + 44, body_y - 32), 6)
        R.draw_glow(surface, (draw_x + 44, body_y - 32), 34, beacon, 90)
        # крюк
        pygame.draw.line(surface, (90, 94, 104), (draw_x - 62, body_y + 18),
                         (draw_x - 90, body_y + 30), 4)
        # колёса
        for wx in (draw_x - 38, draw_x + 40):
            pygame.draw.circle(surface, (32, 34, 40), (wx, base - 12), 14)
            pygame.draw.circle(surface, (72, 76, 86), (wx, base - 12), 7)
        # полоса прогресса ремонта
        if self.state == 'repairing':
            prog = self.get_repair_progress()
            bar = pygame.Rect(draw_x - 50, body_y - 30, 100, 8)
            R.draw_progress_bar(surface, bar, prog, (120, 224, 150))


class Train:
    def __init__(self, x):
        self.x = float(x)
        self.speed = 0.0            # px/с
        self.direction = 1
        self.facing = 1

        self.max_fuel = MAX_FUEL
        self.fuel = MAX_FUEL
        self.engine_temp = AMBIENT_TEMP
        self.max_engine_temp = MAX_ENGINE_TEMP
        self.overheated = False
        self.broken = False

        self.max_coolant = MAX_COOLANT
        self.coolant = MAX_COOLANT
        self.using_coolant = False

        self.money = 300
        self.upgrades = {k: 0 for k in UPGRADES}

        self.accelerating = False
        self.braking = False
        self.horn_timer = 0
        self.wheel_angle = 0.0

        self.tow_truck = TowTruck()

        self.distance_traveled = 0.0     # px
        self.deliveries_done = 0
        self.total_earned = 0

        self.num_wagons = 1
        self.wagon_positions = []
        self._init_wagons()

        self.current_biome = 'forest'
        self.throttle_heat = 0.0        # визуальная «тяга»

    # ── состав ──────────────────────────────────
    def _init_wagons(self):
        self.wagon_positions = [{'wheel_angle': 0.0} for _ in range(self.num_wagons)]

    def add_wagon(self):
        if self.num_wagons < 5:
            self.num_wagons += 1
            self.wagon_positions.append({'wheel_angle': 0.0})

    def wagon_x(self, idx):
        off = (TRAIN_WIDTH / 2 + WAGON_GAP + WAGON_WIDTH / 2 +
               idx * (WAGON_WIDTH + WAGON_GAP))
        return self.x - self.facing * off

    # ── характеристики ──────────────────────────
    def get_y(self):
        return RAIL_Y

    def speed_kmh(self):
        return abs(self.speed) / PIXELS_PER_METER * 3.6

    def signed_kmh(self):
        return self.speed / PIXELS_PER_METER * 3.6

    def distance_km(self):
        return self.distance_traveled / PIXELS_PER_METER / 1000.0

    def get_max_speed(self):
        return kmh_to_px(MAX_SPEED_KMH * (1.0 + self.upgrades['engine'] * 0.12))

    def get_max_speed_kmh(self):
        return self.get_max_speed() / PIXELS_PER_METER * 3.6

    def get_brake_force(self):
        return BASE_BRAKE * (1.0 + self.upgrades['brakes'] * 0.16)

    def get_fuel_capacity(self):
        return MAX_FUEL * (1.0 + self.upgrades['fuel_tank'] * 0.2)

    def get_coolant_capacity(self):
        return MAX_COOLANT * (1.0 + self.upgrades['coolant_tank'] * 0.2)

    def get_heat_multiplier(self):
        return 1.0 - self.upgrades['heat_shield'] * 0.18

    def get_mass(self, cargo_weight=0.0):
        return (LOCO_MASS_T + self.num_wagons * WAGON_MASS_T +
                cargo_weight * CARGO_TON_MULT)

    # ── физика ──────────────────────────────────
    def update(self, cargo_weight, biome, dt=1.0 / 60, weather_slip=1.0):
        self.current_biome = biome
        self.max_fuel = self.get_fuel_capacity()
        self.max_coolant = self.get_coolant_capacity()

        if self.tow_truck.active:
            self.tow_truck.update(self, dt)
            self._update_wheels(dt)
            return

        if self.broken:
            # аварийное торможение сцеплением
            if abs(self.speed) > 1:
                self.speed = math.copysign(max(0.0, abs(self.speed) - 26 * dt), self.speed)
            else:
                self.speed = 0.0
            self.x += self.speed * dt
            self.distance_traveled += abs(self.speed) * dt
            self._cool(dt, biome, at_rest=True)
            self._update_wheels(dt)
            return

        max_speed = self.get_max_speed()
        mass = self.get_mass(cargo_weight)
        accel = BASE_ACCEL * (LOCO_MASS_T / mass) * weather_slip
        brake = self.get_brake_force() * (LOCO_MASS_T / mass) * 0.55 + self.get_brake_force() * 0.45

        throttle_dir = self.direction
        moving = abs(self.speed) > 0.8
        # «газ» против движения = торможение двигателем, а не нагрев
        counter_throttle = moving and self.speed * throttle_dir < -0.5
        driving = self.accelerating and self.fuel > 0 and not self.overheated

        if self.braking:
            if abs(self.speed) <= brake * dt:
                self.speed = 0.0
            else:
                self.speed -= math.copysign(brake * dt, self.speed)
            self.throttle_heat *= 0.9
        elif driving:
            if counter_throttle:
                # двигатель работает в режиме торможения — нагрева нет
                decel = self.get_brake_force() * 0.8
                if abs(self.speed) <= decel * dt:
                    self.speed = 0.0
                else:
                    self.speed -= math.copysign(decel * dt, self.speed)
                self.throttle_heat *= 0.92
                self.fuel = max(0.0, self.fuel - 0.05 * dt)
            else:
                self.speed += accel * throttle_dir * dt
                self.throttle_heat = min(1.0, self.throttle_heat + dt * 1.6)
                speed_ratio = min(1.0, abs(self.speed) / max(1.0, max_speed))
                self.fuel = max(0.0, self.fuel - FUEL_BURN_PER_S *
                                (0.55 + 0.85 * speed_ratio) * (mass / LOCO_MASS_T) * dt)
                heat = (HEAT_RATE * (0.55 + 0.5 * speed_ratio) *
                        self.get_heat_multiplier() *
                        BIOME_HEAT_MULTIPLIER.get(biome, 1.0))
                self.engine_temp += heat * dt
        else:
            self.throttle_heat *= 0.94

        # ограничение скорости
        if self.speed > max_speed:
            self.speed = max_speed
        elif self.speed < -max_speed * 0.55:
            self.speed = -max_speed * 0.55

        # сопротивление качению и воздуха (эквивалентно км/ч-за-сек, независимо от масштаба)
        if self.speed != 0:
            resist = kmh_to_px(ROLL_RESISTANCE_KMH_PER_S +
                               AIR_DRAG_KMH * self.signed_kmh() ** 2) * dt
            if abs(self.speed) <= resist:
                self.speed = 0.0
            else:
                self.speed -= math.copysign(resist, self.speed)

        self._cool(dt, biome, at_rest=abs(self.speed) < 2)

        # перегрев
        if self.engine_temp >= self.max_engine_temp:
            self.engine_temp = self.max_engine_temp
            self.overheated = True
            if not self.using_coolant:
                self.broken = True
        elif self.engine_temp < OVERHEAT_TEMP:
            self.overheated = False

        self.fuel = max(0.0, min(self.fuel, self.max_fuel))
        self.coolant = max(0.0, min(self.coolant, self.max_coolant))

        # движение
        self.x += self.speed * dt
        self.distance_traveled += abs(self.speed) * dt
        if abs(self.speed) > 0.6:
            self.facing = 1 if self.speed > 0 else -1
        self._update_wheels(dt)

        if self.horn_timer > 0:
            self.horn_timer -= 1

    def _cool(self, dt, biome, at_rest):
        cool_mult = BIOME_COOL_MULTIPLIER.get(biome, 1.0)
        if at_rest:
            self.engine_temp -= COOL_RATE_REST * cool_mult * dt
        else:
            ratio = min(1.0, abs(self.speed) / max(1.0, self.get_max_speed()))
            self.engine_temp -= COOL_RATE_MOVING * (0.6 + 0.4 * ratio) * cool_mult * dt

        if self.using_coolant and self.coolant > 0:
            self.coolant = max(0.0, self.coolant - COOLANT_DRAIN_PER_S * dt)
            self.engine_temp -= COOLANT_COOLING * dt
            if self.coolant <= 0:
                self.using_coolant = False
        self.engine_temp = max(AMBIENT_TEMP, self.engine_temp)

    def _update_wheels(self, dt=1.0 / 60):
        deg = math.degrees((self.speed * dt) / WHEEL_RADIUS)
        self.wheel_angle = (self.wheel_angle + deg) % 360
        for w in self.wagon_positions:
            w['wheel_angle'] = (w['wheel_angle'] + deg) % 360

    # ── сервис ──────────────────────────────────
    def can_call_tow(self):
        if self.tow_truck.active:
            return False, L.t('msg_tow_active')
        if self.speed_kmh() > TOW_MAX_SPEED_KMH:
            return False, L.t('msg_tow_speed', speed=TOW_MAX_SPEED_KMH)
        if not (self.broken or self.fuel <= 0):
            return False, L.t('msg_tow_ok')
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
        if amount <= 0.5:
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
        if amount <= 0.5:
            return False, 0
        cost = max(1, int(amount * price_per_unit / 100))
        if self.money >= cost:
            self.money -= cost
            self.coolant = min(self.max_coolant, self.coolant + amount)
            return True, cost
        return False, 0

    def upgrade_price(self, key):
        info = UPGRADES[key]
        lvl = self.upgrades[key]
        return int(info['base_price'] * (info['price_mult'] ** lvl))

    def buy_upgrade(self, key):
        if key not in UPGRADES:
            return False, "?"
        info = UPGRADES[key]
        lvl = self.upgrades[key]
        if lvl >= info['levels']:
            return False, L.t('msg_upgrade_max')
        price = self.upgrade_price(key)
        if self.money >= price:
            self.money -= price
            self.upgrades[key] = lvl + 1
            return True, L.t('msg_upgrade_bought', name=L.pick(info['name']),
                             level=lvl + 1, price=price)
        return False, L.t('msg_upgrade_money', price=price)

    # ══════════════════════════════════════════
    #  Отрисовка
    # ══════════════════════════════════════════
    def draw(self, surface, camera_x, night=0.0, in_tunnel=False):
        self.tow_truck.draw(surface, camera_x, night)
        # сцепки между вагонами
        prev = self.x
        for i in range(self.num_wagons):
            wx = self.wagon_x(i)
            x1 = prev - camera_x
            x2 = wx - camera_x
            if -300 < x2 < SCREEN_WIDTH + 300:
                pygame.draw.line(surface, (48, 52, 62), (x1, RAIL_Y - 20),
                                 (x2, RAIL_Y - 20), 5)
                pygame.draw.line(surface, (86, 90, 100), (x1, RAIL_Y - 21),
                                 (x2, RAIL_Y - 21), 2)
            prev = wx
        for i in range(self.num_wagons - 1, -1, -1):
            self._draw_wagon(surface, i, camera_x, in_tunnel)
        self._draw_locomotive(surface, camera_x, in_tunnel)

    # ── вагоны ──────────────────────────────────
    def wagon_kind(self, idx):
        return WAGON_KINDS[idx % len(WAGON_KINDS)]

    def _draw_wagon(self, surface, idx, camera_x, in_tunnel=False):
        wx = self.wagon_x(idx) - camera_x
        if wx < -WAGON_WIDTH - 120 or wx > SCREEN_WIDTH + WAGON_WIDTH + 120:
            return
        h, w = WAGON_HEIGHT, WAGON_WIDTH
        x = wx - w / 2
        bottom = RAIL_Y
        body_top = bottom - 34 - h + 20

        kind = self.wagon_kind(idx)
        liveries = WAGON_LIVERIES[kind]
        base = liveries[idx % len(liveries)]
        dark = R.shade(base, 0.68)
        light = R.shade(base, 1.16)
        steel = (78, 84, 96)

        # тень
        sh = pygame.Surface((int(w + 20), 12), pygame.SRCALPHA)
        pygame.draw.ellipse(sh, (0, 0, 0, 50), (0, 0, int(w + 20), 12))
        surface.blit(sh, (x - 10, bottom - 4))
        # рама
        pygame.draw.rect(surface, (54, 58, 68), (x - 6, bottom - 26, w + 12, 12),
                         border_radius=3)
        pygame.draw.rect(surface, (72, 76, 88), (x - 6, bottom - 26, w + 12, 3),
                         border_radius=2)

        if kind == 'boxcar':
            self._wagon_box(surface, x, body_top, w, h, bottom, base, dark, light, idx)
        elif kind == 'flatcar':
            self._wagon_flat(surface, x, body_top, w, h, bottom, base, dark, light, idx)
        elif kind == 'tanker':
            self._wagon_tanker(surface, x, body_top, w, h, bottom, base, dark, light, idx)
        elif kind == 'hopper':
            self._wagon_hopper(surface, x, body_top, w, h, bottom, base, dark, light, idx)
        else:
            self._wagon_reefer(surface, x, body_top, w, h, bottom, base, dark, light, idx)

        # тележки и колёса
        for base_x in (x + 30, x + w - 30):
            pygame.draw.rect(surface, (48, 52, 62), (base_x - 22, bottom - 22, 44, 9),
                             border_radius=2)
            for dx in (-16, 16):
                cx = int(base_x + dx)
                cy = int(bottom - 10)
                pygame.draw.circle(surface, (30, 32, 38), (cx, cy), 13)
                pygame.draw.circle(surface, (66, 70, 80), (cx, cy), 9)
                ang = math.radians(self.wagon_positions[idx]['wheel_angle'] + dx * 4)
                for k in range(4):
                    a = ang + k * math.pi / 2
                    pygame.draw.line(surface, (150, 154, 164), (cx, cy),
                                     (cx + math.cos(a) * 8, cy + math.sin(a) * 8), 2)
                pygame.draw.circle(surface, (120, 124, 134), (cx, cy), 3)

        # сцепки
        for side in (-1, 1):
            pygame.draw.rect(surface, (60, 64, 74),
                             (x + (w if side > 0 else -8), bottom - 22, 8, 7),
                             border_radius=2)
        # тормозная площадка и ручной тормоз
        pygame.draw.rect(surface, (52, 56, 66), (x + w - 8, body_top - 2, 6, 20),
                         border_radius=2)
        pygame.draw.line(surface, (58, 62, 72), (x + w - 5, body_top - 6),
                         (x + w - 5, body_top + 2), 2)
        pygame.draw.circle(surface, (196, 160, 96), (int(x + w - 5), int(body_top - 9)), 4, 1)
        pygame.draw.line(surface, (58, 62, 72), (x + w - 6, body_top - 9),
                         (x + w - 4, body_top - 9), 1)
        # номер
        pygame.draw.rect(surface, (30, 34, 42), (x + 8, bottom - 25, 22, 13),
                         border_radius=2)
        R.text(surface, "%02d" % (idx + 1), x + 11, bottom - 24,
               R.font(9, 'bold'), (214, 218, 228))

    def _wagon_box(self, surface, x, top, w, h, bottom, base, dark, light, idx):
        body_h = h - 6
        pygame.draw.rect(surface, base, (x, top, w, body_h), border_radius=4)
        pygame.draw.rect(surface, dark, (x, top, w, body_h), 2, border_radius=4)
        # крыша с обходом
        pygame.draw.rect(surface, light, (x - 5, top - 8, w + 10, 12), border_radius=4)
        pygame.draw.rect(surface, dark, (x - 5, top - 8, w + 10, 12), 1, border_radius=4)
        pygame.draw.rect(surface, R.shade(base, 1.28), (x - 2, top - 6, w + 4, 3),
                         border_radius=2)
        # доски
        for i in range(1, 5):
            yy = top + 8 + i * ((body_h - 14) / 5)
            pygame.draw.line(surface, dark, (x + 3, yy), (x + w - 3, yy), 1)
        # стойки
        for sx in (x + 14, x + w - 14):
            pygame.draw.rect(surface, dark, (sx - 2, top + 4, 4, body_h - 8))
        # дверь
        door_w = 44
        door_x = x + w / 2 - door_w / 2
        pygame.draw.rect(surface, R.shade(base, 0.88), (door_x, top + 10, door_w, body_h - 20),
                         border_radius=2)
        pygame.draw.rect(surface, dark, (door_x, top + 10, door_w, body_h - 20), 1,
                         border_radius=2)
        pygame.draw.rect(surface, (182, 152, 94),
                         (door_x + door_w / 2 - 7, top + body_h / 2, 14, 3), border_radius=1)
        pygame.draw.line(surface, light, (door_x + 4, top + 12),
                         (door_x + 4, top + body_h - 12), 2)
        # табличка владельца
        pygame.draw.rect(surface, (28, 32, 40), (x + 8, top + 6, 30, 11), border_radius=2)
        R.text(surface, "BTR", x + 10, top + 6, R.font(7, 'bold'), (208, 196, 168))

    def _wagon_flat(self, surface, x, top, w, h, bottom, base, dark, light, idx):
        deck_y = bottom - 44
        # настил
        pygame.draw.rect(surface, base, (x, deck_y, w, 14), border_radius=2)
        pygame.draw.rect(surface, light, (x, deck_y, w, 4), border_radius=2)
        pygame.draw.rect(surface, R.shade(base, 0.7), (x, deck_y + 10, w, 4), border_radius=2)
        pygame.draw.rect(surface, dark, (x, deck_y, w, 14), 1, border_radius=2)
        # бортовые стойки с поручнем
        for sx in (x + 12, x + w - 14):
            pygame.draw.rect(surface, dark, (sx, deck_y - 22, 5, 24), border_radius=1)
        pygame.draw.rect(surface, R.shade(base, 0.92), (x + 10, deck_y - 24, w - 20, 4),
                         border_radius=2)
        pygame.draw.rect(surface, dark, (x + 10, deck_y - 24, w - 20, 4), 1, border_radius=2)
        # груз — контейнер или ящики, стоит на настиле
        cy = deck_y
        if idx % 2 == 0:
            cw, ch = 86, 44
            cx = x + w / 2 - cw / 2
            col = (92, 132, 160) if idx % 4 == 0 else (170, 98, 80)
            pygame.draw.rect(surface, col, (cx, cy - ch, cw, ch), border_radius=3)
            pygame.draw.rect(surface, R.shade(col, 0.68), (cx, cy - ch, cw, ch), 2,
                             border_radius=3)
            pygame.draw.rect(surface, R.shade(col, 1.18), (cx + 4, cy - ch + 4, cw - 8, 5),
                             border_radius=2)
            for i in range(1, 6):
                px = cx + i * cw / 6
                pygame.draw.line(surface, R.shade(col, 0.78), (px, cy - ch + 10),
                                 (px, cy - 3), 1)
            pygame.draw.rect(surface, (232, 226, 208), (cx + cw / 2 - 10, cy - ch + 12, 20, 7),
                             border_radius=1)
        else:
            # штабель ящиков в два ряда
            boxes = ((2, 36, 26, 0), (40, 32, 22, 0), (74, 30, 28, 0),
                     (12, 30, 20, 26), (48, 34, 24, 22))
            for bx, bw, bh, up in boxes:
                col = (158, 122, 74) if (bx // 10) % 2 else (140, 106, 62)
                pygame.draw.rect(surface, col, (x + 8 + bx, cy - bh - up - 2, bw, bh),
                                 border_radius=2)
                pygame.draw.rect(surface, R.shade(col, 0.7),
                                 (x + 8 + bx, cy - bh - up - 2, bw, bh), 1, border_radius=2)
                pygame.draw.line(surface, R.shade(col, 0.84),
                                 (x + 8 + bx + 2, cy - bh / 2 - up - 2),
                                 (x + 8 + bx + bw - 2, cy - bh / 2 - up - 2), 1)
                pygame.draw.line(surface, R.shade(col, 1.14),
                                 (x + 8 + bx + 2, cy - bh - up + 1),
                                 (x + 8 + bx + bw - 2, cy - bh - up + 1), 2)

    def _wagon_tanker(self, surface, x, top, w, h, bottom, base, dark, light, idx):
        tank_top = top + 14
        tank_h = h - 26
        ty = tank_top
        pygame.draw.rect(surface, base, (x + 4, ty, w - 8, tank_h), border_radius=tank_h // 2)
        pygame.draw.rect(surface, light, (x + 8, ty + 3, w - 16, tank_h // 3),
                         border_radius=tank_h // 3)
        pygame.draw.rect(surface, R.shade(base, 0.74), (x + 4, ty, w - 8, tank_h), 2,
                         border_radius=tank_h // 2)
        pygame.draw.rect(surface, R.shade(base, 0.6), (x + 4, ty + tank_h - 8, w - 8, 8),
                         border_radius=4)
        # обручи
        for hx in (x + 26, x + w / 2, x + w - 26):
            pygame.draw.rect(surface, R.shade(base, 0.74), (hx - 3, ty - 1, 6, tank_h + 2),
                             border_radius=2)
            pygame.draw.rect(surface, R.shade(base, 1.1), (hx - 3, ty, 2, tank_h), 1)
        # люк
        pygame.draw.rect(surface, R.shade(base, 0.8), (x + w / 2 - 11, ty - 8, 22, 10),
                         border_radius=3)
        pygame.draw.rect(surface, R.shade(base, 1.15), (x + w / 2 - 11, ty - 8, 22, 3),
                         border_radius=2)
        # лестница и площадка
        pygame.draw.rect(surface, (62, 66, 76), (x + w - 22, ty - 4, 14, 4), border_radius=1)
        for i in range(4):
            pygame.draw.line(surface, (62, 66, 76), (x + w - 20, ty + 6 + i * 8),
                             (x + w - 10, ty + 6 + i * 8), 2)
        pygame.draw.line(surface, (62, 66, 76), (x + w - 20, ty + 4), (x + w - 20, ty + 34), 2)
        pygame.draw.line(surface, (62, 66, 76), (x + w - 10, ty + 4), (x + w - 10, ty + 34), 2)
        # табличка «огнеопасно»
        pygame.draw.rect(surface, (170, 78, 62), (x + 14, ty + tank_h // 2 - 7, 18, 14),
                         border_radius=2)
        pygame.draw.line(surface, (34, 20, 18), (x + 23, ty + tank_h // 2 - 4),
                         (x + 23, ty + tank_h // 2 + 2), 2)
        pygame.draw.circle(surface, (34, 20, 18), (x + 23, ty + tank_h // 2 + 5), 1)

    def _wagon_hopper(self, surface, x, top, w, h, bottom, base, dark, light, idx):
        body_top = top + 8
        body_bottom = bottom - 30
        inset = 16
        poly = [(x + 2, body_top), (x + w - 2, body_top),
                (x + w - inset, body_bottom), (x + inset, body_bottom)]
        pygame.draw.polygon(surface, base, [(int(a), int(b)) for a, b in poly])
        pygame.draw.polygon(surface, dark, [(int(a), int(b)) for a, b in poly], 2)
        # рёбра
        for i in range(1, 7):
            t = i / 7
            tx = x + 2 + (w - 4) * t
            bx = x + inset + (w - inset * 2) * t
            pygame.draw.line(surface, R.shade(base, 0.8), (tx, body_top + 4), (bx, body_bottom - 2), 2)
            pygame.draw.line(surface, R.shade(base, 1.12), (tx + 2, body_top + 4),
                             (bx + 2, body_bottom - 2), 1)
        pygame.draw.rect(surface, R.shade(base, 0.72),
                         (x + 2, body_top - 4, w - 4, 6), border_radius=2)
        # уголь
        rnd = ((idx * 37) % 11) / 11.0
        heap = []
        steps = 9
        for i in range(steps + 1):
            t = i / steps
            hx = x + 6 + (w - 12) * t
            hh = 5 + 7 * math.sin(math.pi * t) * (0.8 + 0.4 * rnd)
            heap.append((hx, body_top - 4 - hh))
        heap_pts = [(x + 6, body_top - 4)] + heap + [(x + w - 6, body_top - 4)]
        pygame.draw.polygon(surface, (54, 52, 58), [(int(a), int(b)) for a, b in heap_pts])
        pygame.draw.polygon(surface, (38, 37, 42),
                            [(int(x + 10), int(body_top - 6)),
                             (int(x + w / 2), int(body_top - 14)),
                             (int(x + w - 12), int(body_top - 6))])
        for i in range(6):
            lx = x + 18 + i * (w - 36) / 5
            pygame.draw.circle(surface, (30, 30, 34), (int(lx), int(body_top - 8)), 3)
        # разгрузочные затворы
        for vx in (x + 40, x + w - 40):
            pygame.draw.rect(surface, R.shade(base, 0.66), (vx - 8, body_bottom - 8, 16, 8),
                             border_radius=2)
        # лестница
        for i in range(3):
            pygame.draw.line(surface, (60, 64, 74), (x + 8, body_top + 10 + i * 9),
                             (x + 20, body_top + 10 + i * 9), 2)

    def _wagon_reefer(self, surface, x, top, w, h, bottom, base, dark, light, idx):
        body_h = h - 4
        pygame.draw.rect(surface, base, (x, top + 2, w, body_h), border_radius=3)
        pygame.draw.rect(surface, dark, (x, top + 2, w, body_h), 2, border_radius=3)
        pygame.draw.rect(surface, light, (x, top + 2, w, 6), border_radius=3)
        # вертикальные рёбра
        for i in range(1, 9):
            rx = x + i * w / 9
            pygame.draw.line(surface, R.shade(base, 0.86), (rx, top + 8), (rx, top + body_h - 4), 2)
            pygame.draw.line(surface, R.shade(base, 1.08), (rx + 2, top + 8),
                             (rx + 2, top + body_h - 4), 1)
        # холодильная установка
        ux, uy, uw, uh = x + 6, top + 12, 26, 30
        pygame.draw.rect(surface, (86, 104, 116), (ux, uy, uw, uh), border_radius=3)
        pygame.draw.rect(surface, (56, 68, 78), (ux, uy, uw, uh), 1, border_radius=3)
        for i in range(3):
            pygame.draw.line(surface, (150, 172, 184), (ux + 4, uy + 7 + i * 7),
                             (ux + uw - 4, uy + 7 + i * 7), 2)
        pygame.draw.circle(surface, (200, 220, 230), (ux + uw - 6, uy + uh - 6), 3)
        # дверь-задвижка
        pygame.draw.rect(surface, R.shade(base, 0.92), (x + w - 52, top + 10, 42, body_h - 20),
                         border_radius=2)
        pygame.draw.rect(surface, dark, (x + w - 52, top + 10, 42, body_h - 20), 1,
                         border_radius=2)
        pygame.draw.rect(surface, (188, 192, 200), (x + w - 50, top + body_h // 2 - 2, 38, 4),
                         border_radius=2)
        # иней
        for i in range(4):
            pygame.draw.line(surface, (236, 244, 250),
                             (x + 10 + i * 8, top + body_h - 6),
                             (x + 14 + i * 8, top + body_h - 14), 1)

    # ── локомотив ───────────────────────────────
    def _draw_locomotive(self, surface, camera_x, in_tunnel=False):
        sx = self.x - camera_x
        if sx < -TRAIN_WIDTH - 220 or sx > SCREEN_WIDTH + TRAIN_WIDTH + 220:
            return

        W, H = TRAIN_WIDTH, TRAIN_HEIGHT
        pad_x, pad_top = 44, 66
        surf = pygame.Surface((W + pad_x * 2, H + pad_top + 24), pygame.SRCALPHA)
        ox, oy = pad_x, pad_top

        body_c = (46, 82, 142)
        if self.broken:
            body_c = (120, 62, 60)
        elif self.overheated:
            body_c = (160, 84, 76)
        boiler_c = (56, 62, 74)
        brass = (226, 180, 86)
        dark = (26, 30, 38)

        def rect(color, x, y, w, h, radius=0, width=0):
            pygame.draw.rect(surf, color, (int(ox + x), int(oy + y), int(w), int(h)),
                             width, border_radius=int(radius))

        def circle(color, x, y, r, width=0):
            pygame.draw.circle(surf, color, (int(ox + x), int(oy + y)), int(r), int(width))

        def line(color, p1, p2, width=2):
            pygame.draw.line(surf, color, (int(ox + p1[0]), int(oy + p1[1])),
                             (int(ox + p2[0]), int(oy + p2[1])), int(width))

        def poly(color, pts, width=0):
            pygame.draw.polygon(surf, color,
                                [(int(ox + a), int(oy + b)) for a, b in pts], int(width))

        wy = (RAIL_Y - WHEEL_RADIUS + 3) - (RAIL_Y - H)   # центр колёс, локально

        # ── рама ────────────────────────────────
        rect((24, 28, 36), 2, 72, W - 4, 12, 3)
        rect((52, 56, 68), 6, 70, W - 12, 4, 2)

        # ── бегунки ─────────────────────────────
        for wx in (26, 212):
            circle((22, 24, 30), wx, wy + 12, 13)
            circle((74, 78, 88), wx, wy + 12, 11)
            ang = math.radians(self.wheel_angle * 1.6)
            for k in range(4):
                a = ang + k * math.pi / 2
                line((150, 154, 164), (wx, wy + 12),
                     (wx + math.cos(a) * 9, wy + 12 + math.sin(a) * 9), 2)
            circle((156, 130, 78), wx, wy + 12, 3)

        # ── ведущие колёса ──────────────────────
        drivers = [72, 122, 172]
        crank = math.radians(self.wheel_angle)
        for wx in drivers:
            circle((20, 22, 28), wx, wy, WHEEL_RADIUS + 3)
            circle((112, 54, 52), wx, wy, WHEEL_RADIUS)
            circle((88, 42, 40), wx, wy, WHEEL_RADIUS - 5)
            circle((132, 70, 66), wx, wy, WHEEL_RADIUS - 4, 2)
            for k in range(8):
                a = crank + k * math.pi / 4
                line((160, 120, 116), (wx + math.cos(a) * 4, wy + math.sin(a) * 4),
                     (wx + math.cos(a) * (WHEEL_RADIUS - 6),
                      wy + math.sin(a) * (WHEEL_RADIUS - 6)), 2)
            # противовес
            poly((72, 36, 36), [(wx, wy),
                                (wx + math.cos(crank + 0.5) * (WHEEL_RADIUS - 6),
                                 wy + math.sin(crank + 0.5) * (WHEEL_RADIUS - 6)),
                                (wx + math.cos(crank - 0.5) * (WHEEL_RADIUS - 6),
                                 wy + math.sin(crank - 0.5) * (WHEEL_RADIUS - 6))])
            circle((186, 150, 84), wx, wy, 6)
            circle((70, 58, 34), wx, wy, 6, 2)

        # ── котёл ───────────────────────────────
        rect(boiler_c, 84, 14, 122, 62, 26)
        rect((76, 84, 98), 88, 18, 112, 16, 10)
        rect((44, 48, 58), 84, 56, 122, 20, 10)
        # обручи
        for bx in (108, 144, 180):
            rect((198, 158, 78), bx, 20, 4, 50, 2)
        # заклёпки
        for i in range(5):
            circle((98, 108, 122), 100 + i * 21, 26, 2)
        rect((36, 40, 48), 84, 74, 122, 5, 2)
        # поручни
        line(brass, (92, 40), (200, 40), 2)
        line((120, 126, 140), (92, 38), (92, 44), 2)
        line((120, 126, 140), (200, 38), (200, 44), 2)
        # название на борту
        R.text(surf, "botyaratrain", int(ox + 104), int(oy + 60),
               R.font(10, 'semibold', 'display'), (132, 152, 182))
        R.text(surf, "0.1", int(ox + 66), int(oy + 62), R.font(9, 'bold'),
               (232, 214, 168), align='center')

        # ── дымовая коробка ─────────────────────
        rect((68, 74, 86), 198, 14, 22, 62, 8)
        circle((84, 90, 102), 212, 45, 13)
        circle((52, 58, 70), 212, 45, 13, 2)
        circle((150, 158, 172), 212, 40, 3)
        line((60, 66, 78), (204, 22), (204, 68), 2)

        # ── труба ───────────────────────────────
        poly((40, 44, 54), [(198, 16), (218, 16), (215, -14), (201, -14)])
        rect((30, 34, 42), 195, -24, 26, 12, 3)
        rect((54, 60, 72), 198, -14, 20, 5, 2)
        rect((24, 28, 34), 200, -27, 16, 4, 2)

        # ── купола ──────────────────────────────
        pygame.draw.ellipse(surf, (70, 76, 90), (int(ox + 100), int(oy + 4), 18, 15))
        pygame.draw.ellipse(surf, (206, 162, 74), (int(ox + 134), int(oy + 3), 30, 17))
        pygame.draw.ellipse(surf, (150, 112, 46), (int(ox + 134), int(oy + 3), 30, 17), 2)
        rect((150, 112, 46), 142, -3, 14, 7, 3)
        # свисток
        rect(brass, 116, -8, 5, 12, 2)
        rect(brass, 113, -10, 11, 4, 2)
        # колокол
        pygame.draw.ellipse(surf, brass, (int(ox + 168), int(oy - 6), 14, 14))
        rect((60, 66, 78), 170, 4, 10, 4, 2)

        # ── паровая машина ──────────────────────
        rect((86, 92, 106), 182, 54, 30, 18, 4)
        rect((62, 66, 76), 182, 54, 30, 4, 2)
        # крейцкопф и шток
        rod_y = wy + math.sin(crank) * 9
        piston_x = 196 + math.cos(crank) * 6
        line((176, 180, 190), (drivers[-1] + math.cos(crank) * 9, rod_y),
             (piston_x, rod_y), 4)
        rect((150, 154, 164), 178, rod_y - 4, 14, 8, 2)
        line((198, 202, 212), (piston_x, rod_y), (212, rod_y), 4)
        # главный шатун
        line((186, 190, 200),
             (drivers[0] + math.cos(crank) * 9, wy + math.sin(crank) * 9),
             (drivers[-1] + math.cos(crank) * 9, wy + math.sin(crank) * 9), 5)
        line((120, 124, 134),
             (drivers[0] + math.cos(crank) * 9, wy + math.sin(crank) * 9),
             (drivers[-1] + math.cos(crank) * 9, wy + math.sin(crank) * 9), 1)

        # ── кабина ──────────────────────────────
        cab_x, cab_y, cab_w, cab_h = 0, -14, 82, 98
        rect(body_c, cab_x, cab_y, cab_w, cab_h, 7)
        rect(R.shade(body_c, 0.78), cab_x, cab_y, cab_w, cab_h, 7, 2)
        # крыша
        rect((30, 34, 42), cab_x - 8, cab_y - 12, cab_w + 14, 16, 7)
        rect((54, 60, 70), cab_x - 8, cab_y - 12, cab_w + 14, 4, 4)
        rect((18, 22, 30), cab_x - 8, cab_y + 2, cab_w + 14, 3, 2)
        rect(R.shade(body_c, 0.9), cab_x + 4, cab_y + 8, cab_w - 8, 5, 2)

        # окно
        win = pygame.Rect(int(ox + 11), int(oy + cab_y + 16), 42, 38)
        pygame.draw.rect(surf, (32, 40, 56), win, border_radius=5)
        inner = win.inflate(-4, -4)
        pygame.draw.rect(surf, (255, 224, 166), inner, border_radius=4)
        pygame.draw.rect(surf, (26, 32, 44), win, 2, border_radius=5)
        pygame.draw.line(surf, (26, 32, 44), (win.centerx, win.y + 2),
                         (win.centerx, win.bottom - 2), 1)

        # ── машинист за окном ───────────────────
        dx, dy = 28, cab_y + 27
        sil = (22, 28, 44)
        rim = (255, 206, 142)
        # плечи
        pygame.draw.ellipse(surf, sil, (int(ox + dx - 9), int(oy + dy + 3), 20, 16))
        pygame.draw.arc(surf, rim, (int(ox + dx - 9), int(oy + dy + 3), 20, 16),
                        0.15, 1.35, 2)
        # голова в профиль (лицом вправо)
        circle(sil, dx + 2, dy - 7, 7)
        pygame.draw.polygon(surf, sil, [(int(ox + dx + 9), int(oy + dy - 6)),
                                        (int(ox + dx + 13), int(oy + dy - 4)),
                                        (int(ox + dx + 9), int(oy + dy - 2))])
        # фуражка
        pygame.draw.ellipse(surf, sil, (int(ox + dx - 6), int(oy + dy - 17), 16, 8))
        rect(sil, dx - 5, dy - 11, 16, 3, 2)
        pygame.draw.ellipse(surf, sil, (int(ox + dx + 6), int(oy + dy - 10), 10, 4))
        # блик по козырьку
        line(rim, (dx - 3, dy - 15), (dx + 5, dy - 14), 1)
        # рука на рычаге
        pygame.draw.line(surf, sil, (int(ox + dx - 6), int(oy + dy + 9)),
                         (int(ox + dx - 15), int(oy + dy + 17)), 5)
        circle(sil, dx - 16, dy + 18, 3)
        # рычаг реверса
        line((152, 156, 166), (dx - 17, dy + 28), (dx - 22, dy + 8), 3)
        circle(brass, dx - 22, dy + 7, 4)
        # ── дверь и поручень ────────────────────
        rect(R.shade(body_c, 0.88), 52, cab_y + 44, 26, 50, 3)
        rect((24, 30, 42), 52, cab_y + 44, 26, 50, 3, 2)
        circle(brass, 74, cab_y + 70, 3)
        line((34, 40, 50), (84, cab_y + 8), (84, cab_y + 82), 2)
        # ступенька
        rect((40, 44, 52), 54, 88, 24, 5, 2)

        # ── буферный брус и метельник ───────────
        rect((128, 46, 44), W - 18, 56, 14, 30, 3)
        rect((92, 34, 32), W - 18, 56, 14, 4, 2)
        # метельник
        poly((36, 40, 48), [(W - 2, 82), (W + 22, H + 8), (W + 22, H + 14), (W - 2, H + 10)])
        for i in range(4):
            line((60, 64, 74), (W + 1 + i * 5, 86 + i * 2.5), (W + 20, H + 12), 2)
        line((74, 78, 88), (W - 2, 84), (W + 22, H + 10), 3)
        rect((26, 30, 36), W, H + 6, 22, 5, 2)

        # ── фара ────────────────────────────────
        lamp_x, lamp_y = W - 12, 26
        rect((30, 34, 42), lamp_x - 9, lamp_y - 11, 9, 22, 3)
        circle((30, 34, 42), lamp_x, lamp_y, 11)
        circle((255, 246, 208), lamp_x, lamp_y, 8)
        circle((150, 120, 60), lamp_x, lamp_y, 8, 2)
        circle((255, 255, 255), lamp_x - 2, lamp_y - 2, 3)

        # ── тень ────────────────────────────────
        sh = pygame.Surface((int(W + 44), 14), pygame.SRCALPHA)
        pygame.draw.ellipse(sh, (0, 0, 0, 60), (0, 0, int(W + 44), 14))

        if self.facing < 0:
            surf = pygame.transform.flip(surf, True, False)
        surface.blit(sh, (sx - W / 2 - 22, RAIL_Y + 3))
        if in_tunnel:
            surf.set_alpha(200)
        surface.blit(surf, (sx - W / 2 - pad_x, (RAIL_Y - H) - pad_top))

        # гудок
        if self.horn_timer > 0:
            f = R.font(17, 'bold', 'display')
            txt = "ТУ-ТУ!" if L.get_language() == 'ru' else "TOOT-TOOT!"
            R.text(surface, txt, sx, RAIL_Y - H - pad_top - 8, f, (255, 228, 140),
                   align='center')

    # ── свет ────────────────────────────────────
    def get_chimney_world_pos(self):
        return self.x + self.facing * 90, RAIL_Y - TRAIN_HEIGHT - 30

    def get_wheel_world_pos(self):
        return self.x - self.facing * (TRAIN_WIDTH / 2 - 40), RAIL_Y + 6

    def draw_lights(self, surface, camera_x, night, in_tunnel=False):
        sx = self.x - camera_x
        if sx < -800 or sx > SCREEN_WIDTH + 800:
            return
        lamp_x = sx + self.facing * (TRAIN_WIDTH / 2 + 6)
        lamp_y = RAIL_Y - TRAIN_HEIGHT + 22

        intensity = 0.35 + 0.65 * night
        if in_tunnel:
            intensity = max(intensity, 0.95)
        length = int(430 + 300 * night)
        beam = _beam_surface(length, 250, (255, 240, 196), int(112 * intensity))
        bsurf = beam if self.facing > 0 else pygame.transform.flip(beam, True, False)
        if self.facing > 0:
            surface.blit(bsurf, (lamp_x, lamp_y - 125), special_flags=pygame.BLEND_RGB_ADD)
        else:
            surface.blit(bsurf, (lamp_x - length, lamp_y - 125),
                         special_flags=pygame.BLEND_RGB_ADD)

        R.draw_glow(surface, (int(lamp_x), int(lamp_y)), 46, (255, 246, 200),
                    int(160 * intensity))
        # пятно на рельсах
        pool_x = sx + self.facing * 165
        pool = R.glow_surface(190, (255, 236, 186), int(58 * intensity))
        surface.blit(pool, (int(pool_x) - 190, RAIL_Y - 94), special_flags=pygame.BLEND_RGB_ADD)

        # свет из окна кабины
        cab_x = sx - self.facing * (TRAIN_WIDTH / 2 - 32)
        R.draw_glow(surface, (int(cab_x), int(RAIL_Y - TRAIN_HEIGHT - 8)), 70,
                    (255, 214, 150), int(60 * (0.4 + 0.6 * night)))
        # задний фонарь
        rear_x = sx - self.facing * (TRAIN_WIDTH / 2 + 10)
        R.draw_glow(surface, (int(rear_x), int(RAIL_Y - 40)), 26, (255, 96, 88),
                    int(120 * night + 40))
