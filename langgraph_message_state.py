from langgraph.graph import StateGraph, START, END, MessagesState
from langchain_core.messages import HumanMessage, AIMessage

def receives_question(state: MessagesState):
    usr_msg = HumanMessage(content="What is LangGraph?")
    return {"messages": [usr_msg]}

def answer_question(state: MessagesState):
    ai_msg = AIMessage(content="LangGraph is a library for building stateful AI agents as a graph")
    return {"messages": [ai_msg]}


builder = StateGraph(MessagesState)
builder.add_node("receives_question", receives_question)
builder.add_node("answer_question", answer_question)
builder.add_edge(START, "receives_question")
builder.add_edge("receives_question", "answer_question")
builder.add_edge("answer_question", END)

graph = builder.compile()

result = graph.invoke({"messages": []})

for msg in result["messages"]:
    role = msg.__class__.__name__
    print(f"[{role}] {msg.content}")