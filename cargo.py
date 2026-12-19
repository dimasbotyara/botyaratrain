"""Система грузов."""
import random

from config import (CARGO_TYPES, STATION_DEFINITIONS, LOOP_STATIONS,
                    STATION_SPACING, PIXELS_PER_METER)
import localization as L

KM_PER_STATION = STATION_SPACING / PIXELS_PER_METER / 1000.0


class Cargo:
    def __init__(self, cargo_type, origin_index, dest_index, quantity=1):
        self.cargo_type = cargo_type
        self.origin_index = origin_index
        self.dest_index = dest_index
        self.quantity = quantity
        self.total_weight = cargo_type['weight'] * quantity

        forward = (dest_index - origin_index) % LOOP_STATIONS
        backward = (origin_index - dest_index) % LOOP_STATIONS
        stops = min(forward, backward)
        distance_km = stops * KM_PER_STATION
        self.distance_km = distance_km
        self.reward = int(cargo_type['base_price'] * quantity * (1 + distance_km * 0.42))

        self.dest_biome = STATION_DEFINITIONS[dest_index]['biome']

    @property
    def origin_name(self):
        return L.pick(STATION_DEFINITIONS[self.origin_index]['name'])

    @property
    def dest_name(self):
        return L.pick(STATION_DEFINITIONS[self.dest_index]['name'])

    @property
    def display_name(self):
        return L.pick(self.cargo_type['name'])

    def get_name(self):
        return f"{self.display_name} ×{self.quantity}"

    def get_detailed_info(self):
        return (f"{self.get_name()} | {L.t('st_destination')}: {self.dest_name} "
                f"[{self.dest_index + 1}] | +{self.reward}$")

    def get_pickup_message(self):
        return L.t('msg_cargo_pickup', name=self.get_name(), dest=self.dest_name,
                   num=self.dest_index + 1, reward=self.reward)


class CargoManager:
    def __init__(self):
        self.num_stations = LOOP_STATIONS
        self.available_cargos = {}
        self.carried_cargos = []
        self.max_cargo_slots = 2
        self.total_weight = 0.0
        self.generate_all_cargos()

    def generate_all_cargos(self):
        for i in range(self.num_stations):
            self.generate_station_cargos(i)

    def generate_station_cargos(self, station_loop_index):
        num = random.randint(3, 5)
        cargos = []
        used = set()
        for _ in range(num):
            cargo_type = random.choice(CARGO_TYPES)
            possible = [j for j in range(self.num_stations) if j != station_loop_index]
            dest = random.choice(possible)
            if (cargo_type['id'], dest) in used:
                continue
            used.add((cargo_type['id'], dest))
            cargos.append(Cargo(cargo_type, station_loop_index, dest,
                                random.randint(1, 3)))
        self.available_cargos[station_loop_index] = cargos

    def pick_cargo(self, station_loop_index, cargo_idx):
        if len(self.carried_cargos) >= self.max_cargo_slots:
            return False, L.t('msg_no_space')
        cargos = self.available_cargos.get(station_loop_index, [])
        if cargo_idx < 0 or cargo_idx >= len(cargos):
            return False, "?"
        cargo = cargos.pop(cargo_idx)
        self.carried_cargos.append(cargo)
        self.update_weight()
        return True, cargo.get_pickup_message()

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
        return 1.0 / (1.0 + self.total_weight * 0.06)

    def refresh_station(self, station_loop_index):
        if len(self.available_cargos.get(station_loop_index, [])) < 2:
            self.generate_station_cargos(station_loop_index)
