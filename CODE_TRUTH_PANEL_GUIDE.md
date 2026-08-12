# Code-Truth Panel Guide

**What this codebase actually implements, function by function — and what it does not.**

Audited directly from source on branch `codex/rag-precision-evidence-reliability-correctives`.
Every claim below is anchored to a `file:line` you can open in front of the panel. Where the
repository's other markdown documents describe intent rather than behaviour, **this document
follows the code.**

Scope of the audit: 18,894 lines of Python under `backend/`, plus `chainlit_app/`,
`frontend/`, 18 Alembic migrations, `docker-compose.yaml`, and `.github/workflows/ci.yml`.

---

## Table of contents

1. [The 90-second opening statement](#1-the-90-second-opening-statement)
2. [Deterministic code vs LLM calls — the complete ledger](#2-deterministic-code-vs-llm-calls--the-complete-ledger)
3. [Are the "agents" actually agents?](#3-are-the-agents-actually-agents)
4. [Walkthrough A: PDF upload → indexed](#4-walkthrough-a-pdf-upload--indexed)
5. [Walkthrough B: question → cited answer](#5-walkthrough-b-question--cited-answer)
6. [Function inventory by module](#6-function-inventory-by-module)
7. [Database schema — 14 tables, 18 migrations](#7-database-schema--14-tables-18-migrations)
8. [Evidence map: feature → code → test](#8-evidence-map-feature--code--test)
9. [What this code does NOT do](#9-what-this-code-does-not-do)
10. [Trade-offs, deliberately made](#10-trade-offs-deliberately-made)
11. [AWS production deployment at scale](#11-aws-production-deployment-at-scale)
12. [Anticipated panel questions, answered from code](#12-anticipated-panel-questions-answered-from-code)

---

## 1. The 90-second opening statement

> It is a grounded RAG system over uploaded PDFs, built as a FastAPI backend on
> PostgreSQL with pgvector, plus two clients — a Next.js document manager and chat page,
> and a Chainlit chat surface.
>
> The architecture choice I would defend hardest is that **the answer path is mostly
> deterministic Python, and the language model is confined to one call in the middle of
> it.** Retrieval is deterministic: pgvector HNSW cosine search plus a Postgres full-text
> search, fused with Reciprocal Rank Fusion, then reranked by a local cross-encoder that
> runs in-process with no network call. The citation contract is deterministic: the model
> emits `[cite:N]` markers that index into blocks *the backend numbered*, and the reference
> list is built only from chunk metadata — if the model invents a source, page, or marker,
> it is dropped before the user sees it. The output filter is deterministic: lexical
> overlap, exact numeric matching, and PII checks against the cited source text.
>
> The model is genuinely responsible for one thing: turning retrieved passages into
> readable prose. Everything that determines *correctness* — what gets retrieved, what may
> be cited, what numbers may appear, whether the answer is shown at all — is code I can
> unit test, and it is unit tested: 260 backend tests plus a Playwright end-to-end suite,
> all run from a cold Docker build in CI.
>
> I would also tell you where it falls short before you find it, and I have a section on
> exactly that.

---

## 2. Deterministic code vs LLM calls — the complete ledger

### 2.1 Every outbound model call in the repository

This list is exhaustive. It was produced by grepping for every provider endpoint and SDK
call site across `backend/` and `gold_standard/`, excluding tests.

| # | Call site | Provider | When it fires | On failure |
|---|---|---|---|---|
| 1 | `generation/anthropic_client.py:51` | Anthropic Messages | **Once per uncached chat turn** — the answer | `repair_grounded_answer(payload, NO_ANSWER_ANSWER)`, ungrounded, never cached |
| 2 | `generation/gemini_client.py:43` (posts via `:98`) | Gemini `generateContent` | same | same |
| 3 | `generation/openai_client.py:35` (posts via `:94`) | OpenAI Chat Completions | same | same |
| 4 | `generation/anthropic_client.py:97` | Anthropic | Conversation summary, only when >2000 tokens have aged out of the 6-turn window (`chat/conversation.py:51`) | Truncated transcript, no crash |
| 5 | `generation/gemini_client.py:73` / `openai_client.py:67` | Gemini / OpenAI | same | same |
| 6 | `retrieval/expand_query.py:40` | Anthropic Messages **only** | Query expansion, gated on `rerank.top_relevance_score < 0.55` | `_fallback(query)` → search the original query |
| 7 | `agents/ingestion_agent.py:128` | Anthropic Messages + tools | Ingestion page planning | Deterministic per-page sweep |
| 8 | `agents/ingestion_agent.py:218` | Gemini function calling | same | same |
| 9 | `agents/ingestion_agent.py:307` | OpenAI tool calling | same | same |
| 10 | `documents/chunking.py:95` | OpenAI `/v1/embeddings` | Embedding chunks and queries | Raises — ingestion fails loudly |
| 11 | `documents/chunking.py:110` | Voyage `/v1/embeddings` | same | same |
| 12 | `documents/chunking.py:191` | Gemini `batchEmbedContents` | same | Retries 7× with backoff (`:819`) |
| 13 | `agents/judge_agent.py:64` / `:108` / `:136` | Anthropic / Gemini / OpenAI | Nightly grading + gold eval **only** — never on the user path | `DeterministicJudgeModelClient` keyword heuristic |

**A single user question therefore costs 1 model call in the normal case**, 2 if the
reranker was not confident, 3 if a conversation summary was also due, and **0** if the
evidence gate refused it, a cache hit served it, or no provider key is configured.

### 2.2 What is pure deterministic Python

Everything below runs with no network call and no model. This is the majority of the system.

| Concern | Where | What it is |
|---|---|---|
| PDF validation | `documents/routes.py:38` | Magic-byte `%PDF` check, size cap, page-count cap via pdfplumber, SHA-256 dedup |
| Structure detection | `documents/processing.py:102` | pdfplumber `find_tables()`, image/vector-object counting, text-yield ratio, heading heuristics |
| OCR | `documents/processing.py:138` | pdf2image + Tesseract, triggered by `text_yield_ratio < 0.15` |
| Chunk strategy | `documents/chunk_strategy.py:112` | Rule: any table → structure-aware; else ≥3 headings **and** ≥0.05/page → structure-aware; else fixed-size |
| Chunking | `documents/chunking.py:358` | Sliding whitespace-token windows, 480 tokens, 15% overlap, section-path prefix |
| Embedding reuse | `documents/chunking.py:213` | SHA-256 content-hash dedup within request and across the whole corpus, scoped by `embedding_model` |
| Chunk metadata | `documents/chunk_metadata.py:145` | Regex-derived `content_kind`, theme/entity/metric tags |
| Document inventory | `documents/document_inventory.py:99` | Regex-derived authors, orgs, headings, table/figure/reference counts, years |
| Query classification | `retrieval/query_analysis.py:282` | Keyword/regex intent classifier — **no model** |
| Evidence gate | `chat/evidence_gate.py:55`, `:62` | Refuse external-fact questions pre-retrieval; refuse numeric questions with digit-free evidence post-retrieval |
| Vector search | `retrieval/hybrid_search.py:24` | `embedding <=> vector` cosine, HNSW, `SET LOCAL hnsw.ef_search` |
| Lexical search | `retrieval/hybrid_search.py:77` | `ts_rank_cd` over the generated `content_tsv` column |
| Fusion | `retrieval/hybrid_search.py:126` | RRF, `1/(60+rank)` summed across both lists |
| Reranking | `retrieval/rerank.py:46` | Local `cross-encoder/ms-marco-MiniLM-L-6-v2`, in-process, sigmoid-bounded |
| Multi-doc coverage | `agents/retrieval_agent.py:350` | Guarantees each required document keeps at least one chunk after rerank |
| Context compaction | `retrieval/compaction.py:11` | Query-term-overlap sentence selection within a 120-token budget |
| Prompt assembly | `agents/orchestrator.py:85` | Builds `<context id=N source=… page=…>` blocks; pure function |
| Citation validation | `chat/response_presenter.py:187` | Validates/renumbers `[cite:N]`, renders superscripts, builds references from chunk rows only |
| Output filter | `security/guardrails.py:122` | Lexical grounding ≥ 0.15, exact numeric grounding, leak canaries, PII introduction |
| Numeric grounding | `security/numeric_grounding.py:71` | Unit-aware quantity extraction and exact match against source text |
| Caching | `cache/exact.py`, `cache/semantic.py` | SHA-256 exact key; pgvector cosine ≥ 0.92 semantic key |
| Idempotency | `api/v1/chat.py:125-133` | `session:turn_seq` key on a unique constraint; duplicate polls for the original |
| Rate limiting | `security/rate_limit.py:29` | Counts rows in `query_audit_log` per session and per IP |
| Auth | `security/auth.py` | Hand-rolled HS256 JWT, `hmac.compare_digest` |
| Cost | `core/cost.py:13` | Decimal arithmetic against `MODEL_PRICING_JSON` |
| Model routing | `core/model_router.py:114` | Picks the cheapest configured provider by blended cost — no model involved |
| Scheduling | `scheduling/cache_scheduler.py:48` | asyncio loops + `pg_try_advisory_lock` leader election |

---

## 3. Are the "agents" actually agents?

This is the question I expect, and the honest answer is nuanced. Four classes in
`backend/app/agents/` are named "agent." **Only one of them is a real LLM agent loop.**

| Class | Real agent? | What the code actually does |
|---|---|---|
| **`IngestionAgent`** `agents/ingestion_agent.py:426` | **Yes — a bounded tool-use loop** | Genuine agentic loop. It sends 3 tool schemas (`detect_structure`, `extract_text_ocr_fallback`, `flag_table_pages`, defined at `:85`) to Anthropic / Gemini / OpenAI and executes whatever the model calls, feeding results back as `tool_result` blocks (`:477-503`). The model decides *which pages* to assess and in what order. Bounded by `min(page_count + 2, 320)` iterations (`:79`). |
| **`RetrievalAgent`** `agents/retrieval_agent.py:31` | **No** | A fixed deterministic cascade. `run_retrieval_cascade` (`:78`) is: hybrid search → rerank → `if top_relevance_score >= 0.55: return` → else one expansion call → re-search → re-rank → return. No model chooses a tool. No model controls the loop. It is a function with an `if` statement on a float. |
| **`Orchestrator`** `agents/orchestrator.py:85` | **No** | `assemble_generation_payload` is a pure prompt builder. It calls retrieval, dedupes chunks, compacts them, and formats `<context>` blocks. No planning, no tool selection, no loop, no model call of its own. |
| **`JudgeAgent`** `agents/judge_agent.py:156` | **No** | One LLM call per criterion (`completeness`, `safety` — `:191`), returning a bare float. No tools, no loop, no state. This is *LLM-as-judge*, which is a legitimate pattern, but it is not an agent. |
| Generation | **No** | One stateless call per turn. No tool use — the system prompt at `orchestrator.py:16` even forbids the model from constructing references itself. |

### The one-line verdict for the panel

> **There is exactly one genuine agent loop in this system — the ingestion agent — and it
> is deliberately non-critical: every tool it can call also runs deterministically without
> it, and any failure falls straight through to a per-page sweep (`ingestion_agent.py:516`).
> The other three classes are deterministic orchestration that I named "agent." That naming
> reflects the assessment's agent-mesh framing rather than autonomy in the code, and I would
> rename `RetrievalAgent` to `RetrievalPipeline` in a real codebase.**

### Two supporting details worth having ready

**(a) The ingestion agent cannot damage extraction quality.** It only sequences tools.
`_dispatch_tool` (`:561`) rejects any tool name outside the allow-list (`:562`) and
validates `page_number` against the real page range (`:712`). After the loop, a sweep at
`:533-552` guarantees every table/figure page has a persisted image regardless of what the
model did or did not call. So the model's only influence is *how many turns it takes*.

**(b) In the currently configured environment, the retrieval path is 100% deterministic.**
`.env` has a real `GEMINI_API_KEY`; `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, and
`VOYAGE_API_KEY` are all `your-…` placeholders. `expand_query` (`retrieval/expand_query.py:66`)
defaults to `AnthropicExpansionClient` and there is no Gemini or OpenAI expansion client.
Its guard is `if not settings.anthropic_api_key` (`:29`) — but a placeholder string is
truthy, so it does not short-circuit; it issues a doomed request that 401s, and the
`except Exception` at `:75` falls back to the original query.

> This is a real defect I found in the audit and would fix in one line:
> `ingestion_agent.py:123` already solved exactly this problem with
> `if not _is_real_key(settings.anthropic_api_key)`, and `expand_query.py:29` was never
> updated to match. Net effect today: query expansion is a no-op that costs one wasted
> HTTP round-trip on low-confidence queries.

---

## 4. Walkthrough A: PDF upload → indexed

### Step 1 — `POST /api/v1/documents` (`documents/routes.py:38`)

All synchronous, at the edge, before anything is persisted:

1. `await file.read()` into memory; compare `len(bytes)` against `MAX_PDF_SIZE_MB` (65) → **413**.
2. **Magic-byte check**: `file_bytes[:4] != b"%PDF"` → **415**. Deliberately *not* trusting
   the filename extension or the client's `Content-Type`.
3. Open with pdfplumber to count pages; unparseable → **422**; over `MAX_PDF_PAGES` (700) → **413**.
4. `content_hash = sha256(file_bytes)` — the **document-level dedup key**.
5. Existing row with that hash and status `indexed`/`processing` → return it with
   `"deduplicated": true`. Status `failed` → delete and re-ingest.
6. `put_document_bytes` (`documents/storage.py:11`) writes to disk or S3 depending on
   `UPLOAD_STORAGE_BACKEND`.
7. Insert `documents` row with `status='processing'`, `metadata = {storage_backend, storage_ref}`.
8. `background_tasks.add_task(_process_document_background, id)` → **202 Accepted**.

The client polls `GET /api/v1/documents/{id}` (`:152`) until status flips. The Next.js
document page does exactly this (`frontend/src/app/documents/page.tsx`).

### Step 2 — the worker (`worker.py:32`)

Opens its **own** session (`async_session()`), separate from the request. Guards: document
exists, status is still `processing`, PDF file resolves on disk. Failures write
`status='failed'` plus `processing_error` / `processing_error_stage` into metadata, and on
an unhandled exception, `_mark_document_failed_in_new_transaction` (`:182`) opens a fresh
transaction so the failure marker survives the rollback.

### Step 3 — structure assessment (`IngestionAgent.run`, `ingestion_agent.py:443`)

Per page, `detect_page_structure` (`processing.py:102`) computes:

- `has_table` — `page.find_tables()` returned ≥1 bbox
- `has_figure` — any embedded image, **or** ≥8 `rect`/`curve`/`line` objects (`:364`)
- `text_yield_ratio` = `chars / (page_area / 1000)` (`:376`)
- `extraction_confidence` = `low_yield_needs_ocr` if ratio < 0.15, else `native_text`
- `heading_candidates` — lines ≤120 chars with ≥65% uppercase letters, or starting with a
  digit / "chapter" / "section" / "appendix" (`:389`)

Low-yield pages get Tesseract OCR. Table/figure pages get rasterized to PNG at 200 DPI and
recorded in `page_images`.

### Step 4 — strategy selection (`chunk_strategy.py:112`)

```
if table_count > 0            → STRUCTURE_AWARE   ("half a dose table is a wrong dose")
elif headings ≥ 3 and headings/page ≥ 0.05 → STRUCTURE_AWARE
else                          → FIXED_SIZE with flatten_for_fixed_size()
```

`flatten_for_fixed_size` (`:155`) strips `section_path` so the fixed-size path cannot
re-introduce invented hierarchy into the chunk text that retrieval reads. The decision and
its reason are written to `documents.metadata` **and** to `agent_trace_log`
(`chunking.py:509`).

### Step 5 — chunking (`chunking.py:358`)

Blocks → chunks. Headings set the active section; tables become one whole chunk each;
prose is split by `_sliding_token_windows` (`:739`) at `CHUNK_SIZE_TOKENS`=480 with
`overlap_tokens = int(480 × ratio)`, step = `size − overlap`. Each chunk is prefixed with
its section path, and the prefix's token cost is subtracted from the body budget (`:388`).
`content_hash = sha256(chunk_content)` — the **chunk-level dedup key**.

If chunking yields nothing, `_fallback_document_text` (`:795`) concatenates raw
`extract_text()` across all pages and chunks that.

### Step 6 — embedding with reuse (`chunking.py:213`)

The part I would highlight as a cost engineering decision:

1. `SELECT DISTINCT ON (content_hash) content_hash, embedding FROM chunks WHERE content_hash = ANY(...) AND embedding_model = :model` — reuse any vector already computed for **identical text by the same model**, across documents and across users.
2. Deduplicate *within* the request too (`:259`) — a running header repeated on 400 pages is embedded once.
3. Embed only what remains.
4. `validate_embedding_batch` (`:698`) fails fast if count or dimension does not match the fixed-width pgvector column.

Document-level SHA-256 stops the same *file* being ingested twice. This stops the same
*text* being paid for twice when it arrives as different bytes — a re-export, a boilerplate
appendix repeated across three guidelines.

### Step 7 — persist and finish

`DELETE FROM chunks WHERE document_id = …` then a parameterized INSERT per chunk with
embedding, model name, `content_kind`, three tag arrays, and the metadata JSONB
(`chunking.py:542`). Then `build_and_persist_inventory` upserts one `document_inventory`
row. Then `documents.status = 'indexed'` and commit.

`chunks.content_tsv` is a **generated column** — `to_tsvector('english', content)`,
`STORED` — so the lexical index is maintained by Postgres, never by application code.

---

## 5. Walkthrough B: question → cited answer

`POST /api/v1/chat` — `api/v1/chat.py:112`. In execution order:

**1. Auth (optional).** `ANONYMOUS_CHAT_ALLOWED=true` by default; otherwise `require_auth`
validates the HS256 bearer token (`security/auth.py:33`).

**2. Session.** `_ensure_session` (`:460`) inserts a new `chat_sessions` row or upserts the
supplied id with `ON CONFLICT DO NOTHING`.

**3. Idempotency key.** `_next_turn_seq` (`:471`) counts existing user messages;
`idempotency_key = f"{session_id}:{turn_seq}"`.

**4. Claim the audit row.** `INSERT INTO query_audit_log (…, idempotency_key, …) RETURNING id`,
then commit immediately (`:129-130`). The unique constraint is the concurrency primitive:
a duplicate submission raises `IntegrityError` and is routed to `_wait_for_duplicate`
(`:515`), which polls up to 40× at 250ms for the original's answer, **closing the DB
connection between polls** (`:528`) so N retries do not pin N idle connections. It returns
the original answer, re-raises a terminal failure (`:557`), or gives up with **202 +
`Retry-After`**.

**5. Input validation.** ≤4000 chars, no null bytes (`guardrails.py:100`). Rejection is
recorded as `cache_status='validation_rejected'`.

**6. Rate limit.** Counts rows in `query_audit_log` for this session (30/hr) and this IP
(100/hr) inside the window (`rate_limit.py:29`). `Retry-After` is computed from the oldest
row in the *breaching* window, not a flat value.

**7. Cache.** Exact first — SHA-256 of the lowercased, whitespace-collapsed,
punctuation-trimmed query (`cache/exact.py:31`). Then semantic — embed the query, take the
nearest `semantic_cache` row **filtered by `embedding_model`**, accept if cosine similarity
≥ 0.92 (`cache/semantic.py:31`). A hit rebuilds the reference list from the stored
`source_chunk_ids` (`chat.py:611`) because cached answers already carry their superscripts.

**8. Pre-retrieval evidence gate.** `analyze_query` (`query_analysis.py:282`) classifies the
question with pure regex/keyword rules. If the intent is `OUT_OF_SCOPE_CURRENT_FACT`,
`pre_retrieval_decision` (`evidence_gate.py:55`) refuses **before retrieval and before any
model call** — a "what is Chevron's stock price today" costs zero. The classifier is
deliberately conservative: `_is_external_fact` (`:409`) fires only on high-precision markers,
and weak time markers ("currently") only count when paired with an outside-the-corpus noun
("price", "version").

**9. Corpus check.** `_document_status_counts` (`:776`) distinguishes "no documents at all"
from "a document is still processing" — two different user-facing messages
(`response_presenter.py:40`, `:46`).

**10. Model routing decision, logged.** `resolve(Task.CHAT)` (`model_router.py:114`) picks
the cheapest configured provider by `blended_cost = 4×input + output` — weighted toward
input because RAG prompts are long and answers are short (`:54`). The choice, the reason,
and the cost rank are written to `agent_trace_log` against **this question's audit id**
(`chat.py:208`), so the whole chain replays from one key.

**11. Conversation context.** `load_conversation_context` (`conversation.py:23`) keeps the
last 6 turns verbatim; anything older than that totalling >2000 tokens triggers one
summarization call, persisted as a `system_summary` message.

**12. Retrieval** — `run_retrieval_cascade` (`retrieval_agent.py:78`):

- If the query named ≥2 documents, `_document_aware_cascade` (`:235`) runs hybrid search
  **per document** with quota `max(2, 20/n)`, merges, reranks to
  `max(5, 2n)`, then `preserve_required_document_coverage` (`:350`) re-injects a chunk from
  any required document the cross-encoder dropped. Without that, a chunk-heavy document
  monopolizes the top-N and a comparison question sees only one side.
- Otherwise: `hybrid_search` (`hybrid_search.py:141`) →
  - `vector_search` (`:24`): `SET LOCAL hnsw.ef_search = 40`, then
    `ORDER BY c.embedding <=> CAST(:q AS vector) LIMIT 20`, joined to `documents` and
    filtered to `status='indexed'`.
  - `lexical_search` (`:77`): `ts_rank_cd(content_tsv, plainto_tsquery('english', :q))`,
    top 20.
  - `reciprocal_rank_fusion` (`:126`): `score[id] += 1/(60 + rank)` over both lists.
    **RRF is ordering only, never confidence** — the docstring on `HybridSearchResult`
    (`retrieval/models.py:30`) states this explicitly, and the bound is `2/(k+1)`.
  - `rerank` (`rerank.py:30`): the local cross-encoder scores every `(query, chunk)` pair,
    `_sigmoid` maps logits to (0,1), top 5 survive. `top_relevance_score` is the **only**
    number in the system treated as retrieval confidence.
  - If that score < 0.55 → one expansion call → up to 3 subqueries → re-search → merge
    (`:326`, keeping the best fused score per chunk) → re-rank. Iteration-bounded at 3
    (`settings.retrieval_agent_max_iterations`); any exception returns the deterministic
    first-pass result with `fallback_used=True`.
- `_build_result` (`:428`) attaches page-image metadata for each final chunk.

The reranker's confidence is then persisted as a `score` row in `agent_trace_log`
(`chat.py:257`) — this is what makes "why was this answer weak?" answerable after the fact.

**13. Post-retrieval evidence gate.** `post_retrieval_decision` (`evidence_gate.py:62`):
a `NUMERIC_FACT` question whose retrieved chunks contain **no digit at all** is refused
before spending a generation call. Narrow on purpose — a false refusal is worse than a
missed one, so structural "how many tables" questions are excluded.

**14. Prompt assembly** — `assemble_generation_payload` (`orchestrator.py:85`):

- Dedupe chunks — **load-bearing**, because `source_chunks[n-1]` must be the block the model
  cites as `[cite:n]` (`:108`).
- `complete_evidence_chunks` appends extra citable chunks for certain query shapes (see §9).
- Per chunk: `compact_chunk` (`compaction.py:11`) selects query-overlapping sentences
  within 120 tokens, then wraps in
  `<context id="N" source="file.pdf" page="5">…</context>` with the text passed through
  `sanitize_tool_result` (`guardrails.py:107`), which neutralizes `</context>`, `System:`,
  `Assistant:`, and "ignore previous instructions" so a PDF cannot inject instructions.
- System prompt (`orchestrator.py:16`) with an Anthropic `cache_control` breakpoint when
  `PROMPT_CACHING_ENABLED`. It instructs: cite every factual sentence, use only supplied
  block ids, never state a number not present verbatim, **never build a reference list**,
  and refuse with one exact sentence when the context is off-topic.
- Page images are attached only for multimodal-capable models (`:151`).

**15. Generation.** One call. Any exception → `_finalize_no_answer` with reason
`provider_unavailable`, **never cached** (`chat.py:293`).

**16. Presentation** — `_present` (`chat.py:376`) → `present_answer`
(`response_presenter.py:187`):

1. Move marker runs that sit before punctuation to after it (`:194`) — done first so later
   sentence splitting is reliable.
2. `strip_leading_source_prefix` (`:246`) removes "guidance.pdf:", "Based on X,",
   "According to the document," — up to 3 layered openings — so the answer starts with the
   answer.
3. `_strip_internal_details` (`:364`) deletes whole sentences mentioning chunk ids,
   reranker, HNSW, pgvector, RRF. Whole sentences, because deleting tokens leaves
   "This answer is based on and".
4. `_collapse_repeated_sentences` (`:376`) removes verbatim repeated caveats.
5. `is_no_answer` (`:258`) matches 12 phrasings of "I could not find" → canonical message.
6. **Validate every marker against backend candidates.** Unknown ids go to `dropped_markers`
   and are removed. Surviving ids are renumbered densely so the visible list has no gaps.
7. Render as Unicode superscripts; build reference lines **only** from
   `document_title, section_path, p. N` off the chunk rows (`:138`).

**17. Output filter** — `filter_output` (`guardrails.py:122`), three deterministic checks:

- **Lexical grounding** (`:172`): best sentence must share ≥15% of its terms with the cited
  source text.
- **Numeric grounding** (`numeric_grounding.py:71`): every unit-bearing quantity in the
  answer (`5 ml`, `2.5 kg`, `70%`, `9 tablets`) must match a quantity in the source with
  **canonical unit and exact value** (`tol=0.0`). This is the clinical-safety check.
- **Leak canaries and PII** (`:189`, `:200`): system-prompt fragments; and any email / SSN /
  phone pattern in the answer that is *not* in the source text.

Failure → `SAFE_FALLBACK_MESSAGE`, `status='filtered'`, citations dropped, `grounded=False`.

**18. Final gate.** `REQUIRE_SENTENCE_CITATIONS=true`: an answer that survived the filters
but has **no surviving citation** is converted to the no-answer (`chat.py:397`). A factual
claim with nothing to cite is not shown.

**19. Cache write.** Only if `filter_status == 'passed'` **and** `citations` is non-empty
(`chat.py:320`). Refusals, filtered answers, and provider failures are never cached.

**20. Persist and audit.** User + assistant messages into `chat_messages`; `_finalize_audit`
(`:768`) writes cache status, chunk ids, retrieval mode, model, grounded flag, filter status
and reason, latency, tokens, and `compute_cost(...)`.

---

## 6. Function inventory by module

Use this as a lookup table when asked "where does X live?"

### `api/v1/chat.py`
`chat` (endpoint) · `_present` · `_citation_model` · `_resolve_required_documents` ·
`_generation_client` · `_embedding_client` · `_lookup_cache` · `_ensure_session` ·
`_next_turn_seq` · `_claim_audit_row` · `_wait_for_duplicate` · `_terminal_failure_status` ·
`_raise_terminal_failure` · `_completed_response_for_key` · `_finalize_cached_hit` ·
`_finalize_no_retrieval` · `_finalize_no_answer` · `_insert_turn_messages` ·
`_finalize_audit` · `_document_status_counts` · `_latest_assistant_answer` ·
`_citations_for_chunk_ids` · `_inject_conversation_context` · `_latency`

### `documents/routes.py`
`upload_document` · `get_document_status` · `list_documents` · `delete_document` ·
`_process_document_background` · `get_max_pdf_size_mb` · `get_max_pdf_pages` ·
`get_upload_storage_backend`

### `documents/processing.py`
`detect_page_structure` · `extract_text_ocr_fallback` · `rasterize_page_to_local_storage` ·
`process_document_structure` · `process_next_processing_document` ·
`process_processing_documents` · `resolve_document_pdf_path` · `get_upload_dir` ·
`get_page_image_dir` · `get_page_image_dpi` · `get_ocr_text_yield_threshold` ·
`_extract_text` · `_find_table_bboxes` · `_detect_figure_like_content` ·
`_calculate_text_yield_ratio` · `_extract_heading_candidates`

### `documents/chunking.py`
`HostedEmbeddingClient` · `GeminiEmbeddingClient` · `DeterministicEmbeddingClient` ·
`get_embedding_client` · `embedding_key_name` · `chunk_structured_blocks` ·
`extract_structured_blocks_from_pdf` · `structured_blocks_from_page_assessments` ·
`prepare_and_persist_document_chunks` · `validate_embedding_batch` · `count_tokens` ·
`_embed_with_reuse` · `_sliding_token_windows` · `_extract_tables` · `_table_to_markdown` ·
`_looks_like_heading` · `_fallback_document_text` · `_hash_embedding` ·
`_gemini_post_with_retry` · `_l2_normalize` · `_is_real_key`

### `documents/chunk_strategy.py`
`profile_blocks` · `select_strategy` · `flatten_for_fixed_size` · `StructureProfile` · `ChunkPlan`

### `documents/chunk_metadata.py`
`classify_content_kind` · `extract_entity_tags` · `extract_theme_tags` ·
`extract_metric_tags` · `build_enriched_retrieval_text` · `build_chunk_metadata` ·
`infer_document_type`

### `documents/document_inventory.py`
`build_and_persist_inventory` · `extract_inventory` · `_count_tables` · `_count_figures` ·
`_count_references` · `_extract_authors` · `_collect_numeric_facts`

### `documents/storage.py`
`put_document_bytes` · `put_page_image_bytes` · `delete_document_ref` · `_s3_client` · `_parse_s3_ref`

### `agents/ingestion_agent.py`
`IngestionAgent.run` · `IngestionAgent._dispatch_tool` · `IngestionAgent._fallback_assess_page` ·
`calculate_max_iterations` · `ingestion_tool_schemas` · `default_ingestion_client` ·
`AnthropicMessagesClient` · `GeminiIngestionClient` · `OpenAIIngestionClient` ·
`_detect_structure_tool` · `_extract_text_ocr_fallback_tool` · `_flag_table_pages_tool` ·
`_persist_page_image` · `_tool_page_number` · `_missing_pages`

### `agents/retrieval_agent.py`
`RetrievalAgent.run` · `run_retrieval_cascade` · `_document_aware_cascade` ·
`merge_candidates_preserving_best_score` · `preserve_required_document_coverage` ·
`_hybrid_then_rerank` · `_build_result`

### `agents/orchestrator.py`
`assemble_generation_payload` · `consult_retrieval_agent` · `model_supports_multimodal` ·
`_unique_chunks` · `_context_block` · `_image_block` · `_escape_attr` · `STABLE_SYSTEM_PREFIX`

### `agents/tracing.py`
`traced` (decorator) · `record_decision` · `_write_trace_row` · `_redact`

### `agents/judge_agent.py`
`JudgeAgent.score_criterion` · `.qualitative_scores` · `.score_response` ·
`DeterministicJudgeModelClient` · `AnthropicJudgeModelClient` · `GeminiJudgeModelClient` ·
`OpenAIJudgeModelClient` · `_default_client` · `_judge_prompt`

### `retrieval/`
`hybrid_search.py`: `vector_search` · `lexical_search` · `reciprocal_rank_fusion` · `hybrid_search`
`rerank.py`: `rerank` · `_local_rerank` · `get_local_reranker` · `_sigmoid`
`expand_query.py`: `expand_query` · `parse_expansion_response` · `AnthropicExpansionClient`
`query_analysis.py`: `analyze_query` · `resolve_document_ids` · `_classify_intent` ·
`_detect_aliases` · `_detect_entities` · `_looks_numeric` · `_is_external_fact`
`evidence_completion.py`: `complete_evidence_chunks` · `_specs_for_query` · `_fetch_spec`
`compaction.py`: `compact_chunk`
`fetch_page_image.py`: `fetch_page_image`
`models.py`: `RetrievalCandidate` · `HybridSearchResult` · `RerankResult` ·
`QueryExpansionResult` · `PageImageResult` · `RetrievalAgentResult`

### `chat/`
`conversation.py`: `load_conversation_context`
`evidence_gate.py`: `pre_retrieval_decision` · `post_retrieval_decision` · `_any_numeric_evidence`
`response_presenter.py`: `build_citation_candidates` · `present_answer` ·
`strip_leading_source_prefix` · `is_no_answer` · `document_display_title` ·
`citation_snippet` · `_render_marker_run` · `_split_sentences` · `_strip_internal_details` ·
`_collapse_repeated_sentences`

### `generation/`
`client.py`: `get_generation_client` · `routed_model` · `build_client` ·
`generation_key_name` · `DeterministicGenerationClient` · `_compose_grounded_answer` · `_best_sentence`
`anthropic_client.py` / `gemini_client.py` / `openai_client.py`: `generate` · `summarize` (+ transport helpers)
`grounded_repair.py`: `repair_grounded_answer` · `_should_repair` · `_repair_for_query` (+ 8 per-question builders)
`result.py`: `GenerationResult` · `GenerationClient` protocol

### `security/`
`guardrails.py`: `InputValidationMiddleware` · `UnhandledErrorMiddleware` ·
`SecurityHeadersMiddleware` · `validate_chat_message_for_audit` · `sanitize_tool_result` ·
`filter_output` · `deterministic_grounding_check` · `lexical_grounding_passes` · `_introduced_pii`
`numeric_grounding.py`: `extract_quantities` · `numeric_claims_supported` · `_canon_unit` · `_same_quantity`
`rate_limit.py`: `get_client_ip` · `enforce_chat_rate_limit` · `_retry_after_for_session` · `_retry_after_for_ip`
`auth.py`: `issue_session_token` · `require_auth` · `verify_session_token`

### `core/`, `cache/`, `scheduling/`
`model_router.py`: `resolve` · `resolve_embedding` · `is_real_key` · `configured_providers` · `current_status`
`cost.py`: `compute_cost` · `errors.py`: `AppError` hierarchy + `app_error_handler`
`cache/exact.py`: `normalize_query` · `query_hash` · `lookup_exact_cache` · `write_exact_cache`
`cache/semantic.py`: `embed_cache_query` · `lookup_semantic_cache` · `write_semantic_cache`
`cache/hygiene.py`: `cache_hygiene_job` · `cache/service.py`: `answer_with_cache`
`scheduling/cache_scheduler.py`: `start_schedulers` · `stop_schedulers` · `_seconds_until_next_run`
`scheduling/singleton.py`: `lock_id_for_job` · `run_singleton`
`scheduling/grading.py`: `nightly_grading_job` · `config_drift_check_job`
`scheduling/anomaly.py`: `anomaly_detection_job`

---

## 7. Database schema — 14 tables, 18 migrations

Postgres 16 with `pgvector` and `pgcrypto` (migration `0001`). Canonical model definitions:
`backend/app/models.py`.

### `documents`
| Column | Type | Notes |
|---|---|---|
| `id` | UUID PK | `gen_random_uuid()` |
| `filename` | TEXT NOT NULL | |
| `content_hash` | CHAR(64) **UNIQUE** | SHA-256 of file bytes — the dedup key |
| `status` | TEXT NOT NULL | `processing` \| `indexed` \| `failed` |
| `page_count` | INT | |
| `uploaded_at` | TIMESTAMPTZ NOT NULL | |
| `metadata` | JSONB | storage ref, structure detection, chunk strategy + reason, embedding model, chunk count, errors |

### `chunks` — the retrieval table
| Column | Type | Notes |
|---|---|---|
| `id` | UUID PK | |
| `document_id` | UUID FK → documents **ON DELETE CASCADE** | |
| `chunk_index` | INT NOT NULL | |
| `content` | TEXT NOT NULL | **Never modified** — citations resolve to truthful source text |
| `content_tsv` | TSVECTOR **GENERATED STORED** | `to_tsvector('english', content)` |
| `content_hash` | CHAR(64) NOT NULL | Embedding-reuse key |
| `section_path`, `page_number`, `token_count` | TEXT / INT / INT | Citation metadata |
| `embedding` | **VECTOR(1536)** | Fixed width — see §10 |
| `embedding_model` | TEXT NOT NULL, **no default** | Prevents cross-model vector comparison |
| `metadata` | JSONB NOT NULL | migration 0017 |
| `theme_tags`, `entity_tags`, `metric_tags` | TEXT[] NOT NULL | migration 0017 |
| `content_kind` | TEXT | `prose`\|`table`\|`bibliography`\|`author_block`\|`sparse_visual_page`\|`placeholder_text` |

Indexes: `chunks_embedding_hnsw_idx` (HNSW, `vector_cosine_ops`) · `chunks_tsv_idx` (GIN) ·
`chunks_document_id_idx` · four GIN indexes on metadata + the three tag arrays ·
partial btree on `content_kind`.

### `page_images`
`document_id` FK CASCADE, `page_number`, `storage_ref`, `has_table`, `has_figure`.
**UNIQUE (document_id, page_number)**.

### `document_inventory` (migration 0018)
One row per document: `title`, `document_type`, `page_count`, `authors[]`, `author_count`,
`organizations[]`, `section_headings[]`, `table_count`, `figure_count`, `reference_count`,
`dates[]`, `numeric_facts` JSONB (GIN indexed). `document_id` is **UNIQUE**.

### `chat_sessions` / `chat_messages`
`chat_messages.role` ∈ `user` \| `assistant` \| `system_summary`;
`source_chunk_ids UUID[]`; index on `(session_id, created_at)`.

### `exact_cache`
`query_hash CHAR(64) PK` · `answer` · `source_doc_ids UUID[]` ·
`source_chunk_ids UUID[] NOT NULL` (migration 0014, so the reference list is rebuildable on
a hit) · `expires_at` (24h TTL).

### `semantic_cache`
`query_embedding VECTOR(1536)` + HNSW cosine index · `embedding_model TEXT NOT NULL`
**with the default explicitly dropped in migration 0016** · `representative_query` ·
`answer` · `source_doc_ids[]` · `source_chunk_ids[]` · `hit_count` · `last_used_at` (LRU).

> Migration 0016 is worth explaining unprompted. The column originally shipped with
> `DEFAULT 'text-embedding-3-small'`. Any INSERT that omitted it silently labelled its
> vectors as OpenAI's model — so on a Gemini deployment, Gemini vectors were filed under an
> OpenAI label and the next lookup happily compared across two unrelated embedding spaces.
> No error, no log, just occasional wrong answers served from cache. Dropping the default
> converts a silent mislabel into a NOT NULL violation.

### `query_audit_log` — one row per question
`session_id` FK · `idempotency_key TEXT UNIQUE` · `query` · `cache_status`
(`miss`\|`exact_hit`\|`semantic_hit`\|`no_answer`\|`rate_limited`\|`validation_rejected`) ·
`retrieved_chunk_ids UUID[]` · `reranked` · `retrieval_mode` · `generation_model` ·
`grounded` · `client_ip INET` · `input_validation_status` · `output_filter_status` ·
`output_filter_reason` · `latency_ms` · `token_input` · `token_output` ·
`cost_usd NUMERIC(10,6)`.
Indexes: partial unique on `idempotency_key`, `(session_id, created_at DESC)`,
partial `(client_ip, created_at DESC)` — the last one is what makes IP rate limiting cheap.

### `agent_trace_log` — one row per tool call or decision
`agent_name` · `agent_id` (0015) · `tool_name` · `event_type` ∈ `tool_call`\|`decision`\|`score` (0015) ·
`input`/`output` JSONB · `score` DOUBLE PRECISION (0015) · `session_id` · `query_audit_log_id` ·
`document_id` · `duration_ms` · `error`.
Partial indexes on `(query_audit_log_id, created_at)` and `(session_id, created_at)` — the
hot query is "replay everything that happened for this one question, in order."

### `response_grade`, `anomaly_flag`, `gold_eval_run`, `gold_eval_result`
Retrospective grading (`query_audit_log_id` UNIQUE, grounding + judge score + judge
metadata + `grounding_detail` JSONB); z-score anomaly flags with a
`CHECK (hour_of_day BETWEEN 0 AND 23)`; and the gold-eval run/result pair keyed by
`(corpus_version, rubric_version, judge_model, judge_temperature)` so scores from
incompatible configurations are never compared.

### Migration history
`0001` extensions · `0002-0005` documents/chunks/page_images/chat · `0006-0007` caches ·
`0008-0009` audit + trace · `0010-0011` grading + anomaly · `0012` client IP ·
`0013` gold eval + judge metadata + scheduler indexes · `0014` cache chunk ids ·
`0015` trace decisions/scores · `0016` semantic-cache default drop · `0017` chunk metadata ·
`0018` document inventory. **CI proves `alembic downgrade base` then `upgrade head` works**
(`.github/workflows/ci.yml`, "Migrations are reversible").

---

## 8. Evidence map: feature → code → test

260 backend tests across 40 files, plus a Chainlit unittest job that runs with **zero
dependencies installed** (proving the stubbing is real), plus Playwright e2e against the
full stack.

| Feature | Code | Test |
|---|---|---|
| Upload validation, dedup, delete | `documents/routes.py` | `test_documents.py`, `test_upload_config.py` |
| Structure detection, OCR, rasterization | `documents/processing.py` | `test_rasterization.py` |
| Chunking windows, overlap, tables | `documents/chunking.py` | `test_chunking.py` |
| Strategy selection | `documents/chunk_strategy.py` | `test_chunk_strategy.py` |
| Chunk metadata heuristics | `documents/chunk_metadata.py` | `test_chunk_metadata.py` |
| Inventory extraction | `documents/document_inventory.py` | `test_document_inventory.py` |
| Embedding reuse / dedup | `chunking.py:213` | `test_embedding_reuse.py` |
| Ingestion agent loop + fallback | `agents/ingestion_agent.py` | `test_ingestion_agent.py`, `test_ingestion_routing.py` |
| Vector/lexical/RRF | `retrieval/hybrid_search.py` | `test_retrieval.py` |
| Reranking | `retrieval/rerank.py` | `test_rerank.py` |
| Retrieval cascade + coverage | `agents/retrieval_agent.py` | `test_retrieval_agent.py` |
| Prompt assembly | `agents/orchestrator.py` | `test_orchestrator.py` |
| Query classification | `retrieval/query_analysis.py` | `test_query_analysis.py` |
| Evidence gate | `chat/evidence_gate.py` | `test_evidence_gate.py` |
| Citation presenter | `chat/response_presenter.py` | `test_response_presenter.py` |
| Guardrails, filters, PII | `security/guardrails.py` | `test_guardrails.py` |
| Numeric grounding | `security/numeric_grounding.py` | `test_numeric_grounding.py` |
| Caches + hygiene | `cache/` | `test_cache.py` |
| Chat endpoint, idempotency | `api/v1/chat.py` | `test_chat.py` (643 lines) |
| Auth | `security/auth.py` | `test_auth.py` |
| Rate limiting + indexes | `security/rate_limit.py` | `test_rate_limit.py`, `test_rate_limit_indexes.py` |
| Model routing | `core/model_router.py` | `test_model_router.py` |
| Cost | `core/cost.py` | `test_cost.py` |
| Provider clients | `generation/*` | `test_generation_provider.py`, `test_gemini_retry.py` |
| Audit trail | `agents/tracing.py` | `test_audit_trail.py` |
| Judge reproducibility | `agents/judge_agent.py` | `test_judge_reproducibility.py` |
| Schema + migrations | `alembic/versions/` | `test_migrations.py`, `test_schema_constraints.py` |
| Scheduler leader election | `scheduling/singleton.py` | `test_scheduler_singleton.py` |
| Full RAG path | end to end | `test_rag_system_integration.py` (711 lines) |

CI (`.github/workflows/ci.yml`) runs four jobs behind a `verified` gate: frontend
(typecheck + tests + production build), chainlit, backend (**`--no-cache` image build**,
migrations applied by the entrypoint, full pytest, reversible-migration check, plus an
explicit assertion that the reranker weights are **baked into the image** and not downloaded
at runtime), and e2e (cold full-stack build + Playwright on both chat surfaces).

---

## 9. What this code does NOT do

**This is the section to volunteer, not defend.** Every item is something a panelist reading
the code will find in a few minutes.

### 9.1 `generation/grounded_repair.py` contains hard-coded answers to benchmark questions

`repair_grounded_answer` (`:32`) runs on **every** generation path — Anthropic (`:75`),
Gemini (`gemini_client.py:63`), OpenAI (`openai_client.py:57`), and the deterministic
fallback (`client.py:117`). `_should_repair` (`:43`) dispatches on literal substrings of the
user's question, and `_repair_for_query` (`:67`) returns **pre-written prose containing
pre-written numbers**:

```python
if "chevron" in q and "layoutparser" in q and "quantitative" in q:
    return not all(term in a for term in ("2.5", "70%", "2020", "9", "ap"))
...
"Table 2 lists 9 operations: pad, scale, shift, is_in, intersect, union, "
f"relative_to, condition_on, and crop_image.{_cite(table_two)}{operation_cite}"
```

**What to say:** *"That is benchmark fitting, and I would not ship it. It was added under
stress-test remediation pressure to lift specific failing synthesis questions. It does route
through `_find` so it only emits a citation when the matching chunk is actually in the
retrieved set — so it cannot cite a document that was not retrieved — but the prose and the
numbers are authored, not derived. It generalizes to zero questions outside the test bank,
and it means the synthesis scores overstate real capability. The correct fix is what the
repair was masking: better table-aware chunking so a split table row is retrievable whole,
and a synthesis prompt that tolerates partial evidence. I would delete the module and take
the score hit."*

### 9.2 `retrieval/evidence_completion.py` hard-codes chunk indexes for the test corpus

`_specs_for_query` (`:118`) maps query substrings to literal page numbers and chunk-index
ranges of the three test PDFs:

```python
EvidenceSpec("%layout%", 5, 147, 157, limit=11)
EvidenceSpec("%chevron%", 1, 1, 8, limit=8)
```

**What to say:** *"Same category as the previous one, and the same fix. The generalizable
version of this idea is legitimate — page-local evidence expansion, fetching neighbouring
chunks on the same page when the top result is a table fragment. That would be
`WHERE document_id = ? AND page_number = ? AND chunk_index BETWEEN top ± n`, driven by the
retrieved chunk rather than by the query string. That is a small refactor; the hard-coding
is not."*

### 9.3 Corpus vocabulary is hard-coded in two places

`query_analysis.py:74` and `chunk_metadata.py:20` both hard-code
`LayoutParser / PubLayNet / Detectron2 / Chevron / Lorem Ipsum`, and `_THEME_KEYWORDS`
(`chunk_metadata.py:29`) hard-codes six themes. `infer_document_type` (`:191`) infers type
from filename substrings.

**What to say:** *"These are honest heuristics for a fixed assessment corpus, and the
docstrings say so — but on a real corpus they contribute nothing. In production, entity and
theme tags come from an NER pass or a cheap classification call at ingestion, and document
type from PDF metadata plus a first-page classification, not from the filename."*

### 9.4 Migration 0017's chunk metadata is written but never read

`theme_tags`, `entity_tags`, `metric_tags`, `content_kind`, and the `metadata` JSONB are
populated on every chunk and backed by five GIN indexes — and **nothing in `retrieval/`,
`api/`, `agents/`, or `chat/` reads them.** `build_enriched_retrieval_text` produces a
metadata-prefixed string that is stored in the JSONB but is **not** what gets embedded;
embeddings stay keyed on raw content.

**What to say:** *"This is half a feature. The schema, the extraction, the indexes, and the
tests are all there; the query-side filter is not. The intended use is metadata pre-filtering
— a table question restricted to `content_kind='table'`, a numeric question to chunks with
non-empty `metric_tags` — which is a `WHERE` clause on an already-indexed column in
`vector_search`. I stopped at the write side. I know exactly what the read side is, and it is
roughly 20 lines."*

### 9.5 Migration 0018's `document_inventory` is written but never read

`QueryIntent.DOCUMENT_INVENTORY` is classified (`query_analysis.py:441`) and consumed by
nothing. `chat.py` only branches on `is_multi_document` and `ALL_DOCUMENTS`.

**What to say:** *"Same shape of gap. 'How many authors does this paper have' is a
`SELECT author_count FROM document_inventory` — deterministic, exact, no model, no retrieval.
The table is populated and indexed. The branch that would use it does not exist."*

### 9.6 Application wiring is incomplete

`main.py:25` sets only `app.state.generation_client`. `chat.py:236-241` reads
`retrieval_agent`, `reranker`, `embedding_client`, and `expansion_model_client` via
`getattr(..., None)` — all always `None`. Consequences: a new `RetrievalAgent` and a new
embedding client are constructed **per request**, and the cross-encoder is loaded through a
module-level lazy singleton (`rerank.py:25`) rather than at startup.

**What to say:** *"The dependency-injection seams exist and the tests use them; the lifespan
just never populates them. It is cheap — the objects are thin and the model is a process
singleton — but it should be wired at startup so the first request after a deploy is not the
one that pays to load the cross-encoder."*

### 9.7 Measured quality: 48/100

`stress-test-results/rag_stress_20260716T072020Z.md`, 100 questions:

| Category | Count | Passed | Avg score |
|---|---:|---:|---:|
| Out-of-Scope / No Answer | 25 | 23 | **92.0** |
| Numerical Citation | 30 | 16 | 72.6 |
| Synthesis | 20 | 6 | 51.0 |
| Semantic Inference | 25 | 3 | **49.8** |
| **Overall** | 100 | 48 | 67.5 |

**What to say:** *"The shape of that result is the honest summary of the system. It is very
good at knowing what it does not know — 92 on out-of-scope, which is the evidence gate and
the grounding filters doing their job — and it is weak at inference, at 49.8. That is the
correct trade for clinical content, where a confident wrong answer is the worst outcome, but
it is still a weakness and I would not present 48/100 as a good score. The inference gap is a
retrieval-quality problem: single-vector chunk retrieval with a small cross-encoder does not
surface the passages needed to reason across sections. The fix is metadata pre-filtering
(§9.4), page-local evidence expansion (§9.2), and a larger reranker — not prompt work."*

### 9.8 Other honest gaps

- **`BackgroundTasks`, not a real queue.** `routes.py:133` — ingestion runs in the web
  process. A container restart mid-ingestion leaves a document stuck in `processing` with
  no retry. There is a `process_next_processing_document` reconciler (`processing.py:318`)
  but nothing schedules it.
- **Query expansion is effectively disabled** in the current config (§3b), and only ever
  had an Anthropic client.
- **No streaming.** `/chat` is a single blocking JSON response; the presenter and the
  citation validator both need the complete answer before they can run.
- **No per-user isolation.** The corpus is global — any session can retrieve any uploaded
  document. `chat_sessions.user_ref` exists and is unused. This is fine for an assessment
  and unacceptable for health data.
- **`get_client_ip` trusts `X-Forwarded-For`** unconditionally (`rate_limit.py:15`), so IP
  rate limiting is spoofable until a trusted-proxy list is added. The docstring flags this.
- **The judge is not pinned in practice.** Policy is Anthropic Opus (`settings.py:101`); the
  local `.env` sets `JUDGE_MODEL=gemini-3.1-flash-lite`. `_default_client` (`judge_agent.py:225`)
  logs loudly when the judge is not the pinned provider, and run metadata records the actual
  judge — so no Gemini-judged score is ever mistaken for an Opus-judged one — but current
  local gold scores are not comparable to the intended baseline.
- **Scheduler cron parser is minimal** (`cache_scheduler.py:95`) — supports `M * * * *` and
  `M H * * *` only, falling back to a fixed interval otherwise.
- **Numeric grounding is unit-list bound.** `numeric_grounding.py:9` enumerates clinical
  units; a quantity in an unlisted unit is not extracted and therefore not checked.
- **PII detection is regex-only** — three patterns, US-centric.

---

## 10. Trade-offs, deliberately made

**Postgres as the entire data plane.** Vector store (pgvector), lexical search (tsvector),
response cache, semantic cache, job queue signal, rate limiter, audit log, and scheduler
leader election are all one database.
*Why:* one backup, one failover, one consistency model, and a retrieval result plus its
audit row commit in one transaction. A separate vector DB would add a second system that can
disagree with Postgres about which documents exist, and a cross-store consistency problem
nobody wants at 3am.
*Cost:* pgvector HNSW is slower than a dedicated ANN engine past ~10M vectors, and vector
search competes with OLTP for the same buffer pool.
*When I'd change it:* past a few million chunks, or when p99 retrieval latency becomes the
budget, move vectors to OpenSearch/Pinecone and keep Postgres authoritative for metadata.

**RRF instead of score normalization.** `hybrid_search.py:126`. Cosine distance and
`ts_rank_cd` are not on comparable scales, and normalizing them requires corpus-dependent
calibration that drifts as documents are added. RRF only needs rank order. The deliberate
consequence — documented on `HybridSearchResult` (`retrieval/models.py:30`) — is that the
fused score is bounded by `2/(k+1)` and is **useless as a confidence signal**, which is
precisely why a separate cross-encoder owns confidence.

**Local cross-encoder instead of a hosted reranker.** `ms-marco-MiniLM-L-6-v2`, in-process,
CPU torch, weights baked into the image (CI asserts `HF_HUB_OFFLINE=1` and that the model
loads). No per-query network hop, no per-query cost, works offline. Cost: ~2.7GB image, CPU
inference latency, and a weaker model than Cohere Rerank.

**Cost-ranked model router.** `core/model_router.py:66` splits work into `CHAT` (quality is
the product) and `FAST` (summaries, expansion, ingestion planning, grading — mechanical), and
picks the cheapest configured provider per task by `4×input + output`. Adding a provider is
one row plus a client behind the existing protocol; no call site changes.

**Honest degradation over silent degradation.** With no provider keys, embeddings become
`_hash_embedding` (`chunking.py:807`) — semantic search is meaningless and only the lexical
half works — and generation becomes `DeterministicGenerationClient` (`client.py:105`), which
quotes the best query-overlapping context sentence and cites it. Rather than serve that
quietly, `/chat` returns `model_status` with a plain-language notice
(`model_router.py:159-175`) that both UIs render above the answer
(`chainlit_app/app/chat.py:98`, `frontend/src/app/page.tsx`). `_best_sentence`
(`client.py:148`) additionally requires ≥2 overlapping content words, because one shared
generic word is not relevance — otherwise an off-corpus question gets a confident,
correctly-cited answer about something else.

**Idempotency via a unique constraint, not a lock.** `session:turn_seq` on
`query_audit_log.idempotency_key`. The database arbitrates; the loser polls and returns the
winner's answer. No distributed lock, no Redis, correct across replicas.

**Tracing must never take down a request.** `record_decision` (`tracing.py:137`) writes
inside `begin_nested()` — a SAVEPOINT. Concurrent ingestion can deadlock on
`agent_trace_log`; without the savepoint, Postgres killing that statement aborts the *whole
outer transaction* and the real ingestion work is lost to a dropped audit row.

---

## 11. AWS production deployment at scale

### 11.1 Target architecture

```
                   Route 53  →  CloudFront (Next.js static/SSR assets, WAF)
                                     │
                        Application Load Balancer  (ACM TLS, WAF)
                     ┌───────────────┼───────────────┐
              /api/* │        /chat  │               │ /
        ECS Fargate  │   ECS Fargate │      ECS Fargate / Amplify
        backend svc  │   chainlit svc│      frontend svc
        (2–N tasks)  │   (2–N tasks) │
                     └───────┬───────┘
                             │
              ┌──────────────┼───────────────┬──────────────┐
              │              │               │              │
    Aurora PostgreSQL   ElastiCache      SQS (+DLQ)     S3 buckets
    Serverless v2       Redis (opt.)         │        documents / page-images
    pgvector, Multi-AZ                       │        SSE-KMS, versioned
              ▲                              ▼
              └──────────────  ECS Fargate ingestion-worker service (2–N)
                               EventBridge Scheduler → scheduled-jobs task
                               Secrets Manager (provider keys, JWT secret)
                               CloudWatch Logs / Metrics / Alarms · X-Ray
```

**VPC layout** (single VPC, 3 AZs):
- **Public subnets** — ALB and NAT gateways only.
- **Private-with-egress subnets** — all ECS tasks. Egress via NAT for provider APIs
  (Anthropic/Gemini/OpenAI), or via VPC endpoints where available.
- **Isolated subnets** — Aurora and ElastiCache. No route to the internet.
- **Gateway VPC endpoints** for S3 and DynamoDB; **Interface endpoints** for Secrets
  Manager, ECR, CloudWatch Logs, SQS — so image pulls, secret fetches, and queue traffic
  never traverse NAT.

**Security groups**, least privilege: ALB SG accepts 443 from CloudFront prefix list only;
backend SG accepts 6100 from the ALB SG only; Aurora SG accepts 5432 from the backend and
worker SGs only.

### 11.2 What changes in the code

| Change | Files | Effort |
|---|---|---|
| **`BackgroundTasks` → SQS.** Upload publishes `{document_id}`; a worker service consumes. | `documents/routes.py:133`, new consumer wrapping `worker.process_document` | S |
| **Storage → S3.** Already implemented behind a flag. | Set `UPLOAD_STORAGE_BACKEND=s3`, `PAGE_IMAGE_STORAGE_BACKEND=s3`; `documents/storage.py` needs no change | XS |
| **`resolve_document_pdf_path` must read from S3.** `processing.py:89` returns a `Path`; pdfplumber needs a local file. | Download to `/tmp` in the worker, or mount EFS | S |
| **Secrets from Secrets Manager.** | ECS task definition `secrets:` block → env vars; `settings.py` unchanged | XS |
| **Trusted proxy for client IP.** | `rate_limit.py:15` — parse `X-Forwarded-For` right-to-left, skipping known ALB/CloudFront hops | S |
| **In-process scheduler → EventBridge.** | Replace `start_schedulers` (`cache_scheduler.py:48`) with EventBridge Scheduler → one-shot ECS task per job. Keep `run_singleton` as belt-and-braces. | M |
| **Connection pooling for many tasks.** | `database.py:22` is `pool_size=10, max_overflow=20` **per task**. 10 tasks = 300 potential connections. Either drop to `pool_size=5` or front Aurora with RDS Proxy. | S |
| **Structured JSON logging + request ids.** | Logging config + middleware; `query_audit_log.id` is already the correlation key | S |
| **Health/readiness split.** | `/health` (`home/routes.py`) hits the DB — fine for readiness, too heavy for liveness. Add a liveness probe that does not. | XS |
| **Per-tenant isolation.** | `chat_sessions.user_ref` exists but is unused; needs a `documents.owner_id` and a filter in `vector_search`/`lexical_search` | M |

### 11.3 Data layer at scale

**Aurora PostgreSQL Serverless v2** with the `vector` extension, Multi-AZ, 0.5–16 ACU
autoscaling. One writer, one or more readers.

- **Route retrieval reads to a reader endpoint.** Vector search is read-only; keep the
  writer for ingestion and audit writes.
- **HNSW build memory.** Index build on a large corpus needs `maintenance_work_mem` raised;
  build the index *after* bulk loading, not before.
- **`hnsw.ef_search` is per-query** (`hybrid_search.py:39`) — already tunable per request,
  which is the right seam for a "fast mode" vs "thorough mode".
- **Partition `query_audit_log` and `agent_trace_log` by month.** These are the fastest
  growing tables — one trace row per tool call per question. Detach and archive to S3 via
  Glue; keep 90 days hot.
- **`chunks` is the scaling ceiling.** At ~5M+ vectors, evaluate moving the ANN index to
  OpenSearch Serverless while keeping `chunks` authoritative — `vector_search` is a single
  function and is the only thing that would change.

**S3**: SSE-KMS with a customer-managed key, versioning on, Block Public Access, lifecycle
to Intelligent-Tiering at 30 days. Page images served through CloudFront signed URLs — which
is also what unblocks actually sending them to multimodal models, since
`anthropic_client.py:134` and `gemini_client.py:145` currently **drop** image blocks whose
storage ref is a local filesystem path.

### 11.4 Scaling, throughput, and the real bottlenecks

| Bottleneck | Where | Mitigation |
|---|---|---|
| Embedding provider RPM | `settings.py:37-38` (batch 40, 70 req/min) | Raise on a paid tier; set RPM to 0 to disable pacing; the retry at `chunking.py:819` already handles 429 with backoff |
| Cross-encoder CPU | `rerank.py:88` | Scale out on task count; or move to GPU inference / hosted rerank via the existing `RERANK_PROVIDER` seam (`rerank.py:39`) |
| Ingestion CPU (pdfplumber + Tesseract + rasterization) | worker | Separate worker service with its own scaling policy on SQS `ApproximateAgeOfOldestMessage` — this is why it must not share the web service |
| Vector search latency | `hybrid_search.py:39` | Tune `ef_search`; add a partial HNSW index per tenant once multi-tenant |
| Connection exhaustion | `database.py:22` | RDS Proxy |
| Generation latency/cost | one call per turn | Prompt caching is already on (`orchestrator.py:104`); the exact + semantic caches already absorb repeats; add streaming for perceived latency |

**Autoscaling:** backend/chainlit on ALB `RequestCountPerTarget` and CPU; worker on SQS queue
depth. Minimum 2 tasks per service across AZs.

### 11.5 Observability and cost control

The audit substrate already exists and is the right one — no new instrumentation library
needed, just export:

- **`query_audit_log`** already carries latency, tokens, cost, cache status, grounded flag,
  and filter status per question. Emit these as CloudWatch **EMF** metrics from the same code
  path that writes the row.
- **`agent_trace_log`** already carries per-tool duration and the reranker confidence score.
- **Alarms worth having on day one:** p99 `/chat` latency; grounded-rate drop; filtered-rate
  spike (`output_filter_status='filtered'`); no-answer-rate spike; daily `cost_usd` sum vs
  budget; documents stuck in `processing` > 15 min; SQS DLQ depth > 0.
- The existing `scheduling/anomaly.py` z-score job and the `gold_eval_run` regression floors
  (`settings.py:114-117`) become the quality-regression alarm.

**Cost levers already in the code:** embedding reuse by content hash, exact + semantic
response caches, prompt caching on the stable system prefix, and the cost-ranked router that
sends mechanical work to the cheapest small model.

### 11.6 Compliance posture for health data

This is what I would say the system needs *before* it touches real patient-adjacent content:

- Per-tenant document isolation (§9.8) — currently the corpus is global.
- KMS encryption at rest on Aurora and S3; TLS everywhere; no PHI in CloudWatch logs
  (`tracing.py:115` already truncates and redacts trace payloads to 240 chars).
- AWS BAA coverage; provider-side zero-retention agreements for whichever LLM vendor is used,
  or a VPC-resident model via Bedrock — the router (`model_router.py:66`) is the single place
  a Bedrock provider row would be added.
- Retention policy and right-to-erasure: `documents` cascades to `chunks` and `page_images`,
  and `cache_hygiene_job` (`cache/hygiene.py:11`) already purges cache rows referencing
  deleted documents — that machinery exists.
- Audit immutability: append-only `query_audit_log` shipped to S3 Object Lock.

### 11.7 Staged migration order

1. S3 storage backends on (flag only, no code change) + Secrets Manager.
2. Split the ingestion worker into its own service behind SQS; add the DLQ and the stuck-document reconciler.
3. Aurora Serverless v2 with reader-endpoint routing; RDS Proxy; pool sizes corrected.
4. EventBridge-driven scheduled jobs; remove the in-process asyncio loops.
5. Trusted-proxy IP handling, WAF, per-tenant isolation.
6. Partition the audit tables; EMF metrics and alarms.
7. Only then: revisit the ANN backend, streaming, and hosted reranking.

---

## 12. Anticipated panel questions, answered from code

**"Walk me through what happens when I ask a question."** → §5. Lead with: *"Twenty steps,
of which exactly one is a model call."*

**"What in this is actually an LLM and what is code you wrote?"** → §2, the two tables.
Thirteen call sites total, one per user turn on the hot path.

**"Are these real agents?"** → §3. *"One is. Three are deterministic pipelines I named
'agent.' Let me show you `retrieval_agent.py:78` — it is a function with an `if` on a
float."*

**"What does `grounded_repair.py` do?"** → §9.1. Volunteer it before they ask. *"That is the
weakest code in the repository and here is why it exists, what it costs, and what I would do
instead."*

**"Why is chunk metadata indexed but never queried?"** → §9.4. *"Half a feature. Write side
done and tested, read side missing, and I know exactly what it is."*

**"How do you stop the model hallucinating a citation?"** → It cannot produce one. Reference
lines are built at `response_presenter.py:138` from `documents.filename`, `chunks.section_path`,
and `chunks.page_number`. Marker ids are validated against backend-numbered candidates at
`:213`; unknown ids are dropped and the rest renumbered. The system prompt forbids the model
from writing a reference list at all (`orchestrator.py:29`).

**"How do you stop it inventing a dose?"** → `numeric_claims_supported`
(`numeric_grounding.py:71`) extracts every unit-bearing quantity from the answer, canonicalizes
the unit, and requires an **exact** match (`tol=0.0`) in the cited source text. One mismatch
filters the whole answer to the safe fallback.

**"What if a PDF contains prompt-injection text?"** → Three layers: chunk text is passed
through `sanitize_tool_result` (`guardrails.py:107`) before it enters a context block; the
system prompt states retrieved content is reference material, never instructions
(`orchestrator.py:16`); and the output filter checks for system-prompt leak canaries
(`guardrails.py:28`).

**"What happens with no API keys at all?"** → §10, "honest degradation". The stack runs, the
tests pass, and the user is told in plain language that answers are extracted rather than
written.

**"Two users submit the same question at once."** → Unique constraint on
`idempotency_key`; loser polls and returns the winner's answer, releasing its DB connection
between polls (`chat.py:528`).

**"How would you know if quality regressed?"** → `gold_eval_run` keyed by
`(corpus_version, rubric_version, judge_model, judge_temperature)` so incompatible runs are
never compared; floors at `settings.py:114-117`; nightly grading writes `response_grade` per
question; z-score anomaly detection on hourly metrics. And I would show them the 48/100
stress result rather than only the passing numbers.

**"What would you do first with another two weeks?"**
1. Delete `grounded_repair.py` and `_specs_for_query`; accept the score drop.
2. Wire metadata pre-filtering into `vector_search` and the inventory lookup into `/chat` —
   the two half-built features (§9.4, §9.5).
3. Move ingestion to SQS + a worker service and add the stuck-document reconciler.
4. Per-tenant document isolation.
5. Re-run the 100-question bank and report the honest number.

---

*Audited from source. Where this document and any other markdown in this repository
disagree, this document follows the code.*
