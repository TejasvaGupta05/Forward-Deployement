import json
from typing import Any

import httpx


class WeatherAPI:
    definition = {
        "type": "function",
        "name": "weather",
        "description": "Get the current weather for a city.",
        "parameters": {
            "type": "object",
            "properties": {"city": {"type": "string"}},
            "required": ["city"],
            "additionalProperties": False,
        },
        "strict": True,
    }

    def execute(self, arguments: str | dict[str, Any]) -> dict[str, Any]:
        args = json.loads(arguments) if isinstance(arguments, str) else arguments
        city = args.get("city")
        if not isinstance(city, str) or not city.strip():
            raise ValueError("City must be a non-empty string.")

        location_response = httpx.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city.strip(), "count": 1, "language": "en", "format": "json"},
            timeout=10,
        )
        location_response.raise_for_status()
        locations = location_response.json().get("results", [])
        if not locations:
            raise ValueError(f"No location found for {city}.")

        location = locations[0]
        weather_response = httpx.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": location["latitude"],
                "longitude": location["longitude"],
                "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
            },
            timeout=10,
        )
        weather_response.raise_for_status()
        current = weather_response.json().get("current")
        if not isinstance(current, dict):
            raise ValueError("Weather data is unavailable for this location.")

        return {
            "location": ", ".join(
                part for part in (location.get("name"), location.get("country")) if part
            ),
            **current,
        }
