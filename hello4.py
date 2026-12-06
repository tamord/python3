import json
import os

from dotenv import load_dotenv
from openai import OpenAI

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
        return '{"location": "Paris", "temperature": "32°C", "condition": "Sunny", "humidity": "45%"}'
    elif "new york" in loc_clean:
        return '{"location": "New York", "temperature": "18°C", "condition": "Windy", "humidity": "60%"}'
    else:
        return f'{{"location": "{location}", "temperature": "20°C", "condition": "Partly Cloudy", "humidity": "50%"}}'


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "weather_api",
            "description": "Fetches the current weather data for a given location or city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": 'The name of the city or location (e.g., "Paris", "New York").',
                    }
                },
                "required": ["location"],
            },
        },
    }
]

TOOL_FUNCS = {
    "weather_api": weather_api,
}

# 2. Initialize the OpenAI client from .env
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("OPENAI_API_KEY missing. Add it to your .env file.")
client = OpenAI(api_key=api_key)

# 3. Execute the agent loop with tool calling
prompt = "Should I bring an umbrella if I'm visiting Paris today?"
print(f"User Request: {prompt}\n")

messages = [
    {
        "role": "system",
        "content": (
            "You are a helpful weather assistant. "
            "Use the weather_api tool to look up information when asked about locations."
        ),
    },
    {"role": "user", "content": prompt},
]

while True:
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=TOOLS,
        temperature=0.2,
    )
    message = response.choices[0].message
    messages.append(message)

    if not message.tool_calls:
        break

    for tool_call in message.tool_calls:
        fn_name = tool_call.function.name
        args = json.loads(tool_call.function.arguments)
        result = TOOL_FUNCS[fn_name](**args)
        messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result,
            }
        )

print("Agent Response:")
print(message.content)
