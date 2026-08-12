# 01 — Requirement Traceability Matrix

Source of requirements: the Last Mile Health "Senior Engineer, AI & Digital Health" assessment,
reconstructed from `build-plans-architecture/LMH_Assessment_Submission_Checklist (2).md` (the
assignment framing carried into this repo). Tags per `02_CODEBASE_EVIDENCE_MAP.md`.

## Priority requirements (called out for extra emphasis)

| Requirement | Implementation evidence | Test evidence | Status |
|---|---|---|---|
| **Chicago-style superscript citations**, sequential per message, 1:1 with a reference list | `response_presenter.py:present_answer` renders `⁰¹²³…` superscripts, renumbers, drops invalid markers; `reference_line()` builds Chicago entries (`1. Title, section, p. N.`) | `test_response_presenter.py` (**19**), `chat-ui.spec.ts` links superscripts to `Sources` | **[IMPL] [TEST]** Met |
| Page number is the **actual PDF page**, captured at ingestion | `chunks.page_number` (models.py), set in `chunking.py`; presenter reads it | `test_chunking.py`, `test_response_presenter.py` | **[IMPL]** Met |
| Citations assembled from **retrieved metadata, never LLM-generated** | Model emits only `[cite:N]` markers into a backend-numbered candidate list (`orchestrator.STABLE_SYSTEM_PREFIX`); presenter validates N against `build_citation_candidates`, discards invented ids/names | `test_response_presenter.py` (invalid `[cite:99]` dropped, model-invented reference list discarded) | **[IMPL] [TEST]** Met — strong |
| No fabricated superscripts on ungrounded sentences | `require_sentence_citations=True`: an answer with no surviving citation becomes the no-answer (`chat.py:_present`) | `test_response_presenter.py`, `test_chat.py` | **[IMPL] [TEST]** Met |
| **Responsive upload + chat page** (375/768/1024/1440) | `frontend/src/app/documents/page.tsx`, `page.tsx`, `AppShell.tsx`, `globals.css` (fluid grid, hamburger drawer) | `chat-ui.spec.ts` asserts no horizontal overflow / no overlap at all four widths on both surfaces | **[IMPL] [TEST]** Met |
| **Scalable backend**: async throughout, pooled DB, background ingestion | `async def` request path; `database.py` async pool; `BackgroundTasks` ingestion | integration + unit suites | **[IMPL] [PROTO]** Met (in-process worker is the documented prototype bound) |
| **Secure backend**: MIME+ext+size, no hardcoded secrets, parameterized SQL, CORS restricted, rate limiting | `routes.py` upload checks; env-driven secrets; SQLAlchemy bound params everywhere; `main.py` CORS allow-list; `rate_limit.py` | `test_documents.py`, `test_rate_limit.py`, `test_guardrails.py` | **[IMPL] [TEST]** Met |
| **Well-documented**: OpenAPI `/docs`, inline "why" comments, README arch walkthrough | FastAPI auto `/docs`; dense why-comments across modules; README + ARCHITECTURE | — | **[IMPL]** Met (see [LIMIT] on route summaries below) |

## Core functional requirements

| Requirement | Implementation | Test | Status |
|---|---|---|---|
| User-friendly chat interface | Next.js `page.tsx` + Chainlit `chat.py` (two surfaces, one backend) | `frontend/tests`, `chat-ui.spec.ts`, chainlit tests | **[IMPL] [TEST]** Met |
| Grounded responses | `STABLE_SYSTEM_PREFIX` context-only rule + deterministic `filter_output` grounding + numeric grounding + citation validation | `test_guardrails.py`, `test_numeric_grounding.py` | **[IMPL] [TEST]** Met — exceeds |
| Dedicated PDF upload page | `frontend/src/app/documents/page.tsx` (drag/drop, progress, ingest list, polling) | `documentsCore.test.mjs` | **[IMPL] [TEST]** Met |
| Document ingestion | `worker.process_document` → structure detect → chunk → embed → index | `test_ingestion_agent.py` | **[IMPL] [TEST]** Met |
| Vector storage | `chunks.embedding VECTOR(1536)` + HNSW cosine index (models.py) | `test_retrieval.py` | **[IMPL]** Met |
| Retrieval-augmented generation | hybrid_search → rerank → orchestrator payload → generation client | `test_rag_system_integration.py` (17) | **[IMPL] [TEST]** Met |
| PostgreSQL + pgvector | `pgvector/pgvector:pg16`; extensions in migration 0001 | `test_migrations.py` | **[IMPL] [RUN]** Met |
| Tables and indexes | 12+ tables, HNSW + GIN + partial + composite indexes (models.py `__table_args__`) | `test_schema_constraints.py`, `test_rate_limit_indexes.py` | **[IMPL] [TEST]** Met — exceeds |
| Backend tests | ~45 pytest files, documented **266 passed / 12 skipped** | pytest suite | **[IMPL] [RUN]** Met |
| Frontend tests | `node --test` suite + Playwright e2e | **24 passed**, **16 e2e** | **[IMPL] [RUN]** Met |
| Test + local-run instructions | `tests-README.md`, `local-setup.md`, README | — | **[IMPL]** Met |
| Production deployment plan | `DEPLOYMENT.md` (32 KB): AWS ECS/RDS/S3/SQS staged plan | — | **[IMPL]** Met |
| `.env.example` | 14 KB, all backend/frontend/chainlit/db vars, placeholders only | `test_generation_provider.py` proves placeholder keys are rejected | **[IMPL] [TEST]** Met |
| Architectural decisions + trade-offs | README + ARCHITECTURE + `build-plans-architecture/` | — | **[IMPL]** Met |
| Additional service layers (caching, rate limit, background jobs) | caches, rate limit, scheduler, anomaly detection, grading, eval | dedicated suites | **[IMPL] [TEST]** Exceeds |
| Incremental commit history | branch series `codex/bc6…` through corrective builds; descriptive commits | git log | **[IMPL]** Met |

## Where the solution *exceeds* the assignment (bonus surface)

- Hybrid retrieval + RRF + cross-encoder rerank + bounded LLM query expansion (assignment only
  required vector similarity search).
- Deterministic **numeric grounding** and **citation-id validation** — a health-specific safety
  layer generic RAG skips.
- **Evidence gate** that refuses out-of-corpus/current-fact questions before spending a call.
- Exact **and** semantic caching with model-scoped keys and cache-eligibility rules.
- Idempotency keys, per-session + per-IP rate limits, audit/trace/grade/anomaly tables.
- Multi-provider generation + embeddings with cheapest-configured routing and honest degradation.
- Gold-standard + 100-question stress evaluation harness with an Opus judge.

## Gaps / interviewer-challenge points (be ready)

| Item | Reality | How to frame it |
|---|---|---|
| OpenAPI route summaries/descriptions | Routes work and are typed, but not every route has a rich `summary=`/`description=` | **[LIMIT]** "The contract is typed and self-documenting; adding per-route summaries is a quick polish item." |
| `uv`/`pyproject.toml` | Repo uses `backend/requirements.txt` + pip in the Dockerfile, not `uv`/`pyproject` as the checklist assumed | **[PROTO]** "I pinned via `requirements.txt` and a locked pip install in the image; `uv` was a suggested tool, not a hard requirement." |
| Auth left optional | `anonymous_chat_allowed=True` by default; JWT path exists but off | **[PROTO]** Deliberate reviewer-friendliness; production would flip it (see `10`, `14`). |
| Is it "multi-tenant"? | No — shared corpus | **[PROTO]** State it plainly; never claim tenancy. |
| Complexity vs a 72-hour prototype | Large surface (agents, scheduler, eval) | Justify each layer by the failure mode it guards (see `14`); acknowledge the simplification candidates (see `15`). |
