# 03 — End-to-End Architecture (code-backed)

## The system in one sentence
Two chat surfaces (Next.js and Chainlit) call **one** FastAPI backend, which is the single policy
boundary; the backend runs a hybrid-retrieval → rerank → grounded-generation → citation pipeline
over a PostgreSQL+pgvector store, with external model providers reached only for embeddings and
answer synthesis.

## Verified component graph

```
Browser ────────────────┐
  ├─ Next.js (3000)      │  (browser JS calls backend directly at localhost:6100/api/v1)
  └─ Chainlit (8000) ────┤  (server-side httpx call to backend:6100 inside the compose net)
                         ▼
                 FastAPI backend (6100)  ← the ONLY policy boundary
                   main.py: CORS, SecurityHeaders, InputValidation, UnhandledError middleware
                   routers: home, auth, config, documents, chat
                         │
        ┌────────────────┼─────────────────────────────┐
        ▼                ▼                               ▼
   documents/         api/v1/chat.py                background task
   routes.py          (idempotency, cache, gate,    worker.process_document
   (upload,           rate-limit, orchestrator,     (ingest → chunk → embed → index)
    dedup, enqueue)    presenter, audit)
        │                │                               │
        └────────────────┼───────────────────────────────┘
                         ▼
          PostgreSQL + pgvector  (pgvector/pgvector:pg16)
          documents, chunks(embedding VECTOR(1536)), page_images, chat_*,
          exact_cache, semantic_cache, query_audit_log, agent_trace_log,
          response_grade, anomaly_flag, gold_eval_*, document_inventory
                         │
                         ▼
     External providers: OpenAI / Voyage / Gemini (embeddings),
     Anthropic / OpenAI / Gemini (generation), Anthropic Opus (judge)
     Local, in-image: cross-encoder reranker (ms-marco-MiniLM-L-6-v2)
```

**Both UIs call the same backend contract.** Neither imports backend RAG logic. Chainlit uses
`BackendChatClient` → `POST {BACKEND_URL}/api/v1/chat` (`chainlit_app/app/chat.py:35`). Next.js
uses `postChat` → `POST {NEXT_PUBLIC_API_BASE_URL}/chat` (`frontend/src/lib/chatCore.js:41`). This
means retrieval, grounding, safety, rate limiting, auditing, and citations are identical on both
surfaces — a genuine strength you should lead with.

## Where each cross-cutting concern lives (know these cold)

| Concern | Where enforced | File:symbol |
|---|---|---|
| Policy boundary | FastAPI backend (both UIs are thin) | `backend/app/main.py` |
| CORS | Middleware, allow-list from settings | `main.py:41`, `settings.cors_allowed_origin_list` |
| Auth (optional) | `require_auth` when `anonymous_chat_allowed=False` | `chat.py:118`, `security/auth.py` |
| Rate limit | Before retrieval, per session + per IP | `chat.py:149`, `security/rate_limit.py` |
| Idempotency | Unique `query_audit_log.idempotency_key` = `{session}:{turn_seq}` | `chat.py:126`, `_claim_audit_row` |
| Input validation | ASGI middleware + per-message check | `guardrails.InputValidationMiddleware`, `validate_chat_message_for_audit` |
| Retrieved-content sanitization | `sanitize_tool_result` on every chunk | `hybrid_search.py:_candidate_from_row`, `orchestrator._context_block` |
| Response validation (grounding/leak/PII/numeric) | `filter_output` + presenter | `guardrails.filter_output`, `chat.py:_present` |
| Citation formatting | Presenter only (never the model) | `response_presenter.present_answer` |
| Persistence | One request-scoped async session, commit at end | `database.get_db`, `chat.py` |
| Provider clients | Built once in lifespan / lazily | `main.lifespan`, `generation/client.py` |

## Sync vs async / where CPU-heavy work runs

- **Async (I/O-bound):** the whole `/chat` request path, DB access (asyncpg pool), embedding and
  generation HTTP calls (httpx AsyncClient), page-image fetch.
- **CPU-heavy, runs in the web process:** PDF parsing (`pdfplumber`), rasterization (`pdf2image`),
  OCR (`pytesseract`), and cross-encoder rerank (`sentence-transformers`). **[LIMIT]** These are
  synchronous and, during ingestion, run inside the FastAPI process via `BackgroundTasks`. That is
  the single most important scaling caveat — see `13` and `26`.
- **Delegated to background task:** ingestion only (`_process_document_background`). Everything in
  `/chat` is inline and synchronous-to-the-request.

## The four explanations

### 1-minute
"It's a document-grounded Q&A system for health field guidance. You upload PDFs; the backend
turns them into searchable, embedded chunks in Postgres with pgvector. When you ask a question,
the backend finds the most relevant passages using both keyword and meaning-based search, has a
model re-rank them, then writes an answer that can only use those passages — with a page-cited
source list. Two front ends, one backend, so every safety rule applies to both."

### 5-minute
Add: the upload path (validate → dedup by content hash → store → background ingest → status
`processing`→`indexed`); the chat path (idempotency → cache → evidence gate → hybrid retrieve →
rerank → grounded generate → citation validation → numeric/PII/leak filter → audit); the DB as
the single source of truth for documents, vectors, caches, and audit; PostgreSQL+pgvector chosen
because everything stays transactional in one system; and the deliberate prototype boundary
(in-process ingestion, shared corpus) with a documented AWS production path.

### 20-minute technical walkthrough
Follow `04` (ingestion) then `05` (chat) stage by stage, then `07` (schema/indexes) and `08`
(Docker/networking). Emphasize the citation contract: the model is only allowed to emit
`[cite:N]` markers into a backend-built candidate list; the reference list is assembled from
chunk metadata in `response_presenter.py`, so the model can never invent a filename or page.

### Child-friendly analogy (each part maps to real code)
"It's a library with two front desks (Next.js, Chainlit). The head librarian (FastAPI) is the
only one who touches the archive. The catalogue and the shelves are the same cabinet (Postgres +
pgvector). To answer you, the librarian pulls candidate pages two ways — by exact words and by
meaning — then a senior librarian (the reranker) reads them against your question and keeps the
best few. A fact-checker (grounding + numeric checks) makes sure every sentence is backed by a
page, and the librarian stamps each fact with its exact page number (citations)."

## Panel-ready answer — "Walk me through the architecture"
> "One FastAPI backend is the policy boundary; Next.js and Chainlit are thin clients that call the
> same `/api/v1/chat` contract, so grounding, citations, rate limiting, and auditing are identical
> on both. Ingestion is a background task that parses, chunks, embeds, and indexes PDFs into
> Postgres with pgvector. A chat turn goes idempotency → cache → evidence gate → hybrid retrieval
> → cross-encoder rerank → grounded generation → deterministic citation and numeric validation →
> audit. I kept all state in Postgres so document metadata, vectors, caches, and audit records
> stay in one transactional system. The two deliberate prototype simplifications are in-process
> ingestion and a shared anonymous corpus; the deployment plan replaces those with SQS-backed
> workers and tenant-scoped auth."
