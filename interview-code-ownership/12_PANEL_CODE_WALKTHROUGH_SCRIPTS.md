# 12 — Panel Code Walkthrough Scripts

Rehearsed, code-anchored scripts. Each names the files to open so you never fumble.

---

## Two-minute system overview

"It's a retrieval-augmented Q&A system over uploaded PDFs, built for digital-health documents. Three
processes — a Next.js chat UI, a Chainlit chat UI, and a FastAPI backend — plus one PostgreSQL-with-pgvector
datastore that holds *everything*: documents, chunks with their vectors, chat, caches, audit, and eval.

The backend is the single source of truth; both chat UIs are thin clients that POST the same
`{message, session_id}` to `/api/v1/chat` and own no RAG logic. An uploaded PDF is validated at the edge
— magic bytes, size, page count, SHA-256 dedup — then a background task parses it, OCRs scanned pages,
chunks it into ~480-token windows, embeds each chunk to a 1536-dim vector, and indexes it with an HNSW index
for semantic search plus a generated tsvector for full-text search.

A question runs through: idempotency claim, rate limit, exact-then-semantic cache, an evidence gate, hybrid
retrieval fused by Reciprocal Rank Fusion, a local cross-encoder rerank, grounded generation under a
`[cite:n]` contract, and then deterministic validation of citations and numbers before the answer is shown.
The model writes prose and proposes citation markers; my code builds the Sources list from database metadata,
so the model can't invent a source, page, or dose.

The biggest prototype limitation is that ingestion runs in-process via FastAPI `BackgroundTasks`, so a
restart mid-ingest can strand a document in `processing` — in production that becomes a durable queue with
retries. Everything safety- or money-related is deterministic and unit-tested; the LLM is confined to the one
job only it can do."

---

## Five-minute query walkthrough (≤5 files)

Open, in order: `chat.py` → `hybrid_search.py` → `rerank.py` → `response_presenter.py` → `guardrails.py`.

1. **`app/api/v1/chat.py:112` `chat()`** — the whole pipeline in execution order. Point at: idempotency claim
   (`:129`, INSERT + UNIQUE), rate limit before cache (`:149` then `:160`), evidence gate (`:176-189`),
   retrieval via `assemble_generation_payload` (`:230`), post-retrieval numeric gate (`:275-288`), generation
   (`:292`), `_present` (`:312`), cache-eligibility (`:320`), finalize + cost (`:347-362`).
2. **`app/retrieval/hybrid_search.py:126` `reciprocal_rank_fusion`** — `Σ 1/(60+rank)`, docstring
   *"ordering-only, never confidence."* Then `vector_search` (`:24`, `<=>` cosine + `ef_search`) and
   `lexical_search` (`:77`, `ts_rank_cd`).
3. **`app/retrieval/rerank.py:46` `_local_rerank`** — cross-encoder logits → sigmoid → top-5; the bounded
   score is the audited quality signal.
4. **`app/chat/response_presenter.py:187` `present_answer`** — validate/drop/renumber `[cite:n]`, superscripts,
   Sources built from metadata.
5. **`app/security/guardrails.py:121` `filter_output`** — grounding + numeric + leak canary + PII; failure →
   `SAFE_FALLBACK_MESSAGE`, never cached.

---

## Ten-minute deep code walkthrough (most defensible path)

Focus: **the `/chat` orchestration + grounding + audit**, because it shows judgment, not just features.

1. **Idempotency as a DB invariant** — `chat.py:125-133` + `_claim_audit_row:482-506`; the UNIQUE constraint
   (`models.py:274`) does the real work; `_wait_for_duplicate:515-534` shows the loser polls and *releases the
   pooled connection between sleeps* (`:528`). Interview gold: correctness pushed into the schema.
2. **Ordering choices** — rate limit *before* cache (`:149`→`:160`); evidence gate *before* retrieval/gen
   (`:176`, `:275`). Each is a cost/abuse decision, not an accident.
3. **Hybrid + RRF** — `hybrid_search.py:126-208`; explain why fuse ranks not scores.
4. **Evidence gate** — `evidence_gate.py:55-84`; explain the deliberate asymmetry (a false refusal is worse
   than a missed one), so post-retrieval only refuses numeric-intent with zero digits.
5. **Grounding is structural** — `orchestrator.py:16-43` system prefix (untrusted content, `[cite:n]` rule) →
   `response_presenter.py:187-243` (markers validated, Sources from metadata) → `numeric_grounding.py:71-107`
   (numbers must appear verbatim) → `guardrails.py:121-213` (second filter). Four independent layers.
6. **Auditability** — `chat.py:347-362` finalize with cost; `tracing.py:137-202` `record_decision` with the
   SAVEPOINT that stops a failed trace write from poisoning the request. One join key replays the whole chain.

---

## Fifteen-minute ingestion walkthrough

Open: `routes.py` → `worker.py` → `processing.py` → `chunking.py` → migration `0003`.

1. **Edge validation** — `routes.py:61-89` (size/magic/pages), `:92-112` SHA-256 dedup, `:123-133` insert
   `processing` + enqueue, return `202`.
2. **Worker** — `worker.py:32-66` opens its own session, re-reads and guards `status=='processing'`
   (idempotent re-dispatch); `:68-82` resolve file, missing → `failed`.
3. **Structure + OCR + raster** — `processing.py:102-135` detect, `:138-158` OCR fallback (<0.15 yield),
   `:161-192` 200-DPI PNG; page images persisted (`ingestion_agent.py:678-709`).
4. **Chunk + embed + index** — `chunking.py:358-394` windows (480/0.15), `:213-278` embedding reuse,
   `:518-521` validate batch, `:542-595` INSERT chunks (`CAST(:embedding AS vector)`, generated tsvector),
   `:599-609` document_inventory.
5. **Terminal state** — `worker.py:135-143` `indexed`; `:182-193` `failed` in a fresh transaction.
6. **Schema payoff** — migration `0003:34-39`: HNSW `vector_cosine_ops(m=16,ef_construction=64)` + GIN on
   tsvector. "This is where a semantic and a lexical query each get their own index."
7. **The honest gap** — `BackgroundTasks` isn't durable; a crash between `processing` and `indexed` strands
   the doc. Production: SQS/Celery + visibility-timeout requeue.

---

## Whiteboard script (draw in < 3 minutes)

```
[Next.js]  [Chainlit]          POST {message, session_id}
     \        /                        |
      v      v                         v
  +-------------------- FastAPI /api/v1/chat --------------------+
  | idempotency(UNIQUE) -> rate limit -> exact$ -> semantic$    |
  |   -> evidence gate -> HYBRID(vector<=> + tsv) -> RRF(k=60)  |
  |   -> rerank(cross-encoder top5) -> [gate2 numeric]          |
  |   -> generate([cite:n]) -> present(validate cites) ->       |
  |   -> filter(grounding/numeric/leak/PII) -> cache? -> audit  |
  +-------------------------------+-----------------------------+
                                  v
        PostgreSQL + pgvector (documents, chunks[embedding+tsv],
        caches, query_audit_log, agent_trace_log, gold_eval_*)
                                  ^
        Ingestion: upload -> validate/dedup -> bg task ->
        OCR/raster -> chunk(480) -> embed(1536) -> HNSW index
```
Say while drawing: "One datastore. Model writes prose + `[cite:n]`; my code builds Sources from the DB."

---

## "Show me the code" navigation

| Panel says | Open first | Symbol | One-liner |
| --- | --- | --- | --- |
| "Show me hybrid retrieval." | `app/retrieval/hybrid_search.py` | `hybrid_search:139` | vector ∪ lexical, fused by RRF |
| "Show me RRF." | `app/retrieval/hybrid_search.py` | `reciprocal_rank_fusion:126` | `Σ 1/(60+rank)`, ordering-only |
| "Show me reranking." | `app/retrieval/rerank.py` | `_local_rerank:46` | cross-encoder logits→sigmoid→top5 |
| "Show me how citations can't be invented." | `app/chat/response_presenter.py` | `present_answer:187` | markers validated; Sources from metadata |
| "Show me numeric safety." | `app/security/numeric_grounding.py` | `numeric_claims_supported:71` | numbers must match source verbatim |
| "Show me prompt-injection handling." | `app/security/guardrails.py` | `sanitize_tool_result:107`, `filter_output:121` | neutralize in, filter out |
| "Show me caching." | `app/cache/semantic.py` | `lookup_semantic_cache:31` | cosine≥0.92, model-scoped |
| "Show me idempotency." | `app/api/v1/chat.py` | `_claim_audit_row:482`, `_wait_for_duplicate:515` | UNIQUE claim + in-flight wait |
| "Show me the upload worker." | `app/worker.py` | `process_document:32` | status guard → ingest → `indexed`/`failed` |
| "Show me how you test all this." | `backend/app/tests/` | `test_rag_system_integration.py` | real pgvector, deterministic gen |
