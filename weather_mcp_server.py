"""Weather MCP Server using FastMCP.

Provides three MCP tools for weather queries:
1. get_current_weather - Current conditions for a location
2. get_forecast - Multi-day forecast
3. predict_umbrella_needed - Smart recommendation based on precipitation

Based on the Databricks MCP server pattern from Day 3 homework.
"""

import os
import json
from datetime import datetime, timedelta
from typing import Optional

from fastmcp import FastMCP
from weather_broker import WeatherBroker, WeatherBrokerError

# Initialize FastMCP server
mcp = FastMCP("Weather Forecast Service")

# Initialize weather broker (singleton pattern)
_broker: Optional[WeatherBroker] = None

def create_app():
    """Factory function to create ASGI app for uvicorn."""
    return mcp.get_asgi_app()

# Export the app directly for uvicorn
app = create_app()


def get_broker() -> WeatherBroker:
    """Lazy initialization of weather broker."""
    global _broker
    if _broker is None:
        _broker = WeatherBroker()
    return _broker


@mcp.tool()
def get_current_weather(location: str) -> str:
    """Get current weather conditions for a location.
    
    Fetches real-time temperature, humidity, wind speed, precipitation,
    and general weather conditions from Open-Meteo API.
    
    Args:
        location: City name (e.g., "Chicago", "London", "Tokyo") or 
                 "City, Country" format (e.g., "Paris, France")
    
    Returns:
        JSON string with current weather data:
        {
            "location": {"name": str, "country": str},
            "current": {
                "temperature_c": float,
                "temperature_f": float,
                "conditions": str (e.g., "Clear sky", "Moderate rain"),
                "humidity": int (0-100),
                "wind_speed_kmh": float,
                "wind_speed_mph": float,
                "precipitation_mm": float,
                "cloud_cover": int (0-100),
                "time": str (ISO timestamp)
            }
        }
        
        Or error JSON: {"error": str} if location not found or API fails.
    
    Example:
        >>> get_current_weather("Chicago")
        '{"location": {"name": "Chicago", "country": "United States"}, ...}'
    """
    try:
        broker = get_broker()
        result = broker.get_current_weather(location)
        return json.dumps(result, indent=2)
    except WeatherBrokerError as e:
        return json.dumps({"error": str(e)}, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Unexpected error: {str(e)}"}, indent=2)


@mcp.tool()
def get_forecast(location: str, days: int = 7) -> str:
    """Get multi-day weather forecast for a location.
    
    Fetches daily high/low temperatures, precipitation probability,
    expected rainfall, and general conditions for the next N days.
    
    Args:
        location: City name (e.g., "Austin", "Berlin, Germany")
        days: Number of forecast days (1-16, default 7).
              Values outside this range will be clamped.
    
    Returns:
        JSON string with forecast data:
        {
            "location": {"name": str, "country": str},
            "forecast": [
                {
                    "date": str (YYYY-MM-DD),
                    "temp_max_c": float,
                    "temp_max_f": float,
                    "temp_min_c": float,
                    "temp_min_f": float,
                    "precipitation_chance": int (0-100),
                    "precipitation_mm": float,
                    "conditions": str,
                    "wind_speed_max_kmh": float,
                    "wind_speed_max_mph": float
                },
                ... (one entry per day)
            ]
        }
        
        Or error JSON: {"error": str} if location not found or API fails.
    
    Example:
        >>> get_forecast("Seattle", 3)
        '{"location": {"name": "Seattle", ...}, "forecast": [...]}'
    """
    try:
        broker = get_broker()
        result = broker.get_forecast(location, days)
        return json.dumps(result, indent=2)
    except WeatherBrokerError as e:
        return json.dumps({"error": str(e)}, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Unexpected error: {str(e)}"}, indent=2)


@mcp.tool()
def predict_umbrella_needed(
    location: str, 
    date: Optional[str] = None,
    threshold_percent: int = 40
) -> str:
    """Predict if an umbrella is needed for a location on a specific date.
    
    This is a derived prediction tool that applies a simple decision rule:
    - If precipitation chance > threshold (default 40%), recommend umbrella
    - Also considers total expected rainfall (>= 2mm triggers recommendation)
    
    This demonstrates reasoning on top of raw forecast data, rather than
    just passing through API results.
    
    Args:
        location: City name (e.g., "Boston", "Madrid")
        date: Target date in YYYY-MM-DD format (e.g., "2026-08-10").
              If None or "tomorrow", uses tomorrow's date.
              Must be within the next 16 days.
        threshold_percent: Precipitation probability threshold (0-100, default 40).
                          Above this value, umbrella is recommended.
    
    Returns:
        JSON string with recommendation:
        {
            "location": {"name": str, "country": str},
            "date": str (YYYY-MM-DD),
            "recommendation": str ("Yes, bring an umbrella" or "No umbrella needed"),
            "reasoning": str (explanation of the decision),
            "forecast_details": {
                "precipitation_chance": int,
                "precipitation_mm": float,
                "conditions": str,
                "temp_max_c": float,
                "temp_min_c": float
            },
            "decision_rule": str (description of threshold logic)
        }
        
        Or error JSON: {"error": str} if location/date invalid or API fails.
    
    Example:
        >>> predict_umbrella_needed("Portland", "2026-08-15")
        '{"recommendation": "Yes, bring an umbrella", "reasoning": ...}'
    """
    try:
        broker = get_broker()
        
        # Parse target date
        if date is None or date.lower() == "tomorrow":
            target_date = (datetime.now() + timedelta(days=1)).date()
        else:
            try:
                target_date = datetime.strptime(date, "%Y-%m-%d").date()
            except ValueError:
                return json.dumps({
                    "error": f"Invalid date format '{date}'. Use YYYY-MM-DD (e.g., '2026-08-15')"
                }, indent=2)
        
        # Check if date is in valid range (next 16 days)
        days_ahead = (target_date - datetime.now().date()).days
        if days_ahead < 0:
            return json.dumps({
                "error": f"Date {target_date} is in the past. Please provide a future date."
            }, indent=2)
        if days_ahead > 16:
            return json.dumps({
                "error": f"Date {target_date} is too far in the future. Maximum 16 days ahead."
            }, indent=2)
        
        # Fetch forecast
        forecast_data = broker.get_forecast(location, days=min(days_ahead + 1, 16))
        
        # Find the matching date in forecast
        target_date_str = target_date.strftime("%Y-%m-%d")
        day_forecast = None
        for day in forecast_data["forecast"]:
            if day["date"] == target_date_str:
                day_forecast = day
                break
        
        if not day_forecast:
            return json.dumps({
                "error": f"No forecast data available for {target_date_str}"
            }, indent=2)
        
        # Apply decision logic
        precip_chance = day_forecast["precipitation_chance"]
        precip_mm = day_forecast["precipitation_mm"]
        
        # Decision rule: umbrella needed if EITHER condition is true:
        # 1. Precipitation chance > threshold
        # 2. Expected rainfall >= 2mm
        needs_umbrella = precip_chance > threshold_percent or precip_mm >= 2.0
        
        if needs_umbrella:
            recommendation = "Yes, bring an umbrella"
            if precip_chance > threshold_percent and precip_mm >= 2.0:
                reasoning = (
                    f"High chance of rain ({precip_chance}% > {threshold_percent}% threshold) "
                    f"with significant rainfall expected ({precip_mm}mm). "
                    f"Conditions: {day_forecast['conditions']}."
                )
            elif precip_chance > threshold_percent:
                reasoning = (
                    f"Precipitation probability is {precip_chance}%, "
                    f"which exceeds the {threshold_percent}% threshold. "
                    f"Conditions: {day_forecast['conditions']}."
                )
            else:
                reasoning = (
                    f"Expected rainfall is {precip_mm}mm (>= 2mm threshold), "
                    f"even though probability is only {precip_chance}%. "
                    f"Conditions: {day_forecast['conditions']}."
                )
        else:
            recommendation = "No umbrella needed"
            reasoning = (
                f"Low precipitation chance ({precip_chance}% <= {threshold_percent}% threshold) "
                f"and minimal expected rainfall ({precip_mm}mm < 2mm). "
                f"Conditions: {day_forecast['conditions']}. You should be fine without an umbrella."
            )
        
        result = {
            "location": forecast_data["location"],
            "date": target_date_str,
            "recommendation": recommendation,
            "reasoning": reasoning,
            "forecast_details": {
                "precipitation_chance": precip_chance,
                "precipitation_mm": precip_mm,
                "conditions": day_forecast["conditions"],
                "temp_max_c": day_forecast["temp_max_c"],
                "temp_max_f": day_forecast["temp_max_f"],
                "temp_min_c": day_forecast["temp_min_c"],
                "temp_min_f": day_forecast["temp_min_f"]
            },
            "decision_rule": (
                f"Umbrella recommended if: (precipitation_chance > {threshold_percent}%) "
                f"OR (expected_rainfall >= 2mm)"
            )
        }
        
        return json.dumps(result, indent=2)
        
    except WeatherBrokerError as e:
        return json.dumps({"error": str(e)}, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Unexpected error: {str(e)}"}, indent=2)


if __name__ == "__main__":
    # Run the MCP server in streaming mode
    # This will be launched by Databricks Apps via uvicorn
    import uvicorn
    
    # Get port from environment (Databricks Apps sets this)
    port = int(os.environ.get("PORT", 8000))
    
    print(f"Starting Weather MCP Server on port {port}...")
    print(f"Available tools: get_current_weather, get_forecast, predict_umbrella_needed")
    
    uvicorn.run(
        mcp.get_asgi_app(),
        host="0.0.0.0",
        port=port,
        log_level="info"
    )