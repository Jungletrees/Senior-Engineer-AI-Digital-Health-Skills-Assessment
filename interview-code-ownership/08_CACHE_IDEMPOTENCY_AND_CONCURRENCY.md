# 08 — Caching, Idempotency & Concurrency

**Analogy (12-year-old).** If someone already asked the *exact* same question today, the librarian reuses
the earlier answer (exact cache). If someone asks a *reworded* version that means the same thing, they still
reuse it (semantic cache). And if two people shout the identical question at the same instant, only one
answer is actually written — the other person just waits for it, instead of the library doing the work twice.

---

## 1. Cache lookup order (exact code)

`chat.py:160` → `_lookup_cache` (`:448-457`): **exact first, then semantic**. Both run *after* rate limiting.

```python
async def _lookup_cache(db, query, embedding_client):
    exact_hit = await lookup_exact_cache(db, query)     # cheap: hash lookup
    if exact_hit is not None:
        return exact_hit
    return await lookup_semantic_cache(db, query, embedding_client=embedding_client)  # embeds query
```

Order rationale: exact is a single indexed hash lookup (no embedding call); semantic costs one embedding, so
it only runs on an exact miss.

## 2. Each cache, precisely

| | Exact cache | Semantic cache |
| --- | --- | --- |
| File | `app/cache/exact.py` | `app/cache/semantic.py` |
| Table | `exact_cache` (PK `query_hash`) | `semantic_cache` (HNSW on `query_embedding`) |
| Key | `sha256(normalize_query(q))` — lower, collapse spaces, trim trailing punctuation (`:31-38`) | cosine similarity of query embedding |
| Match | `query_hash = :h AND expires_at > now()` (`:41-62`) | `1 - (query_embedding <=> :emb) ≥ 0.92` (`:44-58`) |
| Model dependency | none | **scoped**: `WHERE embedding_model = get_embedding_model()` (`:46`) — a vector from another model is never a hit |
| TTL | `exact_cache_ttl_seconds = 86400` (24h) | none (LRU-capped, hygiene) |
| On hit | returns answer + `source_chunk_ids` | bumps `hit_count`, `last_used_at` (`:59-69`) |
| Write | `ON CONFLICT (query_hash) DO UPDATE` upsert (`:77-98`) | `INSERT` new row (`:92-125`) |
| Eligibility | `eligible=True` only (`:74`) | `eligible and semantic_cache_enabled` (`:89`) |

**Corpus/prompt dependency (LIMITATION).** Neither cache key includes a corpus version or prompt version.
So after a corpus change, a cached answer can still be served (until TTL/hygiene). `source_chunk_ids` let the
reference list be rebuilt and stale-doc chunks drop out (`chat.py:_citations_for_chunk_ids:809-849`), but the
cached *answer text* is not re-derived. This is the "stale semantic cache → clinical error" risk to name in
the interview.

**What is never cached (cache-poisoning defense).** Cache-eligibility is `filter_status == "passed" and
bool(citations)` (`chat.py:320`). No-answers, filtered answers, provider failures, and answers whose
citations didn't survive are **never** written. `write_exact_cache`/`write_semantic_cache` early-return when
`eligible` is false.

## 3. Cache-flow traces

| Scenario | Behavior |
| --- | --- |
| 1. First question | miss both caches → full pipeline → if grounded+cited, write both caches |
| 2. Same question again | `exact_hit` (`cache_status:"exact_hit"`), skips retrieval+generation, rebuilds refs (`_finalize_cached_hit`) |
| 3. Paraphrase | exact miss → semantic hit at cosine ≥ 0.92 (`cache_status:"semantic_hit"`) |
| 4. Document deleted | cached row persists; on next hit, deleted-doc chunks drop from the rebuilt reference list; **answer text not re-derived** (LIMITATION) |
| 5. New document uploaded | caches **not** proactively purged (LIMITATION); hygiene/TTL eventually reconcile |
| 6. Model change | semantic hits are scoped by `embedding_model`, so a new embedding model naturally misses old rows |
| 7. Prompt-version change | **no** prompt-version key → stale answers possible until TTL (LIMITATION) |
| 8. Provider failure | safe no-answer, **never cached** |
| 9. Unsupported numeric | filtered, `eligible=False`, **never cached** |

**TESTED:** `test_cache.py` (exact hit skips pipeline; semantic hit@0.93 / miss@0.91; LRU eviction; TTL
expiry; doc-deletion invalidation; write-eligibility). **RUNTIME-VERIFIED** in this audit (real pgvector).

## 4. Cache hygiene / invalidation job

`app/cache/hygiene.py:cache_hygiene_job (11-57)` — scheduled hourly (`cache_eviction_cron="0 * * * *"`):
expires exact rows, LRU-caps semantic to `semantic_cache_max_rows=5000`, prunes stale doc refs. Runs under
`run_singleton` advisory lock so only one replica executes it.

## 5. Embedding reuse (a third, ingestion-time cache)

`app/documents/chunking.py:_embed_with_reuse (213-278)` — reuse an existing vector by `content_hash` scoped
to `embedding_model`, cross-document and cross-session. Saves provider calls when the same passage recurs.
**TESTED:** `test_embedding_reuse.py`.

---

## 6. Idempotency — the exact mechanism

**Key:** `f"{session_id}:{turn_seq}"` where `turn_seq = count(user messages)+1` (`chat.py:125-126`,
`_next_turn_seq:471-479`). **Constraint:** `query_audit_log.idempotency_key` is `UNIQUE` (`models.py:274`)
with a partial index (`:294-298`).

```mermaid
sequenceDiagram
  participant A as Request A
  participant B as Request B (identical)
  participant DB as query_audit_log (UNIQUE idempotency_key)
  A->>DB: INSERT (key) — wins
  B->>DB: INSERT (key) — IntegrityError
  A->>A: retrieval + generation
  B->>DB: _wait_for_duplicate: poll for completed answer
  A->>DB: write answer + finalize (latency_ms set)
  B->>DB: reads completed answer
  B-->>B: return SAME ChatResponse (no 2nd generation)
```

| State | Behavior | Code |
| --- | --- | --- |
| First request | INSERT claims the key, commits, proceeds | `chat.py:129-130` |
| Duplicate **in-flight** | `IntegrityError` → `_wait_for_duplicate` polls up to **40× 0.25s** | `chat.py:131-133, 515-534` |
| Duplicate **after success** | `_completed_response_for_key` returns the same answer + rebuilt citations | `chat.py:568-596` |
| Duplicate after **terminal failure** (validation/rate-limit) | surfaces the same terminal error, not a phantom `in_flight` | `chat.py:509-565` |
| Still in-flight after 10s | `202` + `Retry-After: 2`, `{"status":"in_flight"}` | `chat.py:530-534` |

**Connection hygiene under bursts:** `_wait_for_duplicate` calls `await db.close()` *before each sleep*
(`chat.py:528`), so N concurrent duplicate polls don't pin N idle pooled connections. The next iteration
re-acquires a connection. This is a deliberate, commented design choice.

**TESTED / RUNTIME-VERIFIED:** `test_chat.py::test_concurrent_duplicate_requests_only_generate_once` and
`test_duplicate_chat_request_returns_same_result_without_second_generation` passed against real Postgres in
this audit.

---

## 7. Capability table — idempotency

| Field | Content |
| --- | --- |
| Abstract capability | Two identical requests produce one effect and one answer |
| 12-yr-old analogy | Two people shout the same question; the library answers once, the other waits |
| Implementation status | **IMPLEMENTED / TESTED / RUNTIME-VERIFIED** |
| Entry point | `_claim_audit_row` (`chat.py:482`) |
| Exact source | `chat.py:125-133, 482-596`; constraint `models.py:274, 294-298` |
| Primary symbols | `_next_turn_seq`, `_claim_audit_row`, `_wait_for_duplicate`, `_completed_response_for_key`, `_terminal_failure_status` |
| Upstream caller | `chat()` before any expensive work |
| Downstream calls | polling reads of `query_audit_log` + `chat_messages` |
| Input | `session_id`, `turn_seq`, message |
| Output | audit id (winner) or replayed `ChatResponse` (loser) |
| Algorithm | DB `UNIQUE` claim → `IntegrityError` → bounded poll for completion/terminal |
| DB effects | one `query_audit_log` row per unique key |
| External effects | none |
| Failure behavior | terminal-failure duplicates surface the original error; timeout → 202 in_flight |
| Security relevance | prevents duplicate-side-effect abuse and double billing |
| Performance relevance | poll releases pooled connection between iterations |
| Test evidence | `test_chat.py` idempotency cases |
| Trade-off | in-flight losers poll (up to 10s) rather than subscribe; simple, DB-only, no extra infra |
| Production progression | replace poll with pub/sub or a proper job status; add key TTL cleanup |
| Interview explanation | "The idempotency key is `session:turn`, enforced by a UNIQUE column. The loser of the race waits for the winner's answer and returns it verbatim — no second generation, no double effect." |
