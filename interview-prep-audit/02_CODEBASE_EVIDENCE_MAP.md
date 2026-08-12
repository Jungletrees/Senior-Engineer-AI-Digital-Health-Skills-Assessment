# 02 — Codebase Evidence Map

> **Audit method.** Every claim below was checked against the actual source, not against
> `README.md`, `ARCHITECTURE.md`, or the status documents. File paths and line references are
> from the submitted branch `codex/rag-precision-evidence-reliability-correctives` (the branch
> under review). This is a **static audit**: code was read and traced; test *results* are quoted
> from `tests-README.md` and cross-checked against the test files, but were **not re-run** in
> this pass.

## Evidence tags used throughout the manual

| Tag | Meaning |
|-----|---------|
| **[IMPL]** | Implemented in running code (verified by reading it) |
| **[TEST]** | Covered by an automated test (test file named) |
| **[RUN]** | Verified by a documented local/CI run (result quoted from repo docs) |
| **[PROTO]** | Deliberate prototype assumption, documented in the repo |
| **[LIMIT]** | Known limitation |
| **[PROD]** | Production recommendation, not built |
| **[UNVERIFIED]** | Could not be confirmed in this audit |

---

## Repository shape (as inventoried)

```
backend/            FastAPI app, Alembic migrations 0001–0018, ~45 pytest files, Dockerfile
frontend/           Next.js 20 (App Router), src/lib/*Core.js logic, e2e/ Playwright, tests/ node --test
chainlit_app/       Chainlit surface calling the backend /api/v1/chat, own Dockerfile
gold_standard/      Human-reviewable gold eval harness (runner, grader, rubric, corpus, systemd timer examples)
stress-test-*/      100-question stress bank, benchmark script, recorded JSON/CSV/MD results
build-plans-architecture/  Build plans, assessment checklist, handoff docs
.github/workflows/ci.yml    frontend / chainlit / backend / e2e / verified gate
docker-compose.yaml         backend, frontend, chainlit, relational_db (pgvector/pgvector:pg16)
ARCHITECTURE.md (97 KB), ARCHITECTURE_BLUEPRINT.md (78 KB), DEPLOYMENT.md (32 KB), README.md (37 KB)
```

- **Submitted branch:** locally `codex/rag-precision-evidence-reliability-correctives`; **renamed to
  `main` on GitHub** by the candidate for submission.
- **Default branch (repo):** `master` (local + `origin/HEAD → origin/master`).
- **HEAD:** `4c44e35 docs: update verification counts and RAG stress result`
- **Assignment source in repo:** `build-plans-architecture/LMH_Assessment_Submission_Checklist (2).md`
  (there is no `docs/ASSIGNMENT.md` in this checkout).

> **CI branch-coverage — corrected.** `.github/workflows/ci.yml:11-16` triggers on
> `push: [master, "codex/**"]` and `pull_request: [master]`. The submission branch is now named
> **`main`**, which **none** of those filters match. Accurate framing (do not overstate):
> - The submitted **commits** were pushed and built on the `codex/**` branch history, so CI *did*
>   run against this exact code — renaming a branch on GitHub does not delete past workflow runs.
>   The application was tested.
> - **Going forward**, pushes to `main` will **not** trigger this workflow, and PRs still target
>   `master`, so `main` sits outside CI. This is a **repository-maintenance gap**, not evidence the
>   code is untested.
> - **Fix (repo change, not done in this audit):** add `main` to the push filter and PR base (and
>   make `main` the default branch), e.g. `push: [main, master, "codex/**"]`,
>   `pull_request: [main, master]`. Tracked as an immediate-polish item in
>   `15_WHAT_COULD_BE_IMPROVED.md`.

---

## Master claim → evidence table

| Subsystem / claim | Implementation (file:function) | Test file | Audit status |
|---|---|---|---|
| FastAPI app + lifespan + middleware | `backend/app/main.py` (`lifespan`, middleware stack) | `test_chat.py`, `test_documents.py` | **[IMPL]** |
| Async DB engine + pool | `backend/app/database.py` (`create_async_engine`, `pool_size=10, max_overflow=20`; `NullPool` under `ASSESSMENT_TESTING=1`) | `test_migrations.py` | **[IMPL]** |
| ORM schema (12+ tables) | `backend/app/models.py` | `test_schema_constraints.py`, `test_migrations.py` | **[IMPL]** |
| PDF upload + validation | `backend/app/documents/routes.py:upload_document` (size → magic bytes `%PDF` → page count → SHA-256 dedup) | `test_documents.py`, `test_upload_config.py` | **[IMPL] [TEST]** |
| Background ingestion (in-process) | `routes.py:_process_document_background` via FastAPI `BackgroundTasks` → `worker.process_document` | `test_ingestion_agent.py` | **[IMPL] [PROTO]** |
| Structure detection + OCR fallback | `backend/app/documents/processing.py` (`detect_page_structure`, `extract_text_ocr_fallback` — Tesseract) | `test_rasterization.py` | **[IMPL]** |
| Page rasterization + persistence | `processing.py:rasterize_page_to_local_storage` → `storage.py:put_page_image_bytes` | `test_rasterization.py` | **[IMPL]** |
| Structure-aware + dynamic chunking | `backend/app/documents/chunking.py`, `chunk_strategy.py` | `test_chunking.py`, `test_chunk_strategy.py` | **[IMPL] [TEST]** |
| Chunk metadata / inventory | `chunk_metadata.py`, `document_inventory.py` (migrations 0017/0018) | `test_chunk_metadata.py`, `test_document_inventory.py` | **[IMPL]** |
| Embeddings (OpenAI/Voyage/Gemini/deterministic) | `chunking.py` (`HostedEmbeddingClient`, `GeminiEmbeddingClient`, `DeterministicEmbeddingClient`) | `test_embedding_reuse.py` | **[IMPL]** |
| Embedding reuse / cross-doc dedup | `chunking.py:_embed_with_reuse` (keyed on `chunks.content_hash` + `embedding_model`) | `test_embedding_reuse.py` (**6 passed**) | **[IMPL] [TEST]** |
| Vector search (pgvector cosine, HNSW `ef_search`) | `backend/app/retrieval/hybrid_search.py:vector_search` | `test_retrieval.py` | **[IMPL]** |
| Lexical search (Postgres FTS `tsvector`) | `hybrid_search.py:lexical_search` (`ts_rank_cd`, `plainto_tsquery`) | `test_retrieval.py` | **[IMPL]** |
| Reciprocal Rank Fusion | `hybrid_search.py:reciprocal_rank_fusion` (`1/(k+rank)`, `rrf_k=60`) | `test_retrieval.py` | **[IMPL] [TEST]** |
| Cross-encoder rerank + sigmoid confidence | `backend/app/retrieval/rerank.py` (`ms-marco-MiniLM-L-6-v2`) | `test_rerank.py` | **[IMPL]** |
| Retrieval cascade + bounded expansion | `backend/app/agents/retrieval_agent.py:run_retrieval_cascade` | `test_retrieval_agent.py` | **[IMPL]** |
| Query expansion (LLM, gated) | `backend/app/retrieval/expand_query.py` | `test_retrieval_agent.py` | **[IMPL]** |
| Deterministic query analysis / intent | `backend/app/retrieval/query_analysis.py:analyze_query` | `test_query_analysis.py` | **[IMPL] [TEST]** |
| Evidence gate (pre/post retrieval) | `backend/app/chat/evidence_gate.py` | `test_evidence_gate.py` | **[IMPL] [TEST]** |
| Prompt assembly + grounding rules | `backend/app/agents/orchestrator.py` (`STABLE_SYSTEM_PREFIX`, `_context_block`) | `test_orchestrator.py` | **[IMPL]** |
| Citation presenter (Chicago superscripts) | `backend/app/chat/response_presenter.py:present_answer` | `test_response_presenter.py` (**19 passed**) | **[IMPL] [TEST]** |
| Numeric grounding (deterministic) | `backend/app/security/numeric_grounding.py:numeric_claims_supported` | `test_numeric_grounding.py` | **[IMPL] [TEST]** |
| Output filter (grounding/leak/PII) | `backend/app/security/guardrails.py:filter_output` | `test_guardrails.py` | **[IMPL] [TEST]** |
| Input validation + sanitization middleware | `guardrails.py` (`InputValidationMiddleware`, `sanitize_tool_result`) | `test_guardrails.py` | **[IMPL]** |
| Exact + semantic cache | `backend/app/cache/exact.py`, `cache/semantic.py` (pgvector, model-scoped) | `test_cache.py`, `test_semantic_cache_model_scope.py` | **[IMPL] [TEST]** |
| Idempotency (unique key + poll) | `chat.py:_claim_audit_row` (`query_audit_log.idempotency_key` UNIQUE), `_wait_for_duplicate` | `test_chat.py` | **[IMPL] [TEST]** |
| Rate limiting (session + IP) | `backend/app/security/rate_limit.py` | `test_rate_limit.py`, `test_rate_limit_indexes.py` | **[IMPL] [TEST]** |
| Model router (cheapest configured) | `backend/app/core/model_router.py:resolve` | `test_model_router.py` (**12 passed**) | **[IMPL] [TEST]** |
| Cost accounting | `backend/app/core/cost.py:compute_cost` | `test_cost.py` | **[IMPL]** |
| Auth (HS256 session tokens, optional) | `backend/app/security/auth.py` | `test_auth.py` | **[IMPL] [PROTO]** |
| Scheduled jobs (advisory-lock leader) | `backend/app/scheduling/*` | `test_scheduler_singleton.py`, `test_anomaly_detection.py` | **[IMPL]** |
| Judge/grading (Opus pinned) | `backend/app/agents/judge_agent.py`, `scheduling/grading.py` | `test_judge_reproducibility.py` | **[IMPL]** |
| Gold-standard eval harness | `gold_standard/runner.py`, `grader.py` | `test_gold_standard.py`, `test_golden_set.py` | **[IMPL] [PROTO]** |
| Next.js chat + documents pages | `frontend/src/app/page.tsx`, `documents/page.tsx`, `lib/chatCore.js`, `lib/documentsCore.js` | `frontend/tests/*.mjs` (**24 passed**) | **[IMPL] [TEST]** |
| Chainlit surface | `chainlit_app/app/chat.py` (`BackendChatClient`, `render_answer_with_citations`) | `chainlit_app/tests/test_chat.py` (**10 passed**) | **[IMPL] [TEST]** |
| Docker Compose stack | `docker-compose.yaml` (4 services, 3 named volumes, healthchecks) | CI `e2e` job | **[IMPL] [RUN]** |
| Reranker weights baked into image | `backend/Dockerfile` (`CrossEncoder(...)` at build, `HF_HUB_OFFLINE=1`) | CI backend job guard | **[IMPL] [RUN]** |
| Startup migrations | `backend/startup_unix.sh` (`alembic upgrade head` before gunicorn) | CI health wait | **[IMPL] [PROTO]** |
| S3 storage backend (uploads + page images) | `storage.py` (`s3://` path) — code present, **local is the default** | — | **[IMPL] [PROD]** |

---

## Documented test totals (quoted from `tests-README.md`, not re-run)

| Suite | Command | Result (documented) |
|---|---|---|
| Backend full pytest | `docker compose exec backend pytest` | **266 passed, 12 skipped** |
| RAG system integration | `pytest app/tests/test_rag_system_integration.py` | **17 passed** |
| Response presenter | `pytest app/tests/test_response_presenter.py` | **19 passed** |
| Model router + provider | `pytest test_model_router.py test_generation_provider.py` | **12 + 12 passed** |
| Frontend deterministic | `npm test --prefix frontend` | **24 passed** (CI job text says "21 deterministic tests" — see [LIMIT] below) |
| Chainlit client | `python -m unittest chainlit_app.tests.test_chat` | **10 passed** |
| Playwright chat-UI e2e | `npx playwright test e2e/chat-ui.spec.ts` | **16 passed** (4 viewports × both surfaces) |
| Targeted RAG stress | `scripts/rag_stress_benchmark.py` | **12/12 passed, avg 94.44** |

**[LIMIT]** Minor documentation drift: the frontend test count is quoted as **24** in the status
table and **21** in the CI-job description within the same `tests-README.md`. Neither was re-run
in this audit. Flag it before the panel so a reviewer who counts does not catch you off guard.
**[LIMIT]** One known-flaky test is documented: `test_scheduler_singleton.py::test_only_one_concurrent_singleton_job_executes`
(advisory-lock timing under pool load; safe outcome, passes in isolation).

---

## What is *not* present (so you never over-claim)

- **[PROD]** No Terraform / CDK / Kubernetes manifests. Deployment is a written plan (`DEPLOYMENT.md`).
- **[PROD]** No live AWS deployment. S3 backend code exists but default is `local`.
- **[PROD]** No durable queue (SQS/Celery). Ingestion is an in-process `BackgroundTasks` job.
- **[PROTO]** No real user accounts / tenant isolation. Corpus is shared and anonymous by default
  (`anonymous_chat_allowed=True`).
- **[PROD]** No distributed cache (Redis). Caches and rate-limit counters live in PostgreSQL.
- **[PROD]** No OpenTelemetry/metrics exporter; observability is the audit tables + logs.

Each of these is discussed with a trigger-based production path in `12`, `13`, `26`, and `27`.
