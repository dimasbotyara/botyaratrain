"""
Train Simulator v2.1
"""
import pygame
import sys
import math

from config import *
from train import Train
from world import World
from stations import LoopRoute
from particles import ParticleSystem
from ui import UI
from cargo import CargoManager, Cargo
from animals import AnimalManager
from structures import StructureManager
from save_system import save_game, load_game, list_saves


def name_input_screen(screen, clock):
    """Экран ввода ника — поезд НЕ загораживает текст"""
    font_large = pygame.font.SysFont('Arial', 42, bold=True)
    font_medium = pygame.font.SysFont('Arial', 24)
    font_small = pygame.font.SysFont('Arial', 18)
    font_tiny = pygame.font.SysFont('Arial', 14)

    player_name = ""
    cursor_blink = 0
    saves = list_saves()
    selected_save = 0
    mode = 'new'

    while True:
        cursor_blink += 1
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

                if event.key == pygame.K_TAB:
                    mode = 'load' if mode == 'new' else 'new'

                if mode == 'new':
                    if event.key == pygame.K_RETURN and len(player_name.strip()) > 0:
                        return player_name.strip(), None
                    elif event.key == pygame.K_BACKSPACE:
                        player_name = player_name[:-1]
                    elif len(player_name) < 20:
                        if event.unicode.isprintable() and event.unicode:
                            player_name += event.unicode
                else:
                    if event.key == pygame.K_UP:
                        selected_save = max(0, selected_save - 1)
                    elif event.key == pygame.K_DOWN:
                        selected_save = min(len(saves) - 1, selected_save + 1)
                    elif event.key == pygame.K_RETURN and saves and 0 <= selected_save < len(saves):
                        s = saves[selected_save]
                        return s['player_name'], s['player_name']

        screen.fill((15, 20, 40))

        # Заголовок
        title = font_large.render("TRAIN SIMULATOR", True, GOLD)
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 40))

        subtitle = font_small.render("10 stations | 5 biomes | Loop route", True, LIGHT_GRAY)
        screen.blit(subtitle, (SCREEN_WIDTH // 2 - subtitle.get_width() // 2, 90))

        # === Маленький поезд ВВЕРХУ — не мешает тексту ===
        rail_y = 125
        pygame.draw.rect(screen, (80, 70, 55), (200, rail_y, SCREEN_WIDTH - 400, 2))
        tx = SCREEN_WIDTH // 2 - 60 + math.sin(pygame.time.get_ticks() * 0.0008) * 80
        # Маленький локомотив
        pygame.draw.rect(screen, (60, 85, 145), (tx, rail_y - 25, 80, 25), border_radius=4)
        pygame.draw.rect(screen, (200, 180, 50), (tx + 3, rail_y - 14, 74, 3))
        pygame.draw.rect(screen, (55, 55, 55), (tx + 60, rail_y - 38, 10, 16))
        # Вагон
        pygame.draw.rect(screen, (140, 90, 60), (tx - 65, rail_y - 20, 55, 20), border_radius=3)
        # Колёса
        wa = pygame.time.get_ticks() * 0.15
        for wwx in [tx + 15, tx + 45, tx + 65, tx - 45, tx - 20]:
            pygame.draw.circle(screen, (40, 40, 40), (int(wwx), rail_y + 2), 6)

        # Табы
        tab_y = 150
        for i, (key, name) in enumerate([('new', 'New Game'), ('load', 'Load Game')]):
            ttx = SCREEN_WIDTH // 2 - 200 + i * 200
            tc = (40, 60, 120) if mode == key else (25, 35, 60)
            txc = WHITE if mode == key else GRAY
            pygame.draw.rect(screen, tc, (ttx, tab_y, 200, 35), border_radius=5)
            pygame.draw.rect(screen, (70, 90, 150), (ttx, tab_y, 200, 35), 1, border_radius=5)
            ts = font_medium.render(name, True, txc)
            screen.blit(ts, (ttx + 100 - ts.get_width() // 2, tab_y + 6))

        content_y = 205

        if mode == 'new':
            prompt = font_medium.render("Enter your nickname:", True, WHITE)
            screen.blit(prompt, (SCREEN_WIDTH // 2 - prompt.get_width() // 2, content_y))

            input_w, input_h = 400, 50
            input_x = SCREEN_WIDTH // 2 - input_w // 2
            input_y = content_y + 45

            pygame.draw.rect(screen, (30, 40, 70), (input_x, input_y, input_w, input_h), border_radius=8)
            pygame.draw.rect(screen, (80, 120, 200), (input_x, input_y, input_w, input_h), 2, border_radius=8)

            dt = player_name + ("|" if cursor_blink % 60 < 30 else "")
            ns = font_medium.render(dt, True, WHITE)
            screen.blit(ns, (input_x + 15, input_y + 12))

            if len(player_name.strip()) > 0:
                hint = font_small.render("ENTER - start game", True, GREEN)
            else:
                hint = font_small.render("Type a name to begin", True, GRAY)
            screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, input_y + 60))

            # Маршрут
            route_y = input_y + 100
            rt = font_small.render("Route:", True, YELLOW)
            screen.blit(rt, (SCREEN_WIDTH // 2 - 270, route_y))

            for i, sd in enumerate(STATION_DEFINITIONS):
                bcm = {'forest': GREEN, 'desert': ORANGE, 'winter': CYAN,
                       'swamp': (100, 140, 80), 'mountains': LIGHT_GRAY}
                bc = bcm.get(sd['biome'], WHITE)
                sx = SCREEN_WIDTH // 2 - 240 + i * 53
                sy = route_y + 28
                pygame.draw.circle(screen, bc, (sx, sy), 11)
                ns = font_tiny.render(str(i + 1), True, BLACK)
                screen.blit(ns, (sx - ns.get_width() // 2, sy - ns.get_height() // 2))
                nms = font_tiny.render(sd['name'][:5], True, WHITE)
                screen.blit(nms, (sx - nms.get_width() // 2, sy + 16))
                if i < len(STATION_DEFINITIONS) - 1:
                    pygame.draw.line(screen, (60, 70, 100), (sx + 12, sy), (sx + 41, sy), 2)

            # Описание фичей
            features_y = route_y + 65
            features = [
                "Day/night cycle | Weather effects | Animals",
                "Bridges & tunnels | Cargo delivery | Upgrades",
                "Engine heat system | Tow truck | Save/Load",
                "Biomes affect engine temperature!",
                "Loop works BOTH directions!",
            ]
            for i, feat in enumerate(features):
                fc = LIGHT_GRAY if i < 3 else CYAN
                fs = font_tiny.render(feat, True, fc)
                screen.blit(fs, (SCREEN_WIDTH // 2 - fs.get_width() // 2, features_y + i * 20))

        else:
            if not saves:
                ns = font_medium.render("No saved games", True, GRAY)
                screen.blit(ns, (SCREEN_WIDTH // 2 - ns.get_width() // 2, content_y + 50))
            else:
                lt = font_medium.render("Select save (Up/Down + ENTER):", True, WHITE)
                screen.blit(lt, (SCREEN_WIDTH // 2 - lt.get_width() // 2, content_y))

                for i, save in enumerate(saves[:8]):
                    sy = content_y + 45 + i * 40
                    is_sel = i == selected_save
                    bgc = (40, 60, 120) if is_sel else (25, 35, 60)
                    pygame.draw.rect(screen, bgc, (SCREEN_WIDTH // 2 - 250, sy, 500, 35), border_radius=5)
                    if is_sel:
                        pygame.draw.rect(screen, GOLD, (SCREEN_WIDTH // 2 - 250, sy, 500, 35), 2, border_radius=5)
                    st = f"{save['player_name']} | {save['save_time']} | ${save['money']} | {save['deliveries']} del."
                    tc = WHITE if is_sel else GRAY
                    ss = font_small.render(st, True, tc)
                    screen.blit(ss, (SCREEN_WIDTH // 2 - 235, sy + 8))

        th = font_tiny.render("TAB - switch tab | ESC - exit", True, (80, 90, 110))
        screen.blit(th, (SCREEN_WIDTH // 2 - th.get_width() // 2, SCREEN_HEIGHT - 40))

        pygame.display.flip()
        clock.tick(FPS)


class Game:
    def __init__(self, player_name, load_name=None):
        self.player_name = player_name
        self.route = LoopRoute()

        self.day_time = 0
        self.time_ratio = 0.3

        self.structure_manager = StructureManager(self.route.loop_length)

        start_x = self.route.station_positions[0]
        self.train = Train(start_x)

        self.world = World(self.route)
        self.particles = ParticleSystem()
        self.ui = UI()
        self.ui.init_fonts()
        self.cargo_manager = CargoManager()
        self.cargo_manager.max_cargo_slots = 2 + self.train.upgrades['cargo_hold']
        self.animal_manager = AnimalManager(self.route)

        self.camera_x = start_x - SCREEN_WIDTH // 3
        self.running = True
        self.current_station = None
        self.frame_count = 0

        if load_name:
            self._load_save(load_name)
        else:
            self.ui.show_message(f"Welcome, {player_name}! Press E at station to get cargo.", GOLD, 240)

    def _load_save(self, name):
        data = load_game(name)
        if not data:
            self.ui.show_message("Load error!", RED, 120)
            return

        td = data.get('train', {})
        self.train.x = td.get('x', self.route.station_positions[0])
        self.train.money = td.get('money', 300)
        self.train.fuel = td.get('fuel', MAX_FUEL)
        self.train.coolant = td.get('coolant', MAX_COOLANT)
        self.train.engine_temp = td.get('engine_temp', 20)
        self.train.distance_traveled = td.get('distance_traveled', 0)
        self.train.deliveries_done = td.get('deliveries_done', 0)
        self.train.total_earned = td.get('total_earned', 0)
        self.train.num_wagons = td.get('num_wagons', 1)

        for k, v in td.get('upgrades', {}).items():
            if k in self.train.upgrades:
                self.train.upgrades[k] = v

        self.train._init_wagons()
        self.train.max_fuel = self.train.get_fuel_capacity()
        self.train.max_coolant = self.train.get_coolant_capacity()

        cd = data.get('cargo', {})
        self.cargo_manager.max_cargo_slots = cd.get('max_slots', 2)
        self.cargo_manager.carried_cargos = []
        for cdata in cd.get('carried', []):
            ct = None
            for t in CARGO_TYPES:
                if t['name'] == cdata.get('type_name'):
                    ct = t
                    break
            if ct:
                c = Cargo(ct, cdata['origin_index'], cdata['dest_index'], cdata['quantity'])
                c.reward = cdata.get('reward', c.reward)
                self.cargo_manager.carried_cargos.append(c)
        self.cargo_manager.update_weight()

        self.time_ratio = data.get('time_of_day', 0.3)
        self.camera_x = self.train.x - SCREEN_WIDTH // 3
        self.ui.show_message(f"Game loaded! Welcome back, {self.player_name}!", GREEN, 180)

    def _save_game(self):
        station = self.get_station_at_train()
        if station and abs(self.train.speed) < 0.5:
            ok = save_game(self.player_name, self.train, self.cargo_manager, self.time_ratio)
            if ok:
                self.ui.add_notification("Game saved!", GREEN)
                self.ui.show_message(f"Saved at {station.name}!", GREEN, 90)
            else:
                self.ui.add_notification("Save error!", RED)
        else:
            self.ui.show_message("Stop at a station to save!", YELLOW, 90)

    def get_station_at_train(self):
        visible = self.route.get_all_visible_stations(self.train.x - 300, 600)
        for s in visible:
            if s.is_train_at_station(self.train.x):
                return s
        return None

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            if event.type == pygame.KEYDOWN:
                self._handle_key(event)

        keys = pygame.key.get_pressed()
        if not self.ui.show_station_menu and not self.train.tow_truck.active:
            self.train.accelerating = False
            self.train.braking = False
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                self.train.direction = 1
                self.train.accelerating = True
            elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
                self.train.direction = -1
                self.train.accelerating = True
            if keys[pygame.K_SPACE]:
                self.train.braking = True

    def _handle_key(self, event):
        if event.key == pygame.K_ESCAPE:
            if self.ui.show_station_menu:
                self.ui.show_station_menu = False
            else:
                self.running = False

        if event.key == pygame.K_h and not self.train.tow_truck.active:
            self.train.horn_timer = 60

        if event.key == pygame.K_c:
            if self.train.coolant > 0:
                self.train.using_coolant = not self.train.using_coolant
                st = "ON" if self.train.using_coolant else "OFF"
                self.ui.show_message(f"Cooling: {st}", CYAN, 60)
            else:
                self.ui.show_message("No coolant!", RED, 60)

        if event.key == pygame.K_e:
            if self.ui.show_station_menu:
                self.ui.show_station_menu = False
            else:
                station = self.get_station_at_train()
                if station and abs(self.train.speed) < 0.5 and not self.train.tow_truck.active:
                    self.current_station = station
                    self.ui.show_station_menu = True
                    self.ui.station_menu_tab = 'main'

                    delivered, reward = self.cargo_manager.deliver_cargo(station.loop_index)
                    if delivered:
                        self.train.money += reward
                        self.train.total_earned += reward
                        self.train.deliveries_done += len(delivered)
                        names = ", ".join(c.get_name() for c in delivered)
                        self.ui.add_notification(f"Delivered: {names} +{reward}$!", GREEN)
                        if self.train.deliveries_done % 5 == 0 and self.train.num_wagons < 5:
                            self.train.add_wagon()
                            self.ui.add_notification(f"New wagon! Total: {self.train.num_wagons}", CYAN)
                elif abs(self.train.speed) >= 0.5:
                    self.ui.show_message("Stop first!", YELLOW, 60)
                elif self.train.tow_truck.active:
                    self.ui.show_message("Wait for tow truck!", YELLOW, 60)
                else:
                    self.ui.show_message("No station nearby!", RED, 60)

        # Эвакуатор — проверяем скорость
        if event.key == pygame.K_t:
            can, msg = self.train.can_call_tow()
            if can:
                nearest, dist = self.route.get_nearest_station(self.train.x)
                if nearest:
                    if self.train.request_tow(nearest):
                        self.ui.show_message(
                            f"Tow truck called! -> {nearest.name} (-{nearest.tow_price}$)", YELLOW, 120)
                    else:
                        self.ui.show_message(f"Need {nearest.tow_price}$!", RED, 90)
            else:
                self.ui.show_message(msg, YELLOW, 60)

        if event.key == pygame.K_TAB and self.ui.show_station_menu:
            tabs = ['main', 'upgrades', 'cargo', 'save']
            idx = tabs.index(self.ui.station_menu_tab)
            self.ui.station_menu_tab = tabs[(idx + 1) % len(tabs)]

        if event.key == pygame.K_F5:
            self._save_game()
        if event.key == pygame.K_F9:
            self._load_save(self.player_name)

        if self.ui.show_station_menu and self.current_station:
            self._handle_menu_input(event)

    def _handle_menu_input(self, event):
        station = self.current_station

        if self.ui.station_menu_tab == 'main':
            if event.key == pygame.K_1:
                ok, cost = self.train.refuel(25, station.fuel_price)
                self.ui.add_notification(f"Refueled! -{cost}$" if ok else "Full or no money!", GREEN if ok else RED)
            elif event.key == pygame.K_2:
                ok, cost = self.train.buy_coolant(25, station.coolant_price)
                self.ui.add_notification(f"Coolant! -{cost}$" if ok else "Full or no money!", CYAN if ok else RED)
            elif event.key == pygame.K_3:
                ok, cost = self.train.refuel(self.train.max_fuel, station.fuel_price)
                if ok:
                    self.ui.add_notification(f"Full tank! -{cost}$", GREEN)
            elif event.key == pygame.K_4:
                ok, cost = self.train.buy_coolant(self.train.max_coolant, station.coolant_price)
                if ok:
                    self.ui.add_notification(f"Full coolant! -{cost}$", CYAN)

        elif self.ui.station_menu_tab == 'upgrades':
            if station.has_upgrades:
                kl = list(UPGRADES.keys())
                kn = event.key - pygame.K_1
                if 0 <= kn < len(kl):
                    ok, msg = self.train.buy_upgrade(kl[kn])
                    self.ui.add_notification(msg, GREEN if ok else RED)
                    self.cargo_manager.max_cargo_slots = 2 + self.train.upgrades['cargo_hold']

        elif self.ui.station_menu_tab == 'cargo':
            kn = event.key - pygame.K_1
            if 0 <= kn < 8:
                available = self.cargo_manager.available_cargos.get(station.loop_index, [])
                if kn < len(available):
                    ok, msg = self.cargo_manager.pick_cargo(station.loop_index, kn)
                    if ok:
                        self.ui.show_cargo_popup(msg, 200)
                        self.ui.add_notification("Cargo taken!", GREEN)
                    else:
                        self.ui.add_notification(msg, RED)

            if event.key == pygame.K_d:
                delivered, reward = self.cargo_manager.deliver_cargo(station.loop_index)
                if delivered:
                    self.train.money += reward
                    self.train.total_earned += reward
                    self.train.deliveries_done += len(delivered)
                    self.ui.add_notification(f"Delivered! +{reward}$", GREEN)
                else:
                    self.ui.add_notification("No cargo for this station", GRAY)

        elif self.ui.station_menu_tab == 'save':
            if event.key == pygame.K_F5:
                self._save_game()

    def update(self):
        self.frame_count += 1
        self.day_time += 1
        self.time_ratio = (self.day_time % DAY_CYCLE_LENGTH) / DAY_CYCLE_LENGTH

        is_night = self.world.is_night(self.time_ratio)
        in_tunnel = self.structure_manager.is_in_tunnel(self.train.x)
        biome = self.route.get_biome_at(self.train.x)

        if not self.ui.show_station_menu:
            penalty = self.cargo_manager.get_speed_penalty()
            self.train.update(penalty, biome)
            self.world.update()
            self.animal_manager.update(self.camera_x, self.train.x)

        target = self.train.x - SCREEN_WIDTH // 3
        self.camera_x += (target - self.camera_x) * 0.1

        self.particles.update()
        train_y = self.train.get_y()

        if abs(self.train.speed) > 0.1 or self.train.accelerating:
            cx, cy = self.train.get_chimney_world_pos()
            self.particles.emit_smoke(cx, cy, abs(self.train.speed), self.train.engine_temp, is_night)

        if self.train.braking and abs(self.train.speed) > 1:
            wx, wy = self.train.get_wheel_world_pos()
            self.particles.emit_sparks(wx, wy)

        if self.train.using_coolant and self.train.coolant > 0:
            cx, cy = self.train.get_chimney_world_pos()
            self.particles.emit_steam(cx, cy + 10)

        if self.train.overheated:
            cx, cy = self.train.get_chimney_world_pos()
            self.particles.emit_exhaust_fire(cx, cy + 5)

        if biome == 'winter' and self.frame_count % 2 == 0:
            self.particles.emit_snow(self.camera_x)
        elif biome == 'desert' and self.frame_count % 3 == 0:
            self.particles.emit_sand(self.camera_x)
        elif biome == 'swamp' and self.frame_count % 2 == 0:
            self.particles.emit_rain(self.camera_x)

        if in_tunnel and self.frame_count % 3 == 0:
            self.particles.emit_tunnel_dust(self.camera_x, train_y)

        if self.structure_manager.is_on_bridge(self.train.x) and abs(self.train.speed) > 2:
            if self.frame_count % 5 == 0:
                self.particles.emit_water_splash(self.train.x, train_y)

        if is_night and biome in ['forest', 'swamp'] and self.frame_count % 10 == 0:
            self.particles.emit_fireflies(self.camera_x, train_y)

        if self.frame_count % 60 == 0:
            self.particles.clear_far(self.camera_x)

        if self.frame_count % 600 == 0:
            for i in range(LOOP_STATIONS):
                self.cargo_manager.refresh_station(i)

        self.ui.update()

    def draw(self, screen):
        train_y = self.train.get_y()
        is_night = self.world.is_night(self.time_ratio)
        in_tunnel = self.structure_manager.is_in_tunnel(self.train.x)

        self.world.draw_background(screen, self.camera_x, self.time_ratio)
        self.world.draw_objects(screen, self.camera_x, train_y, self.time_ratio)

        loop_num = int(self.camera_x // self.route.loop_length) if self.camera_x >= 0 else int(self.camera_x // self.route.loop_length) - 1
        visible_structs = []
        for lo in [-1, 0, 1]:
            visible_structs.extend(
                self.structure_manager.get_structures_in_range(
                    self.camera_x - 200, self.camera_x + SCREEN_WIDTH + 200, loop_num + lo))

        self.world.draw_ground(screen, self.camera_x, train_y, self.time_ratio, visible_structs)

        for s in visible_structs:
            if s.type == 'bridge':
                s.draw(screen, self.camera_x, train_y, is_night, self.train.x)

        for s in self.route.get_all_visible_stations(self.camera_x, SCREEN_WIDTH):
            s.draw(screen, self.camera_x, train_y, is_night)

        ground_y = train_y + 15
        self.animal_manager.draw(screen, self.camera_x, ground_y, is_night)

        self.particles.draw(screen, self.camera_x)

        self.train.draw(screen, self.camera_x, is_night, in_tunnel)

        for s in visible_structs:
            if s.type == 'tunnel':
                s.draw(screen, self.camera_x, train_y, is_night, self.train.x)

        if is_night:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 20, 30))
            screen.blit(overlay, (0, 0))

        self._draw_station_arrows(screen)

        self.ui.draw_hud(screen, self.train, self.cargo_manager,
                        self.route, self.frame_count, self.time_ratio, self.player_name)

        if self.ui.show_station_menu and self.current_station:
            self.ui.draw_station_menu(screen, self.train, self.current_station, self.cargo_manager)

        pygame.display.flip()

    def _draw_station_arrows(self, screen):
        font = pygame.font.SysFont('Arial', 14, bold=True)

        nr = self.route.get_next_station_ahead(self.train.x, 1)
        if nr:
            sx = nr.x - self.camera_x
            if sx > SCREEN_WIDTH:
                d = (nr.x - self.train.x) / 100
                t = f"{nr.name} [{nr.get_display_number()}] ({d:.1f}km) >>>"
                s = font.render(t, True, YELLOW)
                screen.blit(s, (SCREEN_WIDTH - s.get_width() - 15, 195))

        nl = self.route.get_next_station_ahead(self.train.x, -1)
        if nl:
            sx = nl.x - self.camera_x
            if sx < 0:
                d = (self.train.x - nl.x) / 100
                t = f"<<< [{nl.get_display_number()}] {nl.name} ({d:.1f}km)"
                s = font.render(t, True, YELLOW)
                screen.blit(s, (15, 195))

    def run(self, screen, clock):
        while self.running:
            self.handle_events()
            self.update()
            self.draw(screen)
            clock.tick(FPS)


def main():
    pygame.init()
    pygame.display.set_caption("Train Simulator v2.1")
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()

    player_name, load_name = name_input_screen(screen, clock)
    game = Game(player_name, load_name)
    game.run(screen, clock)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()