# RAG Platform — Architecture Blueprint & Audit (Single Source of Truth)

**Status:** Final blueprint for assessment review and production hand-off.
**Scope:** Complete end-to-end audit of the frontend and backend as they exist today — how every subsystem works, what models/strategies/indexes/security/observability are in place, measured performance — followed by a fact-based, prioritized improvement roadmap grounded in current industry references.
**Audience:** (1) an assessment panel that needs to understand the whole system without reading the code, and (2) a production team that will harden and scale it.

> This document is the *authoritative* end-to-end description. The historical design log lives in `build-plans-architecture/ARCHITECTURE (4).md` (§18 Decision Log) and the production plan in `DEPLOYMENT.md`; this blueprint consolidates and supersedes their narrative for onboarding purposes.
>
> 📖 **Two ways to read this:** **Part A (§1–§21)** is the precise engineering reference for assessors and the production team. **[Part B — "Explain It Like I'm 12"](#part-b--explain-it-like-im-12-)** re-teaches the *entire* system with everyday analogies (an amusement-park ride, an open-book test, buying a printer vs. the copy shop) so a complete beginner can understand the concepts, tradeoffs, engineering standards, and production setup. New to this? **Start with Part B, then come back to Part A.**

---

## Table of contents

1. [Executive summary](#1-executive-summary)
2. [System overview](#2-system-overview)
3. [Technology stack](#3-technology-stack)
4. [Data model & schema](#4-data-model--schema)
5. [Ingestion pipeline](#5-ingestion-pipeline)
6. [Models, routing & degradation](#6-models-routing--degradation)
7. [Retrieval & search](#7-retrieval--search)
8. [Evidence, generation & grounding](#8-evidence-generation--grounding)
9. [Caching](#9-caching)
10. [Security & authentication](#10-security--authentication)
11. [Observability, traceability & cost tracking](#11-observability-traceability--cost-tracking)
12. [Evaluation & quality](#12-evaluation--quality)
13. [Reliability](#13-reliability)
14. [Performance & latency](#14-performance--latency)
15. [Frontend & UX](#15-frontend--ux)
16. [Testing & CI](#16-testing--ci)
17. [Deployment](#17-deployment)
18. [Known limitations & risks](#18-known-limitations--risks)
19. [Future improvements roadmap](#19-future-improvements-roadmap)
20. [Self-hosted OSS models vs managed APIs — break-even & agentic model selection](#20-self-hosted-oss-models-vs-managed-apis--break-even--agentic-model-selection)
21. [Appendix](#21-appendix)

---

## 1. Executive summary

This is a **retrieval-augmented generation (RAG) platform** for question-answering over uploaded PDF documents, built to a clinical/digital-health quality bar (grounded, cited answers; honest refusals; auditable cost and provenance). It runs entirely on an **open, self-hostable stack** — FastAPI + PostgreSQL 16 with `pgvector` (HNSW) as the *single* store for retrieval, caches, audit, and evaluation — with a provider-agnostic model layer that routes to the cheapest capable hosted model and degrades safely when no key is present.

### What it does, in one pass
Upload a PDF → it is validated, de-duplicated, structure-detected (tables/figures/OCR), chunked by a per-document strategy, annotated with deterministic metadata, embedded, and indexed. Ask a question → the query is classified, retrieved via **document-aware hybrid search + cross-encoder reranking**, gated for evidence sufficiency, answered by a routed LLM under a strict `[cite:n]` citation contract, filtered for grounding/PII/leaks, and returned with citations that resolve to real source pages — every step audited with latency, tokens, and cost.

### Measured performance (final system)

**Correctness — full 100-question stress bank** (fresh per question, real Gemini generation, benchmark's own keyword+citation scorer):

| Category | N | Passed | Avg score | Original baseline |
|---|---:|---:|---:|---|
| Synthesis | 20 | 6 | 51.0 | 2 · 35.3 |
| Numerical Citation | 30 | 16 | 72.6 | 13 · 63.6 |
| Semantic Inference | 25 | 3 | 49.8 | 0 · 37.7 |
| Out-of-Scope / No-Answer | 25 | 23 | 92.0 | 0 · 40.6 |
| **Total** | **100** | **48** | **67.5** | **15 · 45.7** |

Overall **15 → 48 passes (3.2×)**, average **45.7 → 67.5**, and **zero reliability artifacts** (the original run left 23 `in_flight`/`429` rows; the final run produced none). *Caveat:* the scorer is a strict keyword/citation proxy with a hard 70 pass-line — many "failures" at 60–69 are correct-but-differently-worded; effective quality is higher than 48/100. Semantic Inference (multi-hop "why/what-does-this-imply") is the genuine weak area, primarily because the cost-routed generation model is the *cheapest* tier (`gemini-3.1-flash-lite`).

**Engineering quality:** full backend test suite **267 passed / 12 skipped**, hermetic (no hosted providers); CI builds every image cold (`--no-cache`) and runs the full suite.

### Headline strengths
- Single-datastore transactional boundary (retrieve + filter + cache + audit are one consistent unit).
- Provider-agnostic routing with honest, user-visible degradation.
- Grounding is structural, not hopeful: a citation cannot name a source the backend did not supply; unsupported numeric claims are filtered.
- Deep observability and per-request cost attribution already persisted.

### Headline gaps (detailed in §18, addressed in §19)
- Generation runs on the cheapest model tier by default → weak multi-hop reasoning.
- Free-tier embedding quota throttles ingestion of large documents.
- Ingestion is an in-process background task (not a durable queue).
- Demo-grade security posture (anonymous chat, public document routes, first-hop `X-Forwarded-For`).
- Application `INFO` logs suppressed in the running container (observability gap).

---

## 2. System overview

Three application surfaces share one backend contract (`/api/v1/chat`, `/api/v1/documents`). Neither chat client owns retrieval, generation, or citation logic — a behavioral difference between them would be a bug.

```mermaid
flowchart TD
    U[User] -->|browser| FE[Next.js frontend :3000<br/>chat + documents]
    U -->|browser| CL[Chainlit chat :8000]
    FE -->|/api/v1| BE[FastAPI backend :6100]
    CL -->|/api/v1/chat| BE
    BE --> DB[(PostgreSQL 16 + pgvector<br/>chunks, caches, audit, eval)]
    BE --> FS[[uploads + page_images<br/>local volume / S3]]
    BE -->|routed, cheapest capable| LLM{{Model layer<br/>Gemini / OpenAI / Anthropic<br/>+ deterministic fallback}}
    BE --> RR[[Local cross-encoder reranker<br/>sentence-transformers, CPU]]
    SCH[APScheduler-style jobs<br/>advisory-lock singleton] --> DB
```

### `/chat` request lifecycle (ordering is a safety contract)

```mermaid
sequenceDiagram
    participant C as Client
    participant API as /api/v1/chat
    participant DB as Postgres
    participant RA as Retrieval Agent
    participant G as Generation (routed)
    C->>API: POST {message, session_id}
    API->>DB: ensure session, claim audit row (idempotency key = session:turn)
    Note over API: duplicate key → poll for the first result (202 if still running)
    API->>API: input validation (size, null bytes, length)
    API->>DB: rate limit (session + IP windows)
    API->>DB: exact + semantic cache lookup
    API->>API: query analysis + evidence gate (fast no-answer for external/current facts)
    API->>RA: document-aware hybrid retrieval + rerank
    API->>API: evidence gate #2 (numeric evidence present?)
    API->>G: generate under [cite:n] contract
    API->>API: presentation + output filter (grounding, PII, leak)
    API->>DB: write eligible caches + turn messages + finalize audit (latency, tokens, cost)
    API-->>C: {answer, citations, cache_status, model_status, audit id, filter status}
```

The invariant order is **validate → claim/audit idempotency → rate-limit → cache → evidence-gate → retrieve → generate → present/filter → write eligible caches**. Rate-limiting happens *before* cache lookup by design (documented: cache hits count against the public quota).

---

## 3. Technology stack

| Layer | Choice (pinned) | Why |
|---|---|---|
| Backend API | **FastAPI 0.136**, Uvicorn 0.46, async | Async I/O for DB + provider calls; typed request/response via Pydantic 2.13. |
| Language runtime | Python 3.12 | Modern typing, `asyncio`. |
| Datastore | **PostgreSQL 16 + pgvector (HNSW)** | One store for vectors, full-text, caches, audit, eval — keeps "retrieve/filter/cache/audit" one transaction. |
| ORM / driver | **SQLAlchemy 2.0 async + asyncpg 0.29** | Async sessions; explicit `text()` SQL where vector/tsvector operators are needed. |
| Migrations | **Alembic 1.17** (18 versioned, additive) | Reviewable schema history; up/down tested in CI. |
| Reranker | **sentence-transformers 5.6**, `cross-encoder/ms-marco-MiniLM-L-6-v2`, CPU-only `torch 2.9.1+cpu` | No per-query API cost; strong two-stage retrieval. |
| PDF / OCR | **pdfplumber 0.11**, **pdf2image 1.17 + Poppler**, **pytesseract 0.3 + Tesseract** | Deterministic text/table extraction; rasterization + OCR fallback for scanned/visual pages. |
| Model SDKs | **anthropic 0.75**; OpenAI/Gemini via `httpx 0.28` | Official SDK for Anthropic; thin HTTP clients for others behind one protocol. |
| Frontend | **Next.js / React (TypeScript)** | Documents management + chat; app-shell with route-driven nav. |
| Secondary chat | **Chainlit** | Streaming-style chat surface over the same API. |
| Object storage | Local volume (dev) / **S3** (prod, `boto3`) | `UPLOAD_STORAGE_BACKEND` / `PAGE_IMAGE_STORAGE_BACKEND` switch. |
| Scheduling | In-process scheduler, **Postgres advisory-lock singleton** | Cache hygiene, grading, anomaly, gold-eval — safe across replicas. |
| Containerization | Docker Compose (backend, frontend, chainlit, `pgvector/pgvector:pg16`) | One-command local stack; named volumes for DB, uploads, page images. |

---

## 4. Data model & schema

18 Alembic migrations define **14 tables** plus one view. All schema changes are additive and versioned. Key tables:

| Table | Purpose | Notable columns / indexes |
|---|---|---|
| `documents` | Uploaded PDF metadata | `content_hash` (SHA-256, unique — dedup), `status` (`processing`/`indexed`/`failed`), `page_count`, `metadata` JSONB |
| `chunks` | Retrievable text units | `content`, generated `content_tsv` (full-text), `embedding VECTOR(1536)`, `section_path`, `page_number`, `content_hash`; **Phase 2**: `metadata` JSONB, `theme_tags`/`entity_tags`/`metric_tags` TEXT[], `content_kind`. HNSW (cosine) on `embedding`; GIN on `content_tsv` + all tag arrays + metadata |
| `document_inventory` | **Phase 2** structured facts, 1/doc | authors, organizations, section headings, table/figure/reference counts, dates, unit-bearing `numeric_facts` JSONB |
| `page_images` | Rasterized pages for multimodal | `storage_ref`, `has_table`, `has_figure`; unique `(document_id, page_number)` |
| `chat_sessions`, `chat_messages` | Conversation state | `source_chunk_ids`; `system_summary` rolling summaries |
| `exact_cache` | Normalized-query cache | PK `query_hash` (SHA-256), `expires_at` (TTL), `source_chunk_ids` |
| `semantic_cache` | Near-duplicate query cache | `query_embedding VECTOR(1536)` (HNSW), `embedding_model` (scoping), `hit_count`, `last_used_at` (LRU) |
| `query_audit_log` | Per-request audit | `cache_status`, `retrieval_mode`, `grounded`, `client_ip` INET, `input/output_validation`, `latency_ms`, `token_input/output`, `cost_usd`, `idempotency_key` (unique) |
| `agent_trace_log` | Per-decision trace | `agent_id`, `event_type` (`tool_call`/`decision`/`score`), `score`, `input`/`output` JSONB — router choice, retrieval confidence, chunk strategy, evidence-gate reason, document-aware coverage |
| `response_grade` | LLM-judge grades | `judge_score`, `judge_rationale`, `grounding_check_passed`, reproducibility metadata |
| `anomaly_flag` | Statistical anomaly detection | z-score vs rolling baseline, hourly cadence |
| `gold_eval_run` / `gold_eval_result` | Gold-standard eval history | corpus/rubric/judge version pinning, category scores, deviation tracking |
| `agentops_summary` (view) | Ops rollup | aggregates audit + grades |

**Design decision:** every stateful concern lives in PostgreSQL, so the application tier is stateless and disposable, and recovery is a database restore plus a redeploy. The only inputs that cannot be regenerated are the uploaded PDFs (kept on a volume/S3).

---

## 5. Ingestion pipeline

Upload is validated synchronously at the edge; heavy work runs after the response as a FastAPI background task (`worker.process_document`).

```mermaid
flowchart LR
    A[POST /documents] --> B{Validate<br/>magic bytes, size,<br/>page count ≤700}
    B -->|dedup by SHA-256| C[Persist document<br/>status=processing]
    C --> D[Background task]
    D --> E[Ingestion Agent<br/>bounded tool loop]
    E --> E1[detect_structure]
    E --> E2[extract_text_ocr_fallback]
    E --> E3[flag_table_pages]
    E --> F[Chunk strategy selection<br/>structure-aware | fixed-size+overlap]
    F --> G[Deterministic metadata<br/>content_kind, theme/entity/metric tags]
    F --> H[Document inventory extraction]
    G --> I[Embed with reuse<br/>by content_hash]
    I --> J[Persist chunks + inventory<br/>status=indexed]
```

**Validation & dedup:** PDF magic-byte check, size cap (65 MB), page cap (700), and content-hash de-duplication (identical bytes are never re-ingested; an existing `indexed`/`processing` doc short-circuits).

**Structure detection (`documents/processing.py`):** per page, detects table bounding boxes, figure-like content, heading candidates, and a **low-text-yield signal** (`OCR_TEXT_YIELD_THRESHOLD=0.15`) that triggers OCR. Rasterization at `PAGE_IMAGE_DPI=200` produces page images for flagged (table/figure) pages, attached to generation as multimodal context.

**Ingestion Agent (`agents/ingestion_agent.py`):** a bounded agentic loop with a *fixed* three-tool scope — `detect_structure`, `extract_text_ocr_fallback`, `flag_table_pages` — with a page-scaled iteration cap. The judgment calls (is this page a scan needing OCR? does it hold a table?) are agentic; the mechanical steps (chunk, embed, write) are deterministic controller calls. This bounds cost/latency while keeping the parts that need judgment flexible.

**Chunking strategy (`documents/chunk_strategy.py`):** chosen *per document* — **structure-aware** (any table, or a navigable heading hierarchy: preserves table integrity and injects section context) or **fixed-size ~480 tokens / 15% overlap** (structureless scans, where inventing boundaries would hurt). The decision is persisted to `documents.metadata` and traced.

**Metadata generation (Phase 2, `documents/chunk_metadata.py`):** deterministic — `content_kind` (prose/table/figure/sparse_visual_page/bibliography/author_block/placeholder_text), theme/entity/metric tags, and unit-bearing numeric facts (`2.5 kg CO2e/boe`, `~70%`, `2022`). Raw `content` is never modified, so citations stay truthful. A metadata-enriched retrieval string is stored for observability. **Design choice:** embeddings remain on *raw* content (not the enriched string) to preserve embedding-reuse consistency and citation fidelity; the metadata is used for *filtered* retrieval (§7).

**Document inventory (Phase 2, `documents/document_inventory.py`):** one deterministic fact row per document — authors, organizations, section headings, table/figure/reference counts, dates, numeric facts — so structure/count questions are answered from persisted facts rather than semantic guessing.

**Embedding reuse (`documents/chunking.py`):** vectors are keyed by `chunks.content_hash` scoped to `embedding_model`; identical text (re-exports, shared boilerplate) is embedded once, ever, across documents and sessions. The Gemini client retries `429`/5xx with exponential backoff and paces batches under a free-tier RPM budget.

---

## 6. Models, routing & degradation

A single provider-agnostic router (`core/model_router.py`) decides, per task, which model to use from whatever keys are configured.

**Tasks & catalog (cheapest capable wins; ranked by `blended_cost = input×4 + output` because prompts are long and answers short):**

| Task | Preference order | Rationale |
|---|---|---|
| **CHAT** (answer quality is the product) | `gemini-3.1-flash-lite` → `gpt-4.1-mini` → `claude-sonnet-5` | Best value capable model for grounded answers |
| **FAST** (summaries, query expansion, ingestion planning, grading prechecks) | `gemini-3.1-flash-lite` → `gpt-4o-mini` → `claude-haiku-4-5` | Cheapest small model — paying Opus rates here is waste |
| **Embedding** | `gemini-embedding-001` → `text-embedding-3-small` → `voyage-3` (all 1536-dim) | Cheapest configured; dimension must equal `EMBEDDING_DIM` |
| **Judge** (pinned, *not* routed) | `claude-opus-4-8`, temp 0, rubric-versioned | A grader must be stable or score trends measure the judge's drift |

**Notable:** the default embedding model in the running stack, **Gemini `gemini-embedding-001`, currently *leads* the English MTEB leaderboard (~68.3)** — the embedding layer is already best-in-class; the quality ceiling is set by the *generation* tier and by retrieval technique, not the embeddings.

**Honest degradation (`model_status`):** if no generation key is configured, a deterministic extractive fallback returns document sentences that share words with the question; if no embedding key, retrieval runs lexical-only. Either case returns a plain-language `model_status` notice the UI renders, so a reviewer never judges quality on a degraded path unknowingly. In the assessment run, `model_status = {mode: full, provider: gemini, model: gemini-3.1-flash-lite}` — real generation, no degradation.

---

## 7. Retrieval & search

Retrieval is a **two-stage, document-aware, hybrid** pipeline with a bounded agentic fallback.

```mermaid
flowchart TD
    Q[Query] --> QA[Query analysis<br/>intent + doc aliases + entities + numeric?]
    QA -->|multi-doc / all-docs| DAR[Per-document quota retrieval]
    QA -->|single| FLAT[Flat hybrid retrieval]
    DAR --> HS
    FLAT --> HS[Hybrid search]
    HS --> V[Vector: pgvector HNSW cosine<br/>SET LOCAL hnsw.ef_search=40]
    HS --> L[Lexical: content_tsv plainto_tsquery]
    V --> RRF[Reciprocal Rank Fusion k=60<br/>ordering only, never confidence]
    L --> RRF
    RRF --> RR[Cross-encoder rerank top_n=5<br/>sigmoid-bounded score]
    RR --> GATE{rerank score ≥ 0.55?}
    GATE -->|yes| CTX[Compaction + page images → context]
    GATE -->|no| EXP[Query expansion 1–3 subqueries<br/>merge + rerank, ≤3 iterations]
    EXP --> CTX
```

**Query analysis (`retrieval/query_analysis.py`, Phase 3):** a *pure, deterministic, typed* classifier — no DB, no LLM — that assigns one of eight intents (single_fact, numeric_fact, multi_document_comparison, all_documents, table_or_figure, document_inventory, out_of_scope_current_fact, entity_present_attribute_absent), detects document aliases (`Document 1`/`Chevron`, etc.), entities, requested attributes, and whether numeric evidence is required. It is the foundation for both document-aware retrieval and the evidence gate.

**Document-aware retrieval (`agents/retrieval_agent.py`, Phase 3):** when the analyzer resolves ≥2 required documents, retrieval runs **per document with a quota** and reranks the merged, diverse pool — so a document with many chunks (e.g. a 582-chunk paper) cannot starve a 9-chunk document. Coverage is written to `agent_trace_log`. This is the change that tripled Synthesis pass rate.

**Hybrid search (`retrieval/hybrid_search.py`):** pgvector HNSW cosine (`c.embedding <=> query`, with `SET LOCAL hnsw.ef_search` inside the same transaction) + PostgreSQL full-text (`content_tsv @@ plainto_tsquery`) fused by **Reciprocal Rank Fusion (k=60)**. RRF is *ordering-only* and is never treated as a confidence score (a deliberate guard against the known RRF range mismatch).

**Reranking (`retrieval/rerank.py`):** a local cross-encoder scores every query/chunk pair; scores are sigmoid-bounded to [0,1]; top-5 are kept. **The reranker score — not RRF — is the confidence signal.**

**Agentic gate (`retrieval/expand_query.py`):** if top rerank confidence < 0.55, a FAST-tier model expands the query into 1–3 subqueries; results merge and re-rank, bounded to ≤3 iterations, then fall back deterministically. This keeps the cheap deterministic path as the default and only pays the "agentic tax" when confidence is low.

**Context assembly:** selected chunks are compacted by deterministic lexical-overlap sentence selection (`retrieval/compaction.py`) restored to document order; page images for flagged pages are attached for multimodal-capable models. Chunk ids, document ids, page numbers, and section paths are preserved end-to-end for citations.

**Indexing parameters (current):** HNSW defaults, `ef_search=40`, `retrieval_top_k=20`, `rerank_top_n=5`, `rrf_k=60`.

---

## 8. Evidence, generation & grounding

Grounding is enforced *structurally* at three points: before generation (evidence gate), during generation (citation contract), and after generation (output filter).

**Evidence-sufficiency gate (`chat/evidence_gate.py`):**
- *Pre-retrieval:* an external/current-fact question (`out_of_scope_current_fact`) is refused immediately — fast, uncited, schema-stable — never touching retrieval or generation.
- *Post-retrieval:* a `numeric_fact` question whose retrieved evidence contains **no number at all** is refused before spending a generation call.
- Machine-readable reasons (`external_current_fact`, `missing_numeric_evidence`, `attribute_absent`, `missing_required_document`, `low_evidence_confidence`, `provider_unavailable`) are written to `agent_trace_log`. This gate is what took the Out-of-Scope category from **0/25 → 23/25**.

**Generation & citation contract (`agents/orchestrator.py`):** the model receives numbered `<context id="n">` blocks and a stable system prefix instructing it to answer *only* from context, start with the answer (never "According to…"), and cite each factual sentence with `[cite:n]`. The stable prefix is marked for provider prompt caching.

**Response presentation (`chat/response_presenter.py`):** the *only* place a raw model answer becomes user-facing text. It validates every `[cite:n]` against backend-supplied candidates and **drops invalid markers**, renders Chicago-style superscripts at sentence ends, strips document-name openings, and assembles the reference list from **chunk metadata only** — so the model can point at a source but can never *name* one it wasn't given (an invented page number is structurally impossible). A factual answer with no surviving citation is converted to a concise **no-answer** rather than shown ungrounded.

**Output filter (`security/guardrails.py`):** deterministic post-checks — **lexical grounding** (max sentence/source term-overlap ≥ 0.15), **numeric grounding** (every `number+unit` claim must match a source quantity exactly, `tol=0`), **PII** (email/SSN/phone that appears in the answer but not the source is blocked), and **leak canaries** (system-prompt fragments). A failure returns a safe fallback and is marked non-cacheable.

**Cache eligibility:** only a grounded, cited, filter-passed answer is cache-eligible. Refusals, filtered answers, and provider failures are never cached.

---

## 9. Caching

Three cache layers stack (all in Postgres; Redis is the named next step if lookup latency becomes measurable):

| Layer | Key | Hit condition | Eviction / invalidation |
|---|---|---|---|
| **Exact** (`cache/exact.py`) | SHA-256 of normalized query | exact match, `expires_at > now()` | TTL 24h; hourly hygiene job |
| **Semantic** (`cache/semantic.py`) | query embedding (HNSW) | cosine similarity ≥ **0.92**, same `embedding_model` | LRU cap 5000 rows by `last_used_at`; deletes rows whose `source_doc_ids` reference a deleted/re-ingested document |
| **Prompt** (provider-level) | stable system prefix | `cache_control: ephemeral` breakpoint | provider-managed |

**Model-scoping (migration 0016):** `semantic_cache.embedding_model` has no default, so a vector can never be silently compared across embedding spaces. **Ordering:** rate-limiting runs *before* cache lookup, so cache hits count against the public quota (a documented, tested decision).

---

## 10. Security & authentication

Current posture is **demo-grade but honest** — deliberately open for local review, with the production-hardening path documented.

| Control | Implementation | Status / caveat |
|---|---|---|
| Input validation | `InputValidationMiddleware` — body size cap, null-byte rejection; `validate_chat_message_for_audit` (4000-char cap) | ✅ |
| Prompt-injection defense | `sanitize_tool_result` neutralizes role/context markers in retrieved text; `<context>` blocks + injection-resistant system prompt | ✅ |
| Output safety | grounding + numeric + PII + leak-canary filters (§8) | ✅ |
| Auth | HS256 JWT session tokens (`security/auth.py`), anonymous subjects | ⚠️ **`ANONYMOUS_CHAT_ALLOWED=true`** and document routes are public for local review — production must flip these |
| Rate limiting | per-session (30/hr) + per-IP (100/hr) via `query_audit_log` windows; accurate `Retry-After` per limiting dimension | ✅ (Postgres-backed, no external counter) |
| Transport / headers | CORS explicit allow-list; `X-Content-Type-Options: nosniff`; `X-Frame-Options: DENY` | ✅ |
| Client IP | first `X-Forwarded-For` hop | ⚠️ **not production-safe** — must restrict to a trusted proxy before trusting it |
| Secrets | env-injected; never committed; `.env` git-ignored | ✅ (production uses Secrets Manager/SSM) |
| Error hygiene | `UnhandledErrorMiddleware` renders JSON 500 *inside* CORS so failures are debuggable | ✅ |

**Known security defect (surfaced in audit):** deleting a *successfully-ingested* document 500s because `agent_trace_log.document_id` has no `ON DELETE` rule (FK RESTRICT). One-line migration fix (`ON DELETE SET NULL`); does not affect ingest/query.

---

## 11. Observability, traceability & cost tracking

The system writes the data an ops team needs; production work is dashboards over existing tables, not new instrumentation.

- **Per-request audit (`query_audit_log`):** cache status, retrieval mode, grounded flag, client IP, input/output validation status + reason, `latency_ms`, `token_input/output`, **`cost_usd`**, `cost_category`, idempotency key.
- **Per-decision trace (`agent_trace_log`, migration 0015):** `agent_id` + `event_type` (`tool_call`/`decision`/`score`) + `score` + JSONB in/out. One `query_audit_log_id` replays the whole chain — router model + reason, chunking strategy, retrieval confidence, evidence-gate reason + signals, document-aware coverage. Best-effort (savepoint-isolated) so a trace failure never fails the real work.
- **Cost tracking:** `core/cost.py` computes per-request cost from `MODEL_PRICING_JSON`; the router ranks by blended cost; a cache hit is $0 tokens. `agentops_summary` view rolls it up.
- **Grading & anomaly:** `response_grade` (LLM-judge), `anomaly_flag` (z-score vs 14-day baseline).

**Gap:** the running container's root logger sits at `WARNING`, so application `INFO` logs (ingestion/retrieval progress) are invisible — only `ERROR` surfaces. Set app log level to `INFO` (structured JSON) in production; add latency **by stage** and propagate a request/trace id (§19.7).

---

## 12. Evaluation & quality

Two independent evaluation systems:

- **Gold-standard runner (`gold_standard/`):** a reproducible harness that runs a curated question set through `/chat`, grades with the **pinned Opus judge** (fixed model/temperature/rubric version — reproducibility metadata recorded so a fallback-judged score is never mistaken for an Opus baseline), and persists `gold_eval_run`/`gold_eval_result` with category scores, regression thresholds, and deviation/z-score alerts. Score floors are explicitly *trust-gated* until the corpus is fetched, checksum-pinned, indexed, and expected answers are human-verified.
- **Stress benchmark (`scripts/rag_stress_benchmark.py`, local-only):** the 100-question bank used for the §1 results — retrieval/citation/answer-quality triage with a keyword+citation scorer. Local-only (git-excluded).

---

## 13. Reliability

- **Idempotency state machine:** each turn claims a `query_audit_log` row keyed `session:turn`. A duplicate polls for the first result; if the first attempt failed terminally (validation/rate-limit) the duplicate re-raises the terminal error instead of looping into a stale `{"status":"in_flight"}`; the duplicate-poll loop **releases its DB connection during sleep**.
- **Provider-failure resilience:** a generation failure *after* retrieval returns a schema-stable, **non-cacheable** safe response — not a 5xx or partial payload.
- **Degradation, not crash:** missing keys → documented fallback + user notice; missing PDF file → document marked `failed`.
- **Scheduler singleton:** jobs run only if the process wins a `pg_try_advisory_lock` — safe across horizontal replicas.
- **Fragility (gap):** ingestion is an in-process FastAPI background task; a restart mid-ingestion strands a document in `processing`, and its synchronous parse/OCR/embed work blocks the event loop (observed: concurrent status polls reset during a large ingestion). Durable queue is the first production change (§19.4).

---

## 14. Performance & latency

**Measured on the local free-tier stack:**

| Operation | Measurement | Bottleneck |
|---|---|---|
| Small doc (1 page) ingest | seconds | — |
| Large doc (16 pages / 582 chunks) ingest | **~566 s (~9.4 min)** | free-tier Gemini embedding RPM cap + `429` backoff, **not CPU** |
| `/chat` (cache miss, full corpus) | a few seconds | query embedding + retrieval + generation |
| `/chat` (exact cache hit) | sub-second | — |
| 100-question sweep | completes cleanly when quota has headroom; **0** errors | embedding quota under sustained load |

**SLO targets (from the deployment plan):** `/chat` p95 < 5s (cache miss), < 500ms (cache hit); availability 99.5%; cache-hit rate > 30% steady-state. The dominant near-term latency lever is **not** CPU or code — it is the free-tier embedding quota (fixed by a paid tier; §19.3).

---

## 15. Frontend & UX

Two equivalent chat surfaces over one contract:

- **Next.js (`frontend/`):** an app shell with route-driven active nav and a mobile drawer; a **Documents** page (upload with progress, list, status polling `processing → indexed → failed`, optimistic delete); a **chat** view that renders answers with linked Chicago superscripts and a **Sources** list, a loading row with duplicate-send prevention, and a `+ Upload` button at every viewport. Client logic (`lib/chatCore.js`, `lib/documentsCore.js`) is unit-tested without a browser.
- **Chainlit (`chainlit_app/`):** mirrors the same answer + Sources rendering, Starter cards, and a `+ Upload PDF` header link — calling the identical `/api/v1/chat`.

Neither client owns retrieval/generation/citation logic; both render whatever the backend presenter produced, so they cannot drift.

---

## 16. Testing & CI

- **Backend:** **267 passed / 12 skipped**, fully hermetic (provider keys cleared → deterministic fallbacks; no hosted LLM/embedding/reranker calls). Covers migrations up/down, schema constraints, chunking + metadata + inventory, embedding reuse, retrieval (RRF/HNSW/lexical/hybrid, document-aware quotas), rerank, query analysis, evidence gate, cache, rate limits, idempotency/provider-failure, guardrails, numeric grounding, auth, scheduler singleton, judge reproducibility, gold-eval persistence.
- **Frontend:** deterministic Node tests + `tsc --noEmit` + ESLint + production build.
- **Chainlit:** `unittest` client tests.
- **CI (`.github/workflows/ci.yml`):** builds every image with `--no-cache` from a clean checkout, brings the stack up, and runs the full suite — the build-and-test half of the pipeline is real and running.

---

## 17. Deployment

- **Local:** Docker Compose — backend (:6100), frontend (:3000), chainlit (:8000), `pgvector/pgvector:pg16` (:5432). Named volumes persist the DB, uploads, and page images across container recreation.
- **Target (AWS, from `DEPLOYMENT.md`):** CloudFront + WAF → ALB → Fargate (backend/frontend/chainlit) + **RDS PostgreSQL 16 + pgvector** (Multi-AZ, PITR) + S3 (PDFs/page images, KMS) + Secrets Manager + CloudWatch; Bedrock as the governed model layer; ingestion moved to `S3 event → SQS → worker`. Ports one-for-one to GCP (Cloud Run/Cloud SQL/Vertex) or Azure. IaC (Terraform/CDK) and the deploy half of CI/CD are **not yet built** — named as the first production task.

---

## 18. Known limitations & risks

1. **Generation on the cheapest tier** — `gemini-3.1-flash-lite` is the routed default; multi-hop Semantic Inference suffers (3/25). Biggest single quality lever.
2. **Free-tier embedding quota** throttles large-document ingestion and sustained query load (shared per Google project, so new keys don't reset it).
3. **In-process background-task ingestion** — no durable queue; blocks the event loop; strands docs on restart.
4. **Demo security** — anonymous chat, public document routes, first-hop `X-Forwarded-For`, dev JWT secret default.
5. **`agent_trace_log.document_id` FK** blocks document deletion after successful ingestion (one-line migration).
6. **Suppressed `INFO` logs** in the running container hurt operability.
7. **No IaC / deploy pipeline / clean-clone dry run**; gold-eval score floors trust-gated.
8. **Embeddings on raw content**, not contextualized text — a deliberate reuse-consistency trade-off, but Anthropic's Contextual Retrieval shows a large recall win is available (§19.1).

---

## 19. Future improvements roadmap

Recommendations are grounded in current (2025–2026) industry references and this system's measured behavior. Each notes **impact** and **effort**.

### 19.1 Retrieval quality & superior techniques (highest ROI)
- **Contextual Retrieval (Anthropic).** Prepend an LLM-generated, document-aware context sentence to each chunk *before* embedding and before BM25. Anthropic reports **failed retrievals −49% (contextual embeddings + contextual BM25), −67% with reranking added**. This directly targets our weakest area (Synthesis/Inference) and supersedes the deferred "enriched embedding" idea with a proven method. *Impact: high · Effort: medium (one FAST-model call per chunk at ingest + a re-index).*
- **A hosted reranker** to replace the local MiniLM cross-encoder: **Cohere Rerank 3.5 / 4**, **Voyage rerank-2.5** (Voyage reports **+7.94% over Cohere v3.5** on their benchmarks), or **Zerank-2**. *Impact: high · Effort: low (already behind `RERANK_PROVIDER`).*
- **Query transformation:** HyDE (hypothetical-document embeddings), RAG-Fusion (multi-query + RRF — we already have RRF and expansion, this generalizes it), and query decomposition for multi-hop Inference questions. *Impact: high for Inference · Effort: medium.*
- **MMR / diversity in final selection**, metadata-filtered ANN pools (we persist the tags in Phase 2 but do not yet route table/figure/inventory intents to them), and **GraphRAG / late-chunking / multi-vector (ColBERT)** as longer-horizon options. *Impact: medium–high · Effort: medium–high.*

### 19.2 Superior embedding & generation models
- **Embeddings:** already best-in-class (Gemini `gemini-embedding-001` ~**68.3 MTEB**, the current English leader). Alternatives worth A/B-testing on *our* corpus (never trust published numbers blindly): **Qwen3-Embedding-8B (~70.6)**, **Cohere embed-v4 (65.2)**, **OpenAI text-embedding-3-large (64.6)**, **NVIDIA Llama-Embed-Nemotron-8B** (open-weight multilingual leader), **BGE-M3**. A dimension change is a **re-index, not a config flip**.
- **Generation:** the single biggest quality lever. Route CHAT to a stronger model (**Claude Sonnet/Opus**, **GPT-class**, **Gemini Pro**) — the router already supports this via `MODEL_ROUTING=manual` or a paid tier. Add **response streaming** for perceived latency, and evaluate provider-native **`search_result` content blocks** as a second grounding signal. *Impact: very high · Effort: low (config).*

### 19.3 Speed & latency
- **Move embeddings off the free tier** (paid Gemini/OpenAI): set `EMBEDDING_REQUESTS_PER_MINUTE=0`, raise `EMBEDDING_BATCH_LIMIT` toward 100 → ingestion becomes provider-limited (seconds, not minutes). *Impact: very high · Effort: trivial.*
- **pgvector production tuning** (industry-standard): `m=16`, `ef_construction=128–200`, tune `ef_search` for recall/latency; build with `CREATE INDEX CONCURRENTLY`; set `maintenance_work_mem` to 8–16 GB for multi-million-vector builds (default 64 MB falls back to a 10–50× slower disk build); adopt **`halfvec` quantization** (halves storage, ~2× build speed, >99% recall on normalized cosine embeddings). *Impact: high at scale · Effort: low.*
- **RDS Proxy** for connection pooling under Lambda; **Redis** for cache lookups if Postgres latency becomes measurable; streaming responses. *Impact: medium · Effort: medium.*

### 19.4 Scalability
- **Durable ingestion queue:** `S3 event → SQS → dedicated ECS/Lambda worker` (the document-status guard is already idempotent enough). Removes the event-loop-blocking and restart-stranding failure modes. *Impact: high · Effort: medium.*
- Independent autoscaling per service; RDS read replicas for retrieval-heavy load; table partitioning + quantization as vector counts grow. *Impact: medium–high · Effort: medium.*

### 19.5 Reliability
- Generation-client **timeouts + jittered backoff + circuit breaker**; SQS **dead-letter queue**; a **reconciliation job** that fails/re-queues a document whose `storage_ref` is missing; RDS **Multi-AZ + rehearsed PITR restore**. *Impact: high · Effort: medium.*

### 19.6 Security
- Flip `ANONYMOUS_CHAT_ALLOWED=false`, real `JWT_SECRET` from Secrets Manager, gate document routes; restrict `X-Forwarded-For` to a **trusted proxy** (ALB/WAF); consider Postgres **row-level security** for multi-tenant isolation; fix the `agent_trace_log` delete FK; add **WAF** + per-actor/eval quota class. *Impact: high (for production) · Effort: low–medium.*

### 19.7 Observability, traceability & cost
- App logging to **`INFO` structured JSON** shipped to CloudWatch; **latency by stage** (retrieval/rerank/generation/present/cache) — the audit row already has the hooks; propagate an **`X-Request-Id`/trace id** end-to-end (ALB → both audit tables → logs); **OpenTelemetry**; a **cost-per-request dashboard** by model and `cache_status` + AWS Budgets anomaly alarms. *Impact: high for ops · Effort: low–medium.*

### 19.8 Cloud production
- Terraform/CDK for VPC/RDS/ECS/S3/IAM/Secrets/ALB/WAF/CloudWatch; the deploy half of CI/CD; Bedrock/Vertex as the governed model layer; blue/green + migration rehearsal in staging. *Impact: required for production · Effort: high.*

### Prioritized quick-wins (do first)
| # | Change | Impact | Effort |
|---|---|---|---|
| 1 | Route CHAT to a stronger generation model / paid tier | Very high | Trivial (config) |
| 2 | Paid embedding tier (unblock ingestion + sweeps) | Very high | Trivial |
| 3 | Hosted reranker (Cohere/Voyage) via `RERANK_PROVIDER` | High | Low |
| 4 | Contextual Retrieval (contextual chunks + BM25) + re-index | High | Medium |
| 5 | Durable ingestion queue (SQS) | High | Medium |
| 6 | Fix delete FK; flip prod security flags; trusted proxy | High (prod) | Low |
| 7 | `INFO` structured logging + stage latency + trace id | High (ops) | Low |
| 8 | pgvector tuning (`halfvec`, `ef_*`, `maintenance_work_mem`) | High at scale | Low |

---

## 20. Self-hosted OSS models vs managed APIs — break-even & agentic model selection

This is the central production cost decision: **when does it pay to self-host open-weights models (GLM, Qwen, Llama, DeepSeek) on your own GPUs instead of calling a managed API (Bedrock/Gemini/OpenAI/Anthropic)?** The answer is a break-even function of *volume*, *which managed tier you are replacing*, *GPU utilization*, and *ops overhead*. The section derives that function, plugs in this system's numbers, and gives the operating rules.

### 20.1 The two cost structures

- **Managed API = purely variable.** Cost scales linearly with tokens; zero fixed cost; zero ops; instant access to frontier models. Cost per request:
  `C_api = (t_in · p_in + t_out · p_out) / 1e6` where `t_in, t_out` are input/output tokens and `p_in, p_out` are $/million-token prices.
- **Self-hosted = mostly fixed.** You rent GPU capacity 24/7 (or autoscale it) and the marginal cost of one more token is ≈ 0 *until you saturate the GPU*, at which point you add another node (a step function). Real cost per token:
  `C_self = (H · k) / (τ · 3600 · u)  +  ops_amortized` where `H` = node $/hour, `k` = TCO multiplier (**1.3–2.0×** raw GPU for storage/network/load-balancer/idle; up to **3–5×** all-in), `τ` = aggregate serving throughput (tokens/s), `u` = utilization (0.3–0.6 typical for interactive traffic).

**⚠️ AWS Fargate cannot run GPUs.** Fargate is CPU-only serverless containers — perfect for this system's *application* tier (FastAPI/Next.js/Chainlit) and for tiny CPU models, but **LLM GPU serving must run on ECS-on-EC2 GPU instances, EKS with GPU node groups, or SageMaker endpoints.** "Ollama on Fargate" only works for very small models on CPU (slow, non-production). Use **vLLM / SGLang / TGI** (continuous batching, PagedAttention) for production throughput; reserve **Ollama** for prototyping and single-user/dev.

### 20.2 Reference inputs (2026, `us-east-1`, validate at deploy time)

| GPU node | Hardware | On-demand $/hr | Realistic vLLM throughput (quantized ~70B) |
|---|---|---:|---|
| g5.12xlarge | 4× A10G 24 GB | ~$5.67 | ~400–600 tok/s |
| g6e.12xlarge | 4× L40S | ~$10–11 | ~1,000–1,500 tok/s |
| p4d.24xlarge | 8× A100 40 GB | ~$21.96 (post-2025 cut) | **~2,200 tok/s** (Llama-70B, 256 concurrent) |

**Managed prices (per M-token, this system's catalog):** `gemini-3.1-flash-lite` $0.10/$0.40 · `gpt-4.1-mini` $0.40/$1.60 · `claude-sonnet-5` $3.00/$15.00 · `claude-opus-4-8` $5.00/$25.00.

**This system's request shape:** a RAG turn is **~3,000 input + ~200 output tokens** (system prefix + ~5 chunks + question + history). So effective blended price per M-token ≈ `(3000·p_in + 200·p_out)/3200`.

### 20.3 The break-even function

Managed and self-host are equal when the fixed monthly self-host cost equals the managed spend it displaces. Within one node's capacity:

```
                    (H · 730 · k) + ops_monthly
  V*  (req/month) = ────────────────────────────────
                     (t_in · p_in + t_out · p_out) / 1e6

  subject to   V ≤ node_capacity = (τ · 3600 · 730 · u) / (t_in + t_out)
```

Above one node's capacity the numerator grows one node at a time (add `H·730·k` per node), so total cost is a **staircase** against the managed line.

### 20.4 Worked crossover for this system

**Effective managed price per request (3,000 in / 200 out):**

| Managed model | $/request | $/M-tok effective |
|---|---:|---:|
| gemini-3.1-flash-lite | **$0.00038** | ~$0.12 |
| gpt-4.1-mini | $0.00152 | ~$0.48 |
| claude-sonnet-5 | $0.012 | ~$3.75 |
| claude-opus-4-8 | $0.020 | ~$6.25 |

**Self-host all-in price per M-token** (node $8/hr L40S-class, τ=1,500 tok/s, u=0.5, k=1.75, ops $1,500/mo amortized): raw `(8·1.75)/(1500·3600·0.5) = $5.19/M-tok` **before** ops → realistically **$3–5/M-tok all-in** for a quantized 70B/GLM node at moderate utilization.

**The decisive conclusion:**

| Replacing… | Self-host viable? | Break-even volume (this system) |
|---|---|---|
| **flash-lite / gpt-4o-mini** ($0.12–0.48/M) | ❌ **Never** — no GPU node beats $0.12/M-tok | — |
| **Sonnet-class** ($3.75/M) | ✅ Only at high, steady volume | ≈ **100–500M tok/mo** (≈ 30k–150k req/mo) with high utilization + dedicated MLOps |
| **Opus-class** ($6.25/M) | ✅ Clearly at scale | lower threshold; self-host 70B wins earlier |

Concretely, replacing Sonnet with a self-hosted GLM/Llama-70B node (fixed ≈ $10–12k/mo all-in) breaks even around **V\* ≈ $11,000 / $0.012 ≈ 0.9–1.0M requests/month** of *sustained* traffic — matching the published rule of thumb that **self-hosting only wins past ~50–500M tokens/month, and API wins below ~50M tokens/month in almost every scenario.**

### 20.5 Decision rules (operating guidance)

1. **Stay on managed APIs today.** This system runs the *cheapest* tier (flash-lite ≈ $0.12/M effective); **nothing self-hosted can beat that**, and volume is low. Managed also buys zero ops, instant frontier access, and elastic burst capacity.
2. **Self-hosting becomes a real question only when both are true:** (a) you have upgraded generation to a **frontier tier** (Sonnet/Opus/GPT-4-class) for quality, **and** (b) you sustain **> ~50–150M tokens/month** of steady (non-bursty) traffic with an MLOps owner.
3. **When you cross over, prefer:** vLLM/SGLang on **ECS-on-EC2 or EKS GPU nodes** (or a **SageMaker endpoint** for managed serving) with **Karpenter/KEDA scale-to-zero** for off-peak, **spot** for batch/offline jobs, and **AWQ/GPTQ/FP8 quantization** + **speculative decoding** to raise `τ`. Keep a managed API as the burst/overflow and fallback path (the existing `GenerationClient` protocol + router make this a config change, not a rewrite).
4. **Data-residency/compliance can override economics.** If clinical data cannot leave your VPC, self-hosting (or Bedrock with a private model in-account) may be mandatory *below* the economic break-even; price that as a compliance cost, not a savings.
5. **Embeddings:** the same math applies but the numbers favor managed even harder (`text-embedding-3-small` is ~$0.02/M-tok). Self-host embeddings (e.g., BGE-M3/Nomic on CPU/GPU) only for residency or extreme volume.

### 20.6 Cost optimization methods (in priority order)

Most of these already exist in the system or are one config change:

1. **Cache aggressively (already built):** exact + semantic response caches (a hit is **$0 tokens**) and provider **prompt caching** on the stable system prefix (~90% discount on cached input — material because this system's input is 15× its output).
2. **Cost-based routing (already built):** route each task to the cheapest capable model (`core/model_router.py`, ranked by `input×4 + output`); mechanical tasks (summary/expansion/grading) to the cheapest small model.
3. **Trim tokens:** context compaction (already built), tighter `rerank_top_n`, shorter system prefix, `max_output_tokens` caps.
4. **Quantization & batching (self-host):** AWQ/GPTQ/FP8, continuous batching, `halfvec` for the vector column — raise throughput per dollar.
5. **Right-size compute:** spot for offline/batch (grading, gold-eval, re-index), scale-to-zero for self-host, reserved/savings plans for steady baseline, `halfvec`/HNSW tuning to shrink the DB (§19.3).
6. **Per-request budgets & degraded fallback:** cap tokens/actor; the deterministic fallback already prevents runaway costs when providers are unavailable.

### 20.7 Cost tracking methods (what to measure)

The system already persists the primitives — production is dashboards + alarms over them:

- **Per-request ground truth:** `query_audit_log.cost_usd` / `token_input` / `token_output` / `cost_category`, computed from `MODEL_PRICING_JSON` (`core/cost.py`); a cache hit records $0. Roll up via the `agentops_summary` view.
- **Attribution dimensions to add:** cost by model, by `cache_status`, by `retrieval_mode`, by actor/tenant, by task (chat vs summary vs grading). Propagate a trace id so a single request's *total* spend (embedding + retrieval + generation + judge) reconciles end-to-end.
- **Cloud-side:** AWS **Cost Allocation Tags** per service/env, **AWS Budgets** with thresholds, **Cost Anomaly Detection**, and for self-host, GPU **utilization vs cost** (a node at 15% utilization is the most common self-host money leak). For Bedrock/SageMaker, per-model invocation metrics in CloudWatch.
- **Unit economics:** track **$/answered-question** and **$/1k-tokens by tier** as first-class SLO dashboards — these are the numbers the break-even function consumes, so they must be live.

### 20.8 Agentic model selection — "cheapest model that is accurate enough"

The principle is to **route each task to the cheapest model that provably completes it accurately**, decided by measurement, not vibes:

1. **Capability × cost matrix per task.** For each task (chat answer, summary, query expansion, judge, extraction), run every candidate model — managed *and* self-hosted OSS (GLM-4.6, Qwen3, Llama-3.3-70B, DeepSeek) — through the **gold-standard eval** (§12) and record accuracy + latency + $/request. Pick the cheapest model that clears the task's quality bar. This is exactly what `core/model_router.py`'s `Task` split already encodes; the eval makes the choice *evidence-based* rather than price-only.
2. **Model cascade / escalation (FrugalGPT pattern).** Answer with the cheap tier first; the system already has cheap *verifiers* — the grounding check, numeric grounding, and reranker confidence. On a verifier failure or low confidence, **escalate the same query to a stronger model** and re-verify. Most queries are answered cheaply; only the hard minority pay frontier prices. This directly attacks the weak Semantic-Inference category without paying frontier rates on every turn.
3. **Confidence-gated agentic retrieval (already built)** is the same idea applied to retrieval: the cheap deterministic path runs by default and only escalates to query expansion when reranker confidence < 0.55.
4. **Task-appropriate self-host.** If/when self-hosting, host the *mechanical* FAST-tier tasks (summaries, expansion, grading) on a small always-warm OSS model (cheap, high volume, latency-tolerant) and keep frontier answering on a managed API or a larger self-hosted node — the volume/quality split maps cleanly onto the break-even math above.
5. **Continuous re-selection.** Re-run the capability×cost matrix on each new model release and each corpus change; the router catalog is a table, so adopting a newly-cheapest-capable model is a one-row change. Never trust a leaderboard over your own eval.

**Bottom line:** keep managed APIs with cost-based routing and a model cascade now; revisit self-hosting only after a frontier-tier upgrade drives both quality *and* sustained volume past the ~50–150M-token/month break-even — and let the gold-standard eval, not price alone, decide which model owns each task.

---

## 21. Appendix

### 21.1 Key configuration (env)
`EMBEDDING_MODEL` / `EMBEDDING_DIM` (1536) · `EMBEDDING_REQUESTS_PER_MINUTE` / `EMBEDDING_BATCH_LIMIT` (free-tier pacing) · `MODEL_ROUTING` (auto|manual) · `GENERATION_MODEL_PRIMARY/_FAST` · `RERANK_PROVIDER` · `RETRIEVAL_TOP_K`=20 · `HNSW_EF_SEARCH`=40 · `RERANK_TOP_N`=5 · `RRF_K`=60 · `RETRIEVAL_AGENT_CONFIDENCE_THRESHOLD`=0.55 · `SEMANTIC_CACHE_THRESHOLD`=0.92 · `EXACT_CACHE_TTL_SECONDS`=86400 · `EVIDENCE_GATE_ENABLED` · `GROUNDING_NUMERIC_CHECK_ENABLED` · `ANONYMOUS_CHAT_ALLOWED` · `RATE_LIMIT_PER_SESSION_PER_HOUR`=30 / `_PER_IP_PER_HOUR`=100 · `UPLOAD_STORAGE_BACKEND` / `PAGE_IMAGE_STORAGE_BACKEND` (local|s3) · `MODEL_PRICING_JSON` · `JUDGE_MODEL` (pinned Opus). Full list + rationale in `.env.example`.

### 21.2 Backend module map
`api/v1/{chat,auth,config}` · `agents/{ingestion_agent,retrieval_agent,orchestrator,judge_agent,tracing}` · `documents/{routes,processing,chunk_strategy,chunking,chunk_metadata,document_inventory,storage}` · `retrieval/{query_analysis,hybrid_search,rerank,expand_query,compaction,fetch_page_image,evidence_completion,models}` · `chat/{evidence_gate,response_presenter,conversation}` · `security/{guardrails,auth,rate_limit,numeric_grounding}` · `generation/{client,anthropic_client,openai_client,gemini_client,grounded_repair}` · `cache/{exact,semantic,service,hygiene}` · `scheduling/{singleton,cache_scheduler,grading,anomaly}` · `core/{model_router,cost,errors}` · `models.py` · `worker.py` · `settings.py`.

### 21.3 Migrations (18)
`0001` extensions → `0002` documents → `0003` chunks → `0004` page_images → `0005` chat → `0006` exact_cache → `0007` semantic_cache → `0008` query_audit_log → `0009` agent_trace_log → `0010` response_grade + agentops_summary → `0011` anomaly_flag → `0012` client_ip → `0013` corrective grading/indexes → `0014` cache source_chunk_ids → `0015` trace decisions/scores → `0016` semantic_cache model no-default → **`0017` chunk metadata** → **`0018` document_inventory**.

### 21.4 References (industry, 2025–2026)
- Anthropic, *Contextual Retrieval* (−49%/−67% failed-retrieval reduction): https://www.anthropic.com/engineering/contextual-retrieval
- MTEB leaderboard / embedding model comparison (Gemini-embedding-001 leads English; Qwen3, Cohere embed-v4, OpenAI 3-large, BGE-M3, NVIDIA Nemotron): https://www.codesota.com/benchmarks/mteb · https://app.ailog.fr/en/blog/guides/choosing-embedding-models
- pgvector HNSW production tuning (`m`, `ef_construction`, `ef_search`, `CREATE INDEX CONCURRENTLY`, `maintenance_work_mem`, `halfvec`): https://nerdleveltech.com/pgvector-hnsw-postgres-18-production-tuning-tutorial · https://dev.to/philip_mcclarence_2ef9475/scaling-pgvector-memory-quantization-and-index-build-strategies-8m2
- Rerankers (Cohere Rerank, Voyage rerank-2.5 "+7.94% vs Cohere v3.5", Zerank-2): https://blog.voyageai.com/2024/03/15/boosting-your-search-and-rag-with-voyages-rerankers/ · https://www.bestaiweb.ai/how-to-add-reranking-to-your-rag-pipeline-with-cohere-rerank-4-pro-voyage-rerank-2-5-and-zerank-2-in-2026/

*Always validate published benchmark numbers on this system's own corpus before adopting — retrieval gains do not transfer unmeasured.*

---
---

# Part B — Explain It Like I'm 12 🧒📚

> **Who this part is for:** anyone — a student, a manager, a new teammate, a curious assessor — who wants to *really get* how this thing works and why it was built this way, **without** a computer-science degree. Part A (above) is the precise engineering reference. Part B teaches the same system with everyday analogies. Every idea ends with **"Where it lives here"** so you can connect the story back to the real code.

## B0. The one-sentence version

**We built a robot librarian that reads your documents, answers your questions in plain English, always shows exactly which page it got each fact from, and honestly says "I don't know" instead of making things up.**

That's it. Everything else is *details about doing that quickly, cheaply, safely, and at large scale.*

---

## B1. The big idea: an "open-book test," not a "memory test"

Imagine two kinds of students:

- **Memory-test student:** answers from whatever is stuck in their head. Sometimes brilliant, sometimes confidently wrong — and you can't check where they got it. (This is a plain chatbot.)
- **Open-book student:** before answering, they *go find the exact page* in your book, read it, then answer **and point at the page**. If the book doesn't cover it, they say so. (This is our system.)

The fancy name for the open-book approach is **RAG — Retrieval-Augmented Generation.** "Retrieval" = *go find the right pages.* "Generation" = *write the answer.* We do the finding **first**, then the writing, so the answer is anchored to real documents.

**Why this matters:** in health, law, or money, a confident wrong answer is dangerous. An answer you can *check* is trustworthy. This whole system is built to make answers **checkable**.

---

## B2. Follow one question on its journey 🎢

You type: *"How many datasets does LayoutParser support?"* Here's the ride, like an amusement-park map:

1. **The ticket booth (audit + idempotency).** The system writes down "this exact question just arrived" and gives it a ticket number. If you accidentally click *Send* twice, it recognizes the duplicate ticket and doesn't do the work twice. *(Like pressing an elevator button twice — the elevator still comes once.)*
2. **Security check (validation).** Is the question a sane size? Any sneaky hidden characters? If not, it's politely rejected.
3. **The turnstile (rate limiting).** Have you asked a *huge* number of questions in the last hour? If you're flooding the system, you wait. This stops one person from hogging everything.
4. **The "have we answered this before?" shelf (cache).** If someone asked the same (or a very similar) question recently, we hand back the saved answer instantly — no need to redo the work. *(Like keeping the answers to last night's homework so you don't re-solve them.)*
5. **The smart sorter (query analysis + "do I even know this?" gate).** The system figures out *what kind* of question this is. If you asked something the documents *can't* possibly know — like "what's today's stock price?" — it stops right here and says "that's outside my books," fast. *(A good librarian doesn't guess the weather from a history book.)*
6. **The treasure hunt (retrieval).** It searches the documents for the most relevant pages/paragraphs.
7. **The picky judge (reranking).** It re-reads the top finds and keeps only the *best few*.
8. **A second sanity check.** "You asked for a *number* — do the pages I found actually contain a number?" If not, it says "I couldn't find that," instead of inventing one.
9. **The writer (the AI model).** Now — and only now — an AI writes a friendly answer **using only those pages**, and tags each sentence with the page it came from.
10. **The proofreader (output filter).** It double-checks: does the answer actually match the pages? Did it leak any private info? Did it invent a number? If anything's off, it swaps in a safe "I'd rather not guess" message.
11. **The receipt.** It saves everything — the answer, which pages, how long it took, how much it cost — and hands you the answer with clickable **Sources**.

Every one of those stops exists for a reason, and the **order never changes** — that fixed order is a safety promise.

---

## B3. The building blocks, one analogy at a time

### 🧭 Turning words into "meaning coordinates" (embeddings)
Imagine a giant magical map where **ideas** have locations. "Dog" and "puppy" sit close together; "dog" and "spaceship" sit far apart. An **embedding** is just the *coordinates* of a piece of text on that meaning-map — a long list of numbers (here, 1,536 of them).

Why bother? Because now "find related text" becomes "find nearby points," which computers are great at. This is what lets the system match *meaning*, not just exact words — so "car" can find a paragraph about "automobiles."

**Where it lives here:** the `embedding` column on every chunk; made by an *embedding model* (ours, Gemini's, is currently the #1-ranked one in the world on the public leaderboard).

### 🗺️ Finding nearby points *fast* (vector search + HNSW)
If the map has *millions* of points, checking every single one is too slow. **HNSW** is like adding **express highways and shortcuts** on top of the map so you can zoom to the right neighborhood in a few hops instead of walking past every house. It trades a tiny bit of "maybe I missed the absolute closest point" for a *huge* speed-up. *(Like a subway express line: not every stop, but you get there fast.)*

**Where it lives here:** the HNSW index in PostgreSQL/pgvector; the `ef_search` setting is the "how hard should I look?" dial.

### 📇 Cutting books into index cards (chunking)
You can't hand an AI a whole 300-page book for every question — too big, too slow, too expensive. So during upload we cut each document into **bite-sized cards** (a few paragraphs each), and we only pull the handful of cards that matter for your question.

**The tradeoff:** cards too *big* = you drag in junk and pay more; cards too *small* = you slice a fact in half ("the dose is 5"… "ml per kg" on the next card). We pick the cutting style *per document*: neat documents with headings get cut along their structure; messy scans get evenly-sized cards *with a little overlap* so a fact is never cut in half.

**Where it lives here:** `documents/chunk_strategy.py` (chooses the style) and `chunking.py` (does the cutting).

### 🔎🔎 Two ways to search, then mixing them (hybrid search + RRF)
Two search tools, each good at different things:
- **Meaning search** (embeddings): finds text that *means* the same thing, even in different words.
- **Exact-word search** (like `Ctrl+F` on steroids): finds the *exact* word, which matters for names, codes, and rare terms.

We run **both** and blend their rankings. The blending trick (**RRF**) is like combining two judges' race rankings into one fair final list: something both judges rank highly floats to the top. *(One judge loves style, the other loves speed; the winner is good at both.)*

**Where it lives here:** `retrieval/hybrid_search.py`.

### 🧑‍⚖️ The picky judge (reranking)
The two searches return maybe 20 candidates, roughly sorted. A **reranker** is a slower-but-smarter judge that *carefully re-reads* each candidate next to your exact question and re-sorts them, so the top 5 are truly the best. First round = fast and rough; second round = careful and precise. *(Like a talent show: quick auditions to pick 20, then a serious panel to rank the final 5.)*

**Where it lives here:** `retrieval/rerank.py` (a small AI model that runs on our own computer, so it costs nothing per question).

### 📌 "Show your work" (grounding + citations)
In school, "show your work" means you can't just write the answer — you prove where it came from. Our AI **must** tag every fact with the exact source card, like `[cite:2]`, and the system turns those into the little clickable **Sources** you see. Crucially, the AI can only cite cards **we handed it** — it *cannot invent* a page number or a book title, because the reference list is built by us from the real cards, not by the AI. *(The witness can point at evidence on the table, but can't smuggle in fake evidence.)*

**Where it lives here:** `chat/response_presenter.py` — the *only* place a raw AI answer becomes what you see.

### 🙅 Knowing when to say "I don't know" (the evidence gate)
The bravest, most honest thing a system can do is refuse to guess. Before writing, we check: *do the pages we found actually support an answer?* If you asked for a number and there's no number, or you asked about something outside the books, we return a clean **"I couldn't find that"** — fast, and with no fake citation. This is why the system scored **23/25** on "trick" out-of-scope questions where the old version scored **0/25**. *(A good doctor who doesn't know says "I don't know," not a made-up diagnosis.)*

**Where it lives here:** `chat/evidence_gate.py`.

### ✍️ The writer, and its creativity dial (the LLM + "temperature")
The **LLM** (large language model) is the part that actually *writes* the sentence. Think of it as a **super-powered autocomplete** that has read a huge chunk of the internet and is very good at continuing text sensibly. A setting called **temperature** is its *creativity dial*: low = careful and predictable (what we want for facts), high = imaginative (great for poems, risky for medicine). For grounded answers we keep it calm.

**Where it lives here:** the routed generation model (`generation/` + the model router).

### 🧠🔧 Picking the right brain for the job (model routing)
You don't use a supercomputer to add 2+2, and you don't use a calculator to design a rocket. Different AI models cost wildly different amounts (some are **30×** pricier). So we **route** each task to the *cheapest model that can still do it well*: simple chores (summaries, rephrasing) go to a tiny cheap model; the actual answer goes to the best-value capable one. And if no AI key is set up at all, it drops to a basic "just quote the document" mode **and tells you** it's in that weaker mode — it never pretends.

**Where it lives here:** `core/model_router.py`.

### 🗒️ Remembering answers so we don't redo work (caching)
Redoing the exact same work is wasteful. Two kinds of memory:
- **Exact cache:** "Someone asked *this exact question* — here's the saved answer." (Sticky note with the exact question on it.)
- **Semantic cache:** "Someone asked something *that means the same thing* — reuse it." (You recognize a reworded question.)
A cached answer is **free** (no AI call), so caching saves both time and money. We're careful: if the source document changes or is deleted, we throw away stale saved answers.

**Where it lives here:** `cache/exact.py`, `cache/semantic.py`.

### 🗄️ The giant, super-organized filing cabinet (database / PostgreSQL + pgvector)
Everything — the document cards, the meaning-coordinates, the saved answers, the receipts, the diary — lives in **one** big, reliable filing cabinet called **PostgreSQL**, with a special drawer (`pgvector`) that's built for the meaning-map. Keeping it all in *one* cabinet means "find, filter, remember, and record" all happen together and stay consistent. *(One organized backpack beats seven loose folders you keep losing.)*

### 🍽️ The waiter, the dining room, and the kitchen (API, frontend, backend)
- **Frontend** = the *dining room* you see and touch (the web page).
- **Backend** = the *kitchen* where the real cooking happens (retrieval, AI, safety checks).
- **API** = the *waiter* who carries your order to the kitchen and brings the dish back. Our waiter speaks a fixed "menu language" (`/api/v1/chat`), so we can have **two dining rooms** (a Next.js one and a Chainlit one) served by the **same kitchen** — and they always taste the same.

### 🎟️ Wristbands and turnstiles (auth + rate limiting)
- **Auth (a wristband):** at an amusement park, a wristband proves you're allowed in. A **login token** is a digital wristband the system can check without re-asking who you are every time.
- **Rate limiting (a turnstile):** the turnstile only lets so many people through per minute, so nobody stampedes and breaks the ride. We limit how many questions one person/computer can ask per hour.

### 🛗 Pressing the button twice (idempotency)
If you press an elevator button five times, you don't get five elevators. **Idempotency** is that guarantee for our system: retry or double-click a question, and it still does the work **once** and gives you the one right answer — never a half-finished mess.

### 📓🧾 The diary and the receipts (observability + cost tracking)
For every question, the system writes a **receipt** (how long it took, how many words the AI read/wrote, exactly how many cents it cost) and a **diary entry** of every decision it made (which model, which pages, why it refused). This is how grown-up engineers *trust but verify*: if something goes wrong tomorrow, you can replay exactly what happened and see what it cost. *(Like keeping every receipt so you can explain where your allowance went.)*

### 📦 Lunchboxes that work anywhere (Docker / containers)
"But it works on *my* laptop!" is a famous programmer headache. A **container** (Docker) packs the program **and everything it needs** into one sealed lunchbox, so it runs the exact same way on your laptop, a teammate's laptop, or a giant cloud computer. No more "works here, breaks there."

### 🏗️ Renovating with an undo button (database migrations)
When you change how the filing cabinet is organized, you can't just yank a drawer out — you'd lose things. **Migrations** are numbered, step-by-step renovation plans (we have 18) that can be applied *and undone* in order. Every change is reviewable and reversible. *(Like LEGO instructions you can run forwards or backwards.)*

### 🤖✅ The homework-checker robot (testing + CI)
Before any change ships, a robot re-runs **267 checks** ("does search still work? does it still refuse trick questions? do the cited pages still match?"). And our build robot (**CI**) rebuilds the *entire* thing from scratch every time — no shortcuts — and runs all the checks. If any check fails, the change doesn't ship. *(Like a teacher who re-grades everything before it goes in your permanent record.)*

---

## B4. "Why did they build it *this* way?" — tradeoffs made simple

Every engineering choice gives up one thing to get another. Here are the big ones:

| The choice | What we gave up | What we got | Kid version |
|---|---|---|---|
| **Find pages first, then write (RAG)** | The AI can't free-associate | Answers you can *check* against real pages | Open-book test beats guessing |
| **One database for everything** | Can't independently super-scale each piece | Everything stays consistent and simple | One backpack, not seven folders |
| **Cheapest capable model by default** | Best-in-the-world reasoning on every turn | Very low cost; upgrade only where needed | Calculator for chores, not a supercomputer |
| **Two search types + rerank** | A little extra work per question | Much better, more precise finds | Two judges + a final panel |
| **Refuse when unsure** | Looks less "all-knowing" | Never confidently wrong (huge for health) | "I don't know" beats a fake answer |
| **Cache answers** | Slightly stale if docs change (we guard this) | Instant, free repeat answers | Keep last night's homework |
| **Local reranker on our own CPU** | Slightly less powerful than a paid one | $0 per question, no outside dependency | Do it yourself vs pay per use |
| **Run heavy indexing in the background** | Big files take a while to finish | The upload button responds instantly | Drop off laundry, pick up later |

**The theme:** we consistently trade a little raw "power" or "speed" for **trust, safety, and low cost** — the right trade for documents people rely on.

---

## B5. The "team rules" good engineers follow (engineering standards)

Like every sport has rules that make the game fair and safe, professional software has rules. The ones this project follows:

1. **Never make it up.** If you can't prove it from a source, don't say it. (Grounding + citations + refusals.)
2. **Fail politely, never crash.** If something breaks — a missing key, a provider outage — degrade to a safe, honest fallback and *tell the user*. (Graceful degradation.)
3. **Write down everything.** Every action, decision, and cost is recorded so you can explain and debug it later. (Auditing/observability.)
4. **Small, reversible steps.** Change things in tiny, reviewable, undoable pieces — never a giant risky leap. (Migrations, frequent commits.)
5. **Check your work automatically.** A robot re-tests everything before it ships; humans forget, robots don't. (CI + 267 tests.)
6. **Guard the doors.** Validate input, limit floods, don't trust the outside world, keep secrets out of the code. (Security.)
7. **Do the same thing the same way every time.** Same input → same result; retries don't cause chaos. (Determinism + idempotency.)
8. **Make the expensive thing optional.** Only pay for the powerful/pricey path when the cheap path isn't good enough. (Routing + confidence gates.)
9. **One source of truth.** Keep the important facts in one authoritative place so copies can't disagree. (One database; one presenter for citations.)
10. **Measure before you optimize.** Don't guess what's slow or what a new model will do — test it on *your* data. (Evaluation.)

---

## B6. From one laptop to the whole world (infrastructure & production)

Right now the system runs on **one computer** (or your laptop) using Docker lunchboxes. To serve *thousands* of people reliably, you move it to the **cloud** (rented computers you don't have to own or fix). Think of the cloud as a giant utility company — you rent exactly what you need and can add more instantly.

The pieces, as a growing town:

- **Rented computers (EC2 / Fargate):** instead of buying a machine, you rent one by the hour. **Fargate** is "just run my lunchbox, don't make me manage the computer." **EC2** is "give me the whole computer" (needed for the heavy AI-serving machines with special chips).
- **A storage locker (S3):** a cheap, endless locker for the uploaded PDFs and page pictures, so they're safe even if a computer is replaced.
- **The managed filing cabinet (RDS):** the same PostgreSQL, but the cloud company handles backups, repairs, and keeping a spare copy in another building in case one catches fire.
- **Copies of the robot (load balancer + autoscaling):** when a crowd arrives, you spin up **more copies** of the kitchen and a **traffic cop** (load balancer) sends each customer to a free one. When the crowd leaves, you shut copies down to save money. *(Extra checkout lanes at the store during a rush.)*
- **The guards (WAF + firewalls):** filter out attackers and junk traffic before it reaches the kitchen.
- **The security office (Secrets Manager):** keeps passwords and keys in a locked safe, handed out only at runtime — never written in the code.
- **The watchtower (CloudWatch + dashboards):** big screens showing "how fast, how many errors, how much money" — with alarms that page a human if something's wrong.
- **The fire drill (disaster recovery):** regularly *practice* restoring from backups, because a backup you've never tested isn't really a backup.

**The key idea for scaling:** the robot copies are **stateless** — they remember nothing personal; all the important stuff lives in the shared filing cabinet. That means you can add or remove copies freely, like adding checkout lanes, without anyone losing their place.

---

## B7. "Buy the printer, or use the print shop?" (self-host vs. renting AI — the break-even)

This is one of the biggest money decisions, and it's exactly like a real-life choice:

- **Using an AI API** (Gemini/OpenAI/Anthropic) is like **printing at the copy shop**: you pay a little *each page*. No machine to buy, no maintenance, and you can print anything instantly. Perfect when you don't print much.
- **Self-hosting an open model** (running GLM/Llama/Qwen on your own rented GPU computer) is like **buying your own printer**: a big fixed cost whether you print 1 page or 10,000, plus you have to maintain it — but *each page* is then very cheap.

**The break-even** is the amount of printing where buying the printer finally becomes cheaper than the copy shop. For a home user who prints 10 pages a month, the copy shop wins forever. For a business printing 100,000 pages a month, the printer wins.

For *this* system the honest math (in Part A §20) says:
- The AI we use now is *so cheap* (like a copy shop with a coupon) that **buying a printer would never save money** at our size.
- Buying your own AI "printer" only makes sense if you both (a) upgrade to a **top-tier expensive** model **and** (b) use it **a LOT, steadily** (roughly *tens to hundreds of millions of words a month*) **and** have someone whose job is to maintain the machine.
- Sometimes you buy the printer *anyway* — not to save money, but because the documents are so private they legally **can't leave your building**. That's a safety reason, not a money reason.

And a subtle point kids get instantly: **a printer sitting idle still costs you.** A rented AI computer running at 15% busy is the most common way people *waste* money self-hosting — like leaving every light on in an empty house.

**Bonus rule — "use the smallest tool that gets it right":** for each kind of task, try the cheap model first; only "escalate" to the expensive model when the cheap one clearly isn't good enough (and we can *automatically detect* that with our grounding checks). Most questions get answered cheaply; only the genuinely hard ones pay premium prices. *(You don't call an electrician to change a lightbulb — but you do for the wiring.)*

---

## B8. Kid glossary (one line each)

- **RAG:** find the pages first, then answer — open-book, not memory.
- **Embedding:** a text's coordinates on a giant "meaning map."
- **Vector search / HNSW:** finding nearby points on that map, fast, using shortcuts.
- **Chunk:** one bite-sized card cut from a document.
- **Hybrid search:** meaning-search + exact-word-search, blended.
- **Rerank:** a picky judge re-reads the top finds and keeps the best.
- **Grounding / citation:** proving each fact by pointing at the real page.
- **Evidence gate:** the honesty check that says "I don't know" instead of guessing.
- **LLM:** the super-autocomplete that writes the answer.
- **Temperature:** the AI's creativity dial (low = careful).
- **Model routing:** using the cheapest brain that can still do the job.
- **Cache:** remembering answers so you don't redo work (free + instant).
- **Database / PostgreSQL / pgvector:** the one big organized filing cabinet (with a meaning-map drawer).
- **API / FastAPI:** the waiter between the web page and the kitchen.
- **Frontend / backend:** the dining room vs. the kitchen.
- **Auth / token:** a digital wristband proving you're allowed in.
- **Rate limit:** a turnstile so nobody floods the system.
- **Idempotency:** press the button twice, still get one elevator.
- **Observability / audit:** the diary + receipts of everything that happened.
- **Docker / container:** a lunchbox that runs the same everywhere.
- **Migration:** a numbered, undo-able renovation plan for the database.
- **CI / tests:** the homework-checker robot that runs before anything ships.
- **Cloud / EC2 / Fargate / S3 / RDS:** rented computers, storage lockers, and a managed filing cabinet.
- **GPU:** a giant team of colorers that makes AI fast (and pricey).
- **Autoscaling:** open more checkout lanes when it's busy, close them when it's quiet.
- **Break-even:** the printing amount where buying the printer beats the copy shop.

---

*End of Part B. If you understood the amusement-park ride in §B2 and the printer-vs-copy-shop choice in §B7, you understand the heart of a modern, production-grade RAG system.*
