#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""🚂 Автоматический скриншоттер botyaratrain.

Запускает игру «без игрока», проигрывает типичные сцены (меню, поездка
днём и ночью, станция, погода в разных биомах, туннель, мост, поломка,
эвакуатор…) и сохраняет PNG-скриншоты в screenshots/.

Работает без графического окружения: если дисплея нет, автоматически
включается SDL-драйвер `dummy` (рендер идёт в память, окно не нужно).

Использование (запускать из корня репозитория):

    python tools/make_screenshots.py                  # EN + RU, все сцены
    python tools/make_screenshots.py --lang en        # только английская версия
    python tools/make_screenshots.py --lang ru        # только русская версия
    python tools/make_screenshots.py --only menu,night,desert
    python tools/make_screenshots.py --scale 0.5      # уменьшить картинки вдвое
    python tools/make_screenshots.py --list           # показать список сцен

Требования: pygame (см. README.md / README.ru.md).

Координаты мира (см. config.py, PIXELS_PER_METER = 18, WORLD_SCALE = 3):
    станции идут с шагом 27000 px (~1,5 км) от x = 500;
    биомы: 0–1 лес, 1–2 пустыня, 2–3 зима, 3–4 болото, 4–5 горы.
"""
import argparse
import os
import random
import sys

# ── путь к корню репозитория ──────────────────────────────────
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)                      # ассеты и saves/ ищутся относительно корня
sys.path.insert(0, ROOT)

# Без звука всегда; окно — только если есть куда его показать.
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
if sys.platform.startswith('linux') and not os.environ.get('DISPLAY') \
        and not os.environ.get('WAYLAND_DISPLAY'):
    os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')

import pygame  # noqa: E402  (импорт после настройки SDL)

from config import SCREEN_WIDTH, SCREEN_HEIGHT, kmh_to_px  # noqa: E402
import localization as L  # noqa: E402
from main import Game, Menu  # noqa: E402
from train import Train  # noqa: E402
from cargo import CargoManager  # noqa: E402
from save_system import save_game  # noqa: E402

NICK = 'Botyara'

# «Чистые» (без переходов) точки биомов — середина сегмента между станциями.
X_FOREST = 7600        # лес, между Новоградом и Берёзово
X_STATION = 500        # станция №1 «Новоград»
X_BRIDGE_MID = 7550    # мост 6200–8900 (лес)
X_DESERT = 90000       # пустыня (между Донбургом и Морозовском)
X_WINTER = 143000      # зима (перед туннелем)
X_SWAMP = 195000       # болото
X_MOUNTAINS = 229000   # горы
X_TUNNEL_MID = 128000  # туннель 126800–129200 (зима)


# ── вспомогательные функции ───────────────────────────────────
def place(game, x, day_phase, speed_kmh=None):
    """Телепортировать поезд, выставить время суток и камеру."""
    game.train.x = x
    if speed_kmh is not None:
        game.train.speed = kmh_to_px(speed_kmh)
        game.train.direction = 1
        game.train.facing = 1
    game.train.accelerating = speed_kmh is not None and speed_kmh > 0
    game.day_phase = day_phase
    game.camera_x = game.train.x - SCREEN_WIDTH * game._camera_frac()


def tick(game, n):
    """Прогнать n кадров симуляции без отрисовки (быстро)."""
    for _ in range(n):
        game.update()


def menu_tick(menu, n):
    for _ in range(n):
        menu.update()


class Shooter:
    """Контекст одного прогона: экран, язык, папка вывода."""

    def __init__(self, screen, lang, out_dir, scale):
        self.screen = screen
        self.lang = lang
        self.out_dir = out_dir
        self.scale = scale
        self.saved = []

    def snap(self, name):
        game_shot = self.screen
        if self.scale != 1.0:
            w = max(1, int(SCREEN_WIDTH * self.scale))
            h = max(1, int(SCREEN_HEIGHT * self.scale))
            game_shot = pygame.transform.smoothscale(game_shot, (w, h))
        path = os.path.join(self.out_dir, f'{name}.png')
        pygame.image.save(game_shot, path)
        self.saved.append(path)
        print(f"  📸 {os.path.relpath(path, ROOT)}")


# ── сцены ─────────────────────────────────────────────────────
# Каждая функция получает shooter и сама решает, что снять.
# random пересеивается перед каждой сценой → кадры воспроизводимы.

def scene_menu_main(sh):
    """Главное меню."""
    menu = Menu()
    menu_tick(menu, 170)
    menu.draw(sh.screen)
    sh.snap('menu-main')


def scene_menu_name(sh):
    """Ввод имени машиниста."""
    menu = Menu()
    menu_tick(menu, 170)
    menu.state = 'name'
    menu.player_name = NICK
    menu.caret = 9          # видимый курсор ввода
    menu.draw(sh.screen)
    sh.snap('menu-name')


def scene_menu_load(sh):
    """Экран загрузки сохранений."""
    train = Train(X_STATION)
    train.money = 1250
    train.deliveries_done = 8
    train.total_earned = 1430
    train.distance_traveled = 54000
    save_game(NICK, train, CargoManager(), 0.3)
    menu = Menu()           # список сейвов читается в конструкторе
    menu_tick(menu, 170)
    menu.state = 'load'
    menu.draw(sh.screen)
    sh.snap('menu-load')


def scene_gameplay_forest(sh):
    """Поездка по лесу днём: дым из трубы, вертящиеся колёса."""
    game = Game(NICK)
    place(game, X_FOREST, 0.34, 72)
    tick(game, 300)
    game.draw(sh.screen)
    sh.snap('gameplay-forest')


def scene_station_services(sh):
    """Меню станции: заправка и охлаждающая жидкость."""
    game = Game(NICK)
    place(game, X_STATION, 0.40, 0)
    game.train.fuel = 58
    game.train.coolant = 42
    tick(game, 300)                 # погода устаканилась, приветствие исчезло
    game._open_station()
    game._service('refuel25')       # свежие уведомления в HUD
    game._service('coolant25')
    tick(game, 2)
    game.draw(sh.screen)
    sh.snap('station-services')


def scene_station_cargo(sh):
    """Меню станции, вкладка «Грузы»: доступные и взятые грузы."""
    game = Game(NICK)
    place(game, X_STATION, 0.42, 0)
    tick(game, 320)
    game._open_station()
    game._pick_cargo(0)
    game._pick_cargo(0)
    tick(game, 330)                 # всплывашки погасли, меню открыто
    game.ui.station_menu_tab = 'cargo'
    game.draw(sh.screen)
    sh.snap('station-cargo')


def scene_station_upgrades(sh):
    """Меню станции, вкладка «Улучшения»."""
    game = Game(NICK)
    place(game, X_STATION, 0.40, 0)
    game.train.money = 5200
    tick(game, 300)
    game._open_station()
    game.train.buy_upgrade('engine')      # один уровень уже куплен
    game.train.buy_upgrade('cargo_hold')
    game.ui.station_menu_tab = 'upgrades'
    tick(game, 3)
    game.draw(sh.screen)
    sh.snap('station-upgrades')


def scene_night(sh):
    """Ночная поездка: фара, фонари, светлячки."""
    game = Game(NICK)
    place(game, X_FOREST, 0.95, 64)
    tick(game, 420)
    game.draw(sh.screen)
    sh.snap('night-ride')


def scene_desert(sh):
    """Пустыня: песчаная буря."""
    game = Game(NICK)
    place(game, X_DESERT, 0.45, 76)
    tick(game, 360)
    game.draw(sh.screen)
    sh.snap('biome-desert')


def scene_winter(sh):
    """Зима: снегопад."""
    game = Game(NICK)
    place(game, X_WINTER, 0.50, 66)
    tick(game, 360)
    game.draw(sh.screen)
    sh.snap('biome-winter')


def scene_swamp(sh):
    """Болото: дождь и туман."""
    game = Game(NICK)
    place(game, X_SWAMP, 0.55, 58)
    tick(game, 360)
    game.draw(sh.screen)
    sh.snap('biome-swamp')


def scene_mountains(sh):
    """Горы: снежная круговерть у Высокогорска."""
    game = Game(NICK)
    place(game, X_MOUNTAINS, 0.32, 68)
    tick(game, 360)
    game.draw(sh.screen)
    sh.snap('biome-mountains')


def scene_bridge(sh):
    """Мост: брызги из-под колёс на скорости."""
    game = Game(NICK)
    place(game, X_BRIDGE_MID, 0.38, 74)
    tick(game, 200)
    game.draw(sh.screen)
    sh.snap('bridge-ride')


def scene_tunnel(sh):
    """Туннель: темнота, пыль и свет фар."""
    game = Game(NICK)
    place(game, X_TUNNEL_MID, 0.40, 60)
    tick(game, 210)
    game.draw(sh.screen)
    sh.snap('tunnel-ride')


def scene_pause(sh):
    """Пауза."""
    game = Game(NICK)
    place(game, X_FOREST, 0.36, 70)
    tick(game, 240)
    game.paused = True
    game.draw(sh.screen)
    sh.snap('pause-menu')


def scene_overheat(sh):
    """Перегрев: двигатель сломан, из трубы вырывается пламя."""
    game = Game(NICK)
    place(game, X_DESERT, 0.45, 0)
    game.train.engine_temp = 99.0
    game.train.overheated = True
    game.train.broken = True
    game.train.using_coolant = True
    tick(game, 200)
    game.draw(sh.screen)
    sh.snap('overheat-fire')


def scene_tow(sh):
    """Поломка в пустыне: эвакуатор приехал и ремонтирует."""
    game = Game(NICK)
    place(game, X_DESERT, 0.45, 0)
    game.train.engine_temp = 100.0
    game.train.broken = True
    game.train.fuel = 0
    game.train.money = 800
    tick(game, 120)                          # погода
    nearest, _ = game.route.get_nearest_station(game.train.x)
    game.train.request_tow(nearest)          # вызвали эвакуатор
    tick(game, 2600)                         # дорога до поезда + начало ремонта
    game.draw(sh.screen)
    sh.snap('tow-truck')


SCENARIOS = [
    ('menu-main', 'Главное меню', scene_menu_main),
    ('menu-name', 'Ввод имени', scene_menu_name),
    ('menu-load', 'Загрузка сохранения', scene_menu_load),
    ('gameplay-forest', 'Поездка по лесу', scene_gameplay_forest),
    ('station-services', 'Меню станции — сервис', scene_station_services),
    ('station-cargo', 'Меню станции — грузы', scene_station_cargo),
    ('station-upgrades', 'Меню станции — улучшения', scene_station_upgrades),
    ('night-ride', 'Ночная поездка', scene_night),
    ('biome-desert', 'Биом: пустыня', scene_desert),
    ('biome-winter', 'Биом: зима', scene_winter),
    ('biome-swamp', 'Биом: болото', scene_swamp),
    ('biome-mountains', 'Биом: горы', scene_mountains),
    ('bridge-ride', 'Мост', scene_bridge),
    ('tunnel-ride', 'Туннель', scene_tunnel),
    ('pause-menu', 'Пауза', scene_pause),
    ('overheat-fire', 'Перегрев двигателя', scene_overheat),
    ('tow-truck', 'Эвакуатор', scene_tow),
]


def main():
    parser = argparse.ArgumentParser(description='Скриншоттер botyaratrain')
    parser.add_argument('--lang', choices=['en', 'ru', 'all'], default='all',
                        help='язык интерфейса на снимках (по умолчанию оба)')
    parser.add_argument('--out', default='screenshots',
                        help='корневая папка вывода (по умолчанию screenshots/)')
    parser.add_argument('--scale', type=float, default=1.0,
                        help='масштаб снимков, 0.5 = половинный размер')
    parser.add_argument('--only', default='',
                        help='снять только сцены, имена которых содержат подстроку '
                             '(через запятую)')
    parser.add_argument('--seed', type=int, default=20261220,
                        help='зерно генератора случайных чисел (воспроизводимость)')
    parser.add_argument('--list', action='store_true', help='показать список сцен')
    args = parser.parse_args()

    if args.list:
        print('Доступные сцены:')
        for name, title, _ in SCENARIOS:
            print(f'  {name:<20} {title}')
        return 0

    only = [s.strip().lower() for s in args.only.split(',') if s.strip()]
    scenes = [s for s in SCENARIOS
              if not only or any(f in s[0].lower() for f in only)]

    langs = ['en', 'ru'] if args.lang == 'all' else [args.lang]

    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption('botyaratrain — screenshotter')
    clock = pygame.time.Clock()

    shots = []
    for lang in langs:
        L.set_language(lang)
        out_dir = os.path.join(args.out, '' if lang == 'en' else lang)
        os.makedirs(out_dir, exist_ok=True)
        print(f'\n🚂 botyaratrain screenshots · язык: {L.LANGUAGE_NAMES[lang]} '
              f'→ {out_dir}/')
        shooter = Shooter(screen, lang, out_dir, args.scale)
        for name, title, fn in scenes:
            random.seed(args.seed)      # каждая сцена воспроизводима
            print(f'🎬 {name} — {title}')
            fn(shooter)
            clock.tick(60)              # чтобы не греть CPU на максимум
        shots.extend(shooter.saved)

    print(f'\n✅ Готово: {len(shots)} снимков в {args.out}/')
    pygame.quit()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
