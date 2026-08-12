# 07 — Database & pgvector

Schema from `backend/app/models.py`; migrations `backend/alembic/versions/0001…0018`. Image:
`pgvector/pgvector:pg16`. Extensions enabled in migration 0001.

## Schema map (12 tables)

| Table | Purpose | PK | Key FKs / constraints | Notable indexes |
|---|---|---|---|---|
| `documents` | one row per uploaded PDF | uuid | `content_hash CHAR(64) UNIQUE` (dedup); `status` processing/indexed/failed; `metadata` JSONB | — |
| `chunks` | retrievable text units | uuid | `document_id → documents ON DELETE CASCADE` | **HNSW** on `embedding` (`vector_cosine_ops`); **GIN** on `content_tsv`, `metadata`, `theme/entity/metric_tags`; btree `document_id`; partial on `content_kind` |
| `page_images` | rasterized page PNstore refs | uuid | `document_id CASCADE`; **`UNIQUE(document_id,page_number)`** | `document_id` |
| `document_inventory` | one-row structural facts (authors, counts, dates) | uuid | `document_id UNIQUE CASCADE` | GIN on `numeric_facts` |
| `chat_sessions` | conversation | uuid | — | — |
| `chat_messages` | turns | uuid | `session_id CASCADE`; `source_chunk_ids UUID[]` | composite `(session_id, created_at)` |
| `exact_cache` | verbatim answer cache | `query_hash` | `expires_at` (TTL) | PK hash |
| `semantic_cache` | paraphrase cache | uuid | `embedding_model NOT NULL` (migration 0016) | **HNSW** on `query_embedding`; btree `embedding_model`, `last_used_at` |
| `query_audit_log` | one row per chat attempt | uuid | `session_id → chat_sessions`; **`idempotency_key UNIQUE`**; `client_ip INET` | partial on `idempotency_key`; `(session_id, created_at DESC)`; partial `(client_ip, created_at DESC)` |
| `agent_trace_log` | per-decision trace | uuid | FKs to session/audit/document; JSONB in/out | session, document |
| `response_grade` | judge scores | uuid | `query_audit_log_id UNIQUE CASCADE` | audit id |
| `anomaly_flag` | metric z-score flags | uuid | `CHECK hour_of_day 0..23` | `(metric_name, created_at)` |
| `gold_eval_run` / `gold_eval_result` | eval history | uuid | result → run CASCADE | compat + category indexes |

### Column details worth knowing
- `chunks.content_tsv` — `Computed("to_tsvector('english', content)", persisted=True)`: Postgres
  maintains the FTS vector automatically; no app write path can forget it.
- `chunks.embedding VECTOR(1536)` — width equals `EMBEDDING_DIM`. This coupling is why the
  embedding model can't be swapped without a migration/re-index.
- `chunks.content_hash` — SHA-256 of chunk text; the cross-document embedding-reuse key.
- `query_audit_log` doubles as the **rate-limit counter store** and the **idempotency store** — one
  table, three jobs (audit, rate limit, idempotency). Elegant, and a scaling consideration (`13`).

## pgvector vs a dedicated vector DB — panel answer
> "pgvector was required, but it's also the right call at this scale: document metadata, chunk
> text, the vectors, cache state, and audit records all live in one transactional system, so I
> avoid dual-write inconsistency between Postgres and a separate vector service. A dedicated vector
> DB earns its keep only when vector-search scale or independent scaling outweighs that consistency
> and operational simplicity — I'd move when the corpus is large enough that HNSW memory or query
> latency in Postgres becomes the bottleneck, and I'd measure before switching."

## HNSW (what to say)
- Approximate nearest-neighbor over a navigable small-world graph; you trade exact recall for big
  speed. Build cost and memory grow with the graph; inserts update it.
- **Here:** `chunks_embedding_hnsw_idx` with `vector_cosine_ops` (models.py:124). Query-time recall
  tuned per call via `SET LOCAL hnsw.ef_search` (`hybrid_search.vector_search:39`,
  `hnsw_ef_search=40`) — higher `ef_search` = better recall, slower. Operator class
  (`vector_cosine_ops`) must match the distance used at query time (`<=>` cosine). The semantic
  cache uses the same index type.
- **Corpus-size note:** at prototype scale HNSW is comfortable; at millions of chunks you weigh
  index memory, build time, and `ef_search` recall vs latency (see `28`).

## Migrations (Alembic)
- 18 versioned migrations, reversible: CI runs `alembic downgrade base` → `upgrade head`
  (`ci.yml:133`), so every migration has a working downgrade.
- **Startup migration:** `startup_unix.sh` runs `alembic upgrade head` before gunicorn forks.
  **[PROTO]** Good for `docker compose up`; the script's own comment says production should run a
  separate one-off migration task ordered before rollout, since Alembic takes a lock (concurrent
  replicas are safe) but a failed migration should fail the deploy, not each container.
- **[PROD]** For rolling deploys, use expand-and-contract (add nullable col → backfill → switch →
  drop) so old and new app versions both work against the schema mid-rollout. Don't run destructive
  downgrades against demo/prod data.

## Transactions & concurrency (real boundaries)
- **Chat:** one request-scoped async session; the audit row is committed early to *claim* the
  idempotency key (`chat.py:130`), then the rest of the turn commits once at the end. A generation
  failure does `db.rollback()` then writes a fresh safe no-answer.
- **Ingestion:** chunk DELETE+INSERT + inventory build in one transaction, single COMMIT
  (`worker.py:143`); any exception → rollback (no partial chunks) → mark `failed` in a **new**
  transaction so the failure record survives.
- **Idempotency race:** two concurrent identical turns both try to INSERT the same
  `idempotency_key`; the UNIQUE constraint makes exactly one win, the loser catches `IntegrityError`
  and polls for the winner's answer (`_wait_for_duplicate`). The DB constraint — not app logic — is
  what makes this correct under concurrency.
- **Scheduler singleton:** Postgres advisory lock (`scheduler_leader_lock_key`) elects one leader so
  scheduled jobs don't double-run across replicas (`test_scheduler_singleton.py`).

## Connection pool (know the numbers)
- `database.py`: `pool_size=10, max_overflow=20, pool_recycle=1800` (so up to 30 connections per
  process); under `ASSESSMENT_TESTING=1` it uses `NullPool` because pytest-asyncio's isolated event
  loops can't safely share pooled asyncpg connections.
- **Critical detail** you should volunteer: `_wait_for_duplicate` **closes the session between
  polls** (`chat.py:528`) so a burst of duplicate retries doesn't pin N idle connections while
  sleeping. This is exactly the "don't hold a pool connection while sleeping" trap, handled.
- **Production pool math** (`27`): total connections = Σ(replicas × pool_max) + workers +
  migrations, kept below RDS `max_connections`; PgBouncer/RDS Proxy when replica count makes that
  tight.

**Pool analogy:** "A pool is a fixed set of phone lines to the database. Each request borrows a
line and returns it. If code sleeps while holding a line, other requests find every line busy — so
the duplicate-poll path deliberately hangs up between checks."

## Retention / lifecycle (be honest)
- CASCADE deletes clean chunks/page_images/messages when a document/session is removed.
- **[LIMIT]** Caches are TTL/`semantic_cache_max_rows`-bounded but not document-delete-invalidated;
  audit/trace/grade tables grow unbounded (no retention job). Production needs retention policies,
  especially for anything touching health data (`10`).
