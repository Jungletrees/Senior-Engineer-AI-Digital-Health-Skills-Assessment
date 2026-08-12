# 11 — Feature → Code Master Matrix

Status key: **I**=Implemented, **T**=Tested, **RV**=Runtime-verified (this audit), **L**=has Limitation,
**D**=Documented-only. Every code reference has line numbers against HEAD `4c44e35`.

| Feature | Status | Entry point | Primary code (file:lines) | Algorithm | DB/storage | Tests | Failure behavior | Limitation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PDF upload | I·T·RV | `POST /api/v1/documents` | `documents/routes.py:38-141` | validate→dedup→store→insert `processing`→enqueue | `documents` | `test_documents.py` | 4xx at edge | in-process bg task (L) |
| PDF magic validation | I·T | `routes.py:68` | `routes.py:68-73` | `bytes[:4]==b"%PDF"` | — | `test_documents.py` | 415 | ext not checked (ok) |
| Page-count limit | I·T | `routes.py:76` | `routes.py:76-89` | pdfplumber `len(pages)` vs 700 | — | `test_documents.py` | 413/422 | full parse to count |
| SHA dedup | I·T | `routes.py:92` | `routes.py:92-112` | sha256 → `content_hash` UNIQUE | `documents.content_hash` | `test_documents.py` | returns existing | immutable docs (L) |
| Local/S3 storage | I·L | `routes.py:115` | `documents/storage.py`, `settings:119-124` | backend abstraction | filesystem/S3 | `test_documents.py` | OSError swallowed on delete | S3 path untested (L) |
| Background ingestion | I·T·L | `routes.py:133` | `worker.py:32-158` | `BackgroundTasks` in-process | writes chunks/images | `test_ingestion_agent.py` | →`failed` new txn | not durable (L) |
| OCR | I·T | `worker.py:94` | `processing.py:138-158` | pdf2image+pytesseract, yield<0.15 | — | `test_rasterization.py` | low-yield fallback | quality varies (L) |
| Rasterization | I·T | `processing.py:161` | `processing.py:161-192` | 200-DPI PNG | `page_images` | `test_rasterization.py` | page skipped | disk growth (L) |
| Structure detection | I·T | `processing.py:102` | `processing.py:102-135` | tables/figures/headings/yield | `documents.metadata` | `test_rasterization.py` | best-effort | heuristic (L) |
| Dynamic chunking | I·T | `chunking.py:445` | `chunking.py:358-394,445-615` | sliding token windows 480/0.15 | `chunks` | `test_chunking.py` | doc `failed` | fixed strategy (L) |
| Chunk metadata | I·T | `chunking.py:599` | `chunk_metadata.py`, mig `0017` | JSONB + tag arrays + GIN | `chunks.metadata` | `test_chunk_metadata.py` | empty defaults | — |
| Embedding batching | I·T | `chunking.py:518` | `chunking.py`, `settings:37-38` | batch≤40, ≤70 rpm | — | `test_chunking.py` | retry/backoff | pacing tuned for free tier (L) |
| Embedding reuse | I·T | `chunking.py:213` | `chunking.py:213-278` | reuse by content_hash+model | reads `chunks` | `test_embedding_reuse.py` | recompute | — |
| pgvector HNSW | I·T·RV | `vector_search` | `hybrid_search.py:24-74`, mig `0003:34` | cosine `<=>`, ef_search 40 | `chunks.embedding` | `test_retrieval.py` | vector-only path | single-node ANN (L) |
| PostgreSQL FTS | I·T·RV | `lexical_search` | `hybrid_search.py:77-123` | `ts_rank_cd`+`plainto_tsquery` | `chunks.content_tsv` GIN | `test_retrieval.py` | empty result set | english only (L) |
| Hybrid retrieval | I·T·RV | `hybrid_search` | `hybrid_search.py:139-208` | union → RRF → order | reads chunks | `test_rag_system_integration.py` | vector-only | — |
| RRF | I·T·RV | `reciprocal_rank_fusion` | `hybrid_search.py:126-136` | Σ 1/(60+rank) | — | `test_retrieval.py` | n/a | rank-only (by design) |
| Local cross-encoder | I·T·RV | `rerank` | `rerank.py:28-108` | logits→sigmoid→top5 | — | `test_rerank.py` | RuntimeError if missing | CPU-bound in-proc (L) |
| Query expansion | I·T | `expand_query` | `expand_query.py:64-99`, `retrieval_agent.py:159-220` | LLM 1-3 subqueries if conf<0.55 | — | `test_query_analysis.py` | fallback to original | LLM cost (bounded) |
| Evidence gate | I·T·RV | `pre/post_retrieval_decision` | `evidence_gate.py:55-84` | refuse external + numeric-no-digit | trace | `test_evidence_gate.py` | safe no-answer | narrow by design (L) |
| Exact cache | I·T·RV | `lookup_exact_cache` | `cache/exact.py:41-98` | sha256(normalized) + TTL | `exact_cache` | `test_cache.py` | miss→pipeline | no corpus-version key (L) |
| Semantic cache | I·T·RV | `lookup_semantic_cache` | `cache/semantic.py:31-125` | cosine≥0.92, model-scoped | `semantic_cache` | `test_cache.py` | miss→pipeline | staleness (L) |
| Conversation history | I·T | `load_conversation_context` | `chat/conversation.py`, `chat.py:225` | window `conversation_window_turns=6` | `chat_messages` | `test_chat.py` | none | — |
| Context compaction | I·T | conversation summary | `chat/conversation.py`, `settings:61-62` | summarize > 2000 tok | — | `test_chat.py` | keep raw | LLM summary (L) |
| Model routing | I·T·RV | `resolve(Task)` | `model_router.py:114-134` | cheapest real-key, blended cost | trace | `test_model_router.py` | deterministic fallback | — |
| Grounded prompt | I·T | `assemble_generation_payload` | `orchestrator.py:16-162` | system prefix + `<context>` blocks | — | `test_orchestrator.py` | RetrievalUnavailable | prompt-version not keyed (L) |
| Citation candidates | I·T·RV | `build_citation_candidates` | `response_presenter.py:164-184` | enumerate chunks from 1 | — | `test_response_presenter.py` | empty list | — |
| Citation validation | I·T·RV | `present_answer` | `response_presenter.py:187-243` | validate/drop/renumber markers | — | `test_response_presenter.py` | invalid dropped | — |
| Chicago superscripts | I·T·RV | `_render_marker_run` | `response_presenter.py:52,285-293` | digit→superscript map | — | `test_response_presenter.py` | run→"" if invalid | — |
| Numeric grounding | I·T·RV | `numeric_claims_supported` | `numeric_grounding.py:71-107` | unit-canon + exact value | — | `test_numeric_grounding.py` | filtered→no-answer | no derived math (L) |
| Prompt-injection defense | I·T | `sanitize_tool_result`/`filter_output` | `guardrails.py:107-118,183-205` | escape+neutralize+canary+PII | — | `test_guardrails.py` | SAFE_FALLBACK | residual risk (L) |
| Output guardrails | I·T·RV | `filter_output` | `guardrails.py:121-213` | length/lexical/numeric/leak/PII | audit reason | `test_guardrails.py` | SAFE_FALLBACK | 0.15 heuristic (L) |
| Rate limiting | I·T·RV | `enforce_chat_rate_limit` | `security/rate_limit.py`, `chat.py:149` | 30/session-h,100/ip-h before cache | `query_audit_log` | `test_rate_limit.py` | 429+Retry-After | IP spoofable (L) |
| Idempotency | I·T·RV | `_claim_audit_row` | `chat.py:129-133,482-596` | UNIQUE key + in-flight wait | `query_audit_log` UNIQUE | `test_chat.py` | 202 in_flight | poll not pub/sub (L) |
| JWT path | I·T·L | `require_auth` | `security/auth.py:25-59`, `chat.py:118` | HS256 bearer | — | `test_auth.py` | 401 | off by default (L) |
| Audit logs | I·T·RV | `_finalize_audit` | `chat.py:347-362,768-773` | claim→finalize row | `query_audit_log` | `test_audit_trail.py` | swallowed | no client trace id (L) |
| Agent traces | I·T·RV | `traced`/`record_decision` | `tracing.py:22-202` | SAVEPOINT insert | `agent_trace_log` | `test_audit_trail.py` | logged+swallowed | — |
| Cost tracking | I·T·RV | `compute_cost` | `core/cost.py:13-25` | pricing table × tokens | `query_audit_log.cost_usd` | `test_cost.py` | None if unpriced | estimate not billed (L) |
| Scheduled evaluation | I·T·D | `gold_eval_job` | `gold_standard/scheduler_job.py`, `cache_scheduler.py` | cron `0 3 * * *` | `gold_eval_*` | `test_gold_standard.py` | logged | in-proc scheduler (L) |
| Gold-standard evaluation | I·T | `run_gold_eval` | `gold_standard/runner.py`, `grader.py` | weighted rubric + judge | `gold_eval_run/result` | `test_gold_standard.py` | skip unverified | Gemini judge locally (L) |
| Next.js chat | I·T | `postChat` | `frontend/src/lib/chatCore.js`, `app/page.tsx` | POST `/chat`, render superscripts | — | `chatCore.test.mjs`, e2e | honest error | direct backend call (L) |
| Chainlit chat | I·T | `BackendChatClient` | `chainlit_app/app/chat.py` | POST `/chat`, handle 202 | — | `chainlit_app/tests/test_chat.py` | error notice | — |
| CI | I·D | `.github/workflows/ci.yml` | frontend/chainlit/backend/e2e/verified | cold build + full pytest + e2e | — | (is the CI) | gate fails | branch filters `master`+`codex/**` (L) |
| Docker health checks | I | `docker-compose.yaml` | backend `/health`, db `pg_isready` | interval 30s | — | — | restart | no CPU/mem limits (L) |
| Production deployment plan | D·L | `DEPLOYMENT.md` | AWS target arch | — | — | — | n/a | no live IaC (L) |

**How to read this:** any row with **RV** I executed this audit; **T**-only rows are proven by an identified
test I did not re-run live; **L** flags the honest limitation to raise before the panel does; **D** is
documented-but-not-running (never present these as implemented).
