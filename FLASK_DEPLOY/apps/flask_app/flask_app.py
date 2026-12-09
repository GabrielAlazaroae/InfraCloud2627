import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import requests
from flask import Flask, render_template

LAT, LON, PLACE = 50.8503, 4.3517, "Brussel"

# WMO weather codes (Open-Meteo) -> korte tekst
WEER = {0: "Onbewolkt", 1: "Overwegend helder", 2: "Half bewolkt", 3: "Bewolkt",
        45: "Mist", 48: "Rijpmist", 51: "Lichte motregen", 53: "Motregen",
        55: "Zware motregen", 61: "Lichte regen", 63: "Regen", 65: "Zware regen",
        71: "Lichte sneeuw", 73: "Sneeuw", 75: "Zware sneeuw", 80: "Regenbuien",
        81: "Regenbuien", 82: "Zware regenbuien", 95: "Onweer", 96: "Onweer met hagel",
        99: "Zwaar onweer met hagel"}

microweb_app = Flask(__name__)


_pool = ThreadPoolExecutor(max_workers=1)
_cache = {"t": 0.0, "v": None}
CACHE_SECONDS = 600


def get_weather():
    # Zonder internet blokkeert de DNS-lookup ~20 s: max 3 s wachten en resultaat 10 min cachen.
    if time.time() - _cache["t"] < CACHE_SECONDS:
        return _cache["v"]
    try:
        v = _pool.submit(_fetch_weather).result(timeout=3)
    except Exception:
        v = None
    _cache.update(t=time.time(), v=v)
    return v


def _fetch_weather():
    try:
        r = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={"latitude": LAT, "longitude": LON,
                    "current": "temperature_2m,wind_speed_10m,weather_code"},
            timeout=5)
        r.raise_for_status()
        c = r.json()["current"]
        return {"temp": c["temperature_2m"], "wind": c["wind_speed_10m"],
                "tekst": WEER.get(c["weather_code"], f"Code {c['weather_code']}")}
    except Exception:
        return None


@microweb_app.route("/")
def index():
    return render_template("index.html",
                           nu=datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
                           weer=get_weather(), lat=LAT, lon=LON, place=PLACE)


@microweb_app.route("/favicon.ico")
def favicon():
    return "", 204  # geen icoon: voorkomt een 404 in de log


if __name__ == "__main__":
    microweb_app.run(host="0.0.0.0", port=5050)
