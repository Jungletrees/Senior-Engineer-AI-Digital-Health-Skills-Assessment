# 13 — Bottlenecks, Failure Modes & Recovery (FMEA)

## Failure-mode & effects table

| Failure | Current behavior (file) | User impact | Detection | Prototype response | Production improvement |
|---|---|---|---|---|---|
| PostgreSQL down | `/health` returns 503; `/chat` DB calls fail → 500 via `UnhandledErrorMiddleware` | errors | healthcheck 503 | restart | RDS Multi-AZ failover, retries |
| Pool exhausted | new requests wait/err; duplicate-poll path frees connections between sleeps (`chat.py:528`) | latency spikes | slow queries | 30 conn/process cap | RDS Proxy/PgBouncer, tune pool |
| Migration fails on start | `startup_unix.sh` aborts; container unhealthy | backend down | `/health` never green | fix + restart | separate migration task gating rollout |
| Missing table (pytest dropped) | `/chat` 500; UI shows a *specific* hint to run `alembic upgrade head` | clear message | error copy | documented | isolated test DB (never touches demo) |
| Provider rate limit (embed) | Gemini backoff up to ~122s, honors `Retry-After` (`_gemini_post_with_retry`) | slower ingest | logs | retry/recover | provider pacing, quota alarms |
| Provider outage (generation) | except → schema-stable safe no-answer, **never cached** (`chat.py:293`) | "try again" | audit `provider_unavailable` | graceful | multi-provider failover (router), retrieval-only mode |
| Embedding failure | ingestion raises → doc `failed` (rolled back); query embed degrades to hash + `model_status` | degraded/failed | logs, status | honest notice | provider failover |
| Reranker missing | `get_local_reranker` raises unless injected | chat error | startup/test | weights baked in image | image guarantees presence |
| No relevant chunks | model emits exact refusal → concise no-answer | honest refusal | audit | correct | + retrieval recall metric |
| Wrong document retrieved | rerank + grounding + citation gate reduce; not eliminated | possible off-answer | grade sample | evidence controls | human review, feedback loop |
| Unsupported numeric claim | `numeric_claims_supported` fails → filtered | safe fallback | audit | deterministic | (already strong) |
| Invalid citation marker | presenter drops `[cite:N]` not in candidates | clean refs | test | deterministic | (already strong) |
| Prompt-injected document | `sanitize_tool_result` + leak canaries + output validation | contained | canary fail | deterministic backstop | red-team suite |
| Duplicate request | UNIQUE idempotency key → poll for original (`_wait_for_duplicate`) | one answer | IntegrityError | correct | idempotent by construction |
| Duplicate upload | content-hash dedup returns existing (`routes.py:99`) | no re-work | dedup flag | correct | same |
| Backend restart mid-ingest | **doc stranded in `processing`** — no reaper | doc never ready | none automatic | **[LIMIT]** re-upload | SQS visibility timeout + reaper Lambda |
| Missing source file | `resolve_document_pdf_path` not found → `failed` | doc failed | logs | volumes prevent it | S3 durability + reconciliation |
| Container recreation | named volumes keep DB+uploads+images consistent (`08`) | none | — | fixed | S3/RDS (state off containers) |
| Disk full (page images) | writes fail → rasterization error recorded, continues | partial images | logs | — | S3 + lifecycle policies |
| Memory exhaustion / OOM | container killed (no compose limits set) | crash/restart | `restart: always` | **[LIMIT]** none | task memory sizing, limits |
| Very large / scanned PDF | page cap; OCR per low-yield page in-process | slow ingest | logs | bounded | worker fleet, per-page timeout |
| OCR timeout | per-page try/except appends warning, continues | missing text | warnings | graceful | timeout + retry in worker |
| Stale cache after doc delete | **[LIMIT]** cached answers not invalidated on delete | stale answer to TTL | none | TTL bound | corpus-version cache keys |
| Browser CORS failure | allow-list misconfig → blocked; `UnhandledErrorMiddleware` keeps CORS on 500s | clear error | browser console | correct | per-env origins |
| Port 5432 conflict | compose publish collides with host Postgres | up fails | startup | documented | don't publish DB port in prod |
| Frontend up, backend unhealthy | chat calls fail; UI shows honest reach-service message | clear error | health | copy | ALB health gating |
| Chainlit→backend failure | httpx error → honest message; 202 → "still working" | clear error | logs | correct | retries/backoff |
| Slow no-answer path | evidence gate refuses *before* retrieval/generation for external facts | fast refusal | audit | optimized | — |
| CI runner disk full | `Free disk space` step removes dotnet/android/ghc | build ok | CI | handled | — |

## Top 10 performance bottlenecks (ranked, this system)
1. **Embedding provider rate limits** during ingestion (Gemini free tier) — paced + retried.
2. **OCR + rasterization** on scanned PDFs — CPU-heavy, in-process.
3. **Cross-encoder inference** — synchronous, per query (bounded to ≤20 candidates).
4. **pgvector HNSW queries** as the corpus grows — `ef_search` recall/latency trade.
5. **Large context assembly** — mitigated by `compact_chunk` token budgeting.
6. **LLM generation latency** — the dominant chat-turn cost when not cached.
7. **Connection-pool pressure** under concurrency — 30/process; duplicate-poll frees connections.
8. **Container image build time** — ~2.7 GB backend image (torch); CI frees disk.
9. **External model cost** — router picks cheapest configured provider.
10. **In-process ingestion competing with API traffic** — the #1 architectural bottleneck; the
    reason production splits workers.

## Recovery runbook snippets (say these)
- **Doc stuck in `processing`:** today — re-upload (dedup deletes the `failed`/re-ingests) or reset
  the row; production — SQS visibility timeout re-delivers, a reaper Lambda flips stale rows.
- **After pytest dropped tables:** `alembic upgrade head` + restart (the UI literally tells the user
  this).
- **Provider outage:** answers degrade to safe no-answers (never cached); flip to another configured
  provider via the router; optionally serve retrieval-only.
