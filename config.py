"""Конфигурация игры v2.1"""
import os

SAVE_DIR = "saves"
if not os.path.exists(SAVE_DIR):
    os.makedirs(SAVE_DIR)

# Экран
SCREEN_WIDTH = 1400
SCREEN_HEIGHT = 700
FPS = 60

# Физика
MAX_SPEED = 12.0
ACCELERATION = 0.03
BRAKE_FORCE = 0.05
FRICTION = 0.005
BROKEN_BRAKE_FORCE = 0.008  # Плавное торможение при поломке

# Поезд
TRAIN_WIDTH = 200
TRAIN_HEIGHT = 80
WHEEL_RADIUS = 18
TRAIN_Y_OFFSET = 150

# Вагоны
WAGON_WIDTH = 140
WAGON_HEIGHT = 60
WAGON_GAP = 15

# Топливо
MAX_FUEL = 100.0
FUEL_CONSUMPTION = 0.008
FUEL_PRICE = 25

# Двигатель
MAX_ENGINE_TEMP = 100.0
TEMP_INCREASE_RATE = 0.015
TEMP_DECREASE_RATE = 0.005
COOLANT_EFFECT = 0.3
MAX_COOLANT = 100.0
COOLANT_PRICE = 20
OVERHEAT_TEMP = 85.0

# Влияние биомов на нагрев
BIOME_HEAT_MULTIPLIER = {
    'forest': 1.0,       # Нормально
    'desert': 1.6,       # Жарко — быстрее греется
    'winter': 0.6,       # Холодно — медленнее греется
    'swamp': 1.2,        # Влажно — чуть быстрее
    'mountains': 0.8,    # Прохладно
}

# Влияние биомов на охлаждение
BIOME_COOL_MULTIPLIER = {
    'forest': 1.0,
    'desert': 0.5,       # В жару хуже остывает
    'winter': 2.0,       # На морозе быстро остывает
    'swamp': 0.8,
    'mountains': 1.5,
}

# Кольцевой маршрут — БОЛЬШИЕ расстояния
STATION_SPACING = 12000  # 12000 пикселей между станциями
LOOP_STATIONS = 10

# Эвакуатор
TOW_MAX_SPEED_TO_CALL = 5.0  # Макс скорость для вызова (в единицах скорости)
TOW_TRAVEL_SPEED = 6.0       # Скорость эвакуатора к поезду
TOW_CARRY_SPEED = 4.0        # Скорость эвакуатора с поездом
TOW_REPAIR_TIME = 15 * 60    # 15 секунд * 60 FPS = 900 кадров

# Время суток — ПЛАВНЕЕ
DAY_CYCLE_LENGTH = 7200  # 2 минуты на полный цикл (было 1)
SUNRISE_START = 0.18
SUNRISE_END = 0.32       # Длиннее рассвет
SUNSET_START = 0.68
SUNSET_END = 0.82        # Длиннее закат

# Биом — плавный переход
BIOME_TRANSITION_ZONE = 2500  # Зона плавного перехода между биомами

# Рельеф
TERRAIN_AMPLITUDE = 15    # Максимальная высота холмов
TERRAIN_FREQUENCY = 0.002 # Частота холмов

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 50, 50)
GREEN = (50, 200, 50)
BLUE = (50, 100, 220)
YELLOW = (255, 220, 50)
ORANGE = (255, 150, 50)
DARK_GRAY = (60, 60, 60)
GRAY = (130, 130, 130)
LIGHT_GRAY = (200, 200, 200)
BROWN = (139, 90, 43)
DARK_BROWN = (100, 65, 30)
GOLD = (255, 215, 0)
CYAN = (0, 200, 200)
PURPLE = (150, 50, 200)

# ═══════════════════════════════════════════
#  СТАНЦИИ
# ═══════════════════════════════════════════

STATION_DEFINITIONS = [
    {
        'name': 'Новоград',
        'biome': 'forest',
        'has_upgrades': True,
        'fuel_price': 22,
        'coolant_price': 18,
        'tow_price': 120,
        'description': 'Столица. Крупный торговый узел.',
    },
    {
        'name': 'Берёзово',
        'biome': 'forest',
        'has_upgrades': False,
        'fuel_price': 25,
        'coolant_price': 20,
        'tow_price': 100,
        'description': 'Тихий лесной посёлок.',
    },
    {
        'name': 'Солнечная',
        'biome': 'desert',
        'has_upgrades': True,
        'fuel_price': 30,
        'coolant_price': 15,
        'tow_price': 150,
        'description': 'Жаркий пустынный форпост.',
    },
    {
        'name': 'Дюнбург',
        'biome': 'desert',
        'has_upgrades': False,
        'fuel_price': 35,
        'coolant_price': 12,
        'tow_price': 180,
        'description': 'Оазис среди песков.',
    },
    {
        'name': 'Морозовск',
        'biome': 'winter',
        'has_upgrades': True,
        'fuel_price': 28,
        'coolant_price': 25,
        'tow_price': 130,
        'description': 'Заснеженный город.',
    },
    {
        'name': 'Белогорье',
        'biome': 'winter',
        'has_upgrades': False,
        'fuel_price': 26,
        'coolant_price': 22,
        'tow_price': 110,
        'description': 'Горный перевал.',
    },
    {
        'name': 'Туманная',
        'biome': 'swamp',
        'has_upgrades': True,
        'fuel_price': 20,
        'coolant_price': 28,
        'tow_price': 160,
        'description': 'Болотистая местность.',
    },
    {
        'name': 'Камышовка',
        'biome': 'swamp',
        'has_upgrades': False,
        'fuel_price': 18,
        'coolant_price': 30,
        'tow_price': 140,
        'description': 'Рыбацкая деревня.',
    },
    {
        'name': 'Высокогорск',
        'biome': 'mountains',
        'has_upgrades': True,
        'fuel_price': 32,
        'coolant_price': 20,
        'tow_price': 200,
        'description': 'Шахтёрский городок.',
    },
    {
        'name': 'Перевальная',
        'biome': 'mountains',
        'has_upgrades': False,
        'fuel_price': 27,
        'coolant_price': 19,
        'tow_price': 170,
        'description': 'Последняя перед кольцом.',
    },
]

BIOMES = {
    'forest': {
        'name': 'Лес',
        'sky_color': (135, 200, 235),
        'sky_night': (15, 20, 40),
        'ground_color': (55, 130, 55),
        'ground_color2': (45, 100, 30),
        'tree_colors': [(34, 139, 34), (0, 110, 0), (50, 160, 50)],
        'tree_density': 0.07,
        'animals': ['deer', 'rabbit', 'fox', 'bird'],
    },
    'desert': {
        'name': 'Пустыня',
        'sky_color': (210, 190, 150),
        'sky_night': (25, 20, 35),
        'ground_color': (215, 195, 145),
        'ground_color2': (195, 175, 125),
        'tree_colors': [(34, 100, 34)],
        'tree_density': 0.01,
        'animals': ['camel', 'scorpion', 'lizard'],
    },
    'winter': {
        'name': 'Зима',
        'sky_color': (185, 205, 225),
        'sky_night': (10, 15, 35),
        'ground_color': (225, 235, 245),
        'ground_color2': (205, 220, 235),
        'tree_colors': [(20, 80, 20), (200, 220, 240)],
        'tree_density': 0.04,
        'animals': ['polar_bear', 'owl', 'wolf'],
    },
    'swamp': {
        'name': 'Болото',
        'sky_color': (125, 145, 115),
        'sky_night': (15, 20, 25),
        'ground_color': (65, 85, 45),
        'ground_color2': (55, 75, 38),
        'tree_colors': [(40, 80, 30), (30, 65, 25)],
        'tree_density': 0.06,
        'animals': ['frog', 'heron', 'snake'],
    },
    'mountains': {
        'name': 'Горы',
        'sky_color': (155, 185, 225),
        'sky_night': (12, 18, 38),
        'ground_color': (105, 105, 95),
        'ground_color2': (85, 85, 75),
        'tree_colors': [(30, 100, 30), (50, 120, 50)],
        'tree_density': 0.03,
        'animals': ['eagle', 'goat', 'bear'],
    },
}

CARGO_TYPES = [
    {'name': 'Древесина', 'weight': 1.0, 'base_price': 50, 'color': BROWN},
    {'name': 'Уголь', 'weight': 1.5, 'base_price': 70, 'color': DARK_GRAY},
    {'name': 'Золото', 'weight': 2.0, 'base_price': 200, 'color': GOLD},
    {'name': 'Продукты', 'weight': 0.8, 'base_price': 40, 'color': GREEN},
    {'name': 'Металл', 'weight': 2.5, 'base_price': 120, 'color': GRAY},
    {'name': 'Электроника', 'weight': 0.5, 'base_price': 300, 'color': CYAN},
    {'name': 'Нефть', 'weight': 1.8, 'base_price': 150, 'color': (30, 30, 30)},
    {'name': 'Медикаменты', 'weight': 0.3, 'base_price': 250, 'color': (255, 100, 100)},
]

UPGRADES = {
    'engine': {
        'name': 'Двигатель',
        'levels': 5,
        'base_price': 200,
        'price_mult': 1.8,
        'description': 'Макс. скорость +15%',
    },
    'fuel_tank': {
        'name': 'Топливный бак',
        'levels': 5,
        'base_price': 150,
        'price_mult': 1.6,
        'description': 'Объём бака +20%',
    },
    'brakes': {
        'name': 'Тормоза',
        'levels': 5,
        'base_price': 100,
        'price_mult': 1.5,
        'description': 'Сила торможения +20%',
    },
    'coolant_tank': {
        'name': 'Бак ОЖ',
        'levels': 5,
        'base_price': 120,
        'price_mult': 1.5,
        'description': 'Объём ОЖ +20%',
    },
    'cargo_hold': {
        'name': 'Грузовой отсек',
        'levels': 5,
        'base_price': 180,
        'price_mult': 1.7,
        'description': 'Макс. груз +1 слот',
    },
    'heat_shield': {
        'name': 'Теплоизоляция',
        'levels': 3,
        'base_price': 300,
        'price_mult': 2.0,
        'description': 'Нагрев -15%',
    },
}

STRUCTURE_TYPES = {
    'bridge': {'min_length': 400, 'max_length': 800},
    'tunnel': {'min_length': 300, 'max_length': 600},
}