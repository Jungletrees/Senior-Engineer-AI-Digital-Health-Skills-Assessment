# 14 — Decisions, Trade-offs & Alternatives

Answer pattern to reuse for every decision:
> "Given the assessment scope and the local reviewer workflow, I chose **X** because it demonstrated
> **Y** without requiring **Z**. The trade-off is **A**. At production scale I'd replace/extend it
> with **B** when **C** becomes true."

## Decision table

| Decision | Chosen | Benefits | Costs | Alternative / why not | Production evolution |
|---|---|---|---|---|---|
| Store | PostgreSQL + pgvector | one transactional system for metadata, vectors, cache, audit; no dual-write | vector scale ceiling vs specialized DB | Pinecone/Weaviate — extra service, dual-write inconsistency | dedicated vector DB only when HNSW memory/latency in PG is the measured bottleneck |
| ANN index | HNSW cosine | fast recall, good defaults | build/memory cost, tuning | IVFFlat — cheaper build, worse recall/latency | tune `ef_search`/`M`; revisit at millions of chunks |
| Retrieval | hybrid (vector + FTS) + RRF | recall across meaning + exact terms (doses, acronyms) | two queries, fusion code | vector-only — misses exact tokens | same; add filters/metadata boosts |
| Fusion | RRF (k=60) | scale-free, tuning-light | ignores raw scores | weighted score blend — brittle across scales | keep; tune k with eval |
| Rerank | local cross-encoder MiniLM | big precision gain, offline, private | CPU/RAM/latency | hosted reranker — cost + data egress; none — worse precision | tiered/ONNX rerank; hosted option via `rerank_provider` |
| Query expansion | LLM, gated <0.55, ≤3 subqueries, 1 pass | recovers thin recall | a model call, drift risk | always-expand — cost/drift; never — misses broad Qs | keep gate; measure lift |
| Cache | exact + semantic (PG, model-scoped) | cost/latency win, correct across models | not corpus/tenant scoped | Redis — extra infra early; no cache — cost | Redis + corpus-version + tenant keys |
| Generation | multi-provider + cheapest-configured router | cost control, honest degradation | routing complexity | single hardcoded provider — lock-in, no fallback | Bedrock client behind same protocol |
| Judge | pinned Anthropic Opus, temp 0 | stable score trends | cost per eval | route judge — drift contaminates trends | keep pinned; record judge in metadata |
| API | FastAPI | async, Pydantic, OpenAPI, DI | — | Flask/Django — less async-native | same |
| Frontends | Next.js + Chainlit | product UI + rapid chat, same contract | two surfaces to keep in parity | one only — lose a demonstration | same; parity tests already assert it |
| Orchestration | Docker Compose | one-command reviewer stack | single host, no HA | k8s — overkill for a prototype | ECS Fargate |
| Ingestion | in-process `BackgroundTasks` | zero extra infra, shows async flow | not durable; can strand docs | Celery/SQS — infra for a reviewer | SQS + ECS worker + DLQ + reaper |
| OCR | Tesseract, low-yield only | offline, cheap, targeted | slow on scans | cloud OCR — cost/egress; always-OCR — waste | PaddleOCR/textract in worker |
| Citations | deterministic presenter | model can't fabricate refs | strict marker protocol | let model format — fabrication risk | keep; strongest safety layer |
| Numeric grounding | deterministic exact-match | catches invented numbers | no derived math/ranges | LLM check — non-repeatable | keep; extend units carefully |
| Prompt-injection | sanitize + instruction hierarchy + output validation | layered defense | probabilistic prompt layer | prompt-only — weak; none — unsafe | red-team suite, stronger output policy |
| Audit tables | in Postgres | replayable "why this answer" | table growth | external log only — no joins | + retention + OTel traces |
| Eval harness | gold + stress + judge | regression signal | judge fallibility | manual only — not repeatable | human-reviewed clinical set |
| Auth | optional HS256, off by default | frictionless review | no identity by default | mandatory auth — reviewer friction | OIDC/Cognito, per-doc authz, RLS |
| Corpus | shared, anonymous | one-command demo | no tenancy | per-user — infra + friction | tenant id in schema/cache/authz |

## The three answers you'll rehearse most

### In-process ingestion
> "For the prototype an in-process background task demonstrated asynchronous ingestion without making
> a reviewer provision a queue. The trade-off is that work isn't durable across backend restarts — a
> doc can strand in `processing`. In production I'd move the same `process_document` boundary to an
> SQS-backed ECS worker with leases, retries, idempotency, and a dead-letter queue, plus a reaper for
> stuck rows."

### Shared corpus
> "The assessment didn't require accounts, so the local prototype uses a shared corpus to keep the
> reviewer flow frictionless. Production adds a tenant id to the schema and cache keys, authorization
> checks, and likely Postgres row-level security before serving multiple organizations."

### Advanced RAG controls (is it overengineered?)
> "I added complexity only around failure modes that are especially dangerous for health guidance:
> irrelevant retrieval, unsupported numbers, fabricated citations, document prompt injection,
> repeated requests, and provider failure. Each control is deterministic, separately testable, and
> earns its place by the failure it prevents. The controls are valuable only if they stay measurable,
> so I split retrieval, rerank, grounding, citation validation, and presentation into testable
> stages rather than one opaque prompt."

## Senior-judgment framing
Every production recommendation in this manual is tied to an **observed** limitation in the code, and
every prototype simplification is **deliberate and documented** — that pairing (bounded now, clear
trigger later) is the judgment signal, not the raw feature count.
