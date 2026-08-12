# 01 — Database & State Model

**Analogy (12-year-old).** The database is one big filing cabinet with 14 labelled drawers. One drawer
holds the uploaded booklets (documents), one holds every paragraph cut out of them with a "meaning
fingerprint" attached (chunks), and the rest are receipts: what people asked, what the computer answered,
how much it cost, and its report-card scores. There is only **one** cabinet — no second database.

**Why Postgres + pgvector together (INFERENCE, supported by config).** A pure vector DB would still need a
second store for documents, chat, cache, audit, and eval — and two stores means two-phase consistency
problems. pgvector lets the *same* transactional Postgres hold the embeddings *and* everything else, so a
chunk and its vector are inserted in one commit and retrieval joins vectors to metadata with plain SQL.
Trade-off: pgvector's HNSW is good to ~10⁵–10⁶ vectors on one node; past that you shard or move to a
dedicated ANN service (**see `14_…`**). `cache_backend="postgres"` (`settings.py:57`) confirms even the
caches are tables, not Redis.

---

## 1. The 14 tables (all in `app/models.py`, created by `alembic/versions/0001…0018`)

| Table | Model (models.py) | Purpose | PK | Key FKs (on-delete) | Uniqueness |
| --- | --- | --- | --- | --- | --- |
| `documents` | 73-85 | uploaded PDFs | `id` | — | `content_hash` UNIQUE (SHA-256 dedup) |
| `chunks` | 88-132 | text + vector + tsvector per passage | `id` | `document_id` → documents (**CASCADE**) | — |
| `page_images` | 135-155 | rasterized page PNG refs | `id` | `document_id` → documents (**CASCADE**) | (`document_id`,`page_number`) |
| `document_inventory` | 158-192 | one-row structured facts per doc | `id` | `document_id` → documents (**CASCADE**) | `document_id` UNIQUE |
| `chat_sessions` | 195-203 | conversation identity | `id` | — | — |
| `chat_messages` | 206-222 | turns (user/assistant) | `id` | `session_id` → sessions (**CASCADE**) | — |
| `exact_cache` | 225-237 | verbatim-query answer cache | `query_hash` | — | PK is the SHA-256 key |
| `semantic_cache` | 240-266 | paraphrase answer cache | `id` | — | — (dedup by cosine sim) |
| `query_audit_log` | 269-306 | one row per question, full trace | `id` | `session_id` → sessions | `idempotency_key` UNIQUE |
| `agent_trace_log` | 309-327 | per-tool decision spans | `id` | `session_id`, `query_audit_log_id`, `document_id` | — |
| `response_grade` | 330-351 | grounding + judge score | `id` | `query_audit_log_id` → audit (**CASCADE**) | `query_audit_log_id` UNIQUE |
| `anomaly_flag` | 354-372 | metric deviation records | `id` | — | — (CHECK `hour_of_day 0..23`) |
| `gold_eval_run` | 375-405 | one gold-eval run | `id` | — | — |
| `gold_eval_result` | 407-431 | per-question eval result | `id` | `run_id` → run (**CASCADE**), `query_audit_log_id` (**SET NULL**) | — |

`agentops_summary` is a **VIEW** (migration 0010), not a table — that is why `test_migrations.py`
counts exactly **14 tables**.

### Deletion behavior (matters for orphans)
- Deleting a `documents` row **cascades** to its chunks, page_images, and inventory (FK `ON DELETE CASCADE`,
  models.py:94/141/171). No orphaned chunks. **IMPLEMENTED / TESTED** (`test_documents.py` delete flow).
- Caches are **not** FK-linked to documents on purpose (they store `source_doc_ids`/`source_chunk_ids`
  arrays, models.py:230-231/252-253). Deleting a document therefore does **not** cascade-invalidate cached
  answers — that is handled by cache hygiene pruning stale refs and by write-time source checks (**see
  `08_…`**; this is a real correctness edge, **LIMITATION**).
- `gold_eval_result.query_audit_log_id` is **SET NULL** on audit deletion so eval history survives audit
  retention pruning.

---

## 2. Entity relationships

```mermaid
erDiagram
  documents ||--o{ chunks : "CASCADE"
  documents ||--o{ page_images : "CASCADE"
  documents ||--|| document_inventory : "CASCADE, unique"
  chat_sessions ||--o{ chat_messages : "CASCADE"
  chat_sessions ||--o{ query_audit_log : "session_id"
  query_audit_log ||--|| response_grade : "CASCADE, unique"
  query_audit_log ||--o{ agent_trace_log : "query_audit_log_id"
  gold_eval_run ||--o{ gold_eval_result : "CASCADE"
  query_audit_log ||--o{ gold_eval_result : "SET NULL"
  exact_cache { char64 query_hash PK }
  semantic_cache { uuid id PK  vector query_embedding }
  anomaly_flag { uuid id PK }
```

`exact_cache`, `semantic_cache`, and `anomaly_flag` are intentionally standalone (no FK) — they reference
documents/chunks only by array columns, not relational constraints.

---

## 3. The vector column — exact facts for the panel

> **File:** `backend/alembic/versions/0003_create_chunks.py` **Lines:** 21, 26, 32-39
> **Symbol:** `chunks` DDL
> **Why it matters:** every retrieval fact the panel asks about is in these 20 lines.

```sql
content_tsv  TSVECTOR GENERATED ALWAYS AS (to_tsvector('english', content)) STORED,   -- lexical
embedding    VECTOR(1536),                                                            -- semantic
...
CREATE INDEX chunks_embedding_hnsw_idx ON chunks
    USING hnsw (embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64);     -- ANN
CREATE INDEX chunks_tsv_idx ON chunks USING gin (content_tsv);                        -- full-text
```

| Question | Exact answer | Anchor |
| --- | --- | --- |
| Vector dimension? | **1536** | `models.py:107`, `0003:26`, `settings.embedding_dim=1536` |
| Operator class? | `vector_cosine_ops` | `0003:35`, `models.py:124` |
| Query operator? | `<=>` (cosine distance) | `hybrid_search.py` vector SQL (`24-74`) |
| ANN index? | HNSW, `m=16`, `ef_construction=64` | `0003:34-36` |
| Query-time ANN knob? | `SET LOCAL hnsw.ef_search = settings.hnsw_ef_search` (40) | `hybrid_search.py:39` |
| Lexical index? | GIN on generated `content_tsv` | `0003:21,39` |
| Lexical config? | `'english'` (`grounding_tsvector_config`) | `0003:21`, `settings.py:104` |

**Why a *generated* tsvector column (INFERENCE):** computing `to_tsvector` in the migration as
`GENERATED ALWAYS … STORED` means Postgres maintains it on every insert/update — the app cannot forget to
populate it, and it stays consistent with `content` by construction.

---

## 4. Document state machine

States are **only** those found in code — `documents.status` defaults to `'processing'`
(`models.py:79`) and the worker sets exactly two terminal values.

```mermaid
stateDiagram-v2
  [*] --> processing : upload_document inserts row<br/>routes.py:114-132
  processing --> indexed : worker success<br/>worker.py:135-140 status="indexed"
  processing --> failed : worker exception<br/>worker.py:182-193 _mark_document_failed_in_new_transaction
  processing --> processing : app restart mid-ingest (STUCK)<br/>LIMITATION — no requeue
  indexed --> [*] : delete_document (CASCADE)
  failed --> [*] : delete_document (CASCADE)
```

| Transition | Trigger | Code | Transactional? |
| --- | --- | --- | --- |
| → `processing` | successful upload | `routes.py:114-132` | Yes — inserted before background task is scheduled |
| `processing` → `indexed` | chunks embedded + persisted | `worker.py:135-140` | Yes — status flip in same session as chunk writes committed |
| `processing` → `failed` | any ingestion exception | `worker.py:182-193` | Yes — failure written in a **new** transaction so a poisoned session can't swallow it |
| stuck in `processing` | process restart before completion | (none) | **LIMITATION** — `BackgroundTasks` is not durable; no retry/requeue (`14_…`) |

**Guard against double-processing:** `process_document` re-reads status and only proceeds if still
`processing` (`worker.py:58-66`), so a re-dispatched task on an already-`indexed` doc is a no-op.

---

## 5. What changes during ONE request

**Chat request** (`chat.py`): inserts one `query_audit_log` row up front (idempotency claim,
`_claim_audit_row` 482-506), later `UPDATE`s it with latency/tokens/cost/grounding (`_finalize_audit`),
inserts two `chat_messages` (user+assistant, `_insert_turn_messages` 737-765), may write one `agent_trace_log`
per traced tool, and may `INSERT … ON CONFLICT` into `exact_cache`/`semantic_cache`.

**Upload request** (`routes.py`): inserts one `documents` row (`processing`); the background worker then
inserts N `chunks`, M `page_images`, one `document_inventory`, and flips the document to `indexed`.

---

## 6. Transactions & concurrency (interview-critical)

- **Idempotency is a DB invariant, not app logic:** `query_audit_log.idempotency_key` is `UNIQUE`
  (`models.py:274`) with a partial index (`294-298`). Two identical in-flight requests race to `INSERT`;
  one wins, the other gets `IntegrityError` and waits for the winner's answer (`08_…`). **TESTED**
  (`test_chat.py::test_concurrent_duplicate_requests_only_generate_once`) — **RUNTIME-VERIFIED** in this audit.
- **Scheduler leader election:** `run_singleton` uses `pg_try_advisory_lock` (`app/scheduling/singleton.py`)
  so with N backend replicas only one runs each cron job.
- **Trace writes are isolated:** `record_decision` uses `begin_nested()` SAVEPOINTs so a failed trace
  insert cannot poison the caller's transaction. **TESTED** (`test_audit_trail.py::test_a_failed_trace_write_does_not_poison_the_caller_transaction`).

---

## 7. Migration structure

`backend/alembic/versions/0001…0018`, one concern per file, reversible (both `upgrade`/`downgrade`).
Highlights: `0001` extensions (`vector`, `pgcrypto`), `0003` chunks+HNSW+GIN, `0006/0007` caches,
`0008` audit+idempotency UNIQUE, `0009` traces, `0010` grades + `agentops_summary` view, `0011` anomaly,
`0012` audit `client_ip INET`, `0013` corrective grading, `0014` cache `source_chunk_ids`,
`0015` trace decisions, `0016` semantic-cache model column (no default), `0017` chunk metadata (JSONB +
tag arrays + GIN), `0018` document_inventory.

**Reversibility test:** `test_migrations.py::test_alembic_upgrade_head_and_downgrade_base_cleanly` asserts
`head → 14 tables → downgrade base → 0 tables`. See `10_…` for the runtime-verification caveat (it passed
in CI's cold-built stack; my ad-hoc `DATABASE_URL`-override harness could not drive the Alembic invocation
the same way, so I do **not** claim it RUNTIME-VERIFIED here).
