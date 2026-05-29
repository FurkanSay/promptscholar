"""
Bilgi tabani / RAG katmani (SRP).

knowledge/ altindaki akademik prompt tekniklerini indeksler ve bir sorguya en
alakali teknikleri DUZ METIN olarak donduren bir retriever saglar.

Onemli sadelestirme: yalnizca *retrieval* yapildigi icin LlamaIndex'in bir
LLM'e ihtiyaci YOK — sadece embedding yeter. Bu yuzden embedding disaridan
enjekte edilir (DIP) ve LLM hic kurulmaz.

Workflow somut LlamaIndex'e degil, asagidaki `Retriever` Protocol'une bagimlidir;
boylece testlerde sahte (fake) retriever enjekte edilebilir.
"""
from __future__ import annotations

from typing import Protocol, runtime_checkable

from llama_index.core import (
    Settings as LlamaSettings,
    SimpleDirectoryReader,
    StorageContext,
    VectorStoreIndex,
    load_index_from_storage,
)
from llama_index.core.base.embeddings.base import BaseEmbedding

from app.config import Settings


@runtime_checkable
class Retriever(Protocol):
    """Bir sorgu icin alakali teknik metnini donduren soyutlama."""

    def retrieve(self, query: str) -> str:  # pragma: no cover - arayuz
        ...


class LlamaIndexRetriever:
    """LlamaIndex vektor indeksini saran somut retriever."""

    def __init__(self, index: VectorStoreIndex, top_k: int) -> None:
        self._engine = index.as_retriever(similarity_top_k=top_k)

    def retrieve(self, query: str) -> str:
        nodes = self._engine.retrieve(query)
        return "\n\n".join(node.get_content() for node in nodes)


def build_retriever(settings: Settings, embed_model: BaseEmbedding) -> Retriever:
    """Indeksi kurar (yoksa) ya da diskten yukler ve retriever dondurur.

    Embedding disaridan verilir; LLM kullanilmadigindan global LLM kapatilir.
    """
    LlamaSettings.embed_model = embed_model
    LlamaSettings.llm = None  # retrieval-only: yanlislikla OpenAI default cikmasin

    storage_dir = settings.storage_dir
    if storage_dir.exists():
        ctx = StorageContext.from_defaults(persist_dir=str(storage_dir))
        index = load_index_from_storage(ctx)
    else:
        documents = SimpleDirectoryReader(str(settings.knowledge_dir)).load_data()
        index = VectorStoreIndex.from_documents(documents)
        index.storage_context.persist(persist_dir=str(storage_dir))

    return LlamaIndexRetriever(index, settings.top_k)
