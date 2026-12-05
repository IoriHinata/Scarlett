"""Загрузка и сохранение конфигурации миссии."""
import json
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parents[1] / "config" / "mission_config.json"
DEFAULT_CONFIG = {
    "mission_name": "Парадокс 11.34ω", "departure": "Звезда X (5 св. лет от TON 618)",
    "destination": "Система Сириуса", "starting_mass_kg": 4.5e12, "hull_length_m": 12000,
    "hull_diameter_m": 1000, "fuel_kg": 4.0e12, "max_speed_c": 0.015,
    "acceleration_years": 15, "cruise_years": 570, "archive_capsules": 5,
    "colonist_minds": 2000, "library_bytes": 4.2e18, "factory_drones": 2,
    "terraformers": 1500
}

def load_config(path=CONFIG_PATH):
    path = Path(path)
    if not path.exists():
        save_config(DEFAULT_CONFIG, path)
    with path.open(encoding="utf-8") as f:
        data = json.load(f)
    return {**DEFAULT_CONFIG, **data}

def save_config(data, path=CONFIG_PATH):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
