"""
Tek kaynak ayar (DRY).

Tum yapilandirma burada toplanir ve .env dosyasindan / ortam degiskenlerinden
okunur. Baska hicbir modul os.getenv cagirmaz; herkes Settings'i kullanir.

Sohbet (chat) saglayicisi  : OpenRouter (OpenAI uyumlu API)
Embedding (RAG) saglayicisi : varsayilan yerel HuggingFace modeli (offline, ucretsiz)

OpenRouter embedding sunmadigi icin embedding ayri tutulur ve degistirilebilir
(OCP): EMBEDDING_BACKEND ile yerel model yerine OpenAI'a gecilebilir.
"""
from __future__ import annotations

from enum import Enum
from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Proje koku: bu dosya app/config.py oldugundan iki seviye yukari cikariz.
PROJECT_ROOT = Path(__file__).resolve().parent.parent


class EmbeddingBackend(str, Enum):
    """RAG embedding'i nereden uretilecek."""

    HUGGINGFACE = "huggingface"  # yerel, ucretsiz, offline (varsayilan)
    OPENAI = "openai"            # OpenAI API anahtari gerektirir


class Settings(BaseSettings):
    """Uygulamanin tum ayarlari. .env veya ortam degiskeninden okunur."""

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- Sohbet modeli (OpenRouter, OpenAI uyumlu) -------------------------
    openrouter_api_key: str = Field(..., alias="OPENROUTER_API_KEY")
    openrouter_base_url: str = Field(
        "https://openrouter.ai/api/v1", alias="OPENROUTER_BASE_URL"
    )
    # OpenRouter model slug'i. Tool-calling destekleyen bir model sec (structured
    # output icin sart). Ornekler: "openai/gpt-4o-mini",
    # "anthropic/claude-3.5-sonnet", "google/gemini-2.0-flash-001".
    llm_model: str = Field("openai/gpt-4o-mini", alias="LLM_MODEL")
    temperature: float = Field(0.3, alias="LLM_TEMPERATURE")

    # --- Embedding (RAG) ----------------------------------------------------
    embedding_backend: EmbeddingBackend = Field(
        EmbeddingBackend.HUGGINGFACE, alias="EMBEDDING_BACKEND"
    )
    # Cok dilli kucuk model — Turkce bilgi tabani icin uygun, ~470MB ilk indirme.
    hf_embed_model: str = Field(
        "intfloat/multilingual-e5-small", alias="HF_EMBED_MODEL"
    )
    openai_api_key: str | None = Field(None, alias="OPENAI_API_KEY")
    openai_embed_model: str = Field(
        "text-embedding-3-small", alias="OPENAI_EMBED_MODEL"
    )

    # --- Retrieval ----------------------------------------------------------
    top_k: int = Field(4, alias="RETRIEVAL_TOP_K")

    # --- Yollar -------------------------------------------------------------
    knowledge_dir: Path = Field(PROJECT_ROOT / "knowledge", alias="KNOWLEDGE_DIR")
    storage_dir: Path = Field(PROJECT_ROOT / "storage", alias="STORAGE_DIR")
    frontend_file: Path = Field(
        PROJECT_ROOT / "frontend" / "index.html", alias="FRONTEND_FILE"
    )

    @field_validator("openrouter_api_key")
    @classmethod
    def _reject_placeholder_key(cls, value: str) -> str:
        """Acilista net hata ver — istek aninda anlamsiz 401 yerine."""
        cleaned = value.strip()
        if not cleaned or cleaned.endswith("...") or cleaned == "sk-or-...":
            raise ValueError(
                "OPENROUTER_API_KEY tanimli degil ya da hala placeholder "
                "('sk-or-...'). .env dosyasina gercek anahtarini yaz: "
                "https://openrouter.ai/keys"
            )
        return cleaned


@lru_cache
def get_settings() -> Settings:
    """Tekil (cached) Settings ornegi. Uygulama boyunca tek instance."""
    return Settings()
