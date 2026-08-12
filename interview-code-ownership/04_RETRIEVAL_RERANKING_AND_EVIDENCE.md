# 04 — Hybrid Retrieval, RRF, Reranking & Evidence

**Analogy (12-year-old).** To find the right index cards, the librarian uses *two* search styles: one
matches the exact words you said (lexical), the other matches the *meaning* even if you used different words
(vector). Each style produces its own ranked shortlist. Instead of arguing about whose "score" is bigger —
they're measured in different units — the librarian just rewards a card for placing near the *top* of either
list (RRF). Then they carefully re-read the finalists one by one against your exact question and keep only
the best five (reranking). Finally they ask: do these cards actually answer the question, and does anything
with a number even contain a number (evidence gate)?

---

## 1. Lexical retrieval

> **File:** `app/retrieval/hybrid_search.py` **Lines:** 77-123 **Symbol:** `lexical_search`
> **Why it matters:** this is the exact PostgreSQL full-text query — no ORM magic hiding it.

```sql
ts_rank_cd(c.content_tsv, plainto_tsquery(CAST(:tsvector_config AS regconfig), :query)) AS lexical_score
...
WHERE d.status = 'indexed'
  AND c.content_tsv @@ plainto_tsquery(CAST(:tsvector_config AS regconfig), :query)
ORDER BY lexical_score DESC, c.chunk_index ASC
LIMIT :limit
```

- **tsvector**: generated column `content_tsv` (migration `0003:21`), GIN-indexed (`chunks_tsv_idx`).
- **Language config**: `settings.grounding_tsvector_config = "english"`.
- **Ranking function**: `ts_rank_cd` (cover-density — rewards proximity of matched terms).
- **Match operator**: `@@` with `plainto_tsquery`.
- **Filter**: only `status='indexed'` documents; optional `document_id_filter`.
- **Returned metadata**: chunk_id, document_id, filename, page_number, section_path, content, lexical_score.
- **Why lexical is necessary despite embeddings (INFERENCE):** exact tokens — a policy code, a drug name, an
  acronym — are exactly where dense embeddings blur nearest neighbors. Lexical retrieval nails literal
  matches that semantic search can miss.

## 2. Vector retrieval

> **File:** `app/retrieval/hybrid_search.py` **Lines:** 24-74 **Symbol:** `vector_search`

```sql
SET LOCAL hnsw.ef_search = 40;                       -- per-query recall/latency knob
...
c.embedding <=> CAST(:query_embedding AS vector) AS vector_distance
...
WHERE d.status = 'indexed' AND c.embedding IS NOT NULL
ORDER BY c.embedding <=> CAST(:query_embedding AS vector)
LIMIT :limit
```

- **Query embedding**: `_embed_query` via the routed embedding client (`resolve_embedding`, cheapest key).
- **Dimension**: 1536; **operator**: `<=>` cosine distance; **index**: HNSW `vector_cosine_ops` (`m=16`,
  `ef_construction=64`); **query knob**: `SET LOCAL hnsw.ef_search` (`settings.hnsw_ef_search=40`).
- **Status filter**: `status='indexed' AND embedding IS NOT NULL`.
- **top-k**: `settings.retrieval_top_k = 20`.

## 3. Reciprocal Rank Fusion — the exact implementation

> **File:** `app/retrieval/hybrid_search.py` **Lines:** 126-136 **Symbol:** `reciprocal_rank_fusion`
> **Why it matters:** the docstring itself is the interview answer — *"This is ordering-only, never confidence."*

```python
def reciprocal_rank_fusion(ranked_lists, k=None):
    rrf_k = k or settings.rrf_k           # k = 60
    scores = defaultdict(float)
    for ranked in ranked_lists:
        for rank, chunk_id in enumerate(ranked, start=1):
            scores[chunk_id] += 1.0 / (rrf_k + rank)
    return dict(scores)
```

`RRF(d) = Σ 1 / (k + rank_i(d))`, **k = 60** (`settings.py:41`), rank is 1-based.

**Why RRF instead of normalizing raw scores.** `ts_rank_cd` and cosine distance are different units on
different scales; min-max normalizing them is arbitrary and unstable as the corpus changes. RRF throws away
the magnitudes and keeps only *rank position*, which is comparable across retrievers by construction. Fusion
is `hybrid_search.py:176-202`: merge candidates, set `fused_score = scores[chunk_id]`, order by
`-fused_score` then vector distance then id (stable tiebreak).

### Worked example (three chunks, different ranks)

| Chunk | Lexical rank | Vector rank | RRF contribution | Fused score |
| --- | --- | --- | --- | --- |
| A | 1 | 3 | 1/61 + 1/63 | 0.01639 + 0.01587 = **0.03226** |
| B | 2 | 1 | 1/62 + 1/61 | 0.01613 + 0.01639 = **0.03252** |
| C | — (not in lexical) | 2 | 1/62 | **0.01613** |

Final order: **B (0.03252) > A (0.03226) > C (0.01613)**. Notice B wins despite A topping the lexical list —
because B is strong in *both* lists, whereas C, strong only in vector, ranks last. That "reward agreement,
punish single-list-only" behavior is the whole point of RRF, and it needs no score normalization.

## 4. Reranking (local cross-encoder)

> **File:** `app/retrieval/rerank.py` **Lines:** 28-108 **Symbols:** `rerank`, `_local_rerank`, `_sigmoid`

- **Model**: `cross-encoder/ms-marco-MiniLM-L-6-v2` (`settings.reranker_model`).
- **Loading**: lazy singleton `get_local_reranker` (`:88-100`) — one `CrossEncoder` per process. **Weights
  are baked into the image**: CI asserts `HF_HUB_OFFLINE=1` with no runtime download (`.github/workflows/ci.yml`).
- **Pair construction**: `(query, candidate.content)` for every candidate (`:63`).
- **Score**: raw logit → `_sigmoid` (`:103-108`), bounded to (0,1); this bounded value is
  `top_relevance_score`, the end-to-end quality signal carried into audit.
- **Top-n**: sorts by score desc, keeps `settings.rerank_top_n = 5` (`:76-79`).
- **CPU/memory**: this is the one **CPU-bound synchronous** step in the request path (runs in the API
  process). Cold start pays the one-time model load. That is why it's a small MiniLM, not a large model.
- **Why local, not hosted (INFERENCE + config):** determinism, no per-call cost, no network dependency for a
  step that runs on every query. A hosted path exists behind `rerank_provider` if ever needed (`:39-42`).
- **Unavailable behavior**: if `sentence-transformers` is missing and no `rerank_provider` is set,
  `get_local_reranker` raises a clear `RuntimeError` (`:94-98`); tests inject a `FakeReranker`.

## 5. Retrieval cascade (bounded)

> **File:** `app/agents/retrieval_agent.py` **Lines:** 78-232 **Symbol:** `run_retrieval_cascade`

1. `_hybrid_then_rerank` — hybrid_search → rerank (`:117-128`, `391-425`).
2. **Confidence check** vs `settings.retrieval_agent_confidence_threshold = 0.55` (`:132`).
3. If low-confidence → **query expansion** path (`:159-220`), bounded by
   `settings.retrieval_agent_max_iterations = 3`.
4. Expansion produces 1-3 sub-queries (`expand_query`, `parse_expansion_response`), each re-retrieved and
   merged via `merge_candidates_preserving_best_score` (`:326-347`).
5. Stopping conditions: confidence satisfied, or iteration cap reached. `retrieval_mode` is recorded as
   `deterministic` or `agentic_expanded` (`_build_result` `:428-460`).
6. Document-aware branch: `_document_aware_cascade` (`:235-323`) runs per-document quotas +
   `preserve_required_document_coverage` so one document can't dominate a multi-doc question.

**Latency/cost control:** expansion only fires when confidence is *below* threshold, and never more than 3
iterations — the cascade cannot spin up unbounded LLM calls.

## 6. Query expansion

> **File:** `app/retrieval/expand_query.py` **Lines:** 25-99 **Symbols:** `expand_query`, `AnthropicExpansionClient`, `parse_expansion_response`, `_fallback`

- Uses the **FAST** task model (cheapest). Produces 1-3 reformulations.
- On any failure, `_fallback` returns the original query — expansion is best-effort, never fatal.

## 7. Evidence gate — six *different* things that "having a chunk" does NOT prove

> **File:** `app/chat/evidence_gate.py` **Lines:** 55-84 **Symbols:** `pre_retrieval_decision`, `post_retrieval_decision`

| Concept | Where enforced | "Retrieved ≠ …" |
| --- | --- | --- |
| 1. Retrieval score | `hybrid_search` fused_score | High fused score ≠ relevant |
| 2. Reranker score | `rerank` top_relevance_score | High rerank score ≠ answerable |
| 3. Relevance to question | `pre_retrieval_decision` (external-fact refuse) + system prompt REFUSE rule | topically retrieved ≠ on-subject |
| 4. Lexical grounding | `guardrails.lexical_grounding_passes` (≥ 0.15 overlap) | present in prose ≠ present in evidence |
| 5. Citation validity | `present_answer` marker validation (`06_…`) | model cited `[cite:n]` ≠ n exists |
| 6. Numeric grounding | `numeric_claims_supported` (tol 0.0) | cited ≠ the *number* is supported |

- **Pre-retrieval** (`:55-59`): refuse `OUT_OF_SCOPE_CURRENT_FACT` before any retrieval — cheapest no-answer.
- **Post-retrieval** (`:62-80`): deliberately narrow — only refuses a `NUMERIC_FACT` intent whose retrieved
  chunks contain **no digit at all** (`_any_numeric_evidence`). The docstring explains the asymmetry: a false
  refusal denies a legitimate answer (worse than a missed one), so broader insufficiency is left to
  generation-time refusal + the output filter as defense in depth.

**Why "retrieved" ≠ "relevant" and "cited" ≠ "supported":** retrieval optimizes *similarity*; relevance and
factual support are separate checks the system runs *after* retrieval (gate, grounding, numeric). This
separation is the core reliability story.

---

## 8. Capability table — hybrid retrieval + RRF

| Field | Content |
| --- | --- |
| Abstract capability | Fuse lexical and semantic retrieval into one ranked candidate set |
| 12-yr-old analogy | Two search styles; reward cards near the top of either list |
| Implementation status | **IMPLEMENTED / TESTED / RUNTIME-VERIFIED** |
| Entry point | `hybrid_search` (`hybrid_search.py:139`) |
| Exact source | `hybrid_search.py:24-208` |
| Primary symbols | `vector_search`, `lexical_search`, `reciprocal_rank_fusion`, `hybrid_search` |
| Upstream caller | `RetrievalAgent._hybrid_then_rerank` → `assemble_generation_payload` → `chat()` |
| Downstream calls | pgvector query, FTS query, `rerank` |
| Input | `query: str`, `top_k`, optional `document_id_filter` |
| Output | `HybridSearchResult(candidates, top_score, rrf_k, hybrid_enabled)` |
| Algorithm | vector top-k ∪ lexical top-k → RRF(k=60) on ranks → order by fused score |
| DB effects | reads `chunks`+`documents` (HNSW + GIN indexes) |
| External effects | one embedding call for the query vector |
| Failure behavior | vector-only if `hybrid_search_enabled` false; retrieval exception → `RetrievalUnavailableError` → safe message |
| Security relevance | `status='indexed'` filter prevents leaking in-progress/failed docs |
| Performance relevance | two indexed SQL queries + CPU rerank; `hnsw.ef_search` trades recall vs latency |
| Test evidence | `test_retrieval.py` (real DB hybrid), `test_rag_system_integration.py` (multi-doc RRF), `test_rerank.py` |
| Trade-off | RRF avoids fragile score normalization at the cost of discarding magnitude information |
| Production progression | move ANN to a dedicated service past ~10⁶ vectors; batch/precompute reranking |
| Interview explanation | "Two retrievers, fused by rank not score, then a local cross-encoder keeps the best five. RRF is ordering-only — relevance and grounding are separate downstream checks." |

**RUNTIME-VERIFIED:** `test_retrieval.py` + `test_rag_system_integration.py` passed against a real
pgvector DB in this audit (command/output in `10_…`).
