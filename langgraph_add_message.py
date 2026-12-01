from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage, AIMessage
from IPython.display import Image, display

class ChatState(TypedDict):
    messages: Annotated[list, add_messages]
    turn: int

def node_human_input(state: ChatState) -> dict:
    new_msg = HumanMessage(content="What is the capital of France?")
    print(f"[Human_Input] appending: {new_msg.content!r}")
    return {
        "messages": [new_msg],
        "turn": state["turn"] + 1
    }

def node_ai_replay(state: ChatState) -> dict:
    new_msg = AIMessage(content="The capital of Franch is parts.")
    print(f"[AI replay] Appending: {new_msg!r}")
    return {
        "messages": [new_msg]
    }


builder = StateGraph(ChatState)
builder.add_node("human_input", node_human_input)
builder.add_node("ai_reply", node_ai_replay)
builder.add_edge(START, "human_input")
builder.add_edge("human_input", "ai_reply")
builder.add_edge("ai_reply", END)

graph = builder.compile()
display(
    Image(
        graph.get_graph().draw_mermaid_png()
    )
)
result = graph.invoke({"messages": [], "turn": 0})

print("\n Final Turn Count:", result["turn"])
print("Final Message list:")

for msg in result["messages"]:
    role = "Human" if isinstance(msg, HumanMessage) else "AI"
    print(f" [{role}] {msg.content}")