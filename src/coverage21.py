"""Fixed, reproducible 21-city cohort. The UI still uses the complete 81-province catalog."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'data' / 'turkey_weather_dataset.csv'
DATA = ROOT / 'data' / 'turkey_weather_21.csv'
MODEL = ROOT / 'models' / 'rain_model_21.pkl'
REPORT = ROOT / 'docs' / 'metrics_21.json'
REGIONS = {
    "Marmara": ("İstanbul", "Bursa", "Edirne"),
    "Central Anatolia": ("Ankara", "Konya", "Kayseri"),
    "Aegean": ("İzmir", "Muğla", "Afyonkarahisar"),
    "Mediterranean": ("Antalya", "Adana", "Isparta"),
    "Black Sea": ("Trabzon", "Samsun", "Bolu"),
    "Eastern Anatolia": ("Erzurum", "Van", "Malatya"),
    "Southeastern Anatolia": ("Diyarbakır", "Şanlıurfa", "Gaziantep"),
}
ORIGINAL = tuple(group[0] for group in REGIONS.values())
CITY_REGION = {name: region for region, group in REGIONS.items() for name in group}
ADDED = tuple(name for name in CITY_REGION if name not in ORIGINAL)
START, END = '2020-01-01', '2025-12-31'
