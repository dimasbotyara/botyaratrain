"""Локализация botyaratrain (русский / английский)."""

LANGUAGES = ('ru', 'en')
LANGUAGE_NAMES = {'ru': 'Русский', 'en': 'English'}

_current = 'ru'


def set_language(lang):
    global _current
    if lang in LANGUAGES:
        _current = lang


def get_language():
    return _current


def toggle_language():
    global _current
    _current = 'en' if _current == 'ru' else 'ru'
    return _current


def pick(value):
    """Локализованное значение из словаря {'ru': ..., 'en': ...}."""
    if isinstance(value, dict):
        return value.get(_current) or value.get('ru') or value.get('en') or ''
    return value


def t(key, **kwargs):
    entry = STRINGS.get(key)
    if entry is None:
        return str(key)
    text = entry.get(_current) or entry.get('ru') or entry.get('en') or str(key)
    if kwargs:
        try:
            text = text.format(**kwargs)
        except (KeyError, IndexError, ValueError):
            pass
    return text


def station_name(station_def):
    return pick(station_def['name'])


def cargo_name(cargo_type):
    return pick(cargo_type['name'])


STRINGS = {
    # ── Главное меню ─────────────────────────────
    'menu_tagline': {
        'ru': 'Паровой симулятор кольцевой железной дороги',
        'en': 'A steam railway loop simulator',
    },
    'menu_new': {'ru': 'Новая игра', 'en': 'New game'},
    'menu_continue': {'ru': 'Продолжить', 'en': 'Continue'},
    'menu_load': {'ru': 'Загрузить игру', 'en': 'Load game'},
    'menu_quit': {'ru': 'Выход', 'en': 'Quit'},
    'menu_back': {'ru': 'Назад', 'en': 'Back'},
    'menu_language': {'ru': 'Язык', 'en': 'Language'},
    'menu_nickname': {'ru': 'Как вас зовут, машинист?', 'en': 'What is your name, driver?'},
    'menu_nickname_short': {'ru': 'Имя', 'en': 'Name'},
    'menu_nickname_hint': {
        'ru': 'Введите имя и нажмите Enter',
        'en': 'Type a name and press Enter',
    },
    'menu_start': {'ru': 'Поехали!', 'en': 'Start!'},
    'menu_no_saves': {'ru': 'Пока нет сохранений', 'en': 'No saved games yet'},
    'menu_saves_title': {'ru': 'Сохранения', 'en': 'Saved games'},
    'menu_route': {'ru': 'Маршрут', 'en': 'Route'},
    'menu_stats': {'ru': 'Станций: {stations} · Биомов: {biomes} · Круг: {km} км',
                   'en': 'Stations: {stations} · Biomes: {biomes} · Loop: {km} km'},
    'menu_hint_tab': {'ru': 'Tab — переключить · Enter — выбрать · Esc — выход',
                      'en': 'Tab — switch · Enter — select · Esc — quit'},
    'menu_delete': {'ru': 'Удалить', 'en': 'Delete'},
    'menu_play_time': {'ru': 'Время в игре', 'en': 'Play time'},

    # ── HUD ──────────────────────────────────────
    'hud_money': {'ru': 'Деньги', 'en': 'Money'},
    'hud_deliveries': {'ru': 'Доставки', 'en': 'Deliveries'},
    'hud_earned': {'ru': 'Заработано', 'en': 'Earned'},
    'hud_distance': {'ru': 'Пробег', 'en': 'Distance'},
    'hud_wagons': {'ru': 'Вагоны', 'en': 'Wagons'},
    'hud_loop': {'ru': 'Круг', 'en': 'Loop'},
    'hud_route': {'ru': 'Маршрут', 'en': 'Route'},
    'hud_next': {'ru': 'Далее', 'en': 'Next'},
    'hud_cargo': {'ru': 'Груз', 'en': 'Cargo'},
    'hud_weight': {'ru': 'Вес', 'en': 'Weight'},
    'hud_fuel': {'ru': 'Топливо', 'en': 'Fuel'},
    'hud_engine': {'ru': 'Двигатель', 'en': 'Engine'},
    'hud_coolant': {'ru': 'Охлаждение', 'en': 'Coolant'},
    'hud_speed': {'ru': 'Скорость', 'en': 'Speed'},
    'hud_throttle': {'ru': 'Тяга', 'en': 'Throttle'},
    'hud_brake': {'ru': 'Тормоз', 'en': 'Brake'},
    'hud_heat_high': {'ru': 'Нагрев +{pct}%', 'en': 'Heat +{pct}%'},
    'hud_heat_low': {'ru': 'Нагрев −{pct}%', 'en': 'Heat −{pct}%'},
    'hud_heat_normal': {'ru': 'Нагрев в норме', 'en': 'Heat normal'},
    'hud_day': {'ru': 'День', 'en': 'Day'},
    'hud_night': {'ru': 'Ночь', 'en': 'Night'},
    'hud_stop': {'ru': 'СТОП', 'en': 'STOP'},
    'hud_forward': {'ru': 'ВПЕРЁД', 'en': 'AHEAD'},
    'hud_backward': {'ru': 'НАЗАД', 'en': 'REVERSE'},
    'hud_tons': {'ru': 'т', 'en': 't'},
    'hud_cooling_on': {'ru': 'ОЖ ВКЛ', 'en': 'COOL ON'},
    'hud_cooling_off': {'ru': 'ОЖ ВЫКЛ', 'en': 'COOL OFF'},

    # ── Управление ───────────────────────────────
    'ctrl_gas': {'ru': '← →  газ', 'en': '← →  throttle'},
    'ctrl_brake': {'ru': 'Пробел — тормоз', 'en': 'Space — brake'},
    'ctrl_cooling': {'ru': 'C — охлаждение', 'en': 'C — coolant'},
    'ctrl_horn': {'ru': 'H — гудок', 'en': 'H — horn'},
    'ctrl_station': {'ru': 'E — станция', 'en': 'E — station'},
    'ctrl_tow': {'ru': 'T — эвакуатор', 'en': 'T — tow truck'},
    'ctrl_save': {'ru': 'F5 — сохранить', 'en': 'F5 — save'},
    'ctrl_pause': {'ru': 'Esc — пауза', 'en': 'Esc — pause'},

    # ── Станция ──────────────────────────────────
    'st_services': {'ru': 'Услуги', 'en': 'Services'},
    'st_upgrades': {'ru': 'Улучшения', 'en': 'Upgrades'},
    'st_cargo': {'ru': 'Груз', 'en': 'Cargo'},
    'st_system': {'ru': 'Система', 'en': 'System'},
    'st_refuel': {'ru': 'Заправить +25', 'en': 'Refuel +25'},
    'st_coolant': {'ru': 'Долить ОЖ +25', 'en': 'Add coolant +25'},
    'st_refuel_full': {'ru': 'Полный бак', 'en': 'Fill fuel tank'},
    'st_coolant_full': {'ru': 'Полный бак ОЖ', 'en': 'Fill coolant tank'},
    'st_max': {'ru': 'МАКС', 'en': 'MAX'},
    'st_no_workshop': {'ru': 'Здесь нет мастерской', 'en': 'No workshop here'},
    'st_available': {'ru': 'Груз на станции', 'en': 'Available cargo'},
    'st_no_cargo': {'ru': 'Груза нет — загляните позже', 'en': 'No cargo — check back later'},
    'st_your_cargo': {'ru': 'Ваш груз', 'en': 'Your cargo'},
    'st_empty': {'ru': 'Пусто — возьмите груз', 'en': 'Empty — pick up some cargo'},
    'st_deliver': {'ru': 'Доставить', 'en': 'Deliver'},
    'st_deliver_here': {'ru': 'ДОСТАВИТЬ ЗДЕСЬ', 'en': 'DELIVER HERE'},
    'st_destination': {'ru': 'Везти на', 'en': 'Destination'},
    'st_reward': {'ru': 'Награда', 'en': 'Reward'},
    'st_save_game': {'ru': 'Сохранить игру', 'en': 'Save game'},
    'st_load_game': {'ru': 'Загрузить игру', 'en': 'Load game'},
    'st_save_hint': {'ru': 'Сохраняться можно на любой станции',
                     'en': 'You can save at any station'},
    'st_close_hint': {'ru': 'Esc / E — закрыть · Tab — вкладка · мышь работает',
                      'en': 'Esc / E — close · Tab — tab · mouse works'},
    'st_platform': {'ru': 'Платформа', 'en': 'Platform'},
    'st_leave_cargo_note': {
        'ru': 'Груз остался в вагоне: {cargo}',
        'en': 'Left in your wagon: {cargo}',
    },
    'st_click_hint': {'ru': 'Клик мышью или цифры 1-6', 'en': 'Click or press 1-6'},

    # ── Сообщения ────────────────────────────────
    'msg_welcome': {'ru': 'Добро пожаловать, {name}! Возьмите груз на станции (E).',
                    'en': 'Welcome, {name}! Pick up cargo at a station (E).'},
    'msg_loaded': {'ru': 'Игра загружена. С возвращением, {name}!',
                   'en': 'Game loaded. Welcome back, {name}!'},
    'msg_load_error': {'ru': 'Ошибка загрузки', 'en': 'Load error'},
    'msg_stop_first': {'ru': 'Сначала остановитесь', 'en': 'Stop the train first'},
    'msg_no_station': {'ru': 'Станции рядом нет', 'en': 'No station nearby'},
    'msg_wait_tow': {'ru': 'Дождитесь эвакуатора', 'en': 'Wait for the tow truck'},
    'msg_saved': {'ru': 'Игра сохранена', 'en': 'Game saved'},
    'msg_save_at_station': {'ru': 'Сохраняйтесь на станции', 'en': 'Save at a station'},
    'msg_save_error': {'ru': 'Ошибка сохранения', 'en': 'Save error'},
    'msg_cooling_on': {'ru': 'Охлаждение включено', 'en': 'Coolant on'},
    'msg_cooling_off': {'ru': 'Охлаждение выключено', 'en': 'Coolant off'},
    'msg_no_coolant': {'ru': 'Нет охлаждающей жидкости', 'en': 'No coolant left'},
    'msg_not_enough_money': {'ru': 'Не хватает денег', 'en': 'Not enough money'},
    'msg_tank_full': {'ru': 'Бак полон', 'en': 'Tank is full'},
    'msg_refueled': {'ru': 'Заправлено на {cost}$', 'en': 'Refueled for ${cost}'},
    'msg_coolant_added': {'ru': 'ОЖ долита на {cost}$', 'en': 'Coolant added for ${cost}'},
    'msg_delivered': {'ru': 'Доставлено: {names} +{reward}$',
                      'en': 'Delivered: {names} +${reward}'},
    'msg_delivered_short': {'ru': 'Груз доставлен +{reward}$', 'en': 'Cargo delivered +${reward}'},
    'msg_new_wagon': {'ru': 'Новый вагон! Всего: {count}', 'en': 'New wagon! Total: {count}'},
    'msg_cargo_taken': {'ru': 'Груз принят', 'en': 'Cargo loaded'},
    'msg_no_cargo_for_station': {'ru': 'Для этой станции груза нет',
                                 'en': 'No cargo for this station'},
    'msg_no_space': {'ru': 'Нет места — нужен грузовой отсек',
                     'en': 'No space — upgrade your cargo hold'},
    'msg_cargo_left': {'ru': 'В вагоне остался груз: {names}',
                       'en': 'Still in the wagon: {names}'},
    'msg_cargo_left_all': {'ru': 'Здесь выгружен весь груз',
                           'en': 'All cargo unloaded here'},
    'msg_station_cargo_left': {'ru': 'Вы уехали без груза — на «{name}» осталось {count} ед.',
                               'en': 'You left without cargo — {count} units left at {name}'},
    'msg_cargo_gone': {'ru': 'Груз на «{name}» обновлён', 'en': 'Cargo at {name} was refreshed'},
    'msg_cargo_pickup': {'ru': 'Взят груз: {name}\nВезти: {dest} [{num}]\nНаграда: {reward}$',
                         'en': 'Cargo loaded: {name}\nDestination: {dest} [{num}]\nReward: ${reward}'},
    'msg_tow_called': {'ru': 'Эвакуатор вызван → {station} (−{price}$)',
                       'en': 'Tow truck called → {station} (−${price})'},
    'msg_tow_need_money': {'ru': 'Нужно {price}$', 'en': 'Need ${price}'},
    'msg_tow_active': {'ru': 'Эвакуатор уже в пути', 'en': 'Tow truck is already coming'},
    'msg_tow_speed': {'ru': 'Слишком быстро для эвакуатора (<{speed} км/ч)',
                      'en': 'Too fast for the tow truck (<{speed} km/h)'},
    'msg_tow_ok': {'ru': 'Поезд в порядке', 'en': 'The train is fine'},
    'msg_upgrade_bought': {'ru': '{name} → ур.{level} (−{price}$)',
                           'en': '{name} → lvl {level} (−${price})'},
    'msg_upgrade_max': {'ru': 'Максимальный уровень', 'en': 'Already max level'},
    'msg_upgrade_money': {'ru': 'Нужно {price}$', 'en': 'Need ${price}'},

    # ── Тревоги ──────────────────────────────────
    'alert_broken': {'ru': 'ДВИГАТЕЛЬ СЛОМАН', 'en': 'ENGINE BROKEN'},
    'alert_overheat': {'ru': 'ПЕРЕГРЕВ', 'en': 'OVERHEATING'},
    'alert_no_fuel': {'ru': 'НЕТ ТОПЛИВА', 'en': 'OUT OF FUEL'},
    'alert_low_fuel': {'ru': 'Мало топлива', 'en': 'Low fuel'},
    'alert_no_coolant': {'ru': 'НЕТ ОЖ', 'en': 'NO COOLANT'},
    'hint_broken': {'ru': 'T — вызов эвакуатора', 'en': 'T — call the tow truck'},
    'hint_overheat': {'ru': 'C — включить охлаждение', 'en': 'C — turn on coolant'},
    'hint_fuel': {'ru': 'Доезжайте до станции', 'en': 'Reach a station'},

    # ── Эвакуатор ────────────────────────────────
    'tow_to_train': {'ru': 'Эвакуатор едет к вам…', 'en': 'Tow truck on the way…'},
    'tow_repairing': {'ru': 'Ремонт… {sec} с', 'en': 'Repairing… {sec}s'},
    'tow_carrying': {'ru': 'Буксировка → {station}', 'en': 'Towing → {station}'},
    'tow_label': {'ru': 'ЭВАКУАТОР', 'en': 'TOW'},

    # ── Пауза ────────────────────────────────────
    'pause_title': {'ru': 'Пауза', 'en': 'Paused'},
    'pause_resume': {'ru': 'Продолжить', 'en': 'Resume'},
    'pause_save': {'ru': 'Сохранить', 'en': 'Save game'},
    'pause_language': {'ru': 'Сменить язык', 'en': 'Switch language'},
    'pause_quit': {'ru': 'Выйти в меню', 'en': 'Exit to menu'},
    'pause_hint': {'ru': 'Esc — вернуться в игру', 'en': 'Esc — back to the game'},
    'pause_saved': {'ru': 'Сохранено', 'en': 'Saved'},

    # ── Прочее ───────────────────────────────────
    'unit_km': {'ru': 'км', 'en': 'km'},
    'unit_kmh': {'ru': 'км/ч', 'en': 'km/h'},
    'unit_c': {'ru': '°C', 'en': '°C'},
    'yes': {'ru': 'Да', 'en': 'Yes'},
    'no': {'ru': 'Нет', 'en': 'No'},
    'on': {'ru': 'Вкл', 'en': 'On'},
    'off': {'ru': 'Выкл', 'en': 'Off'},
}
