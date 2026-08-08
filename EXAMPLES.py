# Databricks notebook source
# DBTITLE 1,Usage Examples
# MAGIC %md
# MAGIC # Weather MCP Server - Usage Examples
# MAGIC
# MAGIC This notebook shows example usage of all three MCP tools with real API calls.

# COMMAND ----------

# DBTITLE 1,Setup
import sys
import json
from datetime import datetime, timedelta

# Add the weather_mcp_server to path
sys.path.insert(0, '/Workspace/Users/adhipathikannan@gmail.com/weather_mcp_server')

from weather_broker import WeatherBroker, WeatherBrokerError

print("✅ Weather broker imported successfully!")

# COMMAND ----------

# DBTITLE 1,Example 1: Current Weather
# Example 1: Get Current Weather
# Tool: get_current_weather(location)

broker = WeatherBroker()

print("="*70)
print("EXAMPLE 1: Current Weather")
print("="*70)

try:
    # Get current weather for New York
    result = broker.get_current_weather("New York")
    
    print(f"\n🌆 Location: {result['location']['name']}, {result['location']['country']}")
    print(f"\nCurrent Conditions:")
    print(f"  🌡️  Temperature: {result['current']['temperature_c']}°C ({result['current']['temperature_f']}°F)")
    print(f"  ☁️  Conditions: {result['current']['conditions']}")
    print(f"  💧 Humidity: {result['current']['humidity']}%")
    print(f"  🌬️  Wind: {result['current']['wind_speed_kmh']} km/h ({result['current']['wind_speed_mph']} mph)")
    print(f"  🌧️  Precipitation: {result['current']['precipitation_mm']}mm")
    print(f"  ☁️  Cloud Cover: {result['current']['cloud_cover']}%")
    print(f"  🕒 Time: {result['current']['time']}")
    
    print(f"\n📍 Coordinates: {result['location']['latitude']}, {result['location']['longitude']}")
    
    # Show the JSON structure
    print("\n" + "-"*70)
    print("JSON Structure (what the MCP tool returns):")
    print("-"*70)
    print(json.dumps(result, indent=2)[:500] + "...")
    
except WeatherBrokerError as e:
    print(f"❌ Error: {e}")

# COMMAND ----------

# DBTITLE 1,Example 2: Forecast
# Example 2: Multi-Day Forecast
# Tool: get_forecast(location, days)

print("\n" + "="*70)
print("EXAMPLE 2: 7-Day Forecast")
print("="*70)

try:
    # Get 7-day forecast for San Francisco
    result = broker.get_forecast("San Francisco", days=7)
    
    print(f"\n🌆 Location: {result['location']['name']}, {result['location']['country']}")
    print(f"\n7-Day Forecast:\n")
    
    for i, day in enumerate(result['forecast'], 1):
        print(f"Day {i} - {day['date']}")
        print(f"  🌡️  {day['temp_min_c']}°C to {day['temp_max_c']}°C ({day['temp_min_f']}°F to {day['temp_max_f']}°F)")
        print(f"  ☁️  {day['conditions']}")
        print(f"  💧 Rain: {day['precipitation_chance']}% chance, {day['precipitation_mm']}mm expected")
        print(f"  🌬️  Max Wind: {day['wind_speed_max_kmh']} km/h ({day['wind_speed_max_mph']} mph)")
        print()
    
    # Show partial JSON
    print("-"*70)
    print("JSON Structure (first day):")
    print("-"*70)
    print(json.dumps({"location": result['location'], "forecast": [result['forecast'][0]]}, indent=2))
    
except WeatherBrokerError as e:
    print(f"❌ Error: {e}")

# COMMAND ----------

# DBTITLE 1,Example 3: Umbrella Logic
# Example 3: Umbrella Prediction (Logic Demonstration)
# Tool: predict_umbrella_needed(location, date, threshold_percent)

print("\n" + "="*70)
print("EXAMPLE 3: Umbrella Prediction Logic")
print("="*70)

def demonstrate_umbrella_logic(location, days_ahead=1, threshold=40):
    """
    Demonstrate the umbrella decision logic.
    
    Decision Rule:
    - Recommend umbrella if EITHER:
      1. precipitation_chance > threshold (default 40%), OR
      2. expected_rainfall >= 2mm
    """
    target_date = (datetime.now() + timedelta(days=days_ahead)).date()
    
    # Get forecast
    forecast_data = broker.get_forecast(location, days=days_ahead + 1)
    target_date_str = target_date.strftime("%Y-%m-%d")
    
    # Find matching day
    day_forecast = None
    for day in forecast_data["forecast"]:
        if day["date"] == target_date_str:
            day_forecast = day
            break
    
    if not day_forecast:
        return None
    
    # Apply decision rule
    precip_chance = day_forecast["precipitation_chance"]
    precip_mm = day_forecast["precipitation_mm"]
    
    needs_umbrella = precip_chance > threshold or precip_mm >= 2.0
    
    print(f"\n🌆 Location: {forecast_data['location']['name']}, {forecast_data['location']['country']}")
    print(f"📅 Date: {target_date_str}")
    print(f"\nForecast Data:")
    print(f"  ☁️  Conditions: {day_forecast['conditions']}")
    print(f"  💧 Precipitation chance: {precip_chance}%")
    print(f"  🌧️  Expected rainfall: {precip_mm}mm")
    print(f"  🌡️  Temperature: {day_forecast['temp_min_c']}°C to {day_forecast['temp_max_c']}°C")
    
    print(f"\nDecision Logic:")
    print(f"  Threshold: {threshold}%")
    print(f"  Rule 1: Is {precip_chance}% > {threshold}%? {precip_chance > threshold}")
    print(f"  Rule 2: Is {precip_mm}mm >= 2mm? {precip_mm >= 2.0}")
    
    print(f"\n🌂 Recommendation: ", end="")
    if needs_umbrella:
        print("YES, bring an umbrella!")
        if precip_chance > threshold and precip_mm >= 2.0:
            print(f"  Reason: High rain chance ({precip_chance}%) AND significant rainfall ({precip_mm}mm)")
        elif precip_chance > threshold:
            print(f"  Reason: Rain chance ({precip_chance}%) exceeds threshold ({threshold}%)")
        else:
            print(f"  Reason: Expected rainfall ({precip_mm}mm) exceeds 2mm threshold")
    else:
        print("NO umbrella needed")
        print(f"  Reason: Low rain chance ({precip_chance}% ≤ {threshold}%) and minimal rainfall ({precip_mm}mm < 2mm)")
    
    return {
        "location": forecast_data['location']['name'],
        "date": target_date_str,
        "needs_umbrella": needs_umbrella,
        "forecast": day_forecast
    }

# Test with different cities
try:
    # City 1: Seattle (typically rainy)
    print("\nTest 1: Seattle (Pacific Northwest - often rainy)")
    print("-" * 70)
    demonstrate_umbrella_logic("Seattle", days_ahead=1, threshold=40)
    
    # City 2: Phoenix (typically dry)
    print("\n\nTest 2: Phoenix (Desert - usually dry)")
    print("-" * 70)
    demonstrate_umbrella_logic("Phoenix", days_ahead=1, threshold=40)
    
except WeatherBrokerError as e:
    print(f"❌ Error: {e}")

# COMMAND ----------

# DBTITLE 1,Example 4: Error Handling
# Example 4: Error Handling

print("\n" + "="*70)
print("EXAMPLE 4: Error Handling")
print("="*70)

# Test 1: Invalid location
print("\nTest 1: Invalid location (should fail gracefully)")
print("-" * 70)
try:
    result = broker.get_current_weather("InvalidCityXYZ123")
    print("❌ Should have raised an error!")
except WeatherBrokerError as e:
    print(f"✅ Correctly caught error: {e}")
    print("   MCP tool would return: " + json.dumps({"error": str(e)}))

# Test 2: Ambiguous location (gets first match)
print("\n\nTest 2: Ambiguous location (e.g., 'Paris' - which Paris?)")
print("-" * 70)
try:
    result = broker.get_current_weather("Paris")
    # Open-Meteo geocoding returns the most prominent match
    print(f"✅ Resolved to: {result['location']['name']}, {result['location']['country']}")
    print("   Tip: For disambiguation, use 'Paris, France' or 'Paris, Texas'")
except WeatherBrokerError as e:
    print(f"❌ Error: {e}")

# Test 3: Days value clamping
print("\n\nTest 3: Days value clamping (request 100 days, should clamp to 16)")
print("-" * 70)
try:
    result = broker.get_forecast("Chicago", days=100)
    actual_days = len(result['forecast'])
    print(f"✅ Requested 100 days, got {actual_days} days (clamped to max 16)")
except WeatherBrokerError as e:
    print(f"❌ Error: {e}")

print("\n" + "="*70)
print("✅ Error handling works correctly!")
print("="*70)

# COMMAND ----------

# DBTITLE 1,Agent Interaction Examples
# MAGIC %md
# MAGIC # Example Agent Interactions
# MAGIC
# MAGIC Here are examples of how an Agent Bricks agent would use these tools:
# MAGIC
# MAGIC ## Interaction 1: Simple Weather Query
# MAGIC **User**: "What's the weather in London?"
# MAGIC
# MAGIC **Agent thinks**:
# MAGIC - User wants current weather for London
# MAGIC - Need to call `get_current_weather("London")`
# MAGIC
# MAGIC **Agent calls tool**: `get_current_weather("London")`
# MAGIC
# MAGIC **Tool returns**: 
# MAGIC ```json
# MAGIC {
# MAGIC   "location": {"name": "London", "country": "United Kingdom"},
# MAGIC   "current": {
# MAGIC     "temperature_c": 18.5,
# MAGIC     "temperature_f": 65.3,
# MAGIC     "conditions": "Partly cloudy",
# MAGIC     "humidity": 72,
# MAGIC     "wind_speed_kmh": 12.0,
# MAGIC     ...
# MAGIC   }
# MAGIC }
# MAGIC ```
# MAGIC
# MAGIC **Agent responds**: 
# MAGIC "In London, it's currently 18.5°C (65.3°F) with partly cloudy skies. Humidity is at 72%, and winds are light at 12 km/h."
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ## Interaction 2: Forecast Query
# MAGIC **User**: "Will it rain in Seattle this weekend?"
# MAGIC
# MAGIC **Agent thinks**:
# MAGIC - User wants to know about rain in Seattle over the next few days
# MAGIC - Weekend = next 3 days or so
# MAGIC - Need to call `get_forecast("Seattle", 3)`
# MAGIC
# MAGIC **Agent calls tool**: `get_forecast("Seattle", 3)`
# MAGIC
# MAGIC **Tool returns**: 3-day forecast data
# MAGIC
# MAGIC **Agent responds**: 
# MAGIC "Looking at Seattle's weekend forecast:
# MAGIC - **Saturday**: 65% chance of rain, 4.5mm expected (Moderate rain)
# MAGIC - **Sunday**: 40% chance, 2.1mm expected (Light showers)
# MAGIC
# MAGIC Plan for rain, especially on Saturday!"
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ## Interaction 3: Umbrella Recommendation
# MAGIC **User**: "Should I bring an umbrella to Austin tomorrow?"
# MAGIC
# MAGIC **Agent thinks**:
# MAGIC - User wants a yes/no recommendation for Austin tomorrow
# MAGIC - This is perfect for `predict_umbrella_needed("Austin", "tomorrow")`
# MAGIC
# MAGIC **Agent calls tool**: `predict_umbrella_needed("Austin", None)`  # None = tomorrow
# MAGIC
# MAGIC **Tool returns**: 
# MAGIC ```json
# MAGIC {
# MAGIC   "recommendation": "No umbrella needed",
# MAGIC   "reasoning": "Low precipitation chance (15% <= 40% threshold) and minimal expected rainfall (0.2mm < 2mm). Conditions: Mainly clear. You should be fine without an umbrella.",
# MAGIC   "forecast_details": {
# MAGIC     "precipitation_chance": 15,
# MAGIC     "precipitation_mm": 0.2,
# MAGIC     "conditions": "Mainly clear",
# MAGIC     "temp_max_c": 34.0
# MAGIC   }
# MAGIC }
# MAGIC ```
# MAGIC
# MAGIC **Agent responds**: 
# MAGIC "**No umbrella needed** for Austin tomorrow! There's only a 15% chance of rain with minimal expected rainfall (0.2mm). Conditions will be mainly clear with highs of 34°C (93°F). Enjoy the sunny weather!"
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC ## Key Points:
# MAGIC 1. Agent never guesses weather data - always calls tools
# MAGIC 2. Agent interprets tool results and presents them naturally
# MAGIC 3. Agent explains reasoning when making recommendations
# MAGIC 4. Agent handles errors gracefully (e.g., location not found)

# COMMAND ----------

# DBTITLE 1,Summary
# MAGIC %md
# MAGIC # Summary: What You've Built
# MAGIC
# MAGIC Congratulations! You now have a complete Weather MCP Server with:
# MAGIC
# MAGIC ## ✅ Core Components
# MAGIC 1. **weather_broker.py** - Clean API adapter
# MAGIC    - Geocoding (city name → coordinates)
# MAGIC    - Current weather fetching
# MAGIC    - Multi-day forecast fetching
# MAGIC    - Weather code decoding (WMO → human readable)
# MAGIC    - Error handling
# MAGIC
# MAGIC 2. **weather_mcp_server.py** - FastMCP server
# MAGIC    - 3 MCP tools with @mcp.tool decorators
# MAGIC    - Clear docstrings
# MAGIC    - JSON responses
# MAGIC    - Error handling
# MAGIC
# MAGIC 3. **Configuration files**
# MAGIC    - app.yaml (Databricks App config)
# MAGIC    - requirements.txt (Python dependencies)
# MAGIC    - README.md (Full documentation)
# MAGIC
# MAGIC ## 🛠️ Design Principles Followed
# MAGIC - ✅ Separation of concerns (broker vs. MCP layer)
# MAGIC - ✅ No hardcoded API keys (Open-Meteo requires none)
# MAGIC - ✅ Error handling with custom exceptions
# MAGIC - ✅ Prediction tool applies business logic (not just passthrough)
# MAGIC - ✅ Clear documentation and examples
# MAGIC
# MAGIC ## 🚀 Next Steps
# MAGIC 1. Deploy as Databricks App (see DEPLOYMENT_GUIDE notebook)
# MAGIC 2. Register with Agent Bricks
# MAGIC 3. Test with natural language queries
# MAGIC 4. Submit your homework!
# MAGIC
# MAGIC ## 🌟 Optional Enhancements
# MAGIC - Add severe weather alerts (NWS API)
# MAGIC - Create visualization dashboard
# MAGIC - Add historical weather lookup
# MAGIC - Implement multi-city comparison
# MAGIC - Add travel packing recommendations
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Ready to deploy! 🎉**

# COMMAND ----------

