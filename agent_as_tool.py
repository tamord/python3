import asyncio
from urllib.parse import quote

import requests
from dotenv import load_dotenv
from agents import Agent, Runner, function_tool

load_dotenv()

# --- שלב 1: הגדרת הכלים (פונקציות API) עם הדפסות ביניים ---

@function_tool
def geocode_city(city_name: str) -> str:
    """Finds the latitude and longitude for a given city name using Open-Meteo."""
    print(f"📍 [Location Agent] מחפש קואורדינטות עבור: {city_name}...")
    
    url = (
        "https://geocoding-api.open-meteo.com/v1/search"
        f"?name={quote(city_name)}&count=1&language=en&format=json"
    )
    response = requests.get(url).json()
    
    if not response.get("results"):
        return f"Could not find coordinates for {city_name}."
    
    result = response["results"][0]
    output = (
        f"Location: {result['name']}, {result.get('country', '')} | "
        f"Latitude: {result['latitude']}, Longitude: {result['longitude']}"
    )
    print(f"   ✅ נמצא: {output}")
    return output

@function_tool
def fetch_weather(latitude: float, longitude: float) -> str:
    """Fetches current temperature and wind speed for given coordinates."""
    print(f"🌤️ [Weather Agent] בודק מזג אוויר בקואורדינטות ({latitude}, {longitude})...")
    
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={latitude}&longitude={longitude}&current_weather=true"
    )
    response = requests.get(url).json()
    current = response.get("current_weather")
    
    if not current:
        return "Weather data unavailable for these coordinates."
        
    output = f"Temperature: {current['temperature']}°C, Wind Speed: {current['windspeed']} km/h"
    print(f"   ✅ נתוני מזג אוויר התקבלו: {output}")
    return output

@function_tool
def lookup_capital(country_name: str) -> str:
    """Returns the capital city of a country."""
    print(f"🏛️ [Capital Agent] מחפש את עיר הבירה של: {country_name}...")

    url = f"https://restcountries.com/v3.1/name/{quote(country_name)}?fields=name,capital"
    response = requests.get(url, timeout=20)
    if response.status_code != 200:
        return f"Could not find a capital for {country_name}."

    matches = response.json()
    if not matches or not matches[0].get("capital"):
        return f"Could not find a capital for {country_name}."

    country = matches[0]["name"]["common"]
    capital = matches[0]["capital"][0]
    output = f"{capital}"
    print(f"   ✅ עיר הבירה של {country}: {capital}")
    return output

# --- שלב 2: יצירת הסוכנים המומחים ---

location_agent = Agent(
    name="Location Specialist",
    instructions=(
        "You are a geography specialist. Use your tool to find the exact "
        "latitude and longitude of any city or location requested."
    ),
    tools=[geocode_city],
)

weather_agent = Agent(
    name="Weather Specialist",
    instructions=(
        "You are a meteorologist. Use your tool to fetch the current weather "
        "when given a pair of latitude and longitude coordinates."
    ),
    tools=[fetch_weather],
)

capital_agent = Agent(
    name="Capital Specialist",
    instructions=(
        "You find the capital city of a country. "
        "Call lookup_capital with the country name in English. "
        "Reply with only the capital city name, nothing else."
    ),
    tools=[lookup_capital],
)

# --- שלב 3: יצירת הסוכן הראשי (המנהל) שמפעיל את השניים ---

orchestrator_agent = Agent(
    name="Travel & Weather Assistant",
    instructions=(
        "You help users check the weather anywhere in the world. "
        "If the user names a country, first use find_capital to get its capital city. "
        "Then ask the Location Specialist for that city's coordinates. "
        "Then pass those coordinates to the Weather Specialist. "
        "If the user already names a city, skip find_capital. "
        "Finally, summarize the answer clearly for the user in the same language they asked."
    ),
    tools=[
        capital_agent.as_tool(
            tool_name="find_capital",
            tool_description="Returns the capital city of a country."
        ),
        location_agent.as_tool(
            tool_name="find_location",
            tool_description="Finds the latitude and longitude of a city or place."
        ),
        weather_agent.as_tool(
            tool_name="check_weather",
            tool_description="Checks current weather using latitude and longitude."
        ),
    ],
)

# --- שלב 4: הרצת התוכנית והדפסת התוצאות ---

async def main():
    user_query = "מה מזג האוויר עכשיו בישראל?"
    print(f"👤 שאלת המשתמש: {user_query}\n" + "-" * 40)

    result = await Runner.run(orchestrator_agent, user_query)

    print("-" * 40)
    print(f"🤖 תשובה סופית:\n{result.final_output}")

if __name__ == "__main__":
    asyncio.run(main())
