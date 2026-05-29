"""
Ince web katmani + kompozisyon koku (composition root).

create_app() tum bagimliliklari TEK yerde birbirine baglar: ayar -> LLM -> zincirler,
embedding -> retriever -> graf. Bu insa, import aninda DEGIL create_app cagrildiginda
(uygulama acilisinda) olur; boylece app.api'yi import etmek API anahtari/model indirme
tetiklemez ve test edilebilir kalir.

Calistirma (factory modu, import-time yan etki olmadan):
    uvicorn app.api:create_app --factory --reload

Endpoint'ler:
    POST /start  {prompt}             -> sorular | gelismis prompt
    POST /answer {thread_id, answers} -> kaldigi yerden devam -> gelismis prompt
    GET  /                            -> frontend
"""
from __future__ import annotations

import uuid

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import Command

from app.chains import build_analyzer, build_synthesizer
from app.config import Settings, get_settings
from app.knowledge import build_retriever
from app.providers import build_chat_llm, build_embed_model
from app.schemas import AnswerRequest, DoneResponse, QuestionsResponse, StartRequest
from app.workflow import build_graph


def build_default_graph(settings: Settings) -> CompiledStateGraph:
    """Ayardan gercek bagimliliklari kurup grafi insa eder."""
    llm = build_chat_llm(settings)
    embed_model = build_embed_model(settings)
    retriever = build_retriever(settings, embed_model)
    analyzer = build_analyzer(llm)
    synthesizer = build_synthesizer(llm)
    return build_graph(analyzer, synthesizer, retriever)


def _format(result: dict, thread_id: str) -> QuestionsResponse | DoneResponse:
    """Graf ciktisindan ya soru listesini ya da nihai prompt'u uretir."""
    if "__interrupt__" in result:
        payload = result["__interrupt__"][0].value
        return QuestionsResponse(questions=payload["questions"], thread_id=thread_id)
    return DoneResponse(
        improved_prompt=result.get("improved_prompt", ""), thread_id=thread_id
    )


def create_app(
    settings: Settings | None = None,
    graph: CompiledStateGraph | None = None,
) -> FastAPI:
    """Uygulama fabrikasi. graf disaridan verilebilir (test icin)."""
    settings = settings or get_settings()
    graph = graph or build_default_graph(settings)

    app = FastAPI(title="Akademik Prompt Gelistirici")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.post("/start", response_model=None)
    def start(req: StartRequest) -> QuestionsResponse | DoneResponse:
        thread_id = str(uuid.uuid4())
        config = {"configurable": {"thread_id": thread_id}}
        result = graph.invoke({"original_prompt": req.prompt}, config=config)
        return _format(result, thread_id)

    @app.post("/answer", response_model=None)
    def answer(req: AnswerRequest) -> QuestionsResponse | DoneResponse:
        config = {"configurable": {"thread_id": req.thread_id}}
        result = graph.invoke(Command(resume=req.answers), config=config)
        return _format(result, req.thread_id)

    @app.get("/")
    def index() -> FileResponse:
        return FileResponse(settings.frontend_file)

    return app
