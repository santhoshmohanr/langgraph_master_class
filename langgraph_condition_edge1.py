from typing import TypedDict, Literal
from langgraph.graph import StateGraph, START, END

class NumberState(TypedDict):
    number: int
    result: str

def receive_number(state: NumberState) -> dict:
    print(f"Received Number: {state["number"]}")
    return {}

def route_even_or_odd(state: NumberState) -> Literal["even", "odd"]:
    if state["number"] % 2 == 0: 
        return "even"
    else:
        return "odd" 

def even_node(state: NumberState) -> dict:
    msg = f"{state["number"]} is even"
    print(f"[even node]: {msg}")
    return {"result": msg}

def odd_node(state: NumberState) -> dict:
    msg = f"{state["number"]} is odd"
    print(f"[odd node]: {msg}")
    return {"result": msg}

buidler = StateGraph(NumberState)
buidler.add_node("receive", receive_number)
buidler.add_node("even_node", even_node)
buidler.add_node("odd_node", odd_node)
buidler.add_edge(START, "receive")
buidler.add_conditional_edges(
    "receive",  route_even_or_odd, 
    {
        "even": "even_node", "odd": "odd_node"
    }
)

buidler.add_edge("even_node", END)
buidler.add_edge("odd_node", END)