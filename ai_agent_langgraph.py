from dotenv import load_dotenv
import os
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain.agents import create_agent

from langchain_core.messages import HumanMessage

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")


if not api_key or not api_key.strip():
    raise ValueError(
        "OPENAI_API_KEY is missing or empty. "
        "Please configure it in your .env file."
    )


@tool
def multiply(a: int, b: int) -> int:
    'Multiply two integers togther and return the result'
    return a * b

@tool
def add(a: int, b: int) -> int:
    'Add two integers together and return the result'
    return a + b

llm = ChatOpenAI(model="gpt-4o-mini")

tools = [multiply, add]

agent = create_agent(llm, tools)

result = agent.invoke({"messages": [HumanMessage(content="What is (6 * 7) + 15?")]})

for msg in result["messages"]:
    role = msg.__class__.__name__

    if hasattr(msg, 'tool_calls') and msg.tool_calls:
        print(f"[{role}] (Thought + Action Request)")
        for tc in msg.tool_calls:
            print(f" --> tool: {tc['name']}, args: {tc['args']}")
    else:
        print(f"[{role}] {msg.content}")

