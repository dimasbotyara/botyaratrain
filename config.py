"""botyaratrain — общая конфигурация игры.

Все расстояния в игре измеряются в пикселях, но для игрока они
пересчитываются в метры/километры через PIXELS_PER_METER.
Скорость поезда тоже хранится в пикселях в секунду, а показывается
в км/ч.

Масштаб мира согласован с реальными размерами: 1 метр = 18 пикселей.
При 150 км/ч поезд проходит 750 px/с (12.5 px за кадр), поэтому
деревья, шпалы, фонари и животные действительно «пролетают» мимо,
а 1500 м между станциями занимают честные 36 секунд.
"""
import os

# ──────────────────────────────────────────────
#  Общее
# ──────────────────────────────────────────────
GAME_TITLE = "botyaratrain"
VERSION = "0.1"

SAVE_DIR = "saves"
if not os.path.exists(SAVE_DIR):
    os.makedirs(SAVE_DIR, exist_ok=True)

SCREEN_WIDTH = 1400
SCREEN_HEIGHT = 700
FPS = 60

# Масштаб мира: 18 пикселей = 1 метр
# (локомотив ~13 м, платформа ~27 м, дерево ~7–12 м, шпала ~1 м)
PIXELS_PER_METER = 18.0
WORLD_SCALE = PIXELS_PER_METER / 6.0     # множитель относительно исходного масштаба


def px_to_m(px):
    return px / PIXELS_PER_METER

def px_to_km(px):
    return px / PIXELS_PER_METER / 1000.0

def speed_to_kmh(px_per_second):
    return px_per_second / PIXELS_PER_METER * 3.6

def kmh_to_px(kmh):
    return kmh / 3.6 * PIXELS_PER_METER

# ──────────────────────────────────────────────
#  Физика поезда (задаётся в км/ч, переводится в px/с)
# ──────────────────────────────────────────────
MAX_SPEED_KMH = 150.0
MAX_SPEED = kmh_to_px(MAX_SPEED_KMH) / FPS       # px за кадр (для совместимости)

ACCEL_KMH_PER_S = 15.0                            # разгон пустого состава
BASE_ACCEL = kmh_to_px(ACCEL_KMH_PER_S)           # px/с²
BRAKE_KMH_PER_S = 38.0
BASE_BRAKE = kmh_to_px(BRAKE_KMH_PER_S)
EMERGENCY_BRAKE_MULT = 1.45

# Сопротивление задано в км/ч за секунду, чтобы физика не зависела от масштаба
ROLL_RESISTANCE_KMH_PER_S = 2.0                    # качение
AIR_DRAG_KMH = 0.00012                             # на (км/ч)²
ROLL_RESISTANCE = kmh_to_px(ROLL_RESISTANCE_KMH_PER_S)
AIR_DRAG = AIR_DRAG_KMH * (3.6 / PIXELS_PER_METER)
GRAVITY_ASSIST = 0.0

LOCO_MASS_T = 46.0
WAGON_MASS_T = 17.0
CARGO_TON_MULT = 4.0                               # «тонна груза» → тонны состава

# Топливо
MAX_FUEL = 100.0
FUEL_BURN_PER_S = 0.30                             # базовый расход на полном газу
FUEL_PRICE = 25

# Двигатель / охлаждение
MAX_ENGINE_TEMP = 100.0
AMBIENT_TEMP = 18.0
HEAT_RATE = 1.05                                   # °C/с при полном газу
COOL_RATE_REST = 2.4                               # °C/с на стоянке
COOL_RATE_MOVING = 0.55                            # °C/с на ходу
COOLANT_COOLING = 16.0                             # °C/с при включённом охлаждении
COOLANT_DRAIN_PER_S = 2.4
OVERHEAT_TEMP = 84.0
MAX_COOLANT = 100.0
COOLANT_PRICE = 20

# Влияние биомов на нагрев
BIOME_HEAT_MULTIPLIER = {
    'forest': 1.0,
    'desert': 1.55,
    'winter': 0.65,
    'swamp': 1.2,
    'mountains': 0.85,
}

BIOME_COOL_MULTIPLIER = {
    'forest': 1.0,
    'desert': 0.55,
    'winter': 1.9,
    'swamp': 0.85,
    'mountains': 1.4,
}

# ──────────────────────────────────────────────
#  Поезд — геометрия
# ──────────────────────────────────────────────
RAIL_Y = 556                 # верх головки рельса
GROUND_Y = 568               # линия земли
TRAIN_WIDTH = 236
TRAIN_HEIGHT = 96
WHEEL_RADIUS = 21
TRAIN_Y_OFFSET = SCREEN_HEIGHT - RAIL_Y   # для совместимости со старым кодом
TRAIN_Y = RAIL_Y                          # псевдоним

WAGON_WIDTH = 150
WAGON_HEIGHT = 76
WAGON_GAP = 26

# ──────────────────────────────────────────────
#  Кольцевой маршрут
# ──────────────────────────────────────────────
STATION_SPACING_M = 1500.0                          # 1.5 км между станциями
STATION_SPACING = int(STATION_SPACING_M * PIXELS_PER_METER)   # 27000 px
STATION_STOP_RADIUS = int(260 * WORLD_SCALE)        # зона остановки ~43 м
LOOP_STATIONS = 10

# ──────────────────────────────────────────────
#  Эвакуатор
# ──────────────────────────────────────────────
TOW_MAX_SPEED_KMH = 8.0
TOW_TRAVEL_SPEED = 260.0 * WORLD_SCALE     # px/с
TOW_CARRY_SPEED = 190.0 * WORLD_SCALE
TOW_REPAIR_TIME = 12 * FPS

# ──────────────────────────────────────────────
#  Время суток
# ──────────────────────────────────────────────
DAY_CYCLE_SECONDS = 8 * 60             # полные сутки — 8 минут реального времени
DAY_CYCLE_LENGTH = DAY_CYCLE_SECONDS * FPS
SUNRISE_START = 0.20
SUNRISE_END = 0.29
SUNSET_START = 0.74
SUNSET_END = 0.84

# Совместимость со старым кодом — теперь это фаза суток, а не «ratio времени»
TIME_SCALE = 1.0

BIOME_TRANSITION_ZONE = int(2600 * WORLD_SCALE)

# ──────────────────────────────────────────────
#  Мир
# ──────────────────────────────────────────────
TERRAIN_AMPLITUDE = 14
TERRAIN_FREQUENCY = 0.002

TIE_SPACING = 18            # ~1 м между шпалами — мелькают на скорости
LAMP_SPACING = int(250 * WORLD_SCALE)   # ~42 м между фонарными столбами
LAMP_ZONE = int(3000 * WORLD_SCALE)     # фонари стоят в окрестностях станций

# ──────────────────────────────────────────────
#  Цвета интерфейса
# ──────────────────────────────────────────────
WHITE = (238, 242, 250)
BLACK = (10, 12, 18)
RED = (239, 92, 92)
GREEN = (86, 214, 138)
BLUE = (96, 176, 255)
YELLOW = (255, 214, 102)
ORANGE = (255, 160, 74)
CYAN = (96, 220, 230)
PURPLE = (172, 132, 255)
DARK_GRAY = (44, 50, 64)
GRAY = (138, 148, 168)
LIGHT_GRAY = (196, 204, 220)
BROWN = (160, 112, 68)
DARK_BROWN = (104, 70, 42)
GOLD = (255, 196, 61)

UI_BG = (13, 17, 27)
UI_PANEL = (22, 28, 43)
UI_PANEL_2 = (31, 40, 60)
UI_PANEL_3 = (42, 53, 78)
UI_LINE = (58, 72, 102)
UI_TEXT = (232, 238, 248)
UI_TEXT_DIM = (146, 158, 182)
UI_ACCENT = (255, 196, 61)
UI_ACCENT_2 = (96, 176, 255)
UI_OK = (86, 214, 138)
UI_WARN = (255, 168, 74)
UI_DANGER = (239, 92, 92)

# ──────────────────────────────────────────────
#  Станции (названия на двух языках)
# ──────────────────────────────────────────────
STATION_DEFINITIONS = [
    {
        'id': 'novograd',
        'name': {'ru': 'Новоград', 'en': 'Novograd'},
        'biome': 'forest',
        'has_upgrades': True,
        'fuel_price': 22,
        'coolant_price': 18,
        'tow_price': 120,
        'description': {'ru': 'Столица. Крупный торговый узел.',
                        'en': 'The capital. A major trade hub.'},
    },
    {
        'id': 'berezovo',
        'name': {'ru': 'Берёзово', 'en': 'Berezovo'},
        'biome': 'forest',
        'has_upgrades': False,
        'fuel_price': 25,
        'coolant_price': 20,
        'tow_price': 100,
        'description': {'ru': 'Тихий лесной посёлок.',
                        'en': 'A quiet forest village.'},
    },
    {
        'id': 'solnechnaya',
        'name': {'ru': 'Солнечная', 'en': 'Solnechnaya'},
        'biome': 'desert',
        'has_upgrades': True,
        'fuel_price': 30,
        'coolant_price': 15,
        'tow_price': 150,
        'description': {'ru': 'Жаркий пустынный форпост.',
                        'en': 'A hot desert outpost.'},
    },
    {
        'id': 'dunburg',
        'name': {'ru': 'Дюнбург', 'en': 'Dunburg'},
        'biome': 'desert',
        'has_upgrades': False,
        'fuel_price': 35,
        'coolant_price': 12,
        'tow_price': 180,
        'description': {'ru': 'Оазис среди песков.',
                        'en': 'An oasis among the dunes.'},
    },
    {
        'id': 'morozovsk',
        'name': {'ru': 'Морозовск', 'en': 'Morozovsk'},
        'biome': 'winter',
        'has_upgrades': True,
        'fuel_price': 28,
        'coolant_price': 25,
        'tow_price': 130,
        'description': {'ru': 'Заснеженный город.',
                        'en': 'A snow-covered town.'},
    },
    {
        'id': 'belogorye',
        'name': {'ru': 'Белогорье', 'en': 'Belogorye'},
        'biome': 'winter',
        'has_upgrades': False,
        'fuel_price': 26,
        'coolant_price': 22,
        'tow_price': 110,
        'description': {'ru': 'Горный перевал в снегах.',
                        'en': 'A snowy mountain pass.'},
    },
    {
        'id': 'tumannaya',
        'name': {'ru': 'Туманная', 'en': 'Tumannaya'},
        'biome': 'swamp',
        'has_upgrades': True,
        'fuel_price': 20,
        'coolant_price': 28,
        'tow_price': 160,
        'description': {'ru': 'Болотистая местность.',
                        'en': 'A misty marshland.'},
    },
    {
        'id': 'kamyshovka',
        'name': {'ru': 'Камышовка', 'en': 'Kamyshovka'},
        'biome': 'swamp',
        'has_upgrades': False,
        'fuel_price': 18,
        'coolant_price': 30,
        'tow_price': 140,
        'description': {'ru': 'Рыбацкая деревня на воде.',
                        'en': 'A fishing village on the water.'},
    },
    {
        'id': 'vysokogorsk',
        'name': {'ru': 'Высокогорск', 'en': 'Vysokogorsk'},
        'biome': 'mountains',
        'has_upgrades': True,
        'fuel_price': 32,
        'coolant_price': 20,
        'tow_price': 200,
        'description': {'ru': 'Шахтёрский городок.',
                        'en': 'A mining town in the mountains.'},
    },
    {
        'id': 'perevalnaya',
        'name': {'ru': 'Перевальная', 'en': 'Perevalnaya'},
        'biome': 'mountains',
        'has_upgrades': False,
        'fuel_price': 27,
        'coolant_price': 19,
        'tow_price': 170,
        'description': {'ru': 'Последняя станция перед кольцом.',
                        'en': 'The last stop before the loop closes.'},
    },
]

# ──────────────────────────────────────────────
#  Биомы
# ──────────────────────────────────────────────
BIOMES = {
    'forest': {
        'name': {'ru': 'Лес', 'en': 'Forest'},
        'sky_color': (128, 196, 236),
        'sky_top': (78, 156, 220),
        'sky_night': (11, 17, 38),
        'sky_night_top': (5, 9, 24),
        'ground_color': (86, 156, 84),
        'ground_color2': (60, 120, 62),
        'tree_colors': [(46, 140, 74), (34, 118, 62), (66, 162, 88)],
        'tree_density': 0.07,
        'animals': ['rabbit', 'parrot', 'pig'],
        'weather': 'rain',
    },
    'desert': {
        'name': {'ru': 'Пустыня', 'en': 'Desert'},
        'sky_color': (236, 206, 156),
        'sky_top': (196, 156, 118),
        'sky_night': (26, 20, 38),
        'sky_night_top': (16, 12, 26),
        'ground_color': (226, 200, 148),
        'ground_color2': (202, 174, 122),
        'tree_colors': [(52, 138, 92)],
        'tree_density': 0.012,
        'animals': ['snake', 'parrot', 'giraffe'],
        'weather': 'sand',
    },
    'winter': {
        'name': {'ru': 'Зима', 'en': 'Winter'},
        'sky_color': (176, 202, 226),
        'sky_top': (132, 168, 208),
        'sky_night': (12, 18, 40),
        'sky_night_top': (6, 10, 26),
        'ground_color': (230, 238, 248),
        'ground_color2': (204, 219, 236),
        'tree_colors': [(40, 110, 74), (226, 236, 248)],
        'tree_density': 0.045,
        'animals': ['penguin', 'panda', 'polar_bear', 'owl'],
        'weather': 'snow',
    },
    'swamp': {
        'name': {'ru': 'Болото', 'en': 'Swamp'},
        'sky_color': (156, 174, 138),
        'sky_top': (116, 138, 116),
        'sky_night': (14, 20, 24),
        'sky_night_top': (8, 12, 16),
        'ground_color': (78, 104, 62),
        'ground_color2': (58, 80, 46),
        'tree_colors': [(58, 92, 46), (40, 70, 34)],
        'tree_density': 0.06,
        'animals': ['hippo', 'snake', 'heron', 'rabbit'],
        'weather': 'rain',
    },
    'mountains': {
        'name': {'ru': 'Горы', 'en': 'Mountains'},
        'sky_color': (150, 182, 222),
        'sky_top': (104, 148, 208),
        'sky_night': (12, 18, 38),
        'sky_night_top': (6, 10, 24),
        'ground_color': (128, 128, 122),
        'ground_color2': (100, 100, 96),
        'tree_colors': [(44, 116, 66), (72, 140, 84)],
        'tree_density': 0.035,
        'animals': ['panda', 'elephant', 'monkey', 'goat'],
        'weather': 'snow',
    },
}

# ──────────────────────────────────────────────
#  Грузы
# ──────────────────────────────────────────────
CARGO_TYPES = [
    {'id': 'wood', 'name': {'ru': 'Древесина', 'en': 'Timber'},
     'weight': 1.0, 'base_price': 60, 'color': (168, 112, 62)},
    {'id': 'coal', 'name': {'ru': 'Уголь', 'en': 'Coal'},
     'weight': 1.5, 'base_price': 85, 'color': (72, 76, 88)},
    {'id': 'gold', 'name': {'ru': 'Золото', 'en': 'Gold'},
     'weight': 2.0, 'base_price': 190, 'color': (255, 196, 61)},
    {'id': 'food', 'name': {'ru': 'Продукты', 'en': 'Food'},
     'weight': 0.8, 'base_price': 55, 'color': (96, 200, 110)},
    {'id': 'metal', 'name': {'ru': 'Металл', 'en': 'Metal'},
     'weight': 2.5, 'base_price': 130, 'color': (150, 160, 178)},
    {'id': 'electronics', 'name': {'ru': 'Электроника', 'en': 'Electronics'},
     'weight': 0.5, 'base_price': 260, 'color': (96, 220, 230)},
    {'id': 'oil', 'name': {'ru': 'Нефть', 'en': 'Oil'},
     'weight': 1.8, 'base_price': 150, 'color': (54, 58, 70)},
    {'id': 'medicine', 'name': {'ru': 'Медикаменты', 'en': 'Medicine'},
     'weight': 0.3, 'base_price': 230, 'color': (240, 110, 130)},
]

# ──────────────────────────────────────────────
#  Улучшения
# ──────────────────────────────────────────────
UPGRADES = {
    'engine': {
        'name': {'ru': 'Двигатель', 'en': 'Engine'},
        'levels': 5, 'base_price': 220, 'price_mult': 1.75,
        'description': {'ru': 'Макс. скорость +12%', 'en': 'Max speed +12%'},
    },
    'fuel_tank': {
        'name': {'ru': 'Топливный бак', 'en': 'Fuel tank'},
        'levels': 5, 'base_price': 160, 'price_mult': 1.6,
        'description': {'ru': 'Объём бака +20%', 'en': 'Tank capacity +20%'},
    },
    'brakes': {
        'name': {'ru': 'Тормоза', 'en': 'Brakes'},
        'levels': 5, 'base_price': 120, 'price_mult': 1.55,
        'description': {'ru': 'Сила торможения +16%', 'en': 'Braking power +16%'},
    },
    'coolant_tank': {
        'name': {'ru': 'Бак охлаждения', 'en': 'Coolant tank'},
        'levels': 5, 'base_price': 140, 'price_mult': 1.55,
        'description': {'ru': 'Объём ОЖ +20%', 'en': 'Coolant capacity +20%'},
    },
    'cargo_hold': {
        'name': {'ru': 'Грузовой отсек', 'en': 'Cargo hold'},
        'levels': 5, 'base_price': 190, 'price_mult': 1.7,
        'description': {'ru': 'Ещё один слот груза', 'en': 'One more cargo slot'},
    },
    'heat_shield': {
        'name': {'ru': 'Теплоизоляция', 'en': 'Heat shield'},
        'levels': 3, 'base_price': 340, 'price_mult': 2.0,
        'description': {'ru': 'Нагрев −18%', 'en': 'Heat build-up −18%'},
    },
}

# ──────────────────────────────────────────────
#  Мосты и туннели — фиксированные места!
#  (gap_index, type, offset_from_station, length)
# ──────────────────────────────────────────────
_BASE_STRUCTURE_LAYOUT = [
    (0, 'bridge', 1900, 900),
    (1, 'tunnel', 4400, 1150),
    (2, 'bridge', 2500, 750),
    (2, 'bridge', 6400, 600),
    (3, 'tunnel', 3900, 1000),
    (4, 'bridge', 2100, 1000),
    (4, 'tunnel', 6100, 800),
    (5, 'tunnel', 5100, 1100),
    (6, 'bridge', 1700, 1350),
    (7, 'tunnel', 3600, 900),
    (8, 'tunnel', 2400, 1350),
    (8, 'bridge', 6300, 650),
    (9, 'tunnel', 4600, 1000),
]
STRUCTURE_LAYOUT = [
    (gap, kind, int(offset * WORLD_SCALE), int(length * WORLD_SCALE))
    for gap, kind, offset, length in _BASE_STRUCTURE_LAYOUT
]

STRUCTURE_TYPES = {
    'bridge': {'min_length': 400, 'max_length': 900},
    'tunnel': {'min_length': 300, 'max_length': 700},
}
