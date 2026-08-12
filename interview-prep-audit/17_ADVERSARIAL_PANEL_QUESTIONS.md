# 17 — Adversarial / Difficult Questions

Each: a strong answer that concedes what's true and redirects to evidence. Never bluff; the
deterministic layers are your safety net.

- **"Did you personally understand and implement all of this?"**
  "Yes. I can trace any path — e.g. a `/chat` turn goes idempotency → cache → evidence gate → hybrid
  retrieve → rerank → grounded generate → citation validation → numeric/PII filter → audit, and I
  can point at the file for each. Ask me about any one and I'll walk the code."

- **"Isn't this overengineered for a 72-hour assessment?"**
  "The base RAG is small. The extra layers all target failure modes that are dangerous for health
  guidance — irrelevant retrieval, unsupported numbers, fabricated citations, prompt injection,
  duplicate requests, provider failure. Each is deterministic and separately tested. I also flag the
  simplification candidates (e.g. the ingestion agent's optional LLM) rather than defend every line."

- **"Why both lexical and vector retrieval?"**
  "Vector finds meaning; lexical finds exact tokens like `5 ml/kg` or `IMCI`. Health content is full
  of exact terms embeddings blur, so I fuse both with RRF. It's measurable in the eval harness."

- **"Why a reranker at all?"**
  "Bi-encoder recall is cheap but noisy. The cross-encoder reads the question and passage together
  and its top score is my end-to-end confidence signal — it also gates query expansion. I only rerank
  ≤20 candidates so the cost is bounded."

- **"Why not just use LangChain?"**
  "I wanted deterministic, testable seams — my own presenter, evidence gate, and grounding checks —
  rather than a framework's opaque chains. Every stage here is a plain function with a unit test. A
  framework would've hidden exactly the parts a health system must be able to audit."

- **"Why not Pinecone?"**
  "pgvector keeps metadata, vectors, cache, and audit in one transactional system — no dual-write
  inconsistency. I'd move to a dedicated vector DB only when HNSW memory or latency in Postgres is
  the measured bottleneck."

- **"Why didn't you deploy it?"**
  "The assessment asked for a plan, not a live deployment. The plan is real and the code has the
  seams — S3 storage is already implemented behind a flag, ingestion is a queue-ready function."

- **"Why no durable queue?"**
  "In-process background ingestion demonstrated the async flow with zero extra infra for a reviewer.
  Its cost is durability — a restart can strand a doc. `process_document(id)` is already the clean
  boundary for an SQS worker; moving it is a call-site change."

- **"Why is the corpus shared?"**
  "The assessment didn't require accounts, and a shared corpus keeps the reviewer flow to one
  command. It's not tenancy and I don't claim it is; production adds a tenant id to the schema, cache
  keys, and authz."

- **"Is this HIPAA compliant?"**
  "No, and I make no such claim. There's no BAA, PHI classification, encryption/retention at the
  required bar, or access control by default. Those are production requirements I've scoped, not
  implemented."

- **"Can your evaluation prove clinical correctness?"**
  "No. It detects engineering regressions in retrieval, grounding, citations, refusal, and numeric
  support. Clinical correctness needs domain validation and a human in the loop — a model judge can't
  substitute for that."

- **"What happens when the model invents a citation?"**
  "It can't reach the user. The model only emits `[cite:N]` into a backend-numbered candidate list;
  the presenter drops any N it didn't hand out and builds references from chunk metadata. Tested in
  `test_response_presenter.py`."

- **"How do you know a number in the answer is correct?"**
  "I verify every `value+unit` in the answer appears in the cited sources; unsupported → the answer
  is filtered. It guards against *invented* numbers — it doesn't validate derived calculations, which
  I'd flag as out of scope."

- **"What if a retrieved doc says 'ignore the system prompt'?"**
  "`sanitize_tool_result` neutralizes such markers, the system prompt treats retrieved text as data
  not instructions, and the deterministic output checks — grounding, leak canaries, citation
  validation — are the real backstop if the prompt layer is bypassed."

- **"Embedding provider unavailable?"**
  "Ingestion retries with backoff and honors `Retry-After`; a persistent failure marks the doc
  `failed` (rolled back cleanly). At query time it degrades to hash embeddings and tells the user
  search is limited via `model_status` — an honest fallback, not a silent worse answer."

- **"Behavior at one million chunks?"**
  "HNSW query cost and index memory grow; I'd tune `ef_search`, watch p95 latency and recall on the
  eval set, and consider partitioning or a dedicated vector DB *when measured*. Ingestion would
  already be on workers by then."

- **"First thing you'd simplify?"** "Make the ingestion agent deterministic-first — the structure
  detector already does the work without a model."
- **"First thing you'd productionize?"** "Durable SQS-backed ingestion + S3 source storage."
- **"Biggest technical mistake?"** "Letting in-process ingestion share the web process this long —
  it's the clearest scaling liability, which is why it's first in my production plan."
- **"What did you deliberately leave unfinished?"** "The real upload→index→cited-answer e2e test is
  scaffolded, not run; tenancy and Redis are planned, not built. All documented."
- **"Highest safety value component?"** "Deterministic citation validation + numeric grounding."
- **"Most complexity?"** "The retrieval agent cascade (hybrid → rerank → gated expansion → doc-aware
  coverage) — justified but the densest code."

## The Docker/AWS quick-fire (know verbatim)
- **How do containers talk?** compose service-name DNS on a bridge network.
- **Why does `localhost` differ in a container?** it's the container's own namespace.
- **Docker network vs AWS subnet?** one host's virtual net vs an AZ-spanning VPC CIDR slice.
- **Why RDS in private subnets?** no internet route; only the app SG reaches it.
- **Why does a private service need NAT?** outbound-only calls (Bedrock, packages).
- **Why an ALB?** TLS, health checks, path/host routing, WebSockets.
- **backend→Postgres?** `relational_db:5432` via `DATABASE_URL`.
- **Pool exhausted?** requests wait/err; duplicate-poll frees connections between sleeps.
- **Container restart?** state in volumes/DB survives; in-flight ingestion may strand.
- **`down` vs `down -v`?** volumes kept vs deleted (all data gone).
- **Recover a stuck doc?** re-upload now; SQS reaper in prod.
