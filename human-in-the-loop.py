from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt, Command

class SimpleState(TypedDict):
    proposed_action: str
    approved: bool
    result: str

def propose_action(state: SimpleState) -> dict:
    #Step 1: the AI propose an action
    action = "Send a welcome email to new users"
    print(f"[propose_action] proposing: '{action}'")
    return {"proposed_action": action}

def ask_human(state: SimpleState) -> dict:
    # Step 2: pause and ask the human for approval
    # interrupt() saves state and halts the graph
    #when the graph is resumed, interrupt() returns the human's answer.
    print("[ask human] calling interrupt() -- graph will PAUSE now.")
    answer = interrupt({
        "question": f"Approve this action? '{state['proposed_action']}'",
        "hint": "Reply 'yes' to approve or 'no' to cancel"
    })

    approved = (str(answer).strip().lower() == 'yes')
    print(f"[ask_human] Resumed! Human Said: '{answer}' --> approved = {approved}")
    return {"approved": approved}


def finish(state: SimpleState) -> dict:
    #Step3: act on the human's decision
    if state['approved']:
        result = f"ACTION EXECUTed: {state['proposed_action']}"
    else:
        result = "Action canceled by human"
    print(f"[Finish] {result}")
    return {"result": result}

builder = StateGraph(SimpleState)

builder.add_node("propose_action", propose_action)
builder.add_node("ask_human", ask_human)
builder.add_node("finish", finish)

builder.add_edge(START, "propose_action")
builder.add_edge("propose_action", "ask_human")
builder.add_edge("ask_human", "finish")
builder.add_edge("finish", END)

checkpointer = MemorySaver()
graph = builder.compile(checkpointer=checkpointer)

config = {"configurable":{"thread_id": "demo-1"}}

result = graph.invoke(
    {"proposed_action": "", "approved": False, "result": ""},
    config
)

snapshot = graph.get_state(config)

print("=== Graph is paused ===")
print(f"Next node to run : {snapshot.next}")
print(f"Current state    : {snapshot.values}")
print()

# The interrupt payload is stored in snapshot.tasks
for task in snapshot.tasks:
    print(f"Pending task     : {task.name}")
    if task.interrupts:
        for intr in task.interrupts:
            print(f"Interrupt payload: {intr.value}")

print("=== Resuming with human answer: 'yes' ===\n")

final_result = graph.invoke(Command(resume="yes"), config)

print(f"\nFinal state: {final_result}")