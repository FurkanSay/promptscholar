"""
LangChain zincirleri (SRP).

Iki bagimsiz zincir, ikisi de bir LLM enjeksiyonuyla kurulur (DIP):

1. analyzer    : ham istegi inceler, eksikleri bulur, netlestirme sorulari uretir
                 (structured output -> PromptAnalysis).
2. synthesizer : orijinal istek + cevaplar + RAG teknikleri -> gelismis prompt.

Sistem promptlari sabittir ve burada tek yerde durur (DRY).
"""
from __future__ import annotations

from langchain_core.language_models import BaseChatModel
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable
from pydantic import BaseModel, Field


class PromptAnalysis(BaseModel):
    """analyzer zincirinin yapilandirilmis ciktisi."""

    needs_clarification: bool = Field(
        description="Prompt'u akademik kalitede gelistirmek icin eksik bilgi var mi?"
    )
    questions: list[str] = Field(
        default_factory=list,
        description="Kullaniciya sorulacak 2-4 net, kisa soru. Eksik yoksa bos liste.",
    )


_ANALYZE_SYSTEM = (
    "Sen akademik yazim icin bir prompt muhendisligi uzmanisin. Kullanicinin yazdigi "
    "ham istegi incele ve onu yuksek kaliteli bir akademik prompt'a cevirebilmek icin "
    "hangi kritik bilgilerin eksik oldugunu belirle. Tipik eksikler: hedef bolum "
    "(giris/yontem/tartisma), akademik alan, dil (TR/EN), ton, hedef dergi/tez formati, "
    "uzunluk, kaynak/atif beklentisi, hedef kitle. En fazla 4 soru sor; gereksizse hic sorma."
)

_SYNTH_SYSTEM = (
    "Sen bir prompt muhendisligi uzmanisin. Asagidaki girdilerden profesyonel, "
    "akademik kalitede, yeniden kullanilabilir bir PROMPT uret. Cikti dogrudan "
    "kullanicinin bir LLM'e yapistirabilecegi prompt olsun.\n\n"
    "Asagidaki en iyi pratik teknikleri uygula:\n{techniques}\n\n"
    "Kurallar: rol/persona ata, gorevi net tanimla, baglami ekle, cikti formatini "
    "belirt, kisitlari (uzunluk, ton, dil, atif disiplini) yaz. Uygunsa adim adim "
    "dusunmeyi ve ornek istemeyi tesvik et. Sadece nihai prompt'u dondur, aciklama yapma."
)


def build_analyzer(llm: BaseChatModel) -> Runnable:
    """Ham istegi analiz eden zincir. invoke({"prompt": ...}) -> PromptAnalysis."""
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", _ANALYZE_SYSTEM),
            ("human", "Kullanicinin ham istegi:\n\n{prompt}"),
        ]
    )
    return prompt | llm.with_structured_output(PromptAnalysis)


def build_synthesizer(llm: BaseChatModel) -> Runnable:
    """Gelismis prompt ureten zincir.
    invoke({"prompt", "answers", "techniques"}) -> str."""
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", _SYNTH_SYSTEM),
            (
                "human",
                "Kullanicinin orijinal istegi:\n{prompt}\n\n"
                "Kullanicinin netlestirme cevaplari:\n{answers}",
            ),
        ]
    )
    return prompt | llm | StrOutputParser()
