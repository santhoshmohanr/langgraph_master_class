from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END


def keep_max(old: int, new: int) -> int:
    # Reducer: keep whichever value is larger.
    result = max(old, new)
    print(f"    keep_max({old}, {new}) -> {result}")
    return result


class ScoreState(TypedDict):
    best_score: Annotated[int, keep_max]   # custom reducer attached here
    label: str                             # plain field — normal overwrite


def evaluator_a(state: ScoreState) -> dict:
    my_score = 42
    print(f"  evaluator_a reports score={my_score}")
    return {"best_score": my_score}


def evaluator_b(state: ScoreState) -> dict:
    my_score = 87
    print(f"  evaluator_b reports score={my_score}")
    return {"best_score": my_score, "label": "evaluator_b_wins"}


builder = StateGraph(ScoreState)
builder.add_node("evaluator_a", evaluator_a)
builder.add_node("evaluator_b", evaluator_b)
builder.add_edge(START,         "evaluator_a")
builder.add_edge("evaluator_a", "evaluator_b")
builder.add_edge("evaluator_b", END)
graph = builder.compile()

result = graph.invoke({"best_score": 0, "label": "none"})
print("\nFinal best_score:", result["best_score"])  # should be 87
print("Final label:     ", result["label"])



