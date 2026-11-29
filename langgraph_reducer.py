from typing import TypedDict, Annotated
from operator import add
from langgraph.graph import START, END, StateGraph

class GoodListState(TypedDict):
    steps: Annotated[list, add]

def step_one(state: GoodListState):
    print(f" step_one returning: {state['steps']}")
    return {"steps": ["step_one"]}

def step_two(state: GoodListState):
   
    print(f"Step_two returning: {state['steps']}")
    return {"steps": ["step_two"]}


builder = StateGraph(GoodListState)
builder.add_node("step_one", step_one)
builder.add_node("step_two", step_two)
builder.add_edge(START, "step_one")
builder.add_edge("step_one", "step_two")
builder.add_edge("step_two", END)

graph = builder.compile()
result = graph.invoke({"steps": []})

print(f"Result : {result}")