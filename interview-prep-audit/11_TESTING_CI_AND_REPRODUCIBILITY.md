# 11 — Testing, CI & Reproducibility

## Test taxonomy (what each layer proves / doesn't)

| Layer | Files | Real DB? | Mocks | Proves | Does NOT prove |
|---|---|---|---|---|---|
| Unit / service | `test_query_analysis`, `test_numeric_grounding`, `test_chunk_strategy`, `test_response_presenter`, `test_model_router`, `test_cost` | no | providers, DB where needed | deterministic logic correctness | end-to-end integration |
| API / route | `test_documents`, `test_chat`, `test_auth`, `test_rate_limit` | yes (test DB) | providers | request/response contract, status codes | provider realism |
| DB / migration | `test_migrations`, `test_schema_constraints`, `test_rate_limit_indexes` | yes | — | schema up/down, constraints, indexes | prod-scale query plans |
| RAG integration | `test_rag_system_integration` (**17**) | yes, multi-doc pgvector | only cross-encoder + hosted embeddings | real hybrid+RRF+compaction+presenter+cache citation contract | hosted model quality |
| Provider boundary | `test_generation_provider` (**12**), `test_gemini_retry` (**7**), `test_judge_reproducibility` (**5**) | no | injected fake clients | request shapes, retries, placeholder-key rejection, judge pinning | live API behavior |
| Browser e2e | `frontend/e2e/chat-ui.spec.ts` (**16**) | live stack | — | both surfaces responsive + citations at 4 viewports | ingestion round-trip |
| Chainlit client | `chainlit_app/tests/test_chat.py` (**10**) | no | chainlit+httpx stubbed | client shape, citation mirroring, jargon guard | live backend |
| Evaluation | `test_gold_standard`, `test_golden_set`; `gold_standard/`; `scripts/rag_stress_benchmark.py` | live | judge optional | retrieval/citation/refusal/numeric regression signal | **clinical correctness** |

**Documented totals** (quoted, not re-run): backend **266 passed / 12 skipped**, frontend **24**
(CI text says 21 — drift, see below), chainlit **10**, playwright **16**, integration **17**, stress
**12/12 avg 94.44**.

## What the integration suite substitutes (be precise)
`test_rag_system_integration.py` drives the real `/api/v1/chat` against a real multi-document
pgvector corpus — real hybrid search, RRF, compaction, conversation window, guardrails, presenter,
caches. Only the **cross-encoder** (weights must not download) and **hosted embeddings** (network)
are substituted; generation uses the deterministic client, so the **citation contract is exercised
for real**. This is your strongest "the pipeline actually works" evidence.

## CI workflow (`.github/workflows/ci.yml`) — accurate reading
Five jobs behind a `verified` gate: `frontend` (npm ci, tsc, eslint non-blocking, tests, build) ·
`chainlit` (unittest with **no deps installed** — proves stubbing) · `backend` (`docker compose
build --no-cache`, stack up, health wait that *also* proves Alembic applied to an empty volume, a
guard that the reranker loads with `HF_HUB_OFFLINE=1`, full pytest, integration suite, **downgrade
base → upgrade head** reversibility) · `e2e` (cold full-stack build + Playwright, uploads report
artifact) · `verified` (needs all four).

**Cold-clone philosophy:** every job starts from a clean checkout; image jobs build `--no-cache` so
no layer is inherited — it reproduces what a reviewer hits first.

## The branch-filter matter — stated accurately (post-rename)
`ci.yml:11-16` triggers on `push: [master, "codex/**"]` and `pull_request: [master]`. The submission
branch was **renamed to `main` on GitHub**, which none of those filters match.
- The submitted **commits were built on the `codex/**` history**, so CI *did* run against this exact
  code; renaming the branch does not delete past runs. **The application was tested.**
- **Going forward**, pushes to `main` won't trigger CI, and PRs still target `master`. This is a
  **repository-maintenance gap**, not evidence the code is untested.
- **Fix:** add `main` to the push filter and PR base (and make `main` default):
  `push: [main, master, "codex/**"]`, `pull_request: [main, master]`.

**Panel line:** "CI ran green on the commit history while it lived on the `codex/**` branch. After I
renamed the branch to `main` for submission, the workflow's branch filter no longer matches it, so
new pushes won't trigger CI until I add `main` to the filters. That's a one-line maintenance change
— it doesn't mean the submitted code is untested."

## Levels of assurance (don't conflate)
1. a test *exists* → 2. it *passes locally* → 3. a *committed report* says it passed → 4. a *CI run*
passed on a cold clone → 5. an *independent reproduction*. This repo has (1)-(4) for the core; this
audit is static, so it verified (1)-(3) by reading and quotes (4); it did **not** perform (5).

## Ten tests most likely to impress the panel
1. `test_response_presenter.py` — invalid `[cite:99]` dropped, model-invented reference list
   discarded (the citation-safety proof).
2. `test_rag_system_integration.py` — real pipeline, real citation contract, only cross-encoder +
   embeddings faked.
3. `test_semantic_cache_model_scope.py` — vectors never compared across embedding models.
4. `test_embedding_reuse.py` — identical text embedded once across documents *and sessions*.
5. `test_gemini_retry.py` — transient 429/5xx *and* DNS/transport blips retried; real 400 never
   retried; `Retry-After` honored.
6. `test_evidence_gate.py` — conservative pre/post refusal (external-fact; numeric-with-no-digit).
7. `test_numeric_grounding.py` — unsupported quantity fails the answer.
8. Migration reversibility (`downgrade base → upgrade head`) in CI.
9. Reranker-offline guard (`HF_HUB_OFFLINE=1`, weights baked) in CI.
10. `chat-ui.spec.ts` — both surfaces, 4 viewports, superscripts linked to `Sources`.

## Reproducibility gaps to acknowledge
- **[LIMIT]** Frontend test count drift (24 vs 21 in the same doc).
- **[LIMIT]** `test_scheduler_singleton` known-flaky under pool load (safe outcome; passes isolated).
- **[LIMIT]** `upload-chainlit-citation.spec.ts` is scaffolded, **not run** (needs a live ingestion
  round-trip). A true upload→index→cited-answer e2e is the highest-value test to finish (`15`).
