"""Система сохранения и загрузки"""
import json
import os
from datetime import datetime
from config import SAVE_DIR, VERSION

SETTINGS_FILENAME = 'settings.json'


def get_save_path(player_name):
    """Путь к файлу сохранения"""
    safe_name = "".join(c for c in (player_name or '') if c.isalnum() or c in (' ', '_', '-')).strip()
    safe_name = safe_name.replace(' ', '_') or "player"
    return os.path.join(SAVE_DIR, f"{safe_name}.json")


def save_game(player_name, train, cargo_manager, time_of_day):
    """Сохранить игру"""
    data = {
        'version': VERSION,
        'player_name': player_name,
        'save_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        
        # Поезд
        'train': {
            'x': train.x,
            'money': train.money,
            'fuel': train.fuel,
            'coolant': train.coolant,
            'engine_temp': train.engine_temp,
            'distance_traveled': train.distance_traveled,
            'deliveries_done': train.deliveries_done,
            'total_earned': train.total_earned,
            'upgrades': train.upgrades,
            'num_wagons': train.num_wagons,
        },
        
        # Грузы
        'cargo': {
            'carried': [
                {
                    'type_id': c.cargo_type.get('id'),
                    'type_name': c.cargo_type['name']['ru'],
                    'origin_index': c.origin_index,
                    'dest_index': c.dest_index,
                    'quantity': c.quantity,
                    'reward': c.reward,
                }
                for c in cargo_manager.carried_cargos
            ],
            'max_slots': cargo_manager.max_cargo_slots,
        },
        
        # Время суток
        'time_of_day': time_of_day,
    }
    
    path = get_save_path(player_name)
    try:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except OSError:
        return False

    return True


def load_game(player_name):
    """Загрузить игру"""
    path = get_save_path(player_name)
    
    if not os.path.exists(path):
        return None

    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict):
        return None

    return data


def _is_save_data(data):
    """Отличить файл сохранения от настроек и прочих JSON-файлов."""
    if not isinstance(data, dict):
        return False
    train = data.get('train')
    return isinstance(train, dict) and isinstance(data.get('player_name'), str) \
        and bool(data['player_name'].strip())


def list_saves():
    """Список всех сохранений"""
    saves = []

    if not os.path.exists(SAVE_DIR):
        return saves

    for filename in os.listdir(SAVE_DIR):
        if not filename.endswith('.json') or filename == SETTINGS_FILENAME:
            continue
        path = os.path.join(SAVE_DIR, filename)
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            if not _is_save_data(data):
                continue
            train = data['train']
            saves.append({
                'filename': filename,
                'player_name': data['player_name'],
                'save_time': data.get('save_time', ''),
                'money': train.get('money', 0),
                'deliveries': train.get('deliveries_done', 0),
            })
        except (OSError, ValueError, TypeError, AttributeError):
            continue

    return sorted(saves, key=lambda x: x['save_time'], reverse=True)


def delete_save_file(filename):
    """Удалить сохранение по имени файла из list_saves()."""
    safe = os.path.basename(filename or '')
    if not safe.endswith('.json') or safe == SETTINGS_FILENAME:
        return False
    path = os.path.join(SAVE_DIR, safe)
    if os.path.isfile(path):
        os.remove(path)
        return True
    return False


def delete_save(player_name):
    """Удалить сохранение по имени игрока"""
    return delete_save_file(os.path.basename(get_save_path(player_name)))