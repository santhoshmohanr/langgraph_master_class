from typing import TypedDict
from langgraph.graph import StateGraph, START, END

class BadListState(TypedDict):
    steps: list

def step_one(state: BadListState):
    current = state["steps"]
    newlist = current + ["step_one"]
    print(f" step_one returning: {newlist}")
    return {"steps": newlist}

def step_two(state: BadListState):
    current = state["steps"]
    new_list = current + ["step_two"]
    print(f"Step_two returning: {new_list}")
    return {"steps": new_list}


builder = StateGraph(BadListState)
builder.add_node("step_one", step_one)
builder.add_node("step_two", step_two)
builder.add_edge(START, "step_one")
builder.add_edge("step_one", "step_two")
builder.add_edge("step_two", END)

graph = builder.compile()
result = graph.invoke({"steps": []})

print(f"Result : {result}")