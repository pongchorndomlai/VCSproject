import json
import urllib.request
from datetime import datetime
from PyQt5.QtCore import QThread, pyqtSignal

CITIES = {
    "Bangkok": (13.7563, 100.5018),
    "Chiang Mai": (18.7883, 98.9853),
    "Phuket": (7.8804, 98.3923),
    "Pattaya": (12.9236, 100.8825),
    "Khon Kaen": (16.4322, 102.8236),
    "Singapore": (1.3521, 103.8198),
    "Tokyo": (35.6762, 139.6503),
    "London": (51.5072, -0.1276),
}

# WMO Weather interpretation codes (Open-Meteo standard)
WEATHER_CODES = {
    0: ("Clear sky", "☀️", "🌙"),
    1: ("Mainly clear", "🌤️", "🌙"),
    2: ("Partly cloudy", "⛅", "☁️"),
    3: ("Overcast", "☁️", "☁️"),
    45: ("Fog", "🌫️", "🌫️"),
    48: ("Rime fog", "🌫️", "🌫️"),
    51: ("Light drizzle", "🌦️", "🌧️"),
    53: ("Drizzle", "🌦️", "🌧️"),
    55: ("Heavy drizzle", "🌧️", "🌧️"),
    61: ("Light rain", "🌦️", "🌧️"),
    63: ("Moderate rain", "🌧️", "🌧️"),
    65: ("Heavy rain", "🌧️", "🌧️"),
    80: ("Rain showers", "🌦️", "🌧️"),
    81: ("Heavy showers", "🌧️", "🌧️"),
    82: ("Violent showers", "⛈️", "⛈️"),
    95: ("Thunderstorm", "⛈️", "⛈️"),
    96: ("Thunderstorm + hail", "⛈️", "⛈️"),
    99: ("Severe thunderstorm", "⛈️", "⛈️"),
}


def get_weather(city: str = "Bangkok") -> str:
    lat, lon = CITIES.get(city, CITIES["Bangkok"])
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        f"&current=temperature_2m,relative_humidity_2m,apparent_temperature,"
        f"is_day,weather_code,wind_speed_10m&timezone=auto"
    )
    try:
        with urllib.request.urlopen(url, timeout=6) as res:
            data = json.loads(res.read().decode("utf-8"))
            cur = data["current"]

            temp = round(cur["temperature_2m"], 1)
            feels = round(cur["apparent_temperature"], 1)
            humidity = int(round(cur["relative_humidity_2m"]))
            wind = round(cur["wind_speed_10m"])
            code = int(cur.get("weather_code", 0))
            is_day = bool(cur.get("is_day", 1))

            desc, day_icon, night_icon = WEATHER_CODES.get(code, ("Clear", "🌤️", "🌙"))
            icon = day_icon if is_day else night_icon
            updated = datetime.now().strftime("%H:%M")

            return (
                f"{icon} {city}: {temp}°C (Feels {feels}°C) · "
                f"{desc} · 💧 {humidity}% · 💨 {wind} km/h · {updated}"
            )
    except Exception:
        return f"⚠️ {city}: Offline / Unable to fetch weather"


class WeatherWorker(QThread):
    """Fetch live weather in the background so the stopwatch never stutters."""
    finished = pyqtSignal(str)

    def __init__(self, city: str = "Bangkok"):
        super().__init__()
        self.city = city

    def run(self):
        self.finished.emit(get_weather(self.city))
