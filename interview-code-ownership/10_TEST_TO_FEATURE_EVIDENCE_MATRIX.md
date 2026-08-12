# 10 — Test → Feature Evidence Matrix & Runtime Verification

Test suite: **41 backend pytest files** (`backend/app/tests/`), plus frontend Node tests, Playwright E2E,
and a Chainlit `unittest`. `conftest.py` sets `ASSESSMENT_TESTING=1`; DB-backed files use a **real
PostgreSQL/pgvector** with a per-file fixture that runs Alembic `downgrade base → upgrade head`. Embeddings,
generation, and the judge are **deterministic by policy** (`DeterministicEmbeddingClient`,
`DeterministicGenerationClient`, `DeterministicJudgeModelClient`); provider SDKs are faked; the cross-encoder
is stubbed to avoid weight downloads.

---

## 1. Runtime verification (this audit — exact commands & unedited results)

**Environment:** commands run inside the already-running `assessment-backend-1` container. DB-backed tests
were pointed at a **throwaway** `pgvector/pgvector:pg16` container (`jt-verify-pg`) on the app network so the
running demo's data and the unrelated `agentnet-core-test-pg` were never touched. The throwaway container was
removed afterward.

### 1a. Pure-logic suite — PASSED
```
$ docker exec assessment-backend-1 python -m pytest \
    app/tests/test_response_presenter.py app/tests/test_numeric_grounding.py \
    app/tests/test_rerank.py app/tests/test_model_router.py app/tests/test_cost.py -q
...........................................                              [100%]
43 passed in 1.00s
```
Covers: citation presentation, numeric grounding, rerank sigmoid/ordering, model routing, cost. **These use
no DB and no network** — pure deterministic logic. → **RUNTIME-VERIFIED**.

### 1b. DB-backed suite — 77 PASSED, 1 FAILED (migrations, harness artifact)
```
$ docker exec -e ASSESSMENT_TESTING=1 \
    -e DATABASE_URL=postgresql+asyncpg://postgres:postgres@jt-verify-pg:5432/postgres \
    assessment-backend-1 python -m pytest \
    app/tests/test_retrieval.py app/tests/test_rag_system_integration.py \
    app/tests/test_cache.py app/tests/test_chat.py app/tests/test_audit_trail.py \
    app/tests/test_rate_limit.py app/tests/test_guardrails.py app/tests/test_migrations.py -q
...
FAILED app/tests/test_migrations.py::test_alembic_upgrade_head_and_downgrade_base_cleanly
1 failed, 77 passed in 66.81s
```
The 77 passing include: hybrid retrieval + RRF over a real multi-doc corpus (`test_retrieval.py`,
`test_rag_system_integration.py`), exact + semantic cache behavior (`test_cache.py`), idempotency +
no-answer + provider-failure paths (`test_chat.py`), full audit-chain replay (`test_audit_trail.py`), rate
limiting (`test_rate_limit.py`), and guardrails (`test_guardrails.py`). → **RUNTIME-VERIFIED**.

**The one failure is a harness artifact, not a product defect.** `test_migrations.py` drives Alembic through
its own configuration path, which did not pick up my ad-hoc `DATABASE_URL` override the same way the app's
async session did (the migration logs and the sync verification query targeted different databases, so 14
tables "remained"). It also fails identically in isolation under my override. **CI runs this exact test green
in a cold-built stack** where the URL is the container's real `DATABASE_URL`. I therefore do **not** claim
migrations reversibility as RUNTIME-VERIFIED here; it remains **TESTED** (CI) and is flagged for follow-up.

### 1c. Live endpoints — PASSED
```
$ curl -s localhost:6100/health
{"status":"ok","database":"ok"}

$ curl -s -X POST localhost:6100/api/v1/chat -H 'Content-Type: application/json' \
    -d '{"message":"What is the recommended dosage for a child weighing 12 kg?"}'
{"session_id":"c4562c59-...","answer":"I could not find that in your documents. ...",
 "cache_status":"miss","source_chunk_ids":[...5 ids...],"citations":[],
 "references_heading":"Sources","query_audit_log_id":"032d8d20-...",
 "output_filter_status":"passed","output_filter_reason":null,
 "model_status":{"mode":"full","provider":"gemini","model":"gemini-3.1-flash-lite","notice":null}}
```
The live pipeline ran end-to-end with a **real Gemini model** (`mode:"full"`) and returned the **safe
no-answer** — the corpus did not support the dose, and the system refused rather than fabricating one. →
**RUNTIME-VERIFIED** end-to-end contract + clinical-safety refusal.

---

## 2. Feature → test matrix

For each: production symbol · substitute vs real dependency · what it prevents · unit/integration/E2E.

| Feature | Test file(s) | Symbol exercised | DB | Embeddings | Generation | Kind | Prevents |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Upload validation | `test_documents.py`, `test_upload_config.py` | `upload_document` | real (success), mock (reject) | n/a | n/a | integration | bad/oversized files indexed |
| Ingestion | `test_ingestion_agent.py`, `test_ingestion_routing.py` | `IngestionAgent.run`, `default_ingestion_client` | real | fake | fake | integration | ingestion regressions, wrong provider |
| Chunking | `test_chunking.py`, `test_chunk_strategy.py`, `test_chunk_metadata.py` | `prepare_and_persist_document_chunks` | real | `FakeEmbeddingClient` | n/a | unit+persist | bad token budgets, empty vectors |
| OCR / raster | `test_rasterization.py` | `rasterize_page_to_local_storage`, `detect_page_structure` | none | n/a | n/a | unit (fakes) | scanned-page text loss |
| Vector + lexical + RRF | `test_retrieval.py`, `test_rag_system_integration.py` | `hybrid_search`, `reciprocal_rank_fusion` | **real** | deterministic | deterministic | integration/E2E | fusion/ranking regressions |
| Reranking | `test_rerank.py` | `rerank`, `_sigmoid` | none | n/a | n/a | unit (`FakeReranker`) | score/order/top_n bugs |
| Query analysis/expansion | `test_query_analysis.py` | `analyze_query`, `resolve_document_ids` | none | n/a | n/a | unit | out-of-scope/intent misfires |
| Exact cache | `test_cache.py` | `lookup/write_exact_cache` | real | n/a | n/a | integration | pipeline re-run on repeat query |
| Semantic cache | `test_cache.py`, `test_semantic_cache_model_scope.py` | `lookup/write_semantic_cache` | real | deterministic | n/a | integration | cross-model false hits, threshold bugs |
| Rate limiting | `test_rate_limit.py`, `test_rate_limit_indexes.py` | `enforce_chat_rate_limit` | real | n/a | n/a | integration | flooding; wrong before-cache order |
| Idempotency | `test_chat.py` | `_claim_audit_row`, `_wait_for_duplicate` | real | n/a | `FakeGenerationClient` | integration | double generation/effects |
| Conversation compaction | `test_chat.py` | `load_conversation_context` | real | n/a | fake | integration | summary over-triggering |
| Prompt injection | `test_guardrails.py` | `sanitize_tool_result`, `filter_output` | real | n/a | n/a | unit+integration | context breakout, canary/PII leak |
| Numeric grounding | `test_numeric_grounding.py` | `numeric_claims_supported` | real (integration case) | n/a | n/a | unit+integration | fabricated doses |
| Citation validation/format | `test_response_presenter.py`, `test_rag_system_integration.py` | `present_answer` | real (integration) | n/a | n/a | unit+integration | invented sources, gap in Sources |
| Model failure | `test_generation_provider.py`, `test_gemini_retry.py` | provider `.generate`, `_gemini_post_with_retry` | none | n/a | fake | unit | fabrication on outage; bad retries |
| Provider routing | `test_model_router.py`, `test_ingestion_routing.py`, `test_judge_reproducibility.py` | `resolve` | none | n/a | n/a | unit | wrong/expensive model chosen |
| Cost | `test_cost.py` | `compute_cost` | none | n/a | n/a | unit | unpriced usage counted as free |
| Audit logging | `test_audit_trail.py` | `_finalize_audit`, `record_decision` | **real** | n/a | fake | integration | broken replay, poisoned txn |
| Both chat clients | `frontend/tests/chatCore.test.mjs`, `chainlit_app/tests/test_chat.py`, `frontend/e2e/chat-ui.spec.ts` | `postChat`, `BackendChatClient` | n/a (mocked/route) | n/a | mocked | unit+E2E | client contract drift, HTML injection |
| Gold evaluation | `test_gold_standard.py`, `test_golden_set.py` | `run_gold_eval`, grader | real | fake | fake judge | integration | rubric math, refusal scoring |
| Migrations reversible | `test_migrations.py` | Alembic up/down | real | n/a | n/a | integration | irreversible schema (CI-green; see §1b) |
| Scheduler leader | `test_scheduler_singleton.py` | `run_singleton` | real | n/a | n/a | integration | duplicate cron across replicas |

**Browser reality:** Playwright (`frontend/e2e/chat-ui.spec.ts`) drives a **real Chromium** against both
Next.js (`:3000`) and Chainlit (`:8000`), mocking `**/api/v1/chat` via `page.route`;
`upload-chainlit-citation.spec.ts` is a **full-stack** E2E (real backend) that uploads a table PDF, waits for
indexing, and answers with a cited page.

## 3. Honest scope statements (per spec)
- Retrieval/RRF/cache/idempotency/audit integration tests use **real Postgres** but **deterministic**
  embeddings and generation — they prove *plumbing and logic*, not model answer quality.
- Provider/routing/numeric/presenter tests verify functions **in isolation**, not always the full HTTP route.
- Model answer *quality* is measured only by the gold eval, whose local judge was **Gemini, not the pinned
  Opus** — explicitly not Opus-comparable.
- I did **not** run the full 41-file suite here (its per-file `downgrade base` would repeatedly reset the DB);
  I ran the targeted subsets above. CI runs the full `pytest -q` in its cold-built stack.
