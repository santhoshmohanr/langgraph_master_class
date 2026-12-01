import os
import getpass
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage

os.environ["OPENAI_API_KEY"] = getpass.getpass("openAI key: ")


llm = ChatOpenAI(model= "gpt-4o-mini")
response = llm.invoke("Hi")

print(response.content)

@tool
def add(a: float, b: float) -> float:
    """add two numbers together and return the sum"""
    return a + b

@tool
def get_weather(city: str) -> str:
    """Get the current weather for a given city. Returns a short weather description."""
    mock_data = {
        "london":   "Cloudy, 15 C, light rain.",
        "paris":    "Sunny, 22 C, clear skies.",
        "new york": "Partly cloudy, 18 C, mild breeze.",
        "tokyo":    "Humid, 28 C, mostly sunny.",
    }

    key = city.lower().strip()
    return mock_data.get(key, f"No weather data available for '{city}'")

tools = [get_weather, add]

llm_with_tool = llm.bind_tools(tools)

test_message = HumanMessage(content="How is the weather in london")

response = llm_with_tool.invoke([test_message])

print(f"Content : {response.content}")
print(f"Tool calls : {response.tool_calls}")

for tool_call in response.tool_calls:
    tool_name = tool_call["name"]
    tool_args = tool_call["args"]

    if tool_name == "get_weather":
        result = get_weather.invoke(tool_args)

    elif tool_name == "add":
        result = add.invoke(tool_args)

    print(f"Tool Result: {result}")