from dotenv import load_dotenv
import os

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, START, END, MessagesState
from langchain.agents import create_agent
from langchain_core.messages import SystemMessage, AIMessage, HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from pydantic import BaseModel
from IPython.display import Image, display
from pathlib import Path

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

if not api_key or not api_key.strip():
    ValueError(
        "OPENAI_API_KEY is missing or empty. "
        "Please configure it in your .env file."
    )


llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

@tool
def search_web(query: str) -> str:
    'Search the web for information about a topic. Returns simulated results.'

    simulated_result = {
         "python": (
            "Python is a high-level, interpreted programming language created by "
            "Guido van Rossum in 1991. It emphasises readability and supports "
            "multiple programming paradigms."
        ),
        "langgraph": (
            "LangGraph is a library for building stateful, multi-step AI applications "
            "as graphs. It is built on top of LangChain and supports loops, branching, "
            "memory, and multi-agent workflows."
        ),
        "ai agents": (
            "AI agents are autonomous programs that perceive their environment, "
            "make decisions, and take actions to achieve goals. Modern LLM-based "
            "agents use a Think -> Act -> Observe loop."
        ),
    }

    query_lower = query.lower()
    for key, content in simulated_result.items():
        if key in query_lower:
            return f"Search results for '{query}': \n{content}"
        else:
             return (
                f"Search results for '{query}':\n"
                "Found general information: This is a topic worth exploring further. "
                "The subject involves multiple interconnected concepts and has grown "
                "significantly in recent years."
             )

@tool
def format_report(content: str, title: str = "Report") -> str:
    'Format raw content into a well-structured report with title and sections.'
    report = (
        f"=== {title.upper()} ===\n\n"
        f"SUMMARY\n"
        f"-------\n"
        f"{content}\n\n"
        f"CONCLUSION\n"
        f"----------\n"
        f"This report was compiled by the Writer agent based on research findings."
    )

    return report


#Creating Agents
research_agent = create_agent(
    model=llm,
    tools=[search_web],
    system_prompt=(
        "you are a research specialist."
        "you job is to find accurate information about any topics. "
        "Use the search_web tool to loop up facts."
        "Return a clear, factual summary of what you found"
    ),
)

writer_agent = create_agent(
    model=llm,
    tools=[format_report],
    system_prompt=(
        "you are a writing specialist."
        "Your job is to take research fidnings and turn them into a"
        "well-strcutured, readable report."
        "Use the format_report tool to structure the output"
        "make the report clear and professional"
    ),
)


class AgentState(MessagesState):
    next: str

class RouteDecision(BaseModel):
    next: Literal["researcher", "writer", "FINISH"]

supervisor_llm = llm.with_structured_output(RouteDecision)

SUPERVISOR_SYSTEM_PROMPT = (
    "You are a supervisor managing a team of two specialist agents:\n"
    "\n"
    "  - researcher : Finds facts, searches for information, gathers data\n"
    "  - writer     : Takes research findings and writes a well-formatted report\n"
    "\n"
    "Given the conversation history, decide which agent should act next.\n"
    "\n"
    "Rules:\n"
    "- If the user request involves finding information, route to 'researcher' first\n"
    "- If research has been done and a report is needed, route to 'writer'\n"
    "- If both research and writing are complete, return 'FINISH'\n"
    "- If the task can be answered without research or writing, return 'FINISH'\n"
    "\n"
    "Respond with ONLY the name of the next agent, or 'FINISH'."
)


def supervisor_node(state: AgentState) -> dict:
    'Read the conversation and decide which worker runs next.'

    #Build the messages to send to the supervisor LLM
    #System prompt first, then the full conversation hisotry
    messages = [SystemMessage(content=SUPERVISOR_SYSTEM_PROMPT)] + state["messages"]

    #Ask supervisor LLM to make a routing decision
    decision: RouteDecision = supervisor_llm.invoke(messages)

    #return the routing decision -- this updates state['next']
    print(f"[Supervisor] --> rotuing to: {decision.next}")
    return {"next": decision.next}


def researcher_node(state: AgentState) -> dict: 
    'Run the researcher agent and return its response to the shared state'

    print("[researcher] working...")

    # Invoke the researcher agent with the current conversation
    result = research_agent.invoke({"messages": state["messages"]})

    # The agent return a full messages list; we take the last message (its answer).
    last_message = result["messages"][-1]

    #wrap it in an AIMessage tagged with the agent's name so we can trace it. 
    agent_message = AIMessage(content=last_message.content, name="researcher")

    #Returning {"messages": [...]} causes MessagesState to APPEND (not replace)
    return {"messages": [agent_message]}


def writer_node(state: AgentState) -> dict:
    'Run the writer agent and return its response to the shared state'

    print(f" [writer] working ...")

    #Invoke the writer agent with the current conversation
    result = writer_agent.invoke({"messages": state["messages"]})

    last_messages = result["messages"][-1]

    agent_message = AIMessage(content=last_messages.content, name="writer")

    return {"messages": [agent_message]}


def route_to_next(state: AgentState) -> Literal["researcher", "writer", "__end__"]:
    'Read the supervisor decision and return the next node name'
    next_agent = state["next"]

    if next_agent == "FINISH":
        return END

    return next_agent


builder = StateGraph(AgentState)

builder.add_node("supervisor", supervisor_node)
builder.add_node("researcher", researcher_node)
builder.add_node("writer", writer_node)

builder.add_edge(START, "supervisor")
builder.add_conditional_edges(
    "supervisor",
    route_to_next,
    {
        "researcher": "researcher",
        "writer": "writer",
        END: END
    },
)

builder.add_edge("researcher", "supervisor")
builder.add_edge("writer", "supervisor")

graph = builder.compile()

png_data = graph.get_graph().draw_mermaid_png()

output_path = Path("langgraph.png")
output_path.write_bytes(png_data)

print(f"Graph saved to: {output_path.resolve()}")


initial_input = {
    "messages": [HumanMessage(content=(
        "Please research LangGraph and then write a short report about it. "
        "First gather the facts, then format them into a report."
    ))]
}

# Run the graph -- it will loop through supervisor -> researcher -> supervisor -> writer -> END
final_state = graph.invoke(initial_input)
# Print all messages in order to see the full agent conversation
for i, msg in enumerate(final_state["messages"]):
    role = getattr(msg, "name", None) or type(msg).__name__
    print(f"\n[{i+1}] {role.upper()}")
    print("-" * 40)
    print(msg.content[:600])  # truncate very long messages for readability
    if len(msg.content) > 600:
        print("  ... (truncated)")

