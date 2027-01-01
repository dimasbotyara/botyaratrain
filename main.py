"""botyaratrain — точка входа."""
import json
import math
import os

import pygame

from config import *
import localization as L
import resources as R
from train import Train
from world import World
from stations import LoopRoute
from particles import ParticleSystem
from ui import UI
from cargo import CargoManager, Cargo
from animals import AnimalManager
from structures import StructureManager
from save_system import save_game, load_game
from screens import Menu

SETTINGS_PATH = os.path.join(SAVE_DIR, 'settings.json')


def load_settings():
    try:
        with open(SETTINGS_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
        L.set_language(data.get('language', 'ru'))
    except Exception:
        pass


def save_settings():
    try:
        with open(SETTINGS_PATH, 'w', encoding='utf-8') as f:
            json.dump({'language': L.get_language()}, f)
    except Exception:
        pass


class Game:
    def __init__(self, player_name, load_name=None):
        self.player_name = player_name
        self.route = LoopRoute()
        self.structure_manager = StructureManager(self.route.loop_length, self.route)

        self.day_phase = 0.28
        self.train = Train(self.route.station_positions[0])
        self.world = World(self.route)
        self.particles = ParticleSystem()
        self.ui = UI()
        self.ui.init_fonts()
        self.cargo_manager = CargoManager()
        self.cargo_manager.max_cargo_slots = 2 + self.train.upgrades['cargo_hold']
        self.animal_manager = AnimalManager(self.route)

        self.camera_x = self.train.x - SCREEN_WIDTH * self._camera_frac()
        self.running = True
        self.station = None
        self.frame_count = 0
        self.paused = False

        self.weather_kind = None
        self.weather_amount = 0.0
        self.wind = 0.0

        self.lights = []
        self._dark = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        self._vignette = self._make_vignette()
        self._weather_tint = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)

        if load_name:
            self._load_save(load_name)
        else:
            self.ui.show_message(L.t('msg_welcome', name=player_name), UI_ACCENT, 260)

    @property
    def time_ratio(self):
        return self.day_phase

    def _make_vignette(self):
        v = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        steps = 90
        for i in range(steps):
            a = int(70 * (1 - i / steps) ** 2)
            pygame.draw.rect(v, (4, 7, 14, a), (i, i, SCREEN_WIDTH - 2 * i,
                                               SCREEN_HEIGHT - 2 * i), 2)
        return v

    # ══════════════════════════════════════════
    #  Сохранения
    # ══════════════════════════════════════════
    def _camera_frac(self):
        """Доля экрана слева от локомотива: длинный состав — камера шире."""
        return min(0.86, 0.40 + 0.10 * max(0, self.train.num_wagons - 1))

    def _load_save(self, name):
        data = load_game(name)
        if not data:
            self.ui.show_message(L.t('msg_load_error'), RED, 120)
            return

        def num(src, key, default, lo=None, hi=None):
            try:
                v = float(src.get(key, default))
            except (TypeError, ValueError):
                v = float(default)
            if v != v:          # NaN
                v = float(default)
            if lo is not None:
                v = max(lo, v)
            if hi is not None:
                v = min(hi, v)
            return v

        td = data.get('train') or {}
        try:
            self.train.x = num(td, 'x', self.route.station_positions[0])
            self.train.money = int(num(td, 'money', 300, 0))
            self.train.distance_traveled = num(td, 'distance_traveled', 0, 0)
            self.train.deliveries_done = int(num(td, 'deliveries_done', 0, 0))
            self.train.total_earned = int(num(td, 'total_earned', 0, 0))
            self.train.num_wagons = int(num(td, 'num_wagons', 1, 1, 5))
            for k, v in (td.get('upgrades') or {}).items():
                if k in self.train.upgrades:
                    lv = int(num({'v': v}, 'v', 0, 0, UPGRADES[k]['levels']))
                    self.train.upgrades[k] = lv
            self.train._init_wagons()
            self.train.max_fuel = self.train.get_fuel_capacity()
            self.train.max_coolant = self.train.get_coolant_capacity()
            self.train.fuel = num(td, 'fuel', self.train.max_fuel, 0, self.train.max_fuel)
            self.train.coolant = num(td, 'coolant', self.train.max_coolant,
                                     0, self.train.max_coolant)
            self.train.engine_temp = num(td, 'engine_temp', AMBIENT_TEMP, 0, 200)
            self.train.broken = self.train.engine_temp >= self.train.max_engine_temp
            self.train.overheated = self.train.engine_temp >= OVERHEAT_TEMP

            cd = data.get('cargo') or {}
            self.cargo_manager.max_cargo_slots = int(
                num(cd, 'max_slots', 2, 1, 2 + UPGRADES['cargo_hold']['levels']))
            self.cargo_manager.carried_cargos = []
            for cdata in (cd.get('carried') or []):
                if not isinstance(cdata, dict):
                    continue
                ctype = None
                for t in CARGO_TYPES:
                    if t.get('id') == cdata.get('type_id') or \
                            t['name']['ru'] == cdata.get('type_name') or \
                            t['name']['en'] == cdata.get('type_name'):
                        ctype = t
                        break
                if ctype is None:
                    continue
                origin = int(num(cdata, 'origin_index', 0, 0, LOOP_STATIONS - 1))
                dest = int(num(cdata, 'dest_index', 0, 0, LOOP_STATIONS - 1))
                qty = max(1, int(num(cdata, 'quantity', 1, 1, 99)))
                c = Cargo(ctype, origin, dest, qty)
                c.reward = int(num(cdata, 'reward', c.reward, 0))
                self.cargo_manager.carried_cargos.append(c)
            self.cargo_manager.update_weight()
            # загруженные грузы уже забраны со станций — убрать их из доступных,
            # иначе после загрузки их можно взять второй раз
            for c in self.cargo_manager.carried_cargos:
                pool = self.cargo_manager.available_cargos.get(c.origin_index, [])
                for j, cand in enumerate(pool):
                    if (cand.cargo_type.get('id') == c.cargo_type.get('id') and
                            cand.dest_index == c.dest_index and
                            cand.quantity == c.quantity):
                        pool.pop(j)
                        break

            self.day_phase = num(data, 'time_of_day', 0.28, 0.0, 0.9999)
        except Exception:
            self.ui.show_message(L.t('msg_load_error'), RED, 160)
            return

        self.camera_x = self.train.x - SCREEN_WIDTH * self._camera_frac()
        self.ui.show_message(L.t('msg_loaded', name=self.player_name), UI_OK, 240)

    def _save_game(self):
        station = self.get_station_at_train()
        if station and abs(self.train.speed) < 2:
            ok = save_game(self.player_name, self.train, self.cargo_manager,
                           self.day_phase)
            if ok:
                self.ui.add_notification(L.t('msg_saved'), UI_OK)
                self.ui.show_message(L.t('msg_saved'), UI_OK, 120)
            else:
                self.ui.add_notification(L.t('msg_save_error'), UI_DANGER)
        else:
            self.ui.show_message(L.t('msg_save_at_station'), UI_WARN, 120)

    # ══════════════════════════════════════════
    #  Станции
    # ══════════════════════════════════════════
    def get_station_at_train(self):
        margin = STATION_STOP_RADIUS + 120
        for s in self.route.get_all_visible_stations(self.train.x - margin, margin * 2):
            if s.is_train_at_station(self.train.x):
                return s
        return None

    def _open_station(self):
        station = self.get_station_at_train()
        if station is None:
            self.ui.show_message(L.t('msg_no_station'), UI_DANGER, 90)
            return
        if abs(self.train.speed) > 2:
            self.ui.show_message(L.t('msg_stop_first'), UI_WARN, 90)
            return
        if self.train.tow_truck.active:
            self.ui.show_message(L.t('msg_wait_tow'), UI_WARN, 90)
            return

        self.station = station
        self.ui.show_station_menu = True
        self.ui.station_menu_tab = 'main'
        cur = getattr(self, '_visit', None)
        if not (cur and abs(cur['x'] - station.x) < 1):
            # новый визит: запоминаем, что было на станции
            self._visit = {'x': station.x, 'name': station.name, 'picked': 0,
                           'count': len(self.cargo_manager.available_cargos.get(
                               station.loop_index, []))}
        self._deliver_cargo(station)

    def _deliver_cargo(self, station):
        delivered, reward = self.cargo_manager.deliver_cargo(station.loop_index)
        if delivered:
            self.train.money += reward
            self.train.total_earned += reward
            self.train.deliveries_done += len(delivered)
            names = ", ".join(f"{L.pick(c.cargo_type['name'])} ×{c.quantity}"
                              for c in delivered)
            self.ui.add_notification(
                L.t('msg_delivered', names=names, reward=reward), UI_OK)
            self.ui.show_cargo_popup(
                L.t('msg_delivered', names=names, reward=reward), 220)
            if self.train.deliveries_done % 5 == 0 and self.train.num_wagons < 5:
                self.train.add_wagon()
                self.ui.add_notification(
                    L.t('msg_new_wagon', count=self.train.num_wagons), UI_ACCENT_2)

        remaining = self.cargo_manager.carried_cargos
        if remaining:
            names = ", ".join(
                f"{L.pick(c.cargo_type['name'])} → {L.pick(STATION_DEFINITIONS[c.dest_index]['name'])}"
                for c in remaining)
            self.ui.add_notification(L.t('msg_cargo_left', names=names), UI_WARN)
        elif delivered:
            self.ui.add_notification(L.t('msg_cargo_left_all'), (150, 166, 192))

    # ══════════════════════════════════════════
    #  События
    # ══════════════════════════════════════════
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return 'quit'
            if event.type == pygame.KEYDOWN:
                result = self._handle_key(event)
                if result:
                    return result
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                action = self.ui.handle_click(event.pos)
                if action:
                    result = self._do_action(action)
                    if result:
                        return result

        keys = pygame.key.get_pressed()
        if not self.ui.show_station_menu and not self.paused and \
                not self.train.tow_truck.active:
            self.train.accelerating = False
            self.train.braking = False
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                self.train.direction = 1
                self.train.accelerating = True
            elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
                self.train.direction = -1
                self.train.accelerating = True
            if keys[pygame.K_SPACE] or keys[pygame.K_s]:
                self.train.braking = True
        else:
            self.train.accelerating = False
            self.train.braking = False
        return None

    def _handle_key(self, event):
        key = event.key
        if key == pygame.K_ESCAPE:
            if self.ui.show_station_menu:
                self.ui.show_station_menu = False
            elif self.paused:
                self.paused = False
            else:
                self.paused = True
            return None

        if self.paused:
            return None

        if key == pygame.K_e:
            if self.ui.show_station_menu:
                self.ui.show_station_menu = False
            else:
                self._open_station()
            return None

        if self.ui.show_station_menu:
            if key == pygame.K_TAB:
                tabs = ['main', 'upgrades', 'cargo', 'save']
                idx = tabs.index(self.ui.station_menu_tab)
                self.ui.station_menu_tab = tabs[(idx + 1) % len(tabs)]
                return None
            if pygame.K_1 <= key <= pygame.K_6:
                num = key - pygame.K_0
                tab = self.ui.station_menu_tab
                if tab == 'main' and 1 <= num <= 4:
                    self._do_action(('service', ['refuel25', 'coolant25',
                                                 'refuel_full', 'coolant_full'][num - 1]))
                elif tab == 'upgrades':
                    keys = list(UPGRADES.keys())
                    if self.station and self.station.has_upgrades and num - 1 < len(keys):
                        self._do_action(('upgrade', keys[num - 1]))
                elif tab == 'cargo':
                    self._do_action(('pick', num - 1))
                return None
            if key == pygame.K_d and self.ui.station_menu_tab == 'cargo':
                self._do_action(('deliver', None))
                return None
            if key == pygame.K_F5:
                self._save_game()
                return None

        if key == pygame.K_h and not self.train.tow_truck.active:
            self.train.horn_timer = 70
        if key == pygame.K_c:
            if self.train.coolant > 0:
                self.train.using_coolant = not self.train.using_coolant
                self.ui.show_message(
                    L.t('msg_cooling_on') if self.train.using_coolant
                    else L.t('msg_cooling_off'), UI_ACCENT_2, 90)
            else:
                self.ui.show_message(L.t('msg_no_coolant'), UI_DANGER, 90)
        if key == pygame.K_t:
            self._call_tow()
        if key == pygame.K_F5:
            self._save_game()
        if key == pygame.K_F9:
            self._load_save(self.player_name)
        return None

    def _call_tow(self):
        can, msg = self.train.can_call_tow()
        if not can:
            self.ui.show_message(msg, UI_WARN, 90)
            return
        nearest, _ = self.route.get_nearest_station(self.train.x)
        if nearest and self.train.request_tow(nearest):
            self.ui.show_message(
                L.t('msg_tow_called', station=nearest.name, price=nearest.tow_price),
                UI_ACCENT, 140)
        else:
            self.ui.show_message(L.t('msg_tow_need_money',
                                     price=nearest.tow_price if nearest else 0),
                                 UI_DANGER, 110)

    # ══════════════════════════════════════════
    #  Действия меню
    # ══════════════════════════════════════════
    def _do_action(self, action):
        kind = action[0]
        arg = action[1] if len(action) > 1 else None

        if kind == 'close_menu':
            self.ui.show_station_menu = False
        elif kind == 'tab':
            self.ui.station_menu_tab = arg
        elif kind == 'language':
            L.toggle_language()
            save_settings()
        elif kind == 'save':
            self._save_game()
        elif kind == 'resume':
            self.paused = False
        elif kind == 'quit':
            self.running = False
            return 'menu'
        elif kind == 'tow':
            self._call_tow()
        elif kind == 'service':
            self._service(arg)
        elif kind == 'upgrade':
            if self.station and not self.station.has_upgrades:
                self.ui.add_notification(L.t('st_no_workshop'), UI_DANGER)
                return None
            ok, msg = self.train.buy_upgrade(arg)
            self.ui.add_notification(msg, UI_OK if ok else UI_DANGER)
            self.cargo_manager.max_cargo_slots = 2 + self.train.upgrades['cargo_hold']
        elif kind == 'pick':
            self._pick_cargo(arg)
        elif kind == 'deliver':
            if self.station:
                self._deliver_cargo(self.station)
        return None

    def _service(self, key):
        station = self.station
        if not station:
            return
        if key == 'refuel25':
            ok, cost = self.train.refuel(25, station.fuel_price)
            msg = L.t('msg_refueled', cost=cost) if ok else L.t('msg_tank_full')
        elif key == 'coolant25':
            ok, cost = self.train.buy_coolant(25, station.coolant_price)
            msg = L.t('msg_coolant_added', cost=cost) if ok else L.t('msg_tank_full')
        elif key == 'refuel_full':
            ok, cost = self.train.refuel(self.train.max_fuel, station.fuel_price)
            msg = L.t('msg_refueled', cost=cost) if ok else L.t('msg_tank_full')
        elif key == 'coolant_full':
            ok, cost = self.train.buy_coolant(self.train.max_coolant, station.coolant_price)
            msg = L.t('msg_coolant_added', cost=cost) if ok else L.t('msg_tank_full')
        else:
            return
        if not ok and self.train.money < 1:
            msg = L.t('msg_not_enough_money')
        self.ui.add_notification(msg, UI_OK if ok else UI_WARN)

    def _pick_cargo(self, idx):
        if not self.station:
            return
        cargo = self.cargo_manager
        available = cargo.available_cargos.get(self.station.loop_index, [])
        if idx >= len(available):
            return
        if len(cargo.carried_cargos) >= cargo.max_cargo_slots:
            self.ui.add_notification(L.t('msg_no_space'), UI_WARN)
            return
        c = available[idx]
        ok, _ = cargo.pick_cargo(self.station.loop_index, idx)
        if ok and getattr(self, '_visit', None):
            self._visit['picked'] += 1
        if ok:
            self.ui.show_cargo_popup(
                L.t('msg_cargo_pickup', name=f"{L.pick(c.cargo_type['name'])} ×{c.quantity}",
                    dest=L.pick(STATION_DEFINITIONS[c.dest_index]['name']),
                    num=c.dest_index + 1, reward=c.reward), 220)
            self.ui.add_notification(L.t('msg_cargo_taken'), UI_OK)

    # ══════════════════════════════════════════
    #  Обновление
    # ══════════════════════════════════════════
    def update(self):
        self.frame_count += 1
        self.ui.update()

        if self.paused:
            return

        dt = 1.0 / FPS
        self.day_phase = (self.day_phase + dt / DAY_CYCLE_SECONDS) % 1.0
        biome = self.route.get_biome_at(self.train.x)

        moving_allowed = not self.ui.show_station_menu
        if moving_allowed:
            self.train.update(self.cargo_manager.total_weight, biome, dt)
            self.world.update(dt)
            self.animal_manager.update(self.camera_x, self.train.x)
        else:
            self.world.update(dt * 0.35)

        # камера
        target = self.train.x - SCREEN_WIDTH * self._camera_frac()
        self.camera_x += (target - self.camera_x) * 0.09

        # погода
        self._update_weather(biome, dt)

        # частицы
        in_tunnel = self.structure_manager.is_in_tunnel(self.train.x)
        if not self.ui.show_station_menu:
            if abs(self.train.speed) > 3 or self.train.accelerating:
                cx, cy = self.train.get_chimney_world_pos()
                self.particles.emit_smoke(cx, cy, self.train.speed_kmh(),
                                          self.train.engine_temp,
                                          self.world.is_night(self.day_phase))
            if self.train.braking and abs(self.train.speed) > 30:
                wx, wy = self.train.get_wheel_world_pos()
                self.particles.emit_sparks(wx, wy)
            if self.train.using_coolant and self.train.coolant > 0:
                cx, cy = self.train.get_chimney_world_pos()
                self.particles.emit_steam(cx, cy + 6)
            if self.train.overheated:
                cx, cy = self.train.get_chimney_world_pos()
                self.particles.emit_exhaust_fire(cx, cy)

        if in_tunnel and self.frame_count % 4 == 0:
            self.particles.emit_tunnel_dust(self.camera_x, RAIL_Y)

        if self.structure_manager.is_on_bridge(self.train.x) and \
                abs(self.train.speed) > 60 and self.frame_count % 6 == 0:
            self.particles.emit_splash(self.train.x, RAIL_Y)

        if self.world.is_night(self.day_phase) and biome in ('forest', 'swamp') and \
                self.frame_count % 14 == 0:
            self.particles.emit_fireflies(self.camera_x, RAIL_Y)

        self.particles.update(self.train.speed)

        floors = self.structure_manager.weather_floors(self.camera_x)
        self.particles.weather_update(floors)

        if self.frame_count % 90 == 0:
            self.particles.clear_world(self.camera_x)

        if self.frame_count % 900 == 0:
            positions = self.route.station_positions
            _, local_x = self.route.get_loop_and_index(self.train.x)
            for i in range(LOOP_STATIONS):
                if abs(local_x - positions[i]) < 2600 * WORLD_SCALE:
                    continue
                self.cargo_manager.refresh_station(i)

        visit = getattr(self, '_visit', None)
        if visit and abs(self.train.x - visit['x']) > 300:
            if visit['picked'] == 0 and visit['count'] > 0:
                self.ui.add_notification(
                    L.t('msg_station_cargo_left', name=visit['name'], count=visit['count']),
                    UI_WARN)
            self._visit = None

        if self.ui.show_station_menu and self.station:
            # обновляем ссылку на станцию, если поезд уехал (не должен)
            if not self.station.is_train_at_station(self.train.x):
                self.ui.show_station_menu = False

    def _update_weather(self, biome, dt):
        target_kind = BIOMES[biome]['weather']
        target_amount = {'rain': 0.85, 'snow': 1.0, 'sand': 0.75}.get(target_kind, 0.0)
        if biome == 'forest':
            target_amount = 0.45
        elif biome == 'mountains':
            target_amount = 0.8

        in_tunnel = self.structure_manager.is_in_tunnel(self.train.x)
        if in_tunnel:
            target_amount *= 0.15

        # сначала плавно стираем осадки предыдущего биома, затем меняем их тип
        if target_kind != self.weather_kind:
            if self.weather_amount < 0.06:
                self.weather_kind = target_kind
                self.weather_amount = 0.02
            else:
                target_amount = 0.0
        self.weather_amount += (target_amount - self.weather_amount) * 0.02
        self.wind = math.sin(self.frame_count * 0.004) * 0.32
        self.particles.set_weather(self.weather_kind, self.weather_amount, self.wind)

    # ══════════════════════════════════════════
    #  Отрисовка
    # ══════════════════════════════════════════
    def draw(self, screen):
        ui = self.ui
        ui.begin_frame(pygame.mouse.get_pos())
        self.lights = []

        t = self.day_phase
        night = self.world.night_factor(t)
        in_tunnel = self.structure_manager.is_in_tunnel(self.train.x)
        camera = self.camera_x
        structures = self.structure_manager.visible(camera)

        self.world.draw_background(screen, camera, t)
        self.world.draw_scenery(screen, camera, night, far=True)
        self.world.draw_ground(screen, camera, t, structures, night)

        # мосты (настил, перила)
        for s in structures:
            if s.type == 'bridge':
                s.draw_bridge(screen, camera, self.world.time, self.lights, night)

        self.world.draw_scenery(screen, camera, night, far=False)
        self.world.draw_lamps(screen, camera, night, self.lights)

        stations = self.route.get_all_visible_stations(camera)
        for s in stations:
            s.draw_back(screen, camera, t, self.lights, night)

        self.animal_manager.draw(screen, camera, GROUND_Y, night)

        for s in structures:
            if s.type == 'tunnel':
                s.draw_back(screen, camera, self.lights, night,
                            biome=self.route.get_biome_at(s.x + s.length / 2))

        self.train.draw(screen, camera, night, in_tunnel)
        # в туннеле состав в тени — свет только от фонарей и фары
        if in_tunnel:
            for st in structures:
                if st.type != 'tunnel':
                    continue
                tx0 = st.x - camera
                tx1 = st.end_x - camera
                cx0 = max(0, int(tx0) + 26)
                cx1 = min(SCREEN_WIDTH, int(tx1) - 26)
                if cx1 - cx0 > 2:
                    band = pygame.Surface((cx1 - cx0, 128), pygame.SRCALPHA)
                    band.fill((8, 8, 14, 88))
                    screen.blit(band, (cx0, RAIL_Y - 118))
        for s in stations:
            s.draw_front(screen, camera, self.lights, night)
        self.particles.draw_world(screen, camera)

        for s in structures:
            if s.type == 'tunnel':
                s.draw_front(screen, camera, night)

        self.world.draw_foreground(screen, camera, night)

        # тонировка от осадков
        wa = getattr(self, 'weather_amount', 0.0)
        if wa > 0.03:
            kind = getattr(self, 'weather_kind', 'clear')
            if kind == 'rain':
                tint, amax = (40, 54, 80), 92
            elif kind == 'snow':
                tint, amax = (212, 226, 246), 40
            elif kind == 'sand':
                tint, amax = (196, 166, 118), 52
            else:
                tint, amax = None, 0
            if tint is not None:
                self._weather_tint.fill((tint[0], tint[1], tint[2], int(amax * min(1.0, wa))))
                screen.blit(self._weather_tint, (0, 0))

        # затемнение ночью
        if night > 0.01:
            alpha = int(150 * night ** 0.9)
            self._dark.fill((8, 12, 28, alpha))
            screen.blit(self._dark, (0, 0))
            screen.blit(self._vignette, (0, 0))
        self.world.draw_night_sky(screen, t)

        # свет: фонари, окна, фара
        if night > 0.02 or in_tunnel:
            for (lx, ly, radius, color, strength) in self.lights[:48]:
                sx = lx
                R.draw_glow(screen, (int(sx), int(ly)), int(radius),
                            color, int(150 * min(1.0, strength)))
            self.train.draw_lights(screen, camera, night, in_tunnel)
        else:
            self.train.draw_lights(screen, camera, night, in_tunnel)

        # осадки — поверх света (ночью приглушаем)
        self.particles.dim = 1.0 - 0.62 * night
        self.particles.draw_weather(screen)

        ui.draw_hud(screen, self)
        if self.ui.show_station_menu and self.station:
            ui.draw_station_menu(screen, self, self.station)
        if self.paused:
            ui.draw_pause_menu(screen, self)

        ui.end_frame()
        pygame.display.flip()

    # ══════════════════════════════════════════
    def run(self, screen, clock):
        while self.running:
            result = self.handle_events()
            if result == 'menu':
                return 'menu'
            if result == 'quit':
                return 'quit'
            self.update()
            self.draw(screen)
            clock.tick(FPS)
        return 'quit'


def main():
    pygame.init()
    pygame.display.set_caption(f"{GAME_TITLE} v{VERSION}")
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()
    pygame.key.set_repeat(320, 28)

    load_settings()

    while True:
        menu = Menu()
        result = None
        while result is None:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                result = menu.handle_event(event)
                if result:
                    break
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    result = menu.handle_click(event.pos)
                    if result:
                        break
            menu.update()
            menu.draw(screen)
            pygame.display.flip()
            clock.tick(FPS)

        if result[0] == 'quit':
            pygame.quit()
            return

        save_settings()
        player_name = result[1]
        load_name = result[1] if result[0] == 'load' else None
        game = Game(player_name, load_name)
        outcome = game.run(screen, clock)
        if outcome == 'quit':
            pygame.quit()
            return


if __name__ == '__main__':
    main()
