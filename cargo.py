"""Система грузов с подробным описанием назначения"""
import random
from config import CARGO_TYPES, STATION_DEFINITIONS, LOOP_STATIONS


class Cargo:
    def __init__(self, cargo_type, origin_index, dest_index, quantity=1):
        self.cargo_type = cargo_type
        self.origin_index = origin_index
        self.dest_index = dest_index
        self.quantity = quantity
        self.total_weight = cargo_type['weight'] * quantity
        
        # Расчёт награды
        forward_dist = (dest_index - origin_index) % LOOP_STATIONS
        backward_dist = (origin_index - dest_index) % LOOP_STATIONS
        min_dist = min(forward_dist, backward_dist)
        self.reward = int(cargo_type['base_price'] * quantity * (1 + min_dist * 0.4))
        
        # Имена станций для отображения
        self.origin_name = STATION_DEFINITIONS[origin_index]['name']
        self.dest_name = STATION_DEFINITIONS[dest_index]['name']
        self.dest_biome = STATION_DEFINITIONS[dest_index]['biome']
    
    def get_name(self):
        return f"{self.cargo_type['name']} x{self.quantity}"
    
    def get_short_info(self):
        """Краткая информация для списка"""
        return f"{self.get_name()} → {self.dest_name} | {self.reward}$"
    
    def get_detailed_info(self):
        """Подробная информация с указанием куда везти"""
        return f"{self.get_name()} | Везти: {self.dest_name} (ст.{self.dest_index + 1}) | +{self.reward}$"
    
    def get_pickup_message(self):
        """Сообщение при взятии груза"""
        biome_hints = {
            'forest': '🌲 Лесная зона',
            'desert': '🏜 Пустыня',
            'winter': '❄ Зимний край',
            'swamp': '🌿 Болота',
            'mountains': '⛰ Горы',
        }
        biome_hint = biome_hints.get(self.dest_biome, '')
        return f"Взят груз: {self.get_name()}\nДоставить на станцию: {self.dest_name} [{self.dest_index + 1}]\n{biome_hint}\nНаграда: {self.reward}$"
    
    def get_destination_hint(self):
        """Подсказка о направлении"""
        return f"→ {self.dest_name} (ст.{self.dest_index + 1})"


class CargoManager:
    def __init__(self):
        self.num_stations = LOOP_STATIONS
        self.available_cargos = {}
        self.carried_cargos = []
        self.max_cargo_slots = 2
        self.total_weight = 0
        self.last_pickup_message = ""
        self.generate_all_cargos()
    
    def generate_all_cargos(self):
        for i in range(self.num_stations):
            self.generate_station_cargos(i)
    
    def generate_station_cargos(self, station_loop_index):
        """Генерация грузов для станции"""
        num_cargos = random.randint(3, 6)
        cargos = []
        for _ in range(num_cargos):
            cargo_type = random.choice(CARGO_TYPES)
            possible_dests = [j for j in range(self.num_stations) if j != station_loop_index]
            dest = random.choice(possible_dests)
            quantity = random.randint(1, 3)
            cargos.append(Cargo(cargo_type, station_loop_index, dest, quantity))
        self.available_cargos[station_loop_index] = cargos
    
    def pick_cargo(self, station_loop_index, cargo_idx):
        if len(self.carried_cargos) >= self.max_cargo_slots:
            return False, "Нет места! Улучшите грузовой отсек."
        
        cargos = self.available_cargos.get(station_loop_index, [])
        if cargo_idx < 0 or cargo_idx >= len(cargos):
            return False, "Неверный груз!"
        
        cargo = cargos.pop(cargo_idx)
        self.carried_cargos.append(cargo)
        self.update_weight()
        
        # Сохраняем подробное сообщение
        self.last_pickup_message = cargo.get_pickup_message()
        
        return True, self.last_pickup_message
    
    def deliver_cargo(self, station_loop_index):
        delivered = []
        remaining = []
        total_reward = 0
        
        for cargo in self.carried_cargos:
            if cargo.dest_index == station_loop_index:
                delivered.append(cargo)
                total_reward += cargo.reward
            else:
                remaining.append(cargo)
        
        self.carried_cargos = remaining
        self.update_weight()
        return delivered, total_reward
    
    def update_weight(self):
        self.total_weight = sum(c.total_weight for c in self.carried_cargos)
    
    def get_speed_penalty(self):
        return 1.0 / (1.0 + self.total_weight * 0.1)
    
    def refresh_station(self, station_loop_index):
        available = self.available_cargos.get(station_loop_index, [])
        if len(available) < 2:
            self.generate_station_cargos(station_loop_index)
    
    def get_destinations_summary(self):
        """Список пунктов назначения текущих грузов"""
        if not self.carried_cargos:
            return []
        return [cargo.get_destination_hint() for cargo in self.carried_cargos]