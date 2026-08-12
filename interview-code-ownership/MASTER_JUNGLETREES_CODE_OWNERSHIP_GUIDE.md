# MASTER — Jungletrees Code Ownership Guide

> Audited at commit `4c44e35` on branch `codex/rag-precision-evidence-reliability-correctives`
> (the spec's expected `Main` does not exist; primary is `master`). Audit date 2026-07-20.
> This is the sequential capstone; each section links to the deep-dive doc that proves it.

## 1. One-sentence system description
A FastAPI + PostgreSQL/pgvector RAG service that turns uploaded digital-health PDFs into a searchable corpus
and answers questions with sentence-level Chicago citations, where the model writes prose and proposes
`[cite:n]` markers but **deterministic code validates every citation and number and builds the Sources list
from database metadata**.

## 2. Repository & runtime snapshot → `00_…`
Backend `:6100` (source of truth), Next.js `:3000`, Chainlit `:8000`, PostgreSQL+pgvector — one datastore,
14 tables. Docker stack was running; **health `{"status":"ok","database":"ok"}`** and a live `/api/v1/chat`
both RUNTIME-VERIFIED. Host Python lacks backend deps; tests run via `docker exec`.

## 3. Service topology → `00_…`
Two thin chat clients POST the same `{message, session_id}` to `/api/v1/chat`; behavioral divergence would be
a bug. Backend owns ingestion, retrieval, generation, guardrails, caching, scheduling, eval.

## 4. Database model → `01_…`
`chunks.embedding VECTOR(1536)` + generated `content_tsv`, HNSW `vector_cosine_ops(m=16,ef_construction=64)`
(`0003`). FK CASCADE from documents → chunks/images/inventory. Idempotency `UNIQUE`, caches unlinked (array
refs). Document states: `processing → indexed | failed` (`worker.py`).

## 5. PDF ingestion → `02_…`
`routes.py:38` validate (magic/size/pages) → SHA-256 dedup → store → insert `processing` → `202` → background
`worker.py:32` → OCR/raster/structure → chunk 480/embed 1536/index → `indexed`. **Failure path:** any error →
`failed` in a fresh txn. **Gap:** in-process, not durable.

## 6. Query → answer path → `03_…`
50 real steps in `chat.py:112-373`: idempotency claim → rate limit → exact/semantic cache → evidence gate →
`assemble_generation_payload` (retrieval) → post-retrieval numeric gate → `generate` → `_present` → filter →
cache(if eligible) → finalize+cost. Six query variants traced.

## 7. Hybrid retrieval → `04_…`
`vector_search` (`<=>` cosine, `ef_search=40`) ∪ `lexical_search` (`ts_rank_cd`+`plainto_tsquery`).
`hybrid_search.py:24-208`.

## 8. RRF → `04_…`
`reciprocal_rank_fusion:126-136`, `Σ 1/(60+rank)`, k=60. Docstring: *"ordering-only, never confidence."*
Worked 3-chunk example shows why agreement across both lists wins.

## 9. Reranking → `04_…`
Local `cross-encoder/ms-marco-MiniLM-L-6-v2`, logits→sigmoid→top-5 (`rerank.py:46-108`); weights baked in
image (CI `HF_HUB_OFFLINE=1`); CPU-bound in-process.

## 10. Query expansion → `04_…`, `05_…`
Fires only when rerank confidence < 0.55, ≤ 3 iterations; FAST model; falls back to original on failure.

## 11. Evidence gate → `04_…`
`pre_retrieval_decision` refuses external/current-fact before retrieval; `post_retrieval_decision` refuses
only numeric-intent with zero digits (deliberate asymmetry — a false refusal is worse than a missed one).
`evidence_gate.py:55-84`.

## 12. Prompt construction → `05_…`
`STABLE_SYSTEM_PREFIX` (untrusted content, `[cite:n]` rule, REFUSE-only-when-off-topic) + `<context id=n
source=… page=…>` blocks; positional citation contract `source_chunks[n-1] == [cite:n]`
(`orchestrator.py:16-162`).

## 13. Model routing → `05_…`
Cheapest real-keyed provider per task, `blended_cost = input*4 + output`; placeholder keys rejected; honest
degraded mode surfaced as `model_status` (`model_router.py:66-189`). Live probe showed `full/gemini`.

## 14. Citation safety → `06_…`
`present_answer:187-243` — move markers to sentence end, validate against candidates, drop invented ids,
renumber, superscripts; `reference_line` builds Sources from chunk metadata only. `[cite:2]/[cite:99]` trace
in `06_…`.

## 15. Numeric grounding → `06_…`
`numeric_claims_supported:71-107` — quantities must match cited source exactly (tol 0.0). Blind spots: derived
math, unit conversion, bare integers. "5 ml vs 10 ml" → filtered → no-answer, uncached.

## 16. Prompt-injection handling → `07_…`
Reduced, not solved: label untrusted + `sanitize_tool_result` neutralize (input); leak canary + PII +
grounding filter (output). Residual risk acknowledged.

## 17. Caching → `08_…`
Exact (sha256 normalized, 24h TTL) → semantic (cosine ≥ 0.92, model-scoped). Only grounded+cited answers are
cacheable. **Staleness on corpus change** is the honest gap.

## 18. Idempotency → `08_…`
`session:turn` UNIQUE key; loser polls for winner's answer, releasing the pooled connection between sleeps.
One generation per unique request. RUNTIME-VERIFIED.

## 19. Rate limiting → `07_…`, `03_…`
Per-session 30/h + per-IP 100/h, enforced **before** cache; IP is spoofable without a trusted proxy (LIMIT).

## 20. Audit & observability → `09_…`
`query_audit_log.id` is the join key; `record_decision` traces router/rerank/refusal with a SAVEPOINT so a
failed trace write can't poison the request. Incident runbook: audit → trace → messages → chunks.

## 21. Testing → `10_…`
41 backend files; real pgvector, deterministic embeddings/generation. **This audit:** 43 pure-logic passed,
77 DB-backed passed (throwaway pg), `test_migrations` failed as a harness artifact (CI-green), live endpoints
passed. Did NOT run the full suite here.

## 22. Failure modes → `02_…`, `05_…`, `08_…`, `14_…`
Upload 4xx at edge; ingest error → `failed`; provider error → safe uncached no-answer; duplicate → replay or
202; unsupported number/ungrounded → SAFE_FALLBACK. Stuck-`processing` on restart is the durability gap.

## 23. Production progression → `14_…`
S3 → SQS+workers → auth/tenancy → versioned cache keys → circuit breakers/trusted-proxy → OTel/log shipping →
IaC/Multi-AZ → PHI controls (no HIPAA claim until complete).

## 24. Code-navigation cheat sheet
| Ask | File:symbol |
| --- | --- |
| orchestration | `chat.py:112 chat()` |
| RRF | `hybrid_search.py:126 reciprocal_rank_fusion` |
| rerank | `rerank.py:46 _local_rerank` |
| citations | `response_presenter.py:187 present_answer` |
| numbers | `numeric_grounding.py:71 numeric_claims_supported` |
| output filter | `guardrails.py:121 filter_output` |
| caches | `cache/exact.py:41`, `cache/semantic.py:31` |
| idempotency | `chat.py:482 _claim_audit_row`, `:515 _wait_for_duplicate` |
| ingestion | `worker.py:32 process_document` |
| routing | `model_router.py:114 resolve` |
| audit/trace | `chat.py:768 _finalize_audit`, `tracing.py:137 record_decision` |
| schema | `models.py`, `alembic/versions/0003` |

## 25. Scripts → `12_…`
Two-minute overview, five-minute query walkthrough (≤5 files), ten-minute deep path (orchestration+grounding+
audit), fifteen-minute ingestion, whiteboard, and "show me the code" navigation are all in `12_…`.

## 26. Panel question bank → `13_…`
~70 code-anchored Q&A (each with a "dangerous answer to avoid"); broader 120-Q + adversarial banks in
`../interview-prep-audit/`.

## 26a. Software engineering fundamentals → `../interview-prep-audit/18_…`
This folder proves the *system*; `18_` teaches the *craft* underneath it, since SOLID, OOP-as-concept
and CAP appear nowhere else in either folder. Every concept is six layers (analogy → plain →
technical → `file:line` → trade-off → panel line) with a clean **and** a strained specimen: SRP vs
`chat.py:113-373`; OCP closed in `CATALOG` but open in four provider dispatchers; the Liskov case that
no type checker catches (`chunking.py:196-199` sleeps ~34 s per batch); `GenerationClient`'s ISP
violation; `resolve`'s internal `os.getenv`. Plus Big-O with the N+1 at `retrieval_agent.py:440-450`,
distributed theory (no jitter, **no circuit breaker anywhere**), a 25-hop fundamentals overlay on
`03_…`, and a 7-day schedule with flashcards.

## 27. Final ownership checklist
- [ ] I can point to the file:line for every capability (`00_…`–`11_…`).
- [ ] I can trace a question through 50 steps without notes (`03_…`).
- [ ] I can explain RRF math and why ranks not scores (`04_…`).
- [ ] I can show that citations/numbers can't be fabricated (`06_…`).
- [ ] I can name every limitation before the panel does (`14_…`).
- [ ] I never claim HIPAA compliance or "can't hallucinate."
- [ ] I state exactly what I ran vs what CI runs (`10_…`).

---

## Final interview-readiness matrix

| Area | Can explain concept? | Can locate code? | Can trace I/O? | Can explain failure? | Can identify tests? | Interview ready? |
| --- | :--: | :--: | :--: | :--: | :--: | :--: |
| Ingestion | ✅ | ✅ `worker.py:32`, `routes.py:38` | ✅ `02_…` | ✅ `failed`/stuck | ✅ `test_ingestion_agent.py` | ✅ |
| Retrieval | ✅ | ✅ `hybrid_search.py:24-208` | ✅ `04_…` | ✅ vector-only/unavailable | ✅ `test_retrieval.py` (RV) | ✅ |
| RRF | ✅ | ✅ `hybrid_search.py:126` | ✅ worked example | ✅ ordering-only caveat | ✅ `test_retrieval.py` (RV) | ✅ |
| Reranking | ✅ | ✅ `rerank.py:46` | ✅ sigmoid/top5 | ✅ RuntimeError if missing | ✅ `test_rerank.py` (RV) | ✅ |
| Evidence gate | ✅ | ✅ `evidence_gate.py:55` | ✅ pre/post | ✅ safe no-answer | ✅ `test_evidence_gate.py` | ✅ |
| Generation | ✅ | ✅ `model_router.py:114` | ✅ `05_…` | ✅ degraded/no-answer | ✅ `test_model_router.py` (RV) | ✅ |
| Citations | ✅ | ✅ `response_presenter.py:187` | ✅ `[cite:2]/[cite:99]` | ✅ drop/renumber/no-answer | ✅ `test_response_presenter.py` (RV) | ✅ |
| Numeric safety | ✅ | ✅ `numeric_grounding.py:71` | ✅ 5 vs 10 ml | ✅ filtered→no-answer | ✅ `test_numeric_grounding.py` (RV) | ✅ |
| Prompt injection | ✅ | ✅ `guardrails.py:107,121` | ✅ neutralize/filter | ✅ SAFE_FALLBACK; residual risk | ✅ `test_guardrails.py` (RV) | ✅ |
| Caching | ✅ | ✅ `cache/exact.py:41`, `semantic.py:31` | ✅ 9 traces | ✅ staleness (L) | ✅ `test_cache.py` (RV) | ✅ |
| Idempotency | ✅ | ✅ `chat.py:482,515` | ✅ race trace | ✅ 202/terminal | ✅ `test_chat.py` (RV) | ✅ |
| Audit | ✅ | ✅ `chat.py:768`, `tracing.py:137` | ✅ join key | ✅ SAVEPOINT | ✅ `test_audit_trail.py` (RV) | ✅ |
| Testing | ✅ | ✅ `backend/app/tests/` | ✅ `10_…` | ✅ harness caveat honest | ✅ this audit | ✅ |
| Production progression | ✅ | ✅ `DEPLOYMENT.md` (D) | ✅ migration path | ✅ each limitation | n/a (planned) | ✅ (as *plan*, labelled DOCUMENTED-ONLY) |
| Software engineering fundamentals | ✅ `../interview-prep-audit/18_…` | ✅ clean + strained specimen per principle | ✅ 25-hop overlay on `03_…` | ✅ own SOLID scorecard + named fixes | ✅ `test_rerank.py:12`, `test_chat.py:538` as DI/ISP evidence | ✅ |

*(RV = a supporting test was RUNTIME-VERIFIED in this audit; see `10_…` for exact commands/output.)*
