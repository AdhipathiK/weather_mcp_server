#!/usr/bin/env python3
"""Test script for weather MCP tools.

Run this locally to verify all tools work before deploying:
    python test_tools.py
"""

import json
import sys
from weather_broker import WeatherBroker, WeatherBrokerError


def test_current_weather():
    """Test get_current_weather functionality."""
    print("\n" + "="*60)
    print("TEST 1: Current Weather")
    print("="*60)
    
    broker = WeatherBroker()
    locations = ["Chicago", "London", "Tokyo"]
    
    for location in locations:
        try:
            print(f"\nFetching current weather for {location}...")
            result = broker.get_current_weather(location)
            
            loc = result["location"]
            curr = result["current"]
            
            print(f"  ✅ {loc['name']}, {loc['country']}")
            print(f"     Temperature: {curr['temperature_c']}°C / {curr['temperature_f']}°F")
            print(f"     Conditions: {curr['conditions']}")
            print(f"     Humidity: {curr['humidity']}%")
            print(f"     Wind: {curr['wind_speed_kmh']} km/h")
            
        except WeatherBrokerError as e:
            print(f"  ❌ Error: {e}")
            return False
    
    return True


def test_forecast():
    """Test get_forecast functionality."""
    print("\n" + "="*60)
    print("TEST 2: Weather Forecast")
    print("="*60)
    
    broker = WeatherBroker()
    test_cases = [
        ("Seattle", 3),
        ("Austin", 7),
    ]
    
    for location, days in test_cases:
        try:
            print(f"\nFetching {days}-day forecast for {location}...")
            result = broker.get_forecast(location, days)
            
            loc = result["location"]
            forecast = result["forecast"]
            
            print(f"  ✅ {loc['name']}, {loc['country']} - {len(forecast)} days")
            
            for day in forecast[:3]:  # Show first 3 days
                print(f"     {day['date']}: {day['temp_min_c']}°C to {day['temp_max_c']}°C")
                print(f"       {day['conditions']}, {day['precipitation_chance']}% rain chance")
            
            if len(forecast) > 3:
                print(f"     ... and {len(forecast) - 3} more days")
            
        except WeatherBrokerError as e:
            print(f"  ❌ Error: {e}")
            return False
    
    return True


def test_umbrella_prediction():
    """Test predict_umbrella_needed logic."""
    print("\n" + "="*60)
    print("TEST 3: Umbrella Prediction (requires MCP server)")
    print("="*60)
    
    # Import the MCP tool
    from weather_mcp_server import predict_umbrella_needed
    
    test_cases = [
        ("Portland", None, 40),  # tomorrow, default threshold
        ("Miami", "2026-08-15", 40),
    ]
    
    for location, date, threshold in test_cases:
        date_str = date if date else "tomorrow"
        print(f"\nChecking if umbrella needed in {location} on {date_str}...")
        
        result_json = predict_umbrella_needed(location, date, threshold)
        result = json.loads(result_json)
        
        if "error" in result:
            print(f"  ❌ Error: {result['error']}")
            return False
        
        print(f"  ✅ {result['location']['name']}, {result['location']['country']}")
        print(f"     Date: {result['date']}")
        print(f"     Recommendation: {result['recommendation']}")
        print(f"     Reasoning: {result['reasoning'][:120]}...")
        
        details = result["forecast_details"]
        print(f"     Forecast: {details['conditions']}")
        print(f"     Precip chance: {details['precipitation_chance']}%")
        print(f"     Expected rain: {details['precipitation_mm']}mm")
    
    return True


def test_error_handling():
    """Test error handling for invalid inputs."""
    print("\n" + "="*60)
    print("TEST 4: Error Handling")
    print("="*60)
    
    broker = WeatherBroker()
    
    # Test invalid location
    print("\nTesting invalid location...")
    try:
        broker.get_current_weather("InvalidCityXYZ123")
        print("  ❌ Should have raised WeatherBrokerError")
        return False
    except WeatherBrokerError as e:
        print(f"  ✅ Correctly caught error: {e}")
    
    # Test extreme days value (should clamp)
    print("\nTesting extreme days value (100 days)...")
    try:
        result = broker.get_forecast("Chicago", 100)
        # Should clamp to 16 days
        if len(result["forecast"]) <= 16:
            print(f"  ✅ Correctly clamped to {len(result['forecast'])} days")
        else:
            print(f"  ❌ Should have clamped to 16 days, got {len(result['forecast'])}")
            return False
    except WeatherBrokerError as e:
        print(f"  ❌ Unexpected error: {e}")
        return False
    
    return True


def main():
    """Run all tests."""
    print("\n" + "#"*60)
    print("# Weather MCP Server - Tool Tests")
    print("#"*60)
    
    tests = [
        ("Current Weather", test_current_weather),
        ("Forecast", test_forecast),
        ("Umbrella Prediction", test_umbrella_prediction),
        ("Error Handling", test_error_handling),
    ]
    
    results = []
    
    for name, test_func in tests:
        try:
            passed = test_func()
            results.append((name, passed))
        except Exception as e:
            print(f"\n❌ {name} failed with exception: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status}: {name}")
    
    total_passed = sum(1 for _, passed in results if passed)
    total_tests = len(results)
    
    print(f"\n  Total: {total_passed}/{total_tests} tests passed")
    
    if total_passed == total_tests:
        print("\n✅ All tests passed! Ready to deploy.")
        return 0
    else:
        print("\n❌ Some tests failed. Please fix before deploying.")
        return 1


if __name__ == "__main__":
    sys.exit(main())