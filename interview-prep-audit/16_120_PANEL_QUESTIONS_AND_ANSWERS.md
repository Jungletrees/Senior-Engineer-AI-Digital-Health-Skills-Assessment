# 16 — 120 Panel Questions & Answers

Format per question: **A** = concise answer · **↳** = deeper/evidence (file) · **⚠** = weak answer to
avoid. Categories match the assignment's expected surface.

## Assessment understanding (1–5)
1. **What did the assignment ask for?** A: a grounded RAG chat over uploaded PDFs, a dedicated
   upload page, pgvector storage, tests, local run, and a production plan. ↳ traced in `01`. ⚠ don't
   recite features you didn't build.
2. **What did you add beyond it?** A: hybrid retrieval, rerank, numeric grounding, citation
   validation, evidence gate, caching, idempotency, audit/eval. ↳ `01` "exceeds". ⚠ don't call it
   "production-ready".
3. **What did you deliberately not build?** A: durable queue, tenancy, live AWS, Redis. ↳ `02`
   "not present". ⚠ don't pretend they exist.
4. **Is auth required?** A: no; it's optional and off by default. ↳ `security/auth.py`,
   `anonymous_chat_allowed`. ⚠ don't claim multi-tenant.
5. **Where's the deployment plan?** A: `DEPLOYMENT.md` — AWS ECS/RDS/S3/SQS staged. ↳ `12`.

## Architecture (6–14)
6. **One backend or two?** A: one FastAPI backend; both UIs are thin clients of `/api/v1/chat`. ↳
   `03`. ⚠ don't say Chainlit has its own RAG.
7. **Policy boundary?** A: the backend — auth, rate limit, idempotency, grounding, citations all
   there. ↳ `main.py`.
8. **Does any UI import backend logic?** A: no; both call the HTTP contract. ↳ `chat.py` clients.
9. **Sync vs async split?** A: request path async; CPU work (OCR/rerank/parse) sync; ingestion in a
   background task. ↳ `03`.
10. **Where are provider clients built?** A: once in `lifespan`. ↳ `main.py`.
11. **How do the two UIs stay consistent?** A: same contract + parity e2e tests. ↳ `11`.
12. **What's in Postgres?** A: docs, chunks+vectors, page images, chat, caches, audit, trace, grade,
    anomaly, eval, inventory. ↳ `07`.
13. **Single source of truth?** A: Postgres for state; provider APIs are stateless calls. ↳ `03`.
14. **Where would you add tenancy?** A: schema tenant id + cache keys + authz + RLS. ↳ `14`.

## RAG (15–24)
15. **Why RAG not fine-tuning?** A: grounding in *these* PDFs with citations and fast doc updates;
    no training loop. ⚠ "RAG stops hallucinations" — it *reduces* them with controls.
16. **What's the retrieval unit?** A: a structure-aware chunk (~480 tokens, 15% overlap) with page +
    section. ↳ `chunking.py`.
17. **Top-k?** A: `retrieval_top_k=20` candidates, rerank to `rerank_top_n=5`. ↳ `settings`.
18. **Distance metric?** A: cosine (`<=>`, `vector_cosine_ops`). ↳ `hybrid_search.py`.
19. **How is context assembled?** A: numbered `<context id source page>` blocks, compacted to a token
    budget, sanitized. ↳ `orchestrator.py`.
20. **What stops answering outside context?** A: system rule + deterministic grounding + refusal
    sentence detection + citation gate. ↳ `05`.
21. **Multi-document questions?** A: per-document retrieval quotas + coverage preservation. ↳
    `retrieval_agent._document_aware_cascade`.
22. **Broad questions?** A: prompt explicitly allows answering from several relevant facts, each
    cited; refuse only when context is off-topic. ↳ `STABLE_SYSTEM_PREFIX`.
23. **Empty corpus?** A: "upload first"; a doc still processing → "still preparing". ↳ `chat.py:194`.
24. **Conversation memory?** A: windowed recent turns + summary over a token trigger. ↳
    `conversation.py`.

## Embeddings (25–31)
25. **Model + dim?** A: `text-embedding-3-small`, 1536. ↳ `settings`.
26. **Why is model coupled to the column?** A: pgvector column is fixed-width 1536. ↳ `07`.
27. **Change models?** A: re-embed corpus; cache scoped by `embedding_model`. ↳ `semantic.py`.
28. **Gemini dimension mismatch?** A: 3072 model truncated (Matryoshka) to 1536, then L2-normalized.
    ↳ `GeminiEmbeddingClient`.
29. **Batching/rate limits?** A: batch limit + RPM pacing + backoff. ↳ `_gemini_post_with_retry`.
30. **No key?** A: deterministic hash embeddings; semantic search meaningless; user told via
    `model_status`. ↳ `model_router`.
31. **Reuse?** A: identical chunk text embedded once across docs/sessions (content-hash + model). ↳
    `_embed_with_reuse`.

## Retrieval / lexical / hybrid (32–41)
32. **Lexical mechanism?** A: Postgres FTS, generated `content_tsv`, `ts_rank_cd`. ↳ `hybrid_search`.
33. **Why lexical + vector?** A: exact terms (doses, acronyms) vs meaning. ↳ `06.3`.
34. **Fuse how?** A: RRF on ranks (k=60), not raw scores. ↳ `reciprocal_rank_fusion`.
35. **Why not add cosine + ts_rank?** A: incommensurable scales; rank fusion is scale-free.
36. **Tie-breaks?** A: fused score, then vector distance, then id. ↳ `hybrid_search`.
37. **HNSW recall control?** A: `SET LOCAL hnsw.ef_search` per query. ↳ `vector_search:39`.
38. **Hybrid toggle?** A: `hybrid_search_enabled`. ↳ `settings`.
39. **Document filter?** A: parameterized `IN` list for scoped/multi-doc retrieval. ↳ `hybrid_search`.
40. **What if both retrievers miss?** A: low rerank score → maybe expand once; else refuse. ↳ `05`.
41. **SQL injection risk in retrieval?** A: none; bound params + `bindparam`. ↳ `10`.

## Reranking (42–47)
42. **Why rerank?** A: bi-encoder recall is noisy; cross-encoder reads query+passage jointly. ↳ `06.5`.
43. **Model?** A: `ms-marco-MiniLM-L-6-v2`, local, baked into image. ↳ `Dockerfile`.
44. **Score meaning?** A: sigmoid(logit) ∈ [0,1]; top score = end-to-end confidence, audited. ↳
    `rerank.py`.
45. **Why only top-K?** A: cross-encoder is expensive; rerank ≤20 → keep 5. ↳ `settings`.
46. **Offline?** A: `HF_HUB_OFFLINE=1`, weights in image; CI guards it. ↳ `11`.
47. **Hosted option?** A: `rerank_provider` switches to a hosted reranker. ↳ `rerank.py`.

## Grounding / citations (48–58)
48. **Grounding vs relevance?** A: relevance = on-topic (rerank); grounding = answer text derives from
    cited source. ↳ `06.8`.
49. **How grounded, concretely?** A: ≥0.15 lexical overlap on a sentence + numeric grounding +
    citation gate. ↳ `guardrails.py`.
50. **Can the model invent a citation?** A: no — only `[cite:N]` into a backend list; invalid dropped;
    refs from metadata. ↳ `response_presenter`, tested.
51. **Citation style?** A: Chicago notes-bibliography superscripts, sequential, 1:1 with `Sources`. ↳
    `01`.
52. **Page number source?** A: real PDF page captured at ingest (`chunks.page_number`). ↳ `04`.
53. **Multi-source sentence?** A: multiple superscripts at sentence end. ↳ `present_answer`.
54. **Ungrounded sentence?** A: no citation → whole answer becomes no-answer. ↳ `require_sentence_citations`.
55. **Cache-hit citations?** A: rebuilt from stored `source_chunk_ids`; deleted-doc chunk drops out,
    renumbered. ↳ `chat._citations_for_chunk_ids`.
56. **Numeric check?** A: extract value+unit from answer and sources; exact match required. ↳
    `numeric_grounding.py`.
57. **Numeric limits?** A: no derived math/ranges/arbitrary conversions. ↳ `06.9`. ⚠ don't claim it
    validates calculations.
58. **PII in answers?** A: emails/SSN/phone not in sources → filtered. ↳ `_introduced_pii`.

## Evaluation (59–64)
59. **How evaluated?** A: deterministic tests + gold set + stress bank + judge. ↳ `06.12`.
60. **Judge?** A: Opus, temp 0, pinned; run records actual judge. ↳ `settings`, `test_judge_reproducibility`.
61. **Why pin the judge?** A: else trends measure judge drift. ↳ `06.12`.
62. **Does eval prove safety?** A: no — engineering-regression signal only. ⚠ never say it proves
    clinical correctness.
63. **Stress result?** A: documented 12/12, avg 94.44 (quoted, not re-run). ↳ `02`.
64. **Recall measured?** A: gold harness measures retrieval/citation/refusal/numeric. ↳ `gold_standard`.

## Ingestion / OCR (65–74)
65. **Upload validation order?** A: size → magic `%PDF` → page count → hash dedup. ↳ `routes.py`.
66. **Extension trusted?** A: no; magic bytes. ↳ `10`.
67. **OCR trigger?** A: text-yield ratio < 0.15 → Tesseract on that page. ↳ `processing.py`.
68. **Page images when?** A: only pages with a table/figure, rasterized at DPI 200. ↳ `processing.py`.
69. **Chunking strategy?** A: structure-aware vs fixed-size chosen from doc profile. ↳ `chunk_strategy`.
70. **Atomic?** A: chunk DELETE+INSERT+inventory in one txn, single commit; failure rolls back. ↳
    `worker.py`.
71. **Duplicate upload?** A: content-hash → return existing; failed → re-ingest. ↳ `routes.py`.
72. **Stuck in processing?** A: possible on restart (no reaper) — re-upload; prod = SQS + reaper. ↳ `13`.
73. **Large/scanned PDF?** A: page cap; OCR in-process; the ingestion bottleneck. ↳ `13`.
74. **Files survive recreation?** A: yes — named volumes. ↳ `08`.

## FastAPI / Postgres / pgvector / transactions / pool (75–90)
75. **Why FastAPI?** A: async, Pydantic, OpenAPI, DI. 76. **Async helps what?** A: I/O concurrency,
    not CPU. 77. **CPU work in event loop?** A: blocks; ingestion offloaded, rerank bounded.
78. **DB session lifecycle?** A: per-request `get_db`, rollback-on-error, close. 79. **Uncaught
    exception?** A: JSON 500 with CORS headers. 80. **Rate limit location?** A: pre-retrieval, DB-
    backed. 81. **Idempotency?** A: UNIQUE key + poll. ↳ all in `05`/`09`.
82. **pgvector vs Pinecone?** A: one transactional system, no dual-write. ↳ `07`.
83. **HNSW vs IVFFlat?** A: HNSW better recall/latency, higher build/memory. 84. **Index op class?**
    A: must match query distance (`vector_cosine_ops` ↔ `<=>`). 85. **Generated tsv column?** A:
    `Computed(persisted=True)`, GIN index. ↳ `models.py`.
86. **Transaction boundaries?** A: chat commits once (audit row early to claim key); ingest one txn.
87. **Idempotency race?** A: UNIQUE constraint picks one winner; loser polls. 88. **Scheduler
    double-run?** A: advisory-lock leader. ↳ `07`.
89. **Pool size?** A: 10+20 overflow/process; NullPool under tests. 90. **Pool while sleeping?** A:
    duplicate-poll closes the session between sleeps. ↳ `chat.py:528`.

## Docker / networking / startup (91–104)
91. **Image vs container?** A: blueprint vs running copy. 92. **Why baked reranker?** A: no runtime
    HF fetch; fast first request, offline. ↳ `Dockerfile`. 93. **Services?** A: backend, frontend,
    chainlit, relational_db.
94. **backend→db address?** A: `relational_db:5432` (compose DNS). 95. **Why not localhost?** A:
    localhost = the container itself. 96. **Browser→backend?** A: `localhost:6100` (host-published);
    browser can't resolve compose names. ↳ `08`.
97. **Ports mapping?** A: `HOST:CONTAINER`; 5432 may collide with host PG. 98. **Volumes?** A:
    db/uploads/page_images named volumes. 99. **`down` vs `down -v`?** A: `down` keeps volumes; `-v`
    deletes all data.
100. **Startup order?** A: `depends_on` + health conditions. 101. **Ready ≠ started?** A: migrations
     + `/health SELECT 1`. 102. **Migrations on start?** A: `alembic upgrade head` in entrypoint
     (prototype). 103. **Resource limits?** A: none set — a laptop caveat. ↳ `25`. 104. **Non-root?**
     A: backend runs as `container_user`. ↳ `08`.

## Security (105–112)
105. **Secrets?** A: env-driven, placeholders rejected, none in repo. 106. **CORS?** A: allow-list,
     not `*`. 107. **SQL injection?** A: bound params only. 108. **Prompt injection (doc)?** A:
     sanitize + instruction hierarchy + output validation. 109. **Leak of system prompt?** A: leak
     canaries fail the answer. 110. **Upload abuse?** A: magic bytes + caps. 111. **IP spoofing?** A:
     `X-Forwarded-For` first hop; trusted-proxy deferred to deploy — a real [LIMIT]. 112. **HIPAA?**
     A: not compliant, no claim. ↳ `10`.

## CI / AWS / reliability / cost (113–120)
113. **CI proves what?** A: cold-clone build, migrations apply + reverse, offline reranker, full
     pytest, e2e. ↳ `11`. 114. **Branch filter after rename?** A: `main` not matched; past `codex/**`
     runs valid; add `main` to filters. ↳ `11`. 115. **Fargate vs Lambda?** A: warm pools + local
     model → Fargate; Lambda for glue. ↳ `12`.
116. **SQS vs Kafka?** A: SQS sufficient; Kafka only for high-throughput/replay. 117. **RDS in
     private subnet why?** A: no internet path; only app SG reaches it. 118. **NAT purpose?** A:
     outbound-only for private tasks. ↳ `12`.
119. **When Redis?** A: when multi-replica rate-limit/cache coherence matters. ↳ `26`. 120. **First
     thing to productionize?** A: durable ingestion (SQS worker) + S3 source storage; both have code
     seams already. ↳ `14`, `26`.
