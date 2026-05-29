"""API istek/yanit modelleri (SRP). Web sozlesmesini tek yerde tanimlar."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class StartRequest(BaseModel):
    prompt: str = Field(..., min_length=1, description="Kullanicinin ham istegi.")


class AnswerRequest(BaseModel):
    thread_id: str = Field(..., description="/start'tan donen oturum kimligi.")
    answers: str = Field(..., description="Netlestirme cevaplari (duz metin).")


class QuestionsResponse(BaseModel):
    status: Literal["questions"] = "questions"
    questions: list[str]
    thread_id: str


class DoneResponse(BaseModel):
    status: Literal["done"] = "done"
    improved_prompt: str
    thread_id: str
