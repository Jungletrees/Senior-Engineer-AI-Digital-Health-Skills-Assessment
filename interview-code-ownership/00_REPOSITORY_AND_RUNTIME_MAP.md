# 00 — Repository & Runtime Map

> **What this folder is.** A *code-ownership manual*: for every capability it names the exact file,
> symbol, and line range that implements it, the test that proves it, the failure path, and the design
> trade-off. It is meant to let the repository owner answer *"show me the code that does this"* in a
> senior interview. Conceptual background already lives in `../interview-prep-audit/` and
> `../ARCHITECTURE_BLUEPRINT.md`; this folder deliberately does **not** re-explain concepts it can cite.

## Evidence labels used throughout

| Label | Meaning |
| --- | --- |
| **IMPLEMENTED** | Present in production code (path+lines given). |
| **TESTED** | Exercised by an identified test. |
| **RUNTIME-VERIFIED** | I executed it during this audit (command + output recorded in `10_TEST_TO_FEATURE_EVIDENCE_MATRIX.md`). |
| **DOCUMENTED ONLY** | In docs but not found in running code. |
| **LIMITATION** | Known weakness / missing control. |
| **RECOMMENDATION** | Proposed improvement, not implemented. |
| **INFERENCE** | Reasonable interpretation, not directly proven. |

Source-of-truth order when sources disagree: **runtime > tests > code > migrations > config > docs > comments > inference.**

---

## 1. Runtime snapshot (this audit)

| Field | Value |
| --- | --- |
| Audit date | 2026-07-20 |
| Branch | `codex/rag-precision-evidence-reliability-correctives` |
| **Branch drift** | The task expected primary branch `Main`. This repo's primary is `master`; work is on a `codex/…` branch. All line numbers below are against the commit under audit, **not** `master`. |
| HEAD commit | `4c44e35477abc7f73d76e32fa7433a6226866a25` |
| Working tree | Clean except untracked `ARCHITECTURE_BLUEPRINT.md`, `interview-prep-audit/`, and this new `interview-code-ownership/`. |
| Docker | 29.3.1 / Compose v5.1.0 — **available**. |
| Stack state | **Already running**: `assessment-backend-1` (healthy, `:6100`), `assessment-chainlit-1` (`:8000`), `assessment-frontend-1` (`:3000`), plus `agentnet-core-test-pg` (a *different* project's test DB). |
| Host Python | 3.12; backend deps **not** importable on host → tests run via `docker exec assessment-backend-1 …`. |
| Model credentials | **Present** — a live `POST /api/v1/chat` returned `model_status.mode = "full"`, `provider = "gemini"`, `model = "gemini-3.1-flash-lite"`. Tests still force determinism via `ASSESSMENT_TESTING=1`. |
| Health probe | `curl -s localhost:6100/health` → `{"status":"ok","database":"ok"}` — **RUNTIME-VERIFIED**. |

---

## 2. Service topology

Four deployable processes plus one datastore (`docker-compose.yaml`). **The backend is the single source
of truth** — both chat surfaces are thin clients that POST to the same `/api/v1/chat` contract and own no
RAG logic.

```mermaid
graph TD
  subgraph Clients
    NX["Next.js chat<br/>frontend/ :3000<br/>src/lib/chatCore.js postChat()"]
    CL["Chainlit chat<br/>chainlit_app/ :8000<br/>app/chat.py BackendChatClient"]
  end
  subgraph Backend["FastAPI backend :6100 (app/main.py)"]
    MW["Middleware chain<br/>InputValidation → SecurityHeaders → CORS → UnhandledError"]
    CHAT["/api/v1/chat<br/>app/api/v1/chat.py chat()"]
    UPLOAD["/api/v1/documents<br/>app/documents/routes.py"]
    ORCH["Orchestrator + agents<br/>app/agents/*"]
    RET["Retrieval<br/>app/retrieval/*"]
    GEN["Generation + routing<br/>app/generation/*, app/core/model_router.py"]
    PRES["Citation/numeric safety<br/>app/chat/response_presenter.py, app/security/*"]
    SCHED["In-process schedulers<br/>app/scheduling/cache_scheduler.py"]
  end
  PG[("PostgreSQL 16 + pgvector<br/>relational_db :5432<br/>14 tables — the ONLY datastore")]
  PROV["LLM providers<br/>Gemini / OpenAI / Anthropic"]
  FS["Local volumes<br/>uploads_volume, page_images_volume"]

  NX -->|POST JSON| CHAT
  CL -->|POST JSON| CHAT
  MW --> CHAT
  MW --> UPLOAD
  CHAT --> ORCH --> RET --> PG
  ORCH --> GEN --> PROV
  GEN --> PRES --> CHAT
  UPLOAD --> FS
  UPLOAD --> PG
  RET --> PG
  SCHED --> PG
```

*(**IMPLEMENTED** — `app/main.py:33-55`, `docker-compose.yaml`.)*

---

## 3. Deployable applications & where they live

| App | Path | Entry | Port | Notes |
| --- | --- | --- | --- | --- |
| Backend API | `backend/` | `app/main.py:33` (`app = FastAPI(lifespan=…)`) | 6100 | Source of truth. Gunicorn/uvicorn in `backend/Dockerfile` + `startup_unix.sh`. |
| Next.js chat | `frontend/` | `src/app/page.tsx`, `src/lib/chatCore.js` | 3000 | Calls backend directly (`next.config.ts` empty, no proxy). |
| Chainlit chat | `chainlit_app/` | `app/chat.py`, `main.py` | 8000 | `BackendChatClient` → `${BACKEND_URL}/api/v1/chat`. |
| Datastore | (image) | `pgvector/pgvector:pg16` | 5432 | 14 tables; documents, chunks, cache, audit, eval all here. |
| Gold eval | `gold_standard/` | `runner.py`, `scheduler_job.py` | — | Offline/scheduled quality harness. |

---

## 4. Backend module inventory (the ownership map)

| Concern | Module(s) | Primary symbols |
| --- | --- | --- |
| App wiring / middleware | `app/main.py` | `lifespan` (21-30), middleware chain (40-49) |
| Chat orchestration | `app/api/v1/chat.py` | `chat()` (112-373), `_present` (376-406), `_claim_audit_row` (482-506), `_wait_for_duplicate` (515-534), `_finalize_*` (599-734) |
| Upload / documents | `app/documents/routes.py` | `upload_document` (38-141), `delete_document` (200-236) |
| Ingestion worker | `app/worker.py`, `app/agents/ingestion_agent.py` | `process_document` (32-158), `IngestionAgent.run` (443-559) |
| PDF processing | `app/documents/processing.py`, `app/documents/chunking.py` | `detect_page_structure` (102-135), `extract_text_ocr_fallback` (138-158), `prepare_and_persist_document_chunks` (445-615) |
| Retrieval | `app/retrieval/hybrid_search.py` | `vector_search` (24-74), `lexical_search` (77-123), `reciprocal_rank_fusion` (126-136), `hybrid_search` (139-208) |
| Reranking | `app/retrieval/rerank.py` | `rerank` (28-43), `_local_rerank` (46-85) |
| Retrieval cascade / expansion | `app/agents/retrieval_agent.py`, `app/retrieval/expand_query.py` | `run_retrieval_cascade` (78-232), `expand_query` (64-77) |
| Query analysis / evidence gate | `app/retrieval/query_analysis.py`, `app/chat/evidence_gate.py` | `analyze_query` (282-309), `pre_retrieval_decision` (55-59), `post_retrieval_decision` (62-80) |
| Prompt assembly | `app/agents/orchestrator.py` | `assemble_generation_payload` (85-137), `STABLE_SYSTEM_PREFIX` (16-43) |
| Model routing / cost | `app/core/model_router.py`, `app/core/cost.py` | `resolve` (114-134), `CATALOG` (66-77), `compute_cost` (13-25) |
| Provider clients | `app/generation/{anthropic,gemini,openai}_client.py`, `client.py`, `grounded_repair.py` | `*GenerationClient.generate`, `DeterministicGenerationClient` (105-128) |
| Citation / presentation | `app/chat/response_presenter.py` | `present_answer` (187-243), `build_citation_candidates` (164-184), `CitationCandidate` (125-145) |
| Numeric grounding | `app/security/numeric_grounding.py` | `numeric_claims_supported` (71-84), `extract_quantities` (55-68) |
| Guardrails / middleware / output filter | `app/security/guardrails.py` | `InputValidationMiddleware` (62-97), `filter_output` (121-132), `deterministic_grounding_check` (135-169) |
| Auth | `app/security/auth.py` | `issue_session_token` (25-32), `require_auth` (35-39), `verify_session_token` (42-59) |
| Caching | `app/cache/exact.py`, `semantic.py`, `hygiene.py`, `service.py` | `lookup_exact_cache` (41-62), `lookup_semantic_cache` (31-76), `cache_hygiene_job` (11-57) |
| Scheduling | `app/scheduling/cache_scheduler.py`, `singleton.py`, `grading.py`, `anomaly.py` | `start_schedulers`, `run_singleton` (advisory-lock leader election) |
| Observability | `app/agents/tracing.py` | `traced` (22-59), `record_decision` (137-202) |
| Settings | `app/settings.py` | `Settings` (23-156) — every tunable constant |
| ORM / schema | `app/models.py` | 14 table classes (73-431), `Vector` (35-45), `TSVector` (47-54) |
| Migrations | `backend/alembic/versions/0001…0018` | one concern per file |
| Evaluation | `gold_standard/` + `app/agents/judge_agent.py` | `run_gold_eval`, `JudgeAgent` |
| Tests | `backend/app/tests/` (41 files), `frontend/tests`, `frontend/e2e`, `chainlit_app/tests` | see `10_…` |
| CI | `.github/workflows/ci.yml` | jobs: frontend, chainlit, backend, e2e, verified |

---

## 5. Config surface (from `app/settings.py:23-124`)

Every "magic number" the panel may ask about is a named setting, not a literal buried in code:

| Setting | Default | Where it bites |
| --- | --- | --- |
| `rrf_k` | **60** | RRF denominator (`hybrid_search.py:135`) |
| `retrieval_top_k` | 20 | candidates per retriever |
| `rerank_top_n` | 5 | survivors after cross-encoder |
| `hnsw_ef_search` | 40 | `SET LOCAL hnsw.ef_search` per vector query |
| `reranker_model` | `cross-encoder/ms-marco-MiniLM-L-6-v2` | local rerank weights (baked into image) |
| `retrieval_agent_confidence_threshold` | 0.55 | triggers query expansion |
| `retrieval_agent_max_iterations` | 3 | bounds expansion cost |
| `semantic_cache_threshold` | 0.92 | cosine-sim floor for a semantic hit |
| `exact_cache_ttl_seconds` | 86400 (24h) | exact-cache TTL |
| `grounding_numeric_tolerance` | **0.0** | numeric match is exact by policy |
| `require_sentence_citations` | True | uncited factual answer → safe no-answer |
| `evidence_gate_enabled` | True | pre/post-retrieval refusals |
| `max_pdf_size_mb` / `max_pdf_pages` | 65 / 700 | upload limits |
| `request_body_size_limit_bytes` | 72 MB | middleware body cap |
| `rate_limit_per_session_per_hour` / `_per_ip` | 30 / 100 | rate limits |
| `anonymous_chat_allowed` | True | JWT path exists but is off by default (**LIMITATION**, see `07_…`) |
| `judge_model` | `claude-opus-4-8` (temp 0) | eval judge pinned, not cost-routed |

---

## 6. What is *not* present (avoid over-claiming)

- **No durable job queue.** Ingestion is an in-process `BackgroundTasks` task (`routes.py:133`). Restart mid-ingest = stuck `processing` (**LIMITATION**, `02_…`, `14_…`).
- **No per-user tenancy.** One shared corpus; document routes are public in the demo posture (`07_…`).
- **No Redis / external cache.** Cache is Postgres tables (`cache_backend="postgres"`).
- **No `.claude/skills` directory.** The "RAG corrective overlay skills" are role-instruction docs under `agents-skills/`, not runtime code.
- **No live cloud deployment / IaC in-repo.** `DEPLOYMENT.md` describes an AWS target; it is a plan, not applied infra (**DOCUMENTED ONLY**).

---

## 7. Known documentation drift (record, don't repeat)

| Claim | Source | Reality |
| --- | --- | --- |
| "266 passed" vs "267 passed" | README vs `ARCHITECTURE_BLUEPRINT.md §1` | Test count is a moving target across branches; treat the *runtime* count in `10_…` as authoritative for this commit. |
| Stress avg "94.44" vs "67.5" | README (12-Q sample) vs blueprint (100-Q bank) | Different samples; never conflate. |
| Primary branch `Main` | Task prompt | Actual primary is `master`; audited on a `codex/…` branch. |

These are documented here once so no downstream doc treats a README number as proof.
