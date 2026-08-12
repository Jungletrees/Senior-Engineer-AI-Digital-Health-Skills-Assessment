# 24 — LLM Usage vs Deterministic Alternatives

**Headline finding:** this codebase is already strongly LLM-minimized. The tasks generic RAG stacks
hand to an LLM — citation formatting, numeric checking, intent classification, cache keys, routing,
fusion, metadata extraction — are **deterministic Python/SQL here**. Generative models are reserved
for answer synthesis and a few bounded semantic tasks. That's a strong, defensible story; this file
gives you the receipts and the one or two places worth softening.

## Every LLM (or model) call site

| Task | Purpose | Implementation | Category | Keep / optional / local |
|---|---|---|---|---|
| Answer synthesis | write the grounded answer over N chunks | `generation/client.py` (Anthropic/OpenAI/Gemini) | **4 — generative justified** | keep |
| Query expansion | recover thin recall | `retrieval/expand_query.py`, gated `<0.55`, ≤3 subqueries, 1 pass, deterministic fallback | 2/4 | keep, stays gated |
| Conversation summary | compress long history | `chat/conversation.py`, `Task.FAST`, over token trigger | 2 | keep (cheap model) |
| Ingestion planning | choose OCR/structure handling per doc | `agents/ingestion_agent.py` (`Task.FAST`), **falls back to deterministic path with no key** | 2/3 | **make deterministic-first / optional** |
| Grading judge | score answers in eval | `agents/judge_agent.py` (Opus, temp 0) | 4 (eval only) | keep, off request path |
| Embeddings | vectorize chunks/queries | `chunking.py` hosted/local + deterministic fallback | 3 — local/managed model | keep |
| Reranking | precision reorder | `retrieval/rerank.py` local cross-encoder | 3 — local model | keep |
| OCR | text from scanned pages | `processing.py` Tesseract (local) | 3 — local | keep |

## What is already deterministic (the impressive part)

| Task | Deterministic implementation | Not an LLM — good |
|---|---|---|
| Citation construction + validation | `response_presenter.present_answer` / `reference_line` | must be repeatable |
| Numeric-claim validation | `security/numeric_grounding.py` (regex + unit canon) | exact, testable |
| Query intent classification | `retrieval/query_analysis.py` (rules/regex) | fast, unit-testable |
| Evidence gate decisions | `chat/evidence_gate.py` | conservative, explainable |
| Result fusion (RRF) | `hybrid_search.reciprocal_rank_fusion` | pure math |
| Rerank score → confidence | sigmoid of logit | deterministic |
| Cache keys | SHA-256 (exact), pgvector NN (semantic) | identity must be stable |
| Duplicate detection | content-hash (`documents.content_hash`, `chunks.content_hash`) | exact |
| Cost/token accounting | `core/cost.py` fixed pricing table | must reconcile |
| Model/provider routing | `core/model_router.py` cheapest-configured | rules, not a model |
| Output filtering / sanitization | `security/guardrails.py` | deterministic policy |
| Doc metadata / inventory extraction | `chunk_metadata.py`, `document_inventory.py` | rule-based, persisted |
| Chunk strategy selection | `documents/chunk_strategy.py` | profile-driven rules |
| Anomaly thresholding | z-score (`scheduling/anomaly.py`) | statistical |
| Rate limit / idempotency | SQL counts + UNIQUE constraint | DB-enforced |

## Category assignment (per the four-bucket rubric)

- **Category 1 — must be deterministic (and are):** citation lookup, numeric evidence matching, cache
  keys, cost, routing, idempotency, schema/migrations, rate limits. ✅ No LLM controls these.
- **Category 2 — deterministic-first, model fallback:** conversation summary, ingestion planning,
  query expansion. Query expansion and ingestion already have deterministic fallbacks; **ingestion
  planning is the one worth making deterministic-*first*** (see below).
- **Category 3 — local model preferred (and used):** embeddings, reranking, OCR. ✅ Local by default,
  hosted optional.
- **Category 4 — generative justified:** answer synthesis (+ bounded expansion, + eval judge). ✅
  With bounded context, structured `[cite:N]` output, timeouts, evidence validation, and cost
  controls around it.

## The `#1 unnecessary-LLM` candidate to be honest about
**Ingestion planning** (`ingestion_agent.py`) can call a `Task.FAST` model to plan per-page handling.
The deterministic structure detector (`processing.detect_page_structure`) already computes tables,
figures, headings, and text-yield/OCR need without a model, and the agent falls back to that path
when no key is configured (`test_ingestion_routing.py`). So the LLM here is additive, not load-
bearing. **Recommendation:** run the deterministic profile first and only consult a model on low-
confidence pages (or make the model path opt-in). This cuts a model dependency from the ingest path,
improves testability, and reduces exposure of document content to a provider.

## LLM-minimization architecture (recommended vs current)
```
PDF validation ------- deterministic     ✅ already
PDF parsing ---------- pdfplumber         ✅ already
OCR ------------------ local Tesseract    ✅ already
Page/chunk metadata -- deterministic      ✅ already
Embeddings ----------- local/managed      ✅ already
Lexical retrieval ---- Postgres FTS        ✅ already
Vector retrieval ----- pgvector            ✅ already
Fusion --------------- deterministic RRF   ✅ already
Reranking ------------ local cross-encoder ✅ already
Relevance gate ------- deterministic       ✅ already
Numeric validation --- deterministic       ✅ already
Citation validation -- deterministic       ✅ already
Reference formatting - deterministic       ✅ already
Ingestion planning --- model-optional      ⚠ make deterministic-first
Query expansion ------ gated LLM           ✅ bounded
Answer synthesis ----- generative LLM      ✅ justified
Output filtering ----- deterministic       ✅ already
```

## Panel-ready answer — "Did you use an LLM where ordinary code was better?"
> "I treat LLMs as probabilistic reasoning components, not a replacement for application logic.
> Deterministic responsibilities — citations, numeric verification, cache identity, routing, cost,
> state transitions, formatting — live in ordinary code because they must be repeatable, and in this
> codebase they already do: intent classification, fusion, grounding, and citation validation are all
> deterministic. I reserve generation for answer synthesis and keep query expansion gated behind a
> confidence threshold. The one place I'd tighten is ingestion planning, where a fast model is
> optional over an already-deterministic structure detector — I'd make the deterministic path primary
> and consult a model only on low-confidence pages."
