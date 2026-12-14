import datetime

import httpx

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

weather_code_mapping = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm (slight or moderate)",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail"
}


def _format_clock(iso_time: str) -> str:
    """Turns an ISO timestamp like '2026-11-27T06:36' into '6:36 AM'."""
    return datetime.datetime.fromisoformat(iso_time).strftime("%I:%M %p").lstrip("0")


def get_weather(city: str) -> str:
    """
    Gets the current weather and today's forecast for a city, using the Open-Meteo API.
    Use for questions about current conditions, temperature, rain, UV, sunrise, or sunset.

    Args:
        city: The city name, e.g. "Los Angeles" or "Paris"
    """
    geo_response = httpx.get(GEOCODING_URL, params={"name": city, "count": 1}, timeout=10.0)
    geo_response.raise_for_status()
    results = geo_response.json().get("results")

    if not results:
        return f"Error: Could not find a city named '{city}'. Check the spelling or try a nearby larger city."

    place = results[0]
    place_name = ", ".join(part for part in (place["name"], place.get("admin1"), place.get("country_code")) if part)

    forecast_response = httpx.get(
        FORECAST_URL,
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,weather_code,wind_speed_10m",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,uv_index_max,sunrise,sunset",
            "timezone": "auto",
            "temperature_unit": "fahrenheit",
            "wind_speed_unit": "mph",
            "forecast_days": 1
        },
        timeout=10.0
    )
    forecast_response.raise_for_status()
    forecast = forecast_response.json()

    current = forecast["current"]
    today = {key: values[0] for key, values in forecast["daily"].items()}  # daily values are lists; [0] is today

    conditions = weather_code_mapping.get(current["weather_code"], "Unknown conditions")
    now_text = f"{current['temperature_2m']:.0f}°F, {conditions.lower()}, wind {current['wind_speed_10m']:.0f} mph"
    today_text = (
        f"high {today['temperature_2m_max']:.0f} / low {today['temperature_2m_min']:.0f}°F, "
        f"{today['precipitation_probability_max']}% chance of rain, UV index {today['uv_index_max']:.0f}, "
        f"sunrise {_format_clock(today['sunrise'])}, sunset {_format_clock(today['sunset'])}"
    )

    return f"{place_name}: {now_text}. Today: {today_text}."
