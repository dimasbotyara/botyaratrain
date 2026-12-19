"""Главное меню и экраны вне игры."""
import math
import random
import pygame

from config import *
import resources as R
import localization as L
from ui import UI
from train import Train
from stations import LoopRoute
from world import World
from save_system import list_saves, delete_save


class Menu:
    """Главное меню: новая игра, загрузка, язык."""

    def __init__(self):
        self.ui = UI()
        self.ui.init_fonts()
        self.route = LoopRoute()
        self.world = World(self.route)
        self.state = 'main'
        self.player_name = ""
        self.caret = 0
        self.saves = list_saves()
        self.selected_save = 0
        self.time_ratio = 0.34
        self.camera_x = self.route.station_positions[0] - SCREEN_WIDTH * 0.3
        self.menu_train_x = 0.0
        self.menu_train = Train(0)
        self.menu_train.speed = 90
        self.smoke = []
        self.frame = 0
        self._dark = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)

    # ────────────────────────────────────────────
    def update(self, dt=1.0):
        self.frame += 1
        self.world.update(dt)
        # медленно идёт время — от дня к закату
        self.time_ratio = (0.30 + (self.frame * 0.000012)) % 1.0
        self.menu_train_x += 1.35
        self.camera_x += 1.05
        if self.frame % 5 == 0:
            self.smoke.append({'x': self.menu_train_x + 40, 'y': 0,
                               'life': random.randint(40, 80), 'size': random.uniform(3, 7),
                               'vx': random.uniform(-0.4, 0.2), 'vy': random.uniform(-1.2, -0.5)})
        for s in self.smoke:
            s['x'] += s['vx'] - 1.1
            s['y'] += s['vy']
            s['life'] -= 1
        self.smoke = [s for s in self.smoke if s['life'] > 0]
        self.ui.update()
        self.caret += 1

    # ────────────────────────────────────────────
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if self.state == 'main':
                if event.key == pygame.K_ESCAPE:
                    return ('quit', None)
                if event.key == pygame.K_TAB:
                    L.toggle_language()
                if event.key == pygame.K_RETURN:
                    self.state = 'name'
                    self.player_name = ""
                if event.key == pygame.K_l:
                    self.state = 'load'
                    self.saves = list_saves()
            elif self.state == 'name':
                if event.key == pygame.K_ESCAPE:
                    self.state = 'main'
                elif event.key == pygame.K_RETURN:
                    name = self.player_name.strip()
                    if name:
                        return ('start', name)
                elif event.key == pygame.K_BACKSPACE:
                    self.player_name = self.player_name[:-1]
                elif event.unicode and event.unicode.isprintable() and len(self.player_name) < 18:
                    self.player_name += event.unicode
            elif self.state == 'load':
                if event.key == pygame.K_ESCAPE:
                    self.state = 'main'
                elif event.key == pygame.K_UP:
                    self.selected_save = max(0, self.selected_save - 1)
                elif event.key == pygame.K_DOWN:
                    self.selected_save = min(max(0, len(self.saves) - 1),
                                             self.selected_save + 1)
                elif event.key == pygame.K_DELETE and self.saves:
                    s = self.saves[self.selected_save]
                    delete_save(s['player_name'])
                    self.saves = list_saves()
                    self.selected_save = min(self.selected_save, max(0, len(self.saves) - 1))
                elif event.key == pygame.K_RETURN and self.saves:
                    s = self.saves[self.selected_save]
                    return ('load', s['player_name'])
        return None

    def _start_new_or_continue(self):
        if self.saves:
            return ('load', self.saves[0]['player_name'])
        self.state = 'name'
        return None

    def handle_click(self, pos):
        action = self.ui.handle_click(pos)
        if not action:
            return None
        kind = action[0]
        if kind == 'new':
            self.state = 'name'
            self.player_name = ""
        elif kind == 'continue':
            if self.saves:
                return ('load', self.saves[0]['player_name'])
        elif kind == 'load_menu':
            self.saves = list_saves()
            self.state = 'load'
        elif kind == 'back':
            self.state = 'main'
        elif kind == 'quit':
            return ('quit', None)
        elif kind == 'language':
            L.toggle_language()
        elif kind == 'start':
            name = self.player_name.strip()
            if name:
                return ('start', name)
        elif kind == 'pick_save':
            self.selected_save = action[1]
            save = self.saves[action[1]]
            return ('load', save['player_name'])
        return None

    # ────────────────────────────────────────────
    def draw(self, surface):
        self.ui.begin_frame(pygame.mouse.get_pos())
        self._draw_scene(surface)
        if self.state == 'main':
            self._draw_main(surface)
        elif self.state == 'name':
            self._draw_name(surface)
        else:
            self._draw_load(surface)
        self.ui.end_frame()
        self._draw_pointer(surface)

    # ── сцена ───────────────────────────────────
    def _draw_scene(self, surface):
        w = self.world
        w.draw_background(surface, self.camera_x, self.time_ratio)

        # земля
        w.draw_ground(surface, self.camera_x, self.time_ratio, [], night=0.0)

        # затемнение снизу для читаемости
        grad = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        for i in range(SCREEN_HEIGHT):
            t = i / SCREEN_HEIGHT
            a = int(170 * max(0.0, (t - 0.28)) ** 1.5)
            if a:
                pygame.draw.line(grad, (8, 12, 22, a), (0, i), (SCREEN_WIDTH, i))
        surface.blit(grad, (0, 0))
        # виньетка
        vig = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        for i in range(0, 260, 4):
            a = int(60 * (1 - i / 260))
            pygame.draw.rect(vig, (4, 6, 12, a), (i, i, SCREEN_WIDTH - 2 * i,
                                                  SCREEN_HEIGHT - 2 * i), 4)
        surface.blit(vig, (0, 0))

        # поезд едет по нижнему краю — поверх затемнения, чтобы не тускнел
        tx = 330 + (self.menu_train_x % (SCREEN_WIDTH + 700))
        ty = RAIL_Y
        self._draw_menu_train(surface, tx, ty)
        for sm in self.smoke:
            x = sm['x'] + 330
            a = max(0, min(220, sm['life'] * 4))
            r = max(1, int(sm['size'] * (1 + (80 - sm['life']) / 120)))
            puff = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(puff, (206, 210, 222, a), (r, r), r)
            surface.blit(puff, (x - r, RAIL_Y - 150 - (80 - sm['life']) * 0.7))

    def _draw_menu_train(self, surface, x, rail_y):
        tr = self.menu_train
        tr.x = x
        tr.wheel_angle = self.menu_train_x * 0.35
        tr.facing = 1
        tr.draw(surface, 0.0, 0.0, False)
        if True:
            return
        body = (44, 82, 144)
        # дым
        pygame.draw.rect(surface, (52, 62, 80), (x - 110, rail_y - 96, 220, 72),
                         border_radius=10)
        pygame.draw.rect(surface, body, (x - 110, rail_y - 96, 220, 72),
                         border_radius=10)
        pygame.draw.rect(surface, (34, 60, 110), (x - 110, rail_y - 34, 220, 10))
        # кабина
        pygame.draw.rect(surface, body, (x - 140, rail_y - 118, 46, 94), border_radius=8)
        pygame.draw.rect(surface, (30, 34, 44), (x - 146, rail_y - 126, 58, 12),
                         border_radius=4)
        pygame.draw.rect(surface, (255, 222, 164), (x - 132, rail_y - 106, 28, 26),
                         border_radius=4)
        pygame.draw.rect(surface, (34, 40, 54), (x - 132, rail_y - 106, 28, 26), 2,
                         border_radius=4)
        # котёл
        pygame.draw.rect(surface, (58, 66, 84), (x - 66, rail_y - 88, 116, 52),
                         border_radius=22)
        pygame.draw.rect(surface, (78, 88, 108), (x - 58, rail_y - 84, 96, 16),
                         border_radius=8)
        for bx in (x - 48, x - 16, x + 16, x + 44):
            pygame.draw.rect(surface, (226, 180, 84), (bx, rail_y - 88, 4, 52))
        # труба
        pygame.draw.rect(surface, (46, 52, 60), (x + 30, rail_y - 120, 16, 34))
        pygame.draw.rect(surface, (64, 72, 84), (x + 24, rail_y - 126, 28, 9),
                         border_radius=3)
        # колесо
        for wx in (x - 96, x - 40, x + 10, x + 60):
            pygame.draw.circle(surface, (26, 28, 34), (wx, rail_y + 2), 20)
            pygame.draw.circle(surface, (70, 74, 84), (wx, rail_y + 2), 13)
            pygame.draw.circle(surface, (170, 142, 88), (wx, rail_y + 2), 5)
        # фара
        pygame.draw.circle(surface, (255, 244, 204), (x + 110, rail_y - 74), 8)
        R.draw_glow(surface, (x + 110, rail_y - 74), 60, (255, 232, 170), 70)

    # ── главный экран ───────────────────────────
    def _draw_main(self, surface):
        ui = self.ui
        # заголовок
        title = GAME_TITLE
        f_title = R.font(78, 'extrabold', 'display')
        tw = R.text_width(title, f_title)
        tx = SCREEN_WIDTH // 2 - tw // 2
        ty = 76
        sh = R.font(78, 'extrabold', 'display').render(title, True, (10, 16, 30))
        surface.blit(sh, (tx + 4, ty + 6))
        img = f_title.render(title, True, (246, 248, 255))
        surface.blit(img, (tx, ty))
        # акцентная линия
        pygame.draw.rect(surface, UI_ACCENT, (SCREEN_WIDTH // 2 - 34, ty + 96, 68, 4),
                         border_radius=2)
        sub = L.t('menu_tagline')
        f_sub = R.font(15, 'semibold')
        sub_w = R.text_width(sub, f_sub)
        sub_sh = f_sub.render(sub, True, (12, 18, 32))
        sub_sh.set_alpha(170)
        surface.blit(sub_sh, (SCREEN_WIDTH // 2 - sub_w // 2 + 1, ty + 109))
        R.text(surface, sub, SCREEN_WIDTH // 2, ty + 108, f_sub, (240, 246, 255),
               align='center')
        R.text(surface, "v" + VERSION, SCREEN_WIDTH // 2 + tw // 2 + 14, ty + 16,
               R.font(15, 'bold'), UI_ACCENT)

        # панель с кнопками
        pw, ph = 380, 300
        px = SCREEN_WIDTH // 2 - pw // 2
        py = 258
        R.glass_panel(surface, (px, py, pw, ph), tint=(14, 19, 31), alpha=225, radius=18)

        has_saves = bool(self.saves)
        y = py + 22
        ui.button(surface, (px + 24, y, pw - 48, 50), L.t('menu_new'), ('new', None),
                  accent=UI_ACCENT)
        y += 62
        if has_saves:
            ui.button(surface, (px + 24, y, pw - 48, 50),
                      L.t('menu_continue'), ('continue', None), accent=(110, 210, 150),
                      sub=self.saves[0]['player_name'])
            y += 62
        ui.button(surface, (px + 24, y, pw - 48, 50), L.t('menu_load'), ('load_menu', None),
                  accent=(150, 176, 230), enabled=True)
        y += 62
        ui.button(surface, (px + 24, y, pw - 48, 50),
                  f"{L.t('menu_language')}: {L.LANGUAGE_NAMES[L.get_language()]}",
                  ('language', None), accent=(200, 176, 120))
        y += 62
        ui.button(surface, (px + 24, y, pw - 48, 46), L.t('menu_quit'), ('quit', None),
                  accent=(226, 120, 120), danger=True)

        # маршрут — превью
        self._draw_route_preview(surface, px + pw + 40, py + 40)

        R.text(surface, L.t('menu_hint_tab'), SCREEN_WIDTH // 2, SCREEN_HEIGHT - 34,
               R.font(11), (168, 180, 206), align='center')

    def _draw_route_preview(self, surface, x, y):
        w, h = 250, 300
        R.glass_panel(surface, (x, y, w, h), tint=(14, 19, 31), alpha=190, radius=16)
        R.text(surface, L.t('menu_route'), x + 16, y + 12, R.font(12, 'bold', 'display'),
               UI_ACCENT)
        km = self.route.loop_length / PIXELS_PER_METER / 1000
        R.text(surface, L.t('menu_stats', stations=self.route.num_stations,
                            biomes=len(BIOMES), km=f"{km:.1f}"),
               x + 16, y + 32, R.font(10), (146, 158, 182))

        cx = x + 46
        for i, sd in enumerate(STATION_DEFINITIONS):
            sy = y + 66 + i * 23
            col = R.shade(BIOMES[sd['biome']]['ground_color'], 0.95)
            if i < len(STATION_DEFINITIONS):
                pygame.draw.line(surface, (62, 74, 100), (cx, sy), (cx, sy + 23), 2)
            pygame.draw.circle(surface, col, (cx, sy), 6)
            pygame.draw.circle(surface, (240, 244, 252), (cx, sy), 6, 1)
            R.text(surface, f"{i + 1}", cx, sy - 6, R.font(8, 'bold'), (20, 24, 34),
                   align='center')
            R.text(surface, L.pick(sd['name']), cx + 16, sy - 7, R.font(11, 'medium'),
                   (206, 214, 230))

    # ── ввод имени ──────────────────────────────
    def _draw_name(self, surface):
        ui = self.ui
        pw, ph = 460, 250
        px = SCREEN_WIDTH // 2 - pw // 2
        py = SCREEN_HEIGHT // 2 - ph // 2 - 30
        R.glass_panel(surface, (px, py, pw, ph), tint=(14, 19, 31), alpha=235, radius=18,
                      border=(80, 100, 140))
        R.text(surface, L.t('menu_nickname'), px + pw // 2, py + 28,
               R.font(20, 'bold', 'display'), UI_TEXT, align='center')

        field = pygame.Rect(px + 50, py + 78, pw - 100, 56)
        focused = True
        R.rounded_panel(surface, field, (22, 28, 42), radius=10,
                        border=UI_ACCENT if focused else (60, 72, 98), alpha=250,
                        shadow=False)
        f = R.font(22, 'semibold')
        txt = self.player_name
        R.text(surface, txt, field.x + 16, field.y + 14, f, UI_TEXT)
        if self.caret % 60 < 32:
            cw = R.text_width(txt, f)
            pygame.draw.line(surface, UI_ACCENT, (field.x + 18 + cw, field.y + 14),
                             (field.x + 18 + cw, field.y + 40), 2)

        R.text(surface, L.t('menu_nickname_hint'), px + pw // 2, py + 144, R.font(11),
               (140, 152, 176), align='center')

        ui.button(surface, (px + 50, py + 172, 170, 46), L.t('menu_back'), ('back', None),
                  accent=(140, 156, 190))
        ui.button(surface, (px + pw - 220, py + 172, 170, 46), L.t('menu_start'),
                  ('start', None), accent=(110, 210, 150),
                  enabled=bool(self.player_name.strip()))

    # ── список сохранений ──────────────────────
    def _draw_load(self, surface):
        ui = self.ui
        pw, ph = 680, 460
        px = SCREEN_WIDTH // 2 - pw // 2
        py = SCREEN_HEIGHT // 2 - ph // 2 - 20
        R.glass_panel(surface, (px, py, pw, ph), tint=(14, 19, 31), alpha=240, radius=18,
                      border=(80, 100, 140))
        R.text(surface, L.t('menu_saves_title'), px + 30, py + 22,
               R.font(22, 'bold', 'display'), UI_TEXT)
        ui.button(surface, (px + pw - 140, py + 20, 110, 38), L.t('menu_back'),
                  ('back', None), accent=(140, 156, 190), small=True)

        if not self.saves:
            R.text(surface, L.t('menu_no_saves'), px + pw // 2, py + 170,
                   R.font(14), UI_TEXT_DIM, align='center')
            return

        for i, s in enumerate(self.saves[:8]):
            ry = py + 76 + i * 44
            rect = pygame.Rect(px + 24, ry, pw - 48, 38)
            hover = rect.collidepoint(self.ui.mouse_pos)
            sel = i == self.selected_save
            self.ui._new_clickables.append((rect, ('pick_save', i)))
            R.rounded_panel(surface, rect,
                            (44, 58, 86) if sel else (34, 44, 62) if hover else (24, 31, 46),
                            radius=9, border=UI_ACCENT if sel else (48, 58, 80),
                            alpha=250, shadow=False)
            R.text(surface, s['player_name'], px + 42, ry + 9, R.font(14, 'semibold'),
                   UI_TEXT)
            R.text(surface, s['save_time'], px + 210, ry + 11, R.font(10), (150, 162, 186))
            R.text(surface, f"{s['money']}$", px + 400, ry + 9, R.font(13, 'bold'),
                   UI_ACCENT, align='right')
            R.text(surface, f"{s['deliveries']} " + L.t('hud_deliveries'), px + 470,
                   ry + 11, R.font(10), (130, 220, 160))
            R.text(surface, "Enter", px + pw - 70, ry + 11, R.font(9), (120, 132, 156))

        R.text(surface, L.t('menu_hint_tab'), px + pw // 2, py + ph - 28, R.font(10),
               (112, 124, 150), align='center')

    def _draw_pointer(self, surface):
        pass
