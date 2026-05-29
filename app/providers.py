"""
Saglayici fabrikalari (OCP + DIP).

Disaridan model nesneleri uretir; uygulamanin geri kalani somut SDK'lara degil
bu fabrikalarin dondurdugu soyutlamalara (BaseChatModel, BaseEmbedding) bagimli
kalir. Saglayici degistirmek = burada tek satir.

- Sohbet : OpenRouter (ChatOpenAI'a base_url verilerek; OpenAI uyumlu).
- Embedding : yerel HuggingFace (varsayilan) veya OpenAI.
"""
from __future__ import annotations

from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI
from llama_index.core.base.embeddings.base import BaseEmbedding

from app.config import EmbeddingBackend, Settings


def build_chat_llm(settings: Settings) -> BaseChatModel:
    """OpenRouter uzerinden sohbet modeli. OpenRouter, OpenAI uyumlu oldugu
    icin ChatOpenAI'a yalnizca base_url + api_key veririz."""
    return ChatOpenAI(
        model=settings.llm_model,
        temperature=settings.temperature,
        api_key=settings.openrouter_api_key,
        base_url=settings.openrouter_base_url,
    )


def build_embed_model(settings: Settings) -> BaseEmbedding:
    """RAG icin embedding modeli. Backend ayarina gore yerel veya OpenAI."""
    if settings.embedding_backend is EmbeddingBackend.OPENAI:
        if not settings.openai_api_key:
            raise ValueError(
                "EMBEDDING_BACKEND=openai secildi ama OPENAI_API_KEY tanimsiz."
            )
        # Sadece bu dal kullanilirsa import edilir (opsiyonel bagimlilik).
        from llama_index.embeddings.openai import OpenAIEmbedding

        return OpenAIEmbedding(
            model=settings.openai_embed_model,
            api_key=settings.openai_api_key,
        )

    from llama_index.embeddings.huggingface import HuggingFaceEmbedding

    return HuggingFaceEmbedding(model_name=settings.hf_embed_model)
