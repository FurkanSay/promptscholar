# Akademik Prompt Geliştirici

Ham bir isteği alır, eksik bilgileri **sorular sorarak** tamamlar, RAG ile çektiği
prompt mühendisliği tekniklerini uygulayıp **gelişmiş, akademik bir prompt** üretir.
Akademik/tez yazımına özelleşmiştir.

## Mimari

```
                       Tarayıcı (frontend/index.html)
                                  │  /start, /answer
                                  ▼
                          FastAPI (app/api.py)
                                  │
                                  ▼
                LangGraph akışı (app/workflow.py)
   analyze ──► [eksik var mı?] ──► clarify  ── INTERRUPT ──► (cevap bekle)
                    │                                              │
                    └── hayır ─────────────────────────────────►  ▼
                                              retrieve ──► synthesize ──► gelişmiş prompt
                                                  │
                                                  ▼
                              LlamaIndex RAG (knowledge/*.md)
```

| Modül             | Sorumluluk (SRP)                                          |
|-------------------|-----------------------------------------------------------|
| `app/config.py`   | Tek kaynak ayar (pydantic-settings) — DRY                 |
| `app/providers.py`| LLM + embedding fabrikaları (OpenRouter / yerel) — OCP     |
| `app/knowledge.py`| LlamaIndex RAG retriever (yalnızca embedding)             |
| `app/chains.py`   | analyzer + synthesizer LangChain zincirleri               |
| `app/workflow.py` | LangGraph akışı; bağımlılıklar **enjekte** edilir — DIP    |
| `app/schemas.py`  | API istek/yanıt modelleri                                 |
| `app/api.py`      | İnce FastAPI katmanı + kompozisyon kökü (yan etkisiz)     |

### Tasarım ilkeleri

- **DIP / test edilebilirlik:** `workflow.build_graph()` analyzer, synthesizer ve
  retriever'ı **parametre** olarak alır. Import anında hiçbir model kurulmaz,
  hiçbir API anahtarı gerekmez. Sahte bağımlılıklarla akış API'siz test edilir
  (`tests/test_workflow.py`).
- **DRY:** Tüm ayar `config.py`'de; sistem promptları `chains.py`'de tek yerde.
- **OCP:** Embedding/sohbet sağlayıcısı tek satırda değişir (`providers.py`).
- **KISS:** Yalnızca retrieval yaptığımız için LlamaIndex'e **LLM gerekmez** —
  sadece embedding. Gereksiz bağımlılık yok.

## Stateless web + stateful döngü

Web istekleri durumsuz, ama "soru sor → cevap bekle" akışı durum ister:

- LangGraph `clarify` düğümü `interrupt()` ile **durur**.
- Checkpointer + `thread_id` her oturumu hatırlar.
- `/start` ya soruları ya prompt'u döner; sorular dönerse istemci `thread_id`'yi saklar.
- `/answer` `Command(resume=cevaplar)` ile grafı **tam kaldığı yerden** sürdürür.

> Not: Varsayılan `MemorySaver` bellekte tutar (demo). Production'da `build_graph`'a
> `SqliteSaver`/`PostgresSaver` enjekte et — kod değişmeden kalıcı olur.

## Sağlayıcılar

- **Sohbet → OpenRouter** (OpenAI uyumlu API; `ChatOpenAI` + `base_url`).
- **Embedding → yerel HuggingFace** (varsayılan; ücretsiz, offline, çok dilli).
  OpenRouter embedding sunmadığı için RAG embedding'i ayrı tutulur ve
  `EMBEDDING_BACKEND=openai` ile değiştirilebilir.

## Kurulum

```bash
pip install -r requirements.txt
cp .env.example .env        # Windows: copy .env.example .env
# .env içine OPENROUTER_API_KEY yaz
```

## Çalıştırma

```bash
uvicorn app.api:create_app --factory --reload
```

Tarayıcıda **http://localhost:8000** aç. İlk çağrıda `knowledge/` indekslenip
`storage/` altına kaydedilir; ilk çalıştırmada yerel embedding modeli indirilir.

## Test

```bash
pip install pytest
pytest
```

## Genişletme fikirleri

- `knowledge/` klasörüne kendi prompt sistemlerini (humanize v1–v5, citation gap
  şablonları) ekle — RAG anında onları kullanmaya başlar.
- Üretilen prompt'tan sonra bir **kalite skoru** düğümü ekle (LLM-as-judge).
- `MemorySaver` → `SqliteSaver` ile kalıcı oturum.
- LangSmith bağlayıp her adımı trace et.
