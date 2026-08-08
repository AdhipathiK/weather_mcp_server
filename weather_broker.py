"""Weather API broker for Open-Meteo.

This module handles all HTTP calls to the Open-Meteo API and returns
clean Python dictionaries. No raw requests calls should appear in
the MCP tool functions.

Open-Meteo API docs: https://open-meteo.com/en/docs
"""

import requests
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta


class WeatherBrokerError(Exception):
    """Custom exception for weather broker errors."""
    pass


class WeatherBroker:
    """Adapter for Open-Meteo weather API."""
    
    BASE_URL = "https://api.open-meteo.com/v1"
    GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
    
    def __init__(self):
        """Initialize the weather broker.
        
        Note: Open-Meteo requires no API key for non-commercial use.
        """
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "DatabricksWeatherMCPServer/1.0"
        })
    
    def _geocode_location(self, location: str) -> Dict[str, Any]:
        """Convert a location string to lat/lon coordinates.
        
        Args:
            location: City name (e.g., "Chicago", "London, UK")
            
        Returns:
            Dict with 'latitude', 'longitude', 'name', 'country'
            
        Raises:
            WeatherBrokerError: If location cannot be found
        """
        try:
            response = self.session.get(
                self.GEOCODING_URL,
                params={
                    "name": location,
                    "count": 1,
                    "language": "en",
                    "format": "json"
                },
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            
            if not data.get("results"):
                raise WeatherBrokerError(f"Location '{location}' not found")
            
            result = data["results"][0]
            return {
                "latitude": result["latitude"],
                "longitude": result["longitude"],
                "name": result["name"],
                "country": result.get("country", "Unknown"),
                "timezone": result.get("timezone", "UTC")
            }
            
        except requests.RequestException as e:
            raise WeatherBrokerError(f"Geocoding API error: {str(e)}")
    
    def get_current_weather(self, location: str) -> Dict[str, Any]:
        """Fetch current weather conditions for a location.
        
        Args:
            location: City name or "lat,lon" coordinates
            
        Returns:
            Dict with current weather data:
            {
                "location": {"name": str, "country": str, "latitude": float, "longitude": float},
                "current": {
                    "temperature_c": float,
                    "temperature_f": float,
                    "conditions": str,
                    "humidity": int,
                    "wind_speed_kmh": float,
                    "wind_speed_mph": float,
                    "precipitation_mm": float,
                    "cloud_cover": int,
                    "time": str (ISO format)
                }
            }
            
        Raises:
            WeatherBrokerError: If API call fails
        """
        # Geocode the location first
        geo = self._geocode_location(location)
        
        try:
            response = self.session.get(
                f"{self.BASE_URL}/forecast",
                params={
                    "latitude": geo["latitude"],
                    "longitude": geo["longitude"],
                    "current": [
                        "temperature_2m",
                        "relative_humidity_2m",
                        "precipitation",
                        "weather_code",
                        "cloud_cover",
                        "wind_speed_10m"
                    ],
                    "temperature_unit": "celsius",
                    "wind_speed_unit": "kmh",
                    "timezone": "auto"
                },
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            
            current = data.get("current", {})
            temp_c = current.get("temperature_2m", 0)
            
            return {
                "location": {
                    "name": geo["name"],
                    "country": geo["country"],
                    "latitude": geo["latitude"],
                    "longitude": geo["longitude"]
                },
                "current": {
                    "temperature_c": round(temp_c, 1),
                    "temperature_f": round(temp_c * 9/5 + 32, 1),
                    "conditions": self._decode_weather_code(current.get("weather_code", 0)),
                    "humidity": current.get("relative_humidity_2m", 0),
                    "wind_speed_kmh": round(current.get("wind_speed_10m", 0), 1),
                    "wind_speed_mph": round(current.get("wind_speed_10m", 0) * 0.621371, 1),
                    "precipitation_mm": current.get("precipitation", 0),
                    "cloud_cover": current.get("cloud_cover", 0),
                    "time": current.get("time", "")
                }
            }
            
        except requests.RequestException as e:
            raise WeatherBrokerError(f"Weather API error: {str(e)}")
    
    def get_forecast(self, location: str, days: int = 7) -> Dict[str, Any]:
        """Fetch weather forecast for a location.
        
        Args:
            location: City name or "lat,lon" coordinates
            days: Number of forecast days (1-16, default 7)
            
        Returns:
            Dict with forecast data:
            {
                "location": {"name": str, "country": str},
                "forecast": [
                    {
                        "date": str (YYYY-MM-DD),
                        "temp_max_c": float,
                        "temp_max_f": float,
                        "temp_min_c": float,
                        "temp_min_f": float,
                        "precipitation_chance": int,
                        "precipitation_mm": float,
                        "conditions": str,
                        "wind_speed_max_kmh": float,
                        "wind_speed_max_mph": float
                    },
                    ...
                ]
            }
            
        Raises:
            WeatherBrokerError: If API call fails
        """
        # Clamp days to valid range
        days = max(1, min(16, days))
        
        # Geocode the location first
        geo = self._geocode_location(location)
        
        try:
            response = self.session.get(
                f"{self.BASE_URL}/forecast",
                params={
                    "latitude": geo["latitude"],
                    "longitude": geo["longitude"],
                    "daily": [
                        "temperature_2m_max",
                        "temperature_2m_min",
                        "precipitation_sum",
                        "precipitation_probability_max",
                        "weather_code",
                        "wind_speed_10m_max"
                    ],
                    "temperature_unit": "celsius",
                    "wind_speed_unit": "kmh",
                    "timezone": "auto",
                    "forecast_days": days
                },
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            
            daily = data.get("daily", {})
            forecast_list = []
            
            for i in range(len(daily.get("time", []))):
                temp_max_c = daily["temperature_2m_max"][i]
                temp_min_c = daily["temperature_2m_min"][i]
                wind_max_kmh = daily["wind_speed_10m_max"][i]
                
                forecast_list.append({
                    "date": daily["time"][i],
                    "temp_max_c": round(temp_max_c, 1),
                    "temp_max_f": round(temp_max_c * 9/5 + 32, 1),
                    "temp_min_c": round(temp_min_c, 1),
                    "temp_min_f": round(temp_min_c * 9/5 + 32, 1),
                    "precipitation_chance": daily["precipitation_probability_max"][i],
                    "precipitation_mm": round(daily["precipitation_sum"][i], 1),
                    "conditions": self._decode_weather_code(daily["weather_code"][i]),
                    "wind_speed_max_kmh": round(wind_max_kmh, 1),
                    "wind_speed_max_mph": round(wind_max_kmh * 0.621371, 1)
                })
            
            return {
                "location": {
                    "name": geo["name"],
                    "country": geo["country"],
                    "latitude": geo["latitude"],
                    "longitude": geo["longitude"]
                },
                "forecast": forecast_list
            }
            
        except requests.RequestException as e:
            raise WeatherBrokerError(f"Forecast API error: {str(e)}")
    
    def _decode_weather_code(self, code: int) -> str:
        """Convert WMO weather code to human-readable string.
        
        WMO codes: https://open-meteo.com/en/docs
        """
        weather_codes = {
            0: "Clear sky",
            1: "Mainly clear",
            2: "Partly cloudy",
            3: "Overcast",
            45: "Foggy",
            48: "Depositing rime fog",
            51: "Light drizzle",
            53: "Moderate drizzle",
            55: "Dense drizzle",
            61: "Slight rain",
            63: "Moderate rain",
            65: "Heavy rain",
            71: "Slight snow",
            73: "Moderate snow",
            75: "Heavy snow",
            77: "Snow grains",
            80: "Slight rain showers",
            81: "Moderate rain showers",
            82: "Violent rain showers",
            85: "Slight snow showers",
            86: "Heavy snow showers",
            95: "Thunderstorm",
            96: "Thunderstorm with slight hail",
            99: "Thunderstorm with heavy hail"
        }
        return weather_codes.get(code, f"Unknown (code {code})")