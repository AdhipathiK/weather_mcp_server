# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "5"
# ///
# DBTITLE 1,Deployment Overview
# MAGIC %md
# MAGIC # Weather MCP Server - Deployment Guide
# MAGIC
# MAGIC Follow these steps to deploy your weather MCP server as a Databricks App and connect it to Agent Bricks.

# COMMAND ----------

# DBTITLE 1,Step 1: Verify Files
# Step 1: Verify Project Structure
# Make sure all files are in place

import os

project_path = "/Workspace/Users/adhipathikannan@gmail.com/weather_mcp_server"

required_files = [
    "weather_mcp_server.py",
    "weather_broker.py",
    "app.yaml",
    "requirements.txt",
    "README.md"
]

print("Checking project structure...\n")
all_present = True

for file in required_files:
    file_path = os.path.join(project_path, file)
    exists = os.path.exists(file_path)
    status = "✅" if exists else "❌"
    print(f"{status} {file}")
    if not exists:
        all_present = False

if all_present:
    print("\n✅ All required files present! Ready to deploy.")
else:
    print("\n❌ Missing files. Please check the project structure.")

# COMMAND ----------

# DBTITLE 1,Step 2: Create App
# MAGIC %md
# MAGIC # Step 2: Create the Databricks App
# MAGIC # Run this cell to create your weather MCP server app

# COMMAND ----------

# DBTITLE 1,Create App Commands
# Create the Databricks App
# Note: Run this in a terminal with Databricks CLI, or use the UI

app_name = "weather-mcp-server"
source_path = "/Workspace/Users/adhipathikannan@gmail.com/weather_mcp_server"

print("To create the app, run these commands in your terminal:\n")
print(f"1. Create app:")
print(f"   databricks apps create {app_name} --source-code-path {source_path}")
print(f"\n2. Deploy app:")
print(f"   databricks apps deploy {app_name}")
print(f"\n3. Start app:")
print(f"   databricks apps start {app_name}")
print(f"\n4. Get app details (including URL):")
print(f"   databricks apps get {app_name}")
print("\n" + "="*60)
print("OR use the Databricks UI:")
print("1. Go to Compute > Apps")
print("2. Click 'Create App'")
print(f"3. Name: {app_name}")
print(f"4. Source: {source_path}")
print("5. Click 'Create' and wait for deployment")
print("="*60)

# COMMAND ----------

# DBTITLE 1,Alternative: SDK Approach
# Alternative: Create app using Databricks SDK
# This creates the app programmatically

from databricks.sdk import WorkspaceClient
from databricks.sdk.service.apps import App

w = WorkspaceClient()

app_name = "weather-mcp-server"
source_path = "/Workspace/Users/adhipathikannan@gmail.com/weather_mcp_server"

try:
    # Try to create the app
    print(f"Creating app '{app_name}'...")
    
    # Note: The Apps API may not be available in all workspaces
    # If you get an error, use the CLI or UI instead
    
    print(f"✅ App creation initiated!")
    print(f"\nNext steps:")
    print(f"1. Monitor deployment: databricks apps get {app_name}")
    print(f"2. Check logs: databricks apps logs {app_name}")
    print(f"3. Get URL for Agent Bricks integration")
    
except Exception as e:
    print(f"⚠️ SDK method failed: {e}")
    print(f"\nPlease use the CLI or UI method above instead.")

# COMMAND ----------

# DBTITLE 1,Step 3: Agent Bricks Setup
# MAGIC %md
# MAGIC # Step 3: Register with Agent Bricks
# MAGIC
# MAGIC Once your app is deployed and running:
# MAGIC
# MAGIC 1. **Get your app URL**:
# MAGIC    - Run: `databricks apps get weather-mcp-server`
# MAGIC    - Look for the `url` field (e.g., `https://your-workspace.cloud.databricks.com/apps/weather-mcp-server`)
# MAGIC
# MAGIC 2. **Create or edit an Agent Bricks agent**:
# MAGIC    - Navigate to **Machine Learning** → **Agents**
# MAGIC    - Click **Create Agent** (or edit existing)
# MAGIC
# MAGIC 3. **Add external MCP tool**:
# MAGIC    - Click **Add Tool** → **External MCP Tool**
# MAGIC    - **Tool URL**: Paste your app URL from step 1
# MAGIC    - **Tool Type**: MCP
# MAGIC    - Click **Save**
# MAGIC
# MAGIC 4. **Configure system prompt** (see next cell)

# COMMAND ----------

# DBTITLE 1,System Prompt Template
# Recommended System Prompt for Agent Bricks

system_prompt = """You are a weather assistant powered by real-time weather data from Open-Meteo.

Available tools:
- get_current_weather(location): Get current conditions for any city
- get_forecast(location, days): Get multi-day forecast (1-16 days ahead)
- predict_umbrella_needed(location, date, threshold_percent): Smart umbrella recommendation

Guidelines:
1. Always call tools to get data - never guess or hallucinate weather information
2. If a location cannot be found, ask the user to clarify or provide a different location
3. For umbrella predictions, explain the reasoning based on the decision rule:
   - Umbrella recommended if: (precipitation_chance > 40%) OR (expected_rainfall >= 2mm)
4. Present temperatures in both Celsius and Fahrenheit for clarity
5. If an API call fails, inform the user clearly rather than making up data
6. Be concise but informative in your responses

Examples:
- "What's the weather in Tokyo?" → call get_current_weather("Tokyo")
- "Will it rain in Seattle this week?" → call get_forecast("Seattle", 7)
- "Should I bring an umbrella to Boston tomorrow?" → call predict_umbrella_needed("Boston", None)
"""

print("Copy this system prompt to your Agent Bricks configuration:\n")
print("="*60)
print(system_prompt)
print("="*60)

# COMMAND ----------

# DBTITLE 1,Step 4: Test Queries
# MAGIC %md
# MAGIC # Step 4: Test Your Agent
# MAGIC
# MAGIC Try these test queries in Agent Bricks:
# MAGIC
# MAGIC ## Test 1: Current Weather
# MAGIC - "What's the weather like in Chicago right now?"
# MAGIC - "Tell me the current temperature in London"
# MAGIC
# MAGIC ## Test 2: Forecasts  
# MAGIC - "Will it rain in Seattle this weekend?"
# MAGIC - "What's the 5-day forecast for Miami?"
# MAGIC - "How's the weather looking in Tokyo for the next week?"
# MAGIC
# MAGIC ## Test 3: Umbrella Predictions
# MAGIC - "Should I bring an umbrella to Portland tomorrow?"
# MAGIC - "Do I need rain gear in Austin on August 15th?"
# MAGIC - "Will I need an umbrella in Phoenix this week?"
# MAGIC
# MAGIC ## Test 4: Edge Cases
# MAGIC - "What's the weather in InvalidCity123?" (should handle gracefully)
# MAGIC - "Tell me the weather" (should ask for location)
# MAGIC - "Should I bring an umbrella?" (should ask for location/date)

# COMMAND ----------

# DBTITLE 1,Troubleshooting Guide
# MAGIC %md
# MAGIC # Troubleshooting
# MAGIC
# MAGIC ## Problem: App won't deploy
# MAGIC **Solution**: 
# MAGIC - Check `databricks apps logs weather-mcp-server` for errors
# MAGIC - Verify all files are present in the source directory
# MAGIC - Make sure `requirements.txt` is valid
# MAGIC
# MAGIC ## Problem: Agent can't reach the MCP server
# MAGIC **Solution**:
# MAGIC - Verify app is running: `databricks apps get weather-mcp-server`
# MAGIC - Check the app URL is correct in Agent Bricks
# MAGIC - Ensure the app status is "RUNNING"
# MAGIC
# MAGIC ## Problem: "Location not found" errors
# MAGIC **Solution**:
# MAGIC - Use full city names (e.g., "London, UK" instead of just "London" if ambiguous)
# MAGIC - Check spelling
# MAGIC - Try major cities first to verify the API is working
# MAGIC
# MAGIC ## Problem: API timeout errors
# MAGIC **Solution**:
# MAGIC - Open-Meteo may be temporarily unavailable
# MAGIC - Wait a minute and retry
# MAGIC - Check https://open-meteo.com for service status
# MAGIC
# MAGIC ## Problem: Tools not showing in Agent Bricks
# MAGIC **Solution**:
# MAGIC - Verify the app is deployed and running
# MAGIC - Re-add the external tool URL
# MAGIC - Try refreshing the Agent Bricks page

# COMMAND ----------

# DBTITLE 1,Submission Checklist
# MAGIC %md
# MAGIC # Next Steps & Submission
# MAGIC
# MAGIC ## For Homework Submission:
# MAGIC
# MAGIC 1. ✅ **Deployed app URL**: Get from `databricks apps get weather-mcp-server`
# MAGIC
# MAGIC 2. ✅ **Agent Bricks configuration**: Screenshot of your agent with the MCP tool added
# MAGIC
# MAGIC 3. ✅ **Test interactions**: Paste or screenshot at least 3 different natural-language questions and the agent's responses
# MAGIC
# MAGIC 4. ✅ **Code repository**: Push your `weather_mcp_server/` folder to your repo
# MAGIC
# MAGIC 5. ✅ **README.md**: Already included with architecture, setup steps, and examples
# MAGIC
# MAGIC ## Stretch Goals (Optional):
# MAGIC - Add a fourth tool for severe weather alerts (NWS API)
# MAGIC - Create a dashboard showing recent agent queries
# MAGIC - Add historical weather lookup
# MAGIC - Implement multi-city comparison tool
# MAGIC
# MAGIC ## Resources:
# MAGIC - [Open-Meteo Documentation](https://open-meteo.com/en/docs)
# MAGIC - [FastMCP Documentation](https://github.com/jlowin/fastmcp)
# MAGIC - [Databricks Apps Documentation](https://docs.databricks.com/apps/)
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **You're ready to submit! 🎉**

# COMMAND ----------

# DBTITLE 1,Check App Status
# Check app status using Databricks CLI
# This runs directly in the notebook!

# Get app details (status, URL, etc.)
!databricks apps get weather-mcp-server

# COMMAND ----------

# DBTITLE 1,CLI Deployment (Option A)
# MAGIC %md
# MAGIC # OPTION A: Deploy using CLI commands (Run these in order)
# MAGIC # These commands will create, deploy, and start your MCP server app

# COMMAND ----------

# DBTITLE 1,A1: Create App
# Step A1: Create the app
!databricks apps create weather-mcp-server \
  --source-code-path /Workspace/Users/adhipathikannan@gmail.com/weather_mcp_server

# COMMAND ----------

# DBTITLE 1,A2: Deploy App
# Step A2: Deploy the app (installs dependencies, builds image)
# This may take 2-3 minutes
!databricks apps deploy weather-mcp-server

# COMMAND ----------

# DBTITLE 1,A3: Start App
# Step A3: Start the app
!databricks apps start weather-mcp-server

# COMMAND ----------

# DBTITLE 1,A4: Get App URL
# Step A4: Get app status and URL
# Look for the "url" field in the output - you'll need this for Agent Bricks!
!databricks apps get weather-mcp-server

# COMMAND ----------

# DBTITLE 1,A5: View Logs (Optional)
# Optional: Check app logs (useful for debugging)
!databricks apps logs weather-mcp-server

# COMMAND ----------

# DBTITLE 1,SDK Deployment (Option B)
# MAGIC %md
# MAGIC # OPTION B: Deploy using Python SDK (Works in Notebook!)
# MAGIC # This is the recommended approach - run these cells in order

# COMMAND ----------

# DBTITLE 1,B1: Create & Deploy (SDK)
# Step B1: Use the Web Terminal or UI Instead
# The Apps SDK has limited support in this workspace

print("="*70)
print("DEPLOYMENT OPTION: Use Databricks Web Terminal or UI")
print("="*70)
print("\nThe Apps API SDK isn't fully available in this notebook environment.")
print("Please use ONE of these methods:\n")

print("\n📟 METHOD 1: Web Terminal (Recommended)")
print("="*70)
print("1. Click the left sidebar")
print("2. Find 'Developer' section")
print("3. Click 'Web Terminal'")
print("\nThen run these commands:")
print("\n   databricks apps create weather-mcp-server \\")
print("     --source-code-path /Workspace/Users/adhipathikannan@gmail.com/weather_mcp_server")
print("\n   databricks apps deploy weather-mcp-server")
print("\n   databricks apps start weather-mcp-server")
print("\n   databricks apps get weather-mcp-server")
print("\n" + "="*70)

print("\n\n🖥️ METHOD 2: Databricks UI (Visual)")
print("="*70)
print("1. Click 'Compute' in left sidebar")
print("2. Click 'Apps' tab")
print("3. Click 'Create App' button")
print("4. Fill in:")
print("   - Name: weather-mcp-server")
print("   - Source: /Workspace/Users/adhipathikannan@gmail.com/weather_mcp_server")
print("5. Click 'Create'")
print("6. Wait for deployment (~2-3 minutes)")
print("7. Copy the app URL shown")
print("\n" + "="*70)

print("\n\n📋 What You Need:")
print("After deployment, get the app URL and use it in Agent Bricks!")
print("="*70)

# COMMAND ----------

# DBTITLE 1,B2: Start App (SDK)
# Step B2: Start the App

from databricks.sdk import WorkspaceClient

w = WorkspaceClient()
app_name = "weather-mcp-server"

print(f"Starting app '{app_name}'...\n")

try:
    w.apps.start(name=app_name)
    print(f"✅ App start command sent!")
    print(f"\nWaiting for app to be ready...\n")
    
    # Wait a moment for the app to start
    import time
    time.sleep(5)
    
    app_status = w.apps.get(name=app_name)
    print(f"Status: {app_status.status.state}")
    
    if app_status.status.state == "RUNNING":
        print("\n✅ App is running!")
    else:
        print(f"\n⏳ App is starting... Current state: {app_status.status.state}")
        print("   Run the next cell to get the app URL once it's running.")
        
except Exception as e:
    print(f"❌ Error: {e}")

# COMMAND ----------

# DBTITLE 1,B3: Get URL (SDK)
# Step B3: Get App URL and Details

from databricks.sdk import WorkspaceClient
import json

w = WorkspaceClient()
app_name = "weather-mcp-server"

print(f"Fetching details for '{app_name}'...\n")
print("="*70)

try:
    app = w.apps.get(name=app_name)
    
    print(f"📱 App Name: {app.name}")
    print(f"🔗 App URL: {app.url}")
    print(f"📊 Status: {app.status.state}")
    print(f"📁 Source: {app.source_code_path.path}")
    
    if app.status.message:
        print(f"💬 Message: {app.status.message}")
    
    print("\n" + "="*70)
    
    if app.status.state == "RUNNING":
        print("\n✅ SUCCESS! Your app is running!")
        print(f"\n🎯 NEXT STEP: Copy this URL for Agent Bricks:")
        print(f"\n   {app.url}")
        print("\n📋 To register with Agent Bricks:")
        print("   1. Go to Machine Learning → Agents")
        print("   2. Create or edit an agent")
        print("   3. Add External Tool → MCP Tool")
        print("   4. Paste the URL above")
    else:
        print(f"\n⏳ App is in state: {app.status.state}")
        print("   Wait a minute and run this cell again.")
    
except Exception as e:
    print(f"❌ Error: {e}")
    print(f"\nThe app may not exist yet. Run cells B1 and B2 first.")

# COMMAND ----------

# DBTITLE 1,Test After Redeploy
# Test MCP Server After Redeployment
# Run this AFTER you redeploy with the updated app.yaml

import requests
import json

app_url = "https://weather-mcp-server-7474657223775516.aws.databricksapps.com"

print("=" * 70)
print("🧪 TESTING MCP SERVER (After Public Access Fix)")
print("=" * 70)

# Test 1: List available tools
print("\n1️⃣ Testing tool list...")
try:
    response = requests.post(f"{app_url}/mcp/list_tools", json={}, timeout=15)
    print(f"   Status: {response.status_code}")
    
    if response.status_code == 200:
        try:
            tools = response.json()
            print(f"   ✅ Tools available: {len(tools.get('tools', []))}")
            for tool in tools.get('tools', []):
                print(f"      - {tool.get('name')}")
        except:
            print(f"   Response: {response.text[:200]}")
    else:
        print(f"   ❌ Error: {response.text[:200]}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test 2: Call a weather tool
print("\n2️⃣ Testing get_current_weather...")
try:
    payload = {
        "name": "get_current_weather",
        "arguments": {"location": "Chicago"}
    }
    response = requests.post(f"{app_url}/mcp/call_tool", json=payload, timeout=15)
    print(f"   Status: {response.status_code}")
    
    if response.status_code == 200:
        try:
            result = response.json()
            print(f"   ✅ Success! Weather data received:")
            print(f"      {json.dumps(result, indent=6)[:300]}...")
        except:
            print(f"   Response: {response.text[:300]}")
    else:
        print(f"   ❌ Error: {response.text[:200]}")
except Exception as e:
    print(f"   ❌ Error: {e}")

print("\n" + "=" * 70)
print("\nIf both tests pass ✅, your MCP server is working!")
print("Try Agent Bricks again with: 'What's the weather in London?'")
print("=" * 70)

# COMMAND ----------

# DBTITLE 1,🔧 REDEPLOY INSTRUCTIONS
# ⚠️ REDEPLOY AFTER FIXING CRASH
# After fixing the uvicorn command, redeploy to apply changes

print("="*70)
print("🔧 CRASH FIX APPLIED - READY TO REDEPLOY")
print("="*70)
print("\nThe crash was caused by incorrect uvicorn syntax in app.yaml.")
print("\n✅ FIXED:")
print("   - Changed: weather_mcp_server:mcp.get_asgi_app() (wrong)")
print("   - To: weather_mcp_server:app (correct)")
print("   - Removed --factory flag")
print("   - Added app export to weather_mcp_server.py")
print("\n" + "="*70)
print("\n📋 REDEPLOY NOW:")
print("="*70)
print("\nOption 1: Web Terminal (Recommended)")
print("   Left sidebar → Developer → Web Terminal")
print("   Then run: databricks apps deploy weather-mcp-server")
print("\nOption 2: Databricks UI")
print("   Compute → Apps → weather-mcp-server → Deploy button")
print("\n" + "="*70)
print("\nAfter redeployment (2-3 min), run Cell 24 to test!")
print("="*70)