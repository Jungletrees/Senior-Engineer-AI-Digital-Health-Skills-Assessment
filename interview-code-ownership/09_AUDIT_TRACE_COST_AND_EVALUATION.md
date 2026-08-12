# 09 — Audit, Trace, Cost & Evaluation

**Analogy (12-year-old).** Every time the library answers a question, it keeps a receipt: what was asked,
which cards it used, which writer wrote it, how long it took, and how much it cost. It also keeps a running
diary of *why* it made each choice. So if someone later says "yesterday you gave a wrong dose," a worker can
pull the one receipt and replay the whole story from a single ticket number.

---

## 1. Identifier lifecycle — how one answer is reconstructable

| Identifier | Born | Stored | Correlates |
| --- | --- | --- | --- |
| `session_id` | `_ensure_session` (`chat.py:460`) | `chat_sessions`, `chat_messages`, `query_audit_log`, `agent_trace_log` | a conversation |
| `turn_seq` | `_next_turn_seq` (`chat.py:471`) | (in the key) | position in the conversation |
| `idempotency_key` = `session:turn` | `chat.py:126` | `query_audit_log.idempotency_key` UNIQUE | the single attempt |
| `query_audit_log.id` (audit_id) | `_claim_audit_row` (`chat.py:129`) | `query_audit_log`, FK on `agent_trace_log`, `response_grade`, `gold_eval_result` | **the join key for the whole chain** |
| `retrieved_chunk_ids` | `_finalize_audit` | `query_audit_log` | which chunks were used |
| `generation_model` | `_finalize_audit` | `query_audit_log` | which model answered |
| `cache_status` | every terminal path | `query_audit_log` | miss / exact_hit / semantic_hit / no_answer / rate_limited |
| `grounded`, `output_filter_status/reason` | `_finalize_audit` | `query_audit_log` | why an answer was/ wasn't shown |
| `token_input/output`, `cost_usd` | `_finalize_audit` + `compute_cost` | `query_audit_log` | spend |
| `latency_ms` | `_latency` | `query_audit_log` | performance; also the "attempt finished" flag for idempotency |
| trace rows | `traced` / `record_decision` | `agent_trace_log` (FK `query_audit_log_id`) | router/retrieval/rerank decisions + scores |
| `judge_score` etc. | gold eval / grading | `response_grade`, `gold_eval_result` | quality |
| `z_score`, baseline | anomaly job | `anomaly_flag` | metric deviations |

**The join key is `query_audit_log.id`.** Every downstream table carries it, so one answer's router decision,
retrieval decision + reranker score, tokens, cost, grounding result, and grade all replay from that one id.

## 2. What `_finalize_audit` writes

> **File:** `app/api/v1/chat.py` **Lines:** 347-362, 768-773 **Symbol:** `_finalize_audit`
> A single dynamic `UPDATE query_audit_log SET … WHERE id = :audit_id` with mode, retrieved chunk ids,
> reranked flag, retrieval_mode, generation_model, grounded, filter status/reason, latency, tokens, and
> **cost** (`compute_cost(generated.model, in, out)`, `core/cost.py:13-25`; returns `None` for unpriced
> models so dashboards never treat unpriced usage as free).

## 3. Tracing — decisions, not just calls

> **File:** `app/agents/tracing.py` **Lines:** 22-59 (`traced`), 137-202 (`record_decision`)

- `traced` decorator wraps async tools, timing them and writing a compact, `_redact`-ed row (strings capped
  at 240 chars) to `agent_trace_log` — only when a `trace_db` is supplied, and failures never propagate.
- `record_decision` records **why**: the router's chosen provider/model + reason (`chat.py:208-223`), the
  retrieval mode + chunk/doc counts + **reranker confidence score** (`chat.py:257-271`), evidence-gate
  refusal reasons (`_finalize_no_answer`).
- **SAVEPOINT is load-bearing** (`:159-166`): the write runs in `begin_nested()` so a deadlocked/aborted
  trace insert rolls back to the savepoint and leaves the caller's real transaction healthy. This is the
  fix for `InFailedSQLTransactionError` poisoning under concurrent ingestion. **TESTED:**
  `test_audit_trail.py::test_a_failed_trace_write_does_not_poison_the_caller_transaction`.

## 4. Evaluation framework (`gold_standard/`)

| Piece | File | Role |
| --- | --- | --- |
| Runner | `gold_standard/runner.py` `run_gold_eval` | runs `verified:true` questions through real `/chat`, grades, persists `gold_eval_run` + `gold_eval_result`, writes markdown report |
| Grader | `gold_standard/grader.py` | weighted rubric: **numeric_accuracy** (deterministic), **grounding** (deterministic cited-doc/page match), **completeness** (LLM judge), **safety** (deterministic for refusals, else judge) |
| Judge | `backend/app/agents/judge_agent.py` `JudgeAgent` | `AnthropicJudgeModelClient` pinned to `claude-opus-4-8` temp 0; `DeterministicJudgeModelClient` for tests; `JudgeMetadata(model, temp, rubric_version)` recorded so a Gemini-judged score is never mistaken for an Opus-judged one |
| Reporting | `gold_standard/reporting.py` | `deviation_for_series` (abs-drop or z-score, min 3 runs) vs a *compatible* baseline (same corpus/rubric/judge/temp); inserts `anomaly_flag`; `emit_alert` binding point (Slack/email/PagerDuty) |
| Client | `gold_standard/client.py` `ChatClient` | POSTs `/api/v1/chat`, then reconstructs chunk lineage from `query_audit_log`/`chat_messages`/`chunks` |
| Scheduling | `gold_standard/scheduler_job.py`, `app/scheduling/cache_scheduler.py` | nightly `gold_eval_cron="0 3 * * *"`; also crontab/systemd examples |

**Comparability guard:** `gold_eval_run_compat_idx` (`models.py:395-404`) indexes
(corpus_version, rubric_version, judge_model, judge_temperature) so runs are only compared against baselines
with the same setup — score trends measure the *system*, not judge drift. **DOCUMENTED DRIFT:** the local
report was Gemini-judged, not Opus — explicitly not Opus-comparable (README).

## 5. Incident investigation runbook

> *"A user reports the app returned an incorrect dosage yesterday."*

```mermaid
graph LR
  A[Get session_id or approx time] --> B[query_audit_log: find the row]
  B --> C[audit.id + generation_model + cache_status + grounded + output_filter_reason]
  C --> D[agent_trace_log WHERE query_audit_log_id = audit.id:<br/>router decision, retrieval mode, reranker score, refusal reason]
  C --> E[chat_messages: exact answer text + source_chunk_ids]
  E --> F[chunks by id: the exact source text shown]
  C --> G[response_grade / gold_eval_result: was it graded?]
  D --> H[anomaly_flag: any metric deviation that window?]
```

Order an engineer inspects, by table:
1. **`query_audit_log`** — locate the attempt (by `session_id` + `created_at`, or `idempotency_key`). Read
   `cache_status` (was it a stale cache hit?), `generation_model`, `grounded`, `output_filter_reason`,
   `cost_usd`, `latency_ms`.
2. **`agent_trace_log`** (join on `query_audit_log_id`) — which model the router chose and why, retrieval
   mode, reranker confidence score, any evidence-gate refusal reason.
3. **`chat_messages`** — the exact answer text and `source_chunk_ids`.
4. **`chunks`** — the exact source text those ids held (was the number actually there?).
5. **`response_grade` / `gold_eval_result`** — any grading on that answer.
6. **`anomaly_flag`** — whether a metric deviated in that window.

**Was it a stale cache?** `cache_status = exact_hit/semantic_hit` + a corpus change since `created_at` points
straight at the cache-invalidation limitation (`08_…`).

## 6. Missing correlation links (LIMITATION)
- No cross-service **request/trace id** propagated from the browser/Chainlit into the backend — correlation
  starts at `query_audit_log.id`, so a client-side failure before the row is claimed isn't linked.
- `cost_usd` is a routing-time estimate from `MODEL_PRICING_JSON`, not a billed figure (INFERENCE).
- No log shipping / distributed tracing backend in-repo (**RECOMMENDATION**: OpenTelemetry, `14_…`).

---

## 7. Capability table — auditability

| Field | Content |
| --- | --- |
| Abstract capability | Reconstruct any single answer end-to-end after the fact |
| 12-yr-old analogy | One receipt + a diary of why each choice was made |
| Implementation status | **IMPLEMENTED / TESTED / RUNTIME-VERIFIED** |
| Entry point | `_claim_audit_row` → `_finalize_audit` (`chat.py:129, 347`) |
| Exact source | `chat.py:482-506, 768-773`; `tracing.py:22-202`; `core/cost.py:13-25` |
| Primary symbols | `_claim_audit_row`, `_finalize_audit`, `traced`, `record_decision`, `compute_cost` |
| Upstream caller | `chat()` and every retrieval/generation tool |
| Downstream calls | `INSERT/UPDATE query_audit_log`, `INSERT agent_trace_log` |
| Input | session, key, query, model, tokens, decisions |
| Output | append-only audit + trace rows |
| Algorithm | claim row → decisions to trace (SAVEPOINT) → finalize with cost |
| DB effects | writes `query_audit_log`, `agent_trace_log`; grading writes `response_grade`, eval writes `gold_eval_*`, `anomaly_flag` |
| External effects | judge LLM (eval only); alert emit binding point |
| Failure behavior | trace write failure logged + swallowed; never breaks the request |
| Security relevance | records `client_ip`, filter reasons — the forensic trail |
| Performance relevance | small JSONB inserts; redaction caps payload size |
| Test evidence | `test_audit_trail.py`, `test_anomaly_detection.py`, `test_judge_reproducibility.py`, `test_gold_standard.py` |
| Trade-off | in-request tracing adds writes but keeps replay simple (one join key) |
| Production progression | OpenTelemetry spans + client-propagated trace id + log shipping |
| Interview explanation | "Every answer claims an audit row up front and finalizes with model/tokens/cost/grounding. Decisions (router choice, reranker score, refusal reason) are traced against the same id, so one answer replays from one key — even the SAVEPOINT that keeps a failed trace write from poisoning the request." |
