from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

class CounterState(TypedDict):
    count: int
    messages: list


def increment(state: CounterState) -> CounterState:
    """Add 1 to the counter and log the event"""
    new_count = state["count"] + 1
    log = state["messages"] + [f"increment to {new_count}"]
    return {"count": new_count, "messages": log}

builder = StateGraph(CounterState)
builder.add_node("increment", increment)
builder.add_edge(START, "increment")
builder.add_edge("increment", END)

memory = MemorySaver()
graph = builder.compile(checkpointer=memory)
config_a = {"configurable": {"thread_id": "test1_thread"}}
result=graph.invoke({"count": 0, "messages": []}, config_a)
print(f"result : {result}")


config_a = {"configurable": {"thread_id": "test2_thread"}}
result=graph.invoke({"count": 0, "messages": []}, config_a)
print(f"result : {result}")
