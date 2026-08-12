# 05 — Chat / RAG Flow Deep Dive

Traced from `POST /api/v1/chat` (`backend/app/api/v1/chat.py:chat`) end to end. This is the file
the panel will push hardest on; know each stage's *purpose*, *cost*, and *failure behavior*.

## Stage-by-stage (in execution order, with line anchors)

| # | Stage | File:symbol | Deterministic? | LLM? | Purpose / failure behavior |
|---|---|---|---|---|---|
| 1 | Auth (optional) | `chat.py:118` `require_auth` | yes | no | Only if `anonymous_chat_allowed=False`. |
| 2 | Ensure session | `chat.py:_ensure_session` | yes | no | Create or upsert `chat_sessions` row. |
| 3 | Turn seq + idempotency key | `chat.py:125` (`{session}:{turn_seq}`) | yes | no | Deterministic key = user-turn count + 1. |
| 4 | Claim audit row | `chat.py:_claim_audit_row` | yes | no | INSERT `query_audit_log` with UNIQUE `idempotency_key`. Duplicate → `IntegrityError` → `_wait_for_duplicate`. |
| 5 | Input validation | `guardrails.validate_chat_message_for_audit` | yes | no | ≤4000 chars, no null bytes → else audit `validation_rejected`. |
| 6 | Rate limit | `rate_limit.enforce_chat_rate_limit` | yes | no | Per-session (30/h) + per-IP (100/h) counts over `query_audit_log`; sets `Retry-After`. |
| 7 | Cache lookup | `chat.py:_lookup_cache` → exact then semantic | yes | embed only | Exact hash hit, else pgvector semantic hit ≥ 0.92. Hit → finalize, cost 0. |
| 8 | Query analysis | `query_analysis.analyze_query` | yes | no | Intent + aliases + numeric flag (pure, no DB). |
| 9 | Pre-retrieval evidence gate | `evidence_gate.pre_retrieval_decision` | yes | no | `OUT_OF_SCOPE_CURRENT_FACT` → refuse before any retrieval (cheapest no-answer). |
| 10 | Document readiness check | `chat.py:_document_status_counts` | yes | no | 0 indexed → "upload first" or "still preparing". |
| 11 | Model-router decision (audited) | `model_router.resolve(Task.CHAT)` | yes | no | Records chosen provider/model + reason to trace. |
| 12 | Conversation context | `conversation.load_conversation_context` | mostly | fast-model summary if long | Window of recent turns; summarizes when over token trigger. |
| 13 | Required-doc resolution | `chat.py:_resolve_required_documents` | yes | no | Multi-doc/all-docs → per-document retrieval quotas. |
| 14 | Retrieval cascade | `retrieval_agent.run_retrieval_cascade` | yes (+optional expansion) | expansion only | hybrid search → rerank; low confidence → 1 bounded LLM query-expansion pass. |
| 15 | Evidence completion | `retrieval/evidence_completion.complete_evidence_chunks` | yes | no | Fills adjacent/needed chunks before generation. |
| 16 | Post-retrieval gate | `evidence_gate.post_retrieval_decision` | yes | no | NUMERIC_FACT with zero digits in evidence → refuse before generating. |
| 17 | Prompt assembly | `orchestrator.assemble_generation_payload` | yes | no | Context blocks `<context id=N source= page=>`, sanitized, cache_control on system. |
| 18 | Generation | `generation_client.generate` | no | **yes** | The one genuinely generative call. Any exception → schema-stable safe no-answer, never cached. |
| 19 | Presentation | `chat.py:_present` → `response_presenter.present_answer` | yes | no | Validate `[cite:N]`, strip source-openings, render superscripts, build references. |
| 20 | Output filter | `guardrails.filter_output` | yes | no | Lexical grounding ≥0.15 + numeric grounding + leak canaries + PII-introduction → else safe fallback. |
| 21 | Citation gate | `chat.py:397` `require_sentence_citations` | yes | no | No surviving citation → concise no-answer (not an empty reference list). |
| 22 | Cache write | `cache.exact/semantic.write_*` | yes | embed only | Only `passed` + cited answers are cache-eligible. |
| 23 | Persist turn + audit | `_insert_turn_messages`, `_finalize_audit`, `compute_cost` | yes | no | Messages, chunk ids, tokens, cost, latency; single COMMIT. |

## Why each stage exists (and whether it could be removed)

- **Idempotency (4):** a retried/duplicated POST must not double-charge a generation or write two
  answers. Removable only if you accept duplicate work; keep it. *Could be removed in a trivial
  demo, not here.*
- **Two-layer cache (7):** exact hash for verbatim repeats (free), semantic for paraphrases. The
  key includes `embedding_model` (`semantic.py:47`), so vectors are never compared across models —
  this is the correctness bug it exists to prevent (`test_semantic_cache_model_scope.py`).
- **Evidence gate (9,16):** turns predictable no-answers into fast, cheap refusals. Deliberately
  conservative: pre-gate only fires on high-precision external-fact markers; post-gate only on
  NUMERIC_FACT with no digits at all — a false refusal is worse than a missed one
  (`evidence_gate.py` docstring).
- **Rerank inside cascade (14):** bi-encoder recall is cheap but noisy; the cross-encoder reads
  query+passage together and its top score is the end-to-end confidence signal that gates
  expansion and is audited per query.
- **Presentation + filter + citation gate (19-21):** the safety core. Even a fluent answer is
  discarded if it isn't lexically grounded, states an unsupported number, leaks internals,
  introduces PII, or has no surviving citation.

## The citation contract (the thing to explain best)

1. Backend enumerates retrieved chunks as candidates numbered 1..N
   (`response_presenter.build_citation_candidates`).
2. The system prompt tells the model: cite each factual sentence with `[cite:N]` using **only the
   ids you were given**, and "never invent an id, a document name, a page number, or a reference
   list; the application builds the reference list itself" (`orchestrator.STABLE_SYSTEM_PREFIX`).
3. `present_answer` parses `[cite:N]`, **drops any N not in the candidate set**, renumbers the
   survivors sequentially, moves markers to sentence end, renders Chicago superscripts, and builds
   each reference line from **chunk metadata only** (`reference_line()`).
4. On a cache hit, the reference list is *rebuilt* from the stored `source_chunk_ids`
   (`chat.py:_citations_for_chunk_ids`), and a chunk whose document was deleted simply drops out,
   with the list renumbered so there's never a gap.

**Panel line:** "The model may only point at evidence cards the backend handed it; it is never
allowed to print its own catalogue entry. Invalid markers are dropped, and the reference text is
built from chunk metadata, so a fabricated filename or page can't reach the user."
(Verified by `test_response_presenter.py`: invalid `[cite:99]` dropped, model-invented reference
list discarded.)

## Failure behaviors you can quote

| Failure | Code path | User sees | Cached? |
|---|---|---|---|
| Retrieval throws | `orchestrator.RetrievalUnavailableError` → `_finalize_no_retrieval` | "couldn't search right now" | no |
| Generation provider fails | `chat.py:293` except → `_finalize_no_answer(provider_unavailable)` | safe retry message | **no** |
| No relevant chunks (off-topic) | model emits the exact refusal sentence; `is_no_answer` detects it | concise no-answer | no |
| Unsupported number in answer | `numeric_claims_supported` fails → `filter_output` filtered | safe fallback | no |
| Answer with no valid citation | `require_sentence_citations` | concise no-answer | no |
| Duplicate in-flight request | `_wait_for_duplicate` polls, releases connection each 0.25s | replayed answer or 202 | n/a |

## Determinism map (what the panel loves)
Of 23 stages, exactly **one** calls a generative LLM for the answer (stage 18). Query expansion
(14) and conversation summary (12) are the only other model calls, both bounded and optional.
Everything else — routing, gating, fusion, rerank scoring math, citation validation, numeric
grounding, caching keys, rate limits — is deterministic Python/SQL. This is the backbone of the
"we don't use an LLM where code is more reliable" story (see `24`).
