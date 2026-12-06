import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

# 1. Define the weather API tool
def weather_api(location: str) -> str:
    """
    Fetches the current weather data for a given location or city.
    
    Args:
        location: The name of the city or location (e.g., "Paris", "New York").
    """
    # In a production app, you would make an HTTP request to an actual provider 
    # (e.g., OpenWeatherMap or Open-Meteo) here.
    loc_clean = location.lower().strip()
    
    if "tokyo" in loc_clean:
        return '{"location": "Tokyo", "temperature": "14°C", "condition": "Rainy", "humidity": "82%"}'
    elif "paris" in loc_clean:
        return '{"location": "Paris", "temperature": "22°C", "condition": "Sunny", "humidity": "45%"}'
    elif "new york" in loc_clean:
        return '{"location": "New York", "temperature": "18°C", "condition": "Windy", "humidity": "60%"}'
    else:
        return f'{{"location": "{location}", "temperature": "20°C", "condition": "Partly Cloudy", "humidity": "50%"}}'


# 2. Initialize the Gemini Client from .env
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY missing. Add it to your .env file.")
client = genai.Client(api_key=api_key)

# 3. Create a chat session with tools (AFC works via Chat.send_message)
config = types.GenerateContentConfig(
    tools=[weather_api],
    temperature=0.2,
    system_instruction="You are a helpful weather assistant. Use the weather_api tool to look up information when asked about locations."
)
# gemini-3.8-flash often returns 503 under high demand; flash-lite is more available
MODEL = "gemini-3.5-flash-lite"
chat = client.chats.create(model=MODEL, config=config)

# 4. Execute the agent turn
prompt = "Should I bring an umbrella if I'm visiting Tokyo today?"
print(f"User Request: {prompt}\n")

response = chat.send_message(prompt)

print("Agent Response:")
print(response.text)

