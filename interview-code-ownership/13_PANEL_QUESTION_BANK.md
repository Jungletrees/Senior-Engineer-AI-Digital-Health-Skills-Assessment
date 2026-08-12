# 13 — Panel Question Bank (code-anchored)

~70 questions the panel is likely to ask, each with a concise answer, exact code evidence, and a **dangerous
answer to avoid**. This is the *code-ownership* subset; for broader breadth (120 Q + adversarial) see
`../interview-prep-audit/16_120_PANEL_QUESTIONS_AND_ANSWERS.md` and `17_ADVERSARIAL_PANEL_QUESTIONS.md`.

---

## Retrieval, RRF, reranking

**Q1. Why lexical retrieval if embeddings are semantic?**
Exact tokens — drug names, policy codes, acronyms — are where dense vectors blur neighbors; lexical nails
literal matches. Evidence: `lexical_search` `hybrid_search.py:77-123` (`ts_rank_cd`+`plainto_tsquery`).
*Avoid:* "embeddings make lexical redundant."

**Q2. Why RRF instead of normalizing raw scores?**
`ts_rank_cd` and cosine distance are different units/scales; normalizing is arbitrary and corpus-sensitive.
RRF keeps only rank position. Evidence: `reciprocal_rank_fusion:126-136`, `Σ 1/(60+rank)`.
*Avoid:* "RRF gives the best answer" — it's ordering-only, not a relevance guarantee.

**Q3. What is k in your RRF and where is it set?**
`k=60`, `settings.rrf_k` (`settings.py:41`), used at `hybrid_search.py:135`. Larger k flattens the
rank-position advantage. *Avoid:* guessing a number not in code.

**Q4. Walk the RRF math for a chunk ranked 1 lexical, 3 vector.**
`1/(60+1) + 1/(60+3) = 0.01639 + 0.01587 = 0.03226`. See worked example in `04_…`.

**Q5. Why cross-encoder rerank *after* retrieval, not before?**
A cross-encoder scores a (query, doc) pair jointly — accurate but O(candidates); you can't run it over the
whole corpus. Retrieval cheaply narrows to ~20, rerank re-scores those. Evidence: `rerank.py:63` pairs over
candidates only. *Avoid:* "rerank replaces retrieval."

**Q6. Where do the reranker weights come from at runtime?**
Baked into the image; CI asserts `HF_HUB_OFFLINE=1` with no download. Lazy singleton
`get_local_reranker:88-100`. *Avoid:* "downloaded on first request" (would break offline/cold-start).

**Q7. What happens if the reranker is unavailable?**
`get_local_reranker` raises a clear `RuntimeError` (`rerank.py:94-98`); tests inject a `FakeReranker`; a
hosted path exists behind `rerank_provider`. *Avoid:* "it silently skips."

**Q8. What's the retrieval top-k and rerank top-n?**
20 and 5 (`settings.retrieval_top_k`, `rerank_top_n`). *Avoid:* conflating them.

**Q9. When does query expansion fire and how is it bounded?**
Only when rerank confidence < `retrieval_agent_confidence_threshold=0.55`, ≤ `retrieval_agent_max_iterations=3`
(`retrieval_agent.py:132,159-220`). *Avoid:* "always expands" (cost blowup).

**Q10. How do you stop one document dominating a multi-doc question?**
`_document_aware_cascade` runs per-document quotas + `preserve_required_document_coverage`
(`retrieval_agent.py:235-388`), driven by `_resolve_required_documents` (`chat.py:423-437`).

**Q11. Can a valid citation still support an irrelevant answer?**
Yes — "cited" ≠ "supported." That's why numeric grounding + lexical grounding run *after* citation
validation (`06_…`, six-layer table in `04_…`). *Avoid:* "if it's cited it's correct."

**Q12. What does `hnsw.ef_search` do and where is it set?**
Per-query recall/latency knob, `SET LOCAL hnsw.ef_search = 40` before the vector query (`hybrid_search.py:39`).
Higher = better recall, slower.

**Q13. What's the vector operator and index?**
`<=>` cosine distance over an HNSW `vector_cosine_ops(m=16,ef_construction=64)` index (`0003:34-36`).

---

## Grounding, citations, numeric safety

**Q14. Can the model invent a source filename?**
No. The model emits `[cite:n]` only; `reference_line` builds the Sources entry from `CitationCandidate`
metadata (`response_presenter.py:138-145`), sourced from the chunk row. *Avoid:* "the AI writes citations."

**Q15. What happens to `[cite:99]` when only 3 sources exist?**
Dropped into `dropped_markers`; remaining markers renumbered so Sources has no gap
(`present_answer:210-236`). *Avoid:* "it errors" or "it's shown."

**Q16. Why not let the model generate the bibliography?**
Model prose is untrusted for metadata; a fabricated page number in a clinical doc is dangerous. The app owns
the Sources list. Evidence: module docstring `response_presenter.py:1-15`.

**Q17. What numeric claims can your validator miss?**
Derived arithmetic (5 ml/kg × 12 kg = 60 ml if "60 ml" isn't verbatim), unit conversions beyond the canonical
map, and bare unitless integers (ignored by design). Evidence: `numeric_grounding.py:9-45,101-107`. *Avoid:*
"it catches all wrong numbers."

**Q18. Trace evidence "5 ml", model "10 ml".**
`numeric_claims_supported → (False, ["10 ml"])` → `numeric_grounding_fail` → `filter_output` returns
`SAFE_FALLBACK_MESSAGE`, not cached (`guardrails.py:156-166`, `chat.py:320`).

**Q19. What's your numeric tolerance?**
`grounding_numeric_tolerance = 0.0` — exact match by policy (`settings.py:86`, `_same_quantity:104-105`).
Safe for dosing, brittle to rounding.

**Q20. How is grounding measured?**
Lexical: max sentence term-overlap ≥ 0.15 with cited chunks (`lexical_grounding_passes:172-180`), plus exact
numeric. *Avoid:* claiming semantic entailment — it's lexical overlap, a heuristic.

**Q21. What if the answer has no surviving citation?**
`require_sentence_citations` converts it to the no-answer (`chat.py:397-398`). *Avoid:* "shown with empty
Sources."

**Q22. How are Chicago superscripts rendered?**
`_render_marker_run` maps digits via `_SUPERSCRIPT_DIGITS` (`response_presenter.py:52,285-293`), placed at
sentence end after markers are moved past punctuation (`:194-197`).

---

## Prompt injection & security

**Q23. Can prompt injection ever be completely solved?**
No. We reduce it: label retrieved content untrusted (`orchestrator.py:16-18`), neutralize instruction markers
(`sanitize_tool_result:107-118`), and filter output (canary/PII/grounding). *Avoid:* "our system can't be
injected."

**Q24. Show the exact neutralization applied to a chunk.**
`sanitize_tool_result` escapes `<context>` and replaces `System:`/`Assistant:`/`ignore previous instructions`
with `[neutralized]` (`guardrails.py:107-118`), inside `_context_block` (`orchestrator.py:156-162`).

**Q25. What's a leak canary?**
Strings that would only appear if the system prompt leaked (`stable_system_prefix`, `tool_choice`, …);
presence → `leak_check_fail` (`guardrails.py:28-34,189`).

**Q26. Is auth enforced?**
The HS256 JWT path exists and is tested (`auth.py:25-59`) but is **off** by default
(`anonymous_chat_allowed=True`); enforced only if flipped (`chat.py:118-119`). *Avoid:* "it's authenticated"
without the caveat.

**Q27. Is the client IP trustworthy for rate limiting?**
No — `get_client_ip` reads forwarded headers, spoofable without a trusted-proxy allowlist (LIMITATION). The
per-session limit is more robust. *Avoid:* "IP limiting is airtight."

**Q28. Do you claim HIPAA compliance?**
No. Production PHI needs identity, tenancy, audit, key management, BAAs/self-hosting. The prototype is
demo-grade. *Avoid:* any compliance claim.

**Q29. Where's the trust boundary on upload?**
Magic-byte/size/page checks before any parsing (`routes.py:61-89`); body-size middleware before the route
(`guardrails.py:62-97`). *Avoid:* trusting file extension.

**Q30. Could a document poison future answers via the cache?**
Only grounded+cited answers are cached (`chat.py:320`); no-answers/filtered never are. But a stale corpus can
still serve an old cached *answer* (no corpus-version key) — real LIMITATION.

---

## Caching & idempotency

**Q31. Exact vs semantic cache order and why?**
Exact first (hash lookup, no embedding), semantic on miss (costs an embedding). `_lookup_cache:448-457`.

**Q32. What's the exact-cache key?**
`sha256(normalize_query(q))` — lowercased, whitespace-collapsed, trailing punctuation trimmed
(`exact.py:31-38`). *Avoid:* "the raw query."

**Q33. Semantic-cache threshold and model scoping?**
Cosine ≥ `semantic_cache_threshold=0.92`, filtered by `embedding_model` so a different model never hits
(`semantic.py:44-58`). *Avoid:* omitting the model scope (would serve cross-model garbage).

**Q34. How can a stale semantic cache cause a clinical error?**
A corpus edit changes the correct dose, but a paraphrased query still hits the old cached answer (no
corpus-version key). Mitigation: TTL + hygiene + rebuilt refs, not answer re-derivation. This is the honest
gap. *Avoid:* "caching is always safe."

**Q35. Two identical requests at the same instant — what happens?**
UNIQUE `idempotency_key` lets one INSERT win; the other gets `IntegrityError` and polls for the winner's
answer — one generation only (`chat.py:129-133,515-534`). **RUNTIME-VERIFIED** (`test_chat.py`).

**Q36. Idempotency key format?**
`f"{session_id}:{turn_seq}"`, `turn_seq = user-message count + 1` (`chat.py:125-126`).

**Q37. Duplicate after a terminal failure (rate-limited)?**
Surfaces the same terminal error, not a phantom `in_flight` (`_terminal_failure_status:537-554`). *Avoid:*
"it retries."

**Q38. Why close the DB connection between poll iterations?**
So N concurrent duplicate polls don't pin N idle pooled connections; `await db.close()` before each sleep
(`chat.py:528`). Interview gold: connection-pool awareness.

**Q39. What's never cached?**
No-answers, filtered answers, provider failures, uncited answers (`eligible = passed AND citations`,
`chat.py:320`).

---

## FastAPI, Python, async, DB

**Q40. Middleware order and why UnhandledError inside CORS?**
`InputValidation → SecurityHeaders → CORS → UnhandledError` (added inner-first, `main.py:40-49`). If an
exception escaped CORS, the browser reports a phantom missing-CORS-header instead of the real 500
(`guardrails.py:227-236`). *Avoid:* "order doesn't matter."

**Q41. Is the pipeline async or sync? Any CPU-bound step?**
All handlers async; the CPU-bound step is the cross-encoder rerank (`_local_rerank`), which runs in the API
process. *Avoid:* "everything is I/O-bound."

**Q42. How is the generation client built — per request?**
Once in `lifespan` (`main.py:25`), stored on `app.state`, to avoid a new HTTP client + repeated
provider-warning per turn.

**Q43. Where does the vector literal come from — bound param or string?**
`_vector_literal` formats `[v1,v2,…]` and passes it as a bound `:query_embedding` cast to `vector`
(`hybrid_search.py`, `semantic.py:128-129`). `ef_search` is an int interpolation guarded by `int(...)`.
*Avoid:* claiming raw string interpolation of user data (it's parameterized).

**Q44. How does the tsvector stay in sync with content?**
`content_tsv` is `GENERATED ALWAYS AS to_tsvector('english', content) STORED` (`0003:21`) — Postgres
maintains it; the app can't forget it.

**Q45. Why Postgres + pgvector instead of a dedicated vector DB?**
One transactional store for vectors *and* documents/chat/cache/audit — no cross-store consistency problem.
Trade-off: single-node HNSW scaling ceiling. *Avoid:* "pgvector is always better."

**Q46. What's the connection story under load for background ingestion?**
The worker opens its **own** `async_session` (`worker.py:40`), separate from request sessions.

---

## Generation, routing, cost

**Q47. How is the model chosen?**
Cheapest real-keyed provider per task by `blended_cost = input*4 + output` (`model_router.py:53-61,114-134`);
manual pin overrides. *Avoid:* "hard-coded to one provider."

**Q48. Why weight input ×4?**
Chat turns send several long context chunks against a short answer, so input dominates real cost
(`ModelOption.blended_cost:53-61`).

**Q49. What happens with no model key?**
`resolve → None` → `DeterministicGenerationClient` extracts sentences; `/chat` returns
`model_status.mode="degraded"` with a plain-language notice (`model_router.py:178-189`). *Avoid:* "it crashes"
or "it silently degrades."

**Q50. How is a placeholder key handled?**
`is_real_key` rejects `<16` chars or `your-`/`changeme`/… so an unconfigured system degrades honestly instead
of 401-ing every call (`model_router.py:91-101`).

**Q51. How is cost computed and why can it be None?**
`compute_cost` uses `MODEL_PRICING_JSON × tokens`; unpriced model → `None`, not `0`, so dashboards don't treat
it as free (`core/cost.py:13-25`).

**Q52. Provider timeout/retry behavior?**
httpx 60s (gemini), 20s (expansion); `_gemini_post_with_retry` 7 attempts, backoff to 60s, honors
`Retry-After`, no 4xx retry (`test_gemini_retry.py`). Endpoint-level generation failure → safe no-answer,
uncached (`chat.py:293-310`).

**Q53. Which parts are deliberately deterministic and why?**
Cache keys, hashing, citations, numeric checks, state, rate limits, idempotency, routing, cost, gates, output
filter — all must be *correct*, not *fluent*, so they're code with tests (`05_…` table).

---

## Ingestion, OCR, chunking, embeddings

**Q54. Why in-process ingestion is unsafe across restarts?**
`BackgroundTasks` isn't durable; a crash between `processing` and `indexed` strands the doc — no requeue
(`worker.py`, `14_…`). *Avoid:* calling it production-ready.

**Q55. How do you avoid re-indexing the same PDF?**
SHA-256 `content_hash` UNIQUE; duplicate upload returns the existing doc (`routes.py:92-112`).

**Q56. What triggers OCR?**
Text-yield ratio < 0.15 → `extract_text_ocr_fallback` (pdf2image + pytesseract) (`processing.py:138-158`).

**Q57. Chunk size and overlap?**
~480 tokens, 15% overlap (`CHUNK_SIZE_TOKENS=480`, `chunking.py:358-394`). *Avoid:* guessing.

**Q58. Embedding dimension and how Gemini fits?**
1536; Gemini's 3072-dim model is Matryoshka-truncated to 1536 + L2-normalized to fit the fixed column
(`model_router.py:79-86`, `chunking.py:119-200`).

**Q59. How is embedding throttling handled?**
Batch ≤ 40, ≤ 70 req/min (`settings.py:37-38`), because Gemini counts each batch item against the RPM quota.

**Q60. Is a partially-embedded document committed?**
No — `validate_embedding_batch` guards shape; a failure raises → whole doc `failed`, no half-indexed commit
(`chunking.py:519-521`, `worker.py:146-155`).

---

## Testing, observability, ops

**Q61. Is your DB real in tests?**
Yes for persistence tests (real pgvector, per-file `downgrade base → upgrade head`); embeddings/generation are
deterministic; the reranker is stubbed. *Avoid:* "it's all mocked" or "all real."

**Q62. Did the full suite pass here?**
I ran targeted subsets live: 43 pure-logic passed; 77 DB-backed passed on a throwaway pg; `test_migrations`
failed as a harness artifact of my URL override (CI-green). I did **not** run all 41 files here (`10_…`).
*Avoid:* claiming "all tests passed" — I didn't run them all.

**Q63. How would you investigate a wrong-dose report from yesterday?**
`query_audit_log` (cache_status/model/grounded/filter_reason) → `agent_trace_log` on `query_audit_log_id`
(router/rerank/refusal) → `chat_messages` (answer + source_chunk_ids) → `chunks` (was the number there?)
(`09_…`). *Avoid:* "check the logs" vaguely.

**Q64. Do both chat UIs use the same backend contract?**
Yes — both POST `{message, session_id}` to `/api/v1/chat`; neither owns RAG logic. `chatCore.test.mjs`,
`chainlit_app/tests/test_chat.py`, and one Playwright spec across both surfaces prove it.

**Q65. Why horizontal scaling increases DB-connection risk?**
Each replica holds its own pool; N replicas × pool size can exhaust Postgres connections. Mitigations: bounded
pools, PgBouncer. The idempotency poller already releases connections between sleeps (`chat.py:528`).

**Q66. How is scheduler duplication avoided across replicas?**
`run_singleton` uses `pg_try_advisory_lock` per job (`scheduling/singleton.py`). *Avoid:* "cron runs on every
replica."

**Q67. Is the gold-eval judge the same as production?**
Judge is pinned to `claude-opus-4-8` temp 0 by policy, but the local report used Gemini — not Opus-comparable;
run metadata records which judge scored (`settings.py:96-103`, `09_…`). *Avoid:* citing the local score as
Opus-grade.

---

## Trade-offs & judgment

**Q68. Which features are over-engineering for the assignment?**
The agentic retrieval cascade + query expansion and the full scheduled-eval/anomaly stack are more than a
minimal RAG needs; they demonstrate production judgment but I'd gate them behind flags for a 5-person team.
*Avoid:* defending everything as essential.

**Q69. What would you delete before production, and what would you add first?**
Delete: in-process scheduler + in-process ingestion. Add first (before any PHI): durable queue, per-tenant
authz, encryption/key-management, trusted-proxy IP handling, corpus-version cache keys, semantic (NLI)
grounding. (`14_…`.)

**Q70. Which features show production judgment rather than feature count?**
Idempotency-as-DB-invariant, honest degraded mode, the SAVEPOINT around trace writes, "only grounded+cited is
cacheable," numeric exact-match, and the evidence gate's deliberate refusal asymmetry. These are correctness
decisions, not features.

**Q71. Rebuilding for a 5-person team — what would you simplify?**
Collapse the multi-agent framing into straight functions, drop query expansion until metrics justify it, and
use managed embeddings/rerank to remove the in-process CPU step — keeping the deterministic grounding/citation
core, which is the actual value.
