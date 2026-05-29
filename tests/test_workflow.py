"""
Akis testleri — bagimlilik enjeksiyonunun asil getirisi burada.

Gercek LLM, embedding ya da API anahtari OLMADAN tum graf dogrulanir: sahte
(fake) analyzer / synthesizer / retriever enjekte edilir. Bu, eski tasarimda
(import aninda gercek modeller kuruluyordu) mumkun degildi.
"""
from __future__ import annotations

from app.chains import PromptAnalysis
from app.workflow import build_graph


class FakeAnalyzer:
    """invoke({"prompt": ...}) -> PromptAnalysis dondurur."""

    def __init__(self, analysis: PromptAnalysis) -> None:
        self._analysis = analysis

    def invoke(self, _inputs: dict) -> PromptAnalysis:
        return self._analysis


class FakeSynthesizer:
    def invoke(self, inputs: dict) -> str:
        return f"GELISMIS::{inputs['prompt']}::{inputs['answers']}::{inputs['techniques']}"


class FakeRetriever:
    def retrieve(self, _query: str) -> str:
        return "teknik-1\n\nteknik-2"


def _graph(needs_clarification: bool, questions: list[str]):
    analysis = PromptAnalysis(
        needs_clarification=needs_clarification, questions=questions
    )
    return build_graph(
        analyzer=FakeAnalyzer(analysis),
        synthesizer=FakeSynthesizer(),
        retriever=FakeRetriever(),
    )


def test_eksik_bilgi_yoksa_dogrudan_prompt_uretir():
    graph = _graph(needs_clarification=False, questions=[])
    config = {"configurable": {"thread_id": "t1"}}

    result = graph.invoke({"original_prompt": "tez tartisma bolumu"}, config=config)

    assert "__interrupt__" not in result
    assert result["improved_prompt"].startswith("GELISMIS::tez tartisma bolumu")
    assert "teknik-1" in result["improved_prompt"]


def test_eksik_bilgi_varsa_durur_ve_cevapla_devam_eder():
    from langgraph.types import Command

    graph = _graph(
        needs_clarification=True, questions=["Hangi alan?", "Dil TR mi EN mi?"]
    )
    config = {"configurable": {"thread_id": "t2"}}

    # 1. cagri: clarify'da durmali ve sorulari dondurmeli.
    first = graph.invoke({"original_prompt": "literatur taramasi"}, config=config)
    assert "__interrupt__" in first
    assert first["__interrupt__"][0].value["questions"] == [
        "Hangi alan?",
        "Dil TR mi EN mi?",
    ]

    # 2. cagri: ayni thread_id ile cevap verilince kaldigi yerden devam eder.
    resumed = graph.invoke(Command(resume="alan: NLP, dil: TR"), config=config)
    assert "__interrupt__" not in resumed
    assert "alan: NLP, dil: TR" in resumed["improved_prompt"]
