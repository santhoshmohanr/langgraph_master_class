import os
import getpass
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.prebuilt import ToolNode, tools_condition

os.environ["OPENAI_API_KEY"] = getpass.getpass("openAI key: ")


llm = ChatOpenAI(model= "gpt-4o-mini")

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

llm_with_tools = llm.bind_tools(tools)

def chatbot(state: MessagesState) -> dict:
    #Calling LLM (with tools bound) using the full message history
    response = llm_with_tools.invoke(state["messages"])
    #Returning a dict with 'message' appends the response to the list
    return {"messages": [response]}

tool_node = ToolNode(tools)

builder = StateGraph(MessagesState)
builder.add_node("chatbot", chatbot)
builder.add_node("tools", tool_node)

builder.add_edge(START, "chatbot")
builder.add_conditional_edges("chatbot", tools_condition)

builder.add_edge("tools", "chatbot")

graph = builder.compile()

question = "What is 3 times 12? Then add 5 to the result."

for step in graph.stream(
    {"messages": [HumanMessage(content=question)]},
    stream_mode="values"
):
    last = step["messages"][-1]
    last.pretty_print()