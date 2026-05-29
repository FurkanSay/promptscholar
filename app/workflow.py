"""
LangGraph akisi (DIP'in kalbi).

Akis:
    START -> analyze -> [eksik bilgi var mi?]
                          |- evet -> clarify (INTERRUPT: sorulari sor) -+
                          |                                              |
                          |- hayir ------------------------------------>+--> retrieve -> synthesize -> END

Kilit nokta 1: 'clarify' dugumu interrupt() ile durur; kullanici cevaplayinca
checkpointer sayesinde tam kaldigi yerden devam eder (stateless web + stateful akis).

Kilit nokta 2: analyzer / synthesizer / retriever bu fonksiyona PARAMETRE olarak
gelir. Import aninda hicbir model kurulmaz, hicbir API anahtari gerekmez. Bu sayede
testlerde sahte (fake) bagimliliklar enjekte edilip akis API'siz dogrulanabilir.
"""
from __future__ import annotations

from typing import TypedDict

from langchain_core.runnables import Runnable
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import interrupt

from app.knowledge import Retriever


class State(TypedDict, total=False):
    original_prompt: str
    questions: list[str]
    answers: str
    techniques: str
    improved_prompt: str


def build_graph(
    analyzer: Runnable,
    synthesizer: Runnable,
    retriever: Retriever,
    checkpointer: BaseCheckpointSaver | None = None,
) -> CompiledStateGraph:
    """Bagimliliklari enjekte edilmis, derlenmis grafi dondurur.

    checkpointer verilmezse MemorySaver kullanilir (demo). Production'da
    SqliteSaver/PostgresSaver enjekte edilir.
    """

    def analyze(state: State) -> State:
        result = analyzer.invoke({"prompt": state["original_prompt"]})
        if result.needs_clarification and result.questions:
            return {"questions": result.questions}
        return {"questions": []}

    def clarify(state: State) -> State:
        # Akis burada DURUR. Web katmani sorulari gosterir; cevap gelince
        # Command(resume=...) ile tam buradan devam eder.
        answers = interrupt({"questions": state["questions"]})
        return {"answers": answers}

    def retrieve(state: State) -> State:
        query = state["original_prompt"] + "\n" + state.get("answers", "")
        return {"techniques": retriever.retrieve(query)}

    def synthesize(state: State) -> State:
        improved = synthesizer.invoke(
            {
                "prompt": state["original_prompt"],
                "answers": state.get("answers") or "(ek bilgi verilmedi)",
                "techniques": state["techniques"],
            }
        )
        return {"improved_prompt": improved}

    def route(state: State) -> str:
        return "clarify" if state.get("questions") else "retrieve"

    graph = StateGraph(State)
    graph.add_node("analyze", analyze)
    graph.add_node("clarify", clarify)
    graph.add_node("retrieve", retrieve)
    graph.add_node("synthesize", synthesize)

    graph.add_edge(START, "analyze")
    graph.add_conditional_edges(
        "analyze", route, {"clarify": "clarify", "retrieve": "retrieve"}
    )
    graph.add_edge("clarify", "retrieve")
    graph.add_edge("retrieve", "synthesize")
    graph.add_edge("synthesize", END)

    return graph.compile(checkpointer=checkpointer or MemorySaver())
