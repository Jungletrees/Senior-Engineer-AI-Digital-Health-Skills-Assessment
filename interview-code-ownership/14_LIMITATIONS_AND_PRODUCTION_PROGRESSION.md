# 14 — Limitations & Production Progression

**Framing pattern (use for every item):** *current implementation → why it was reasonable for the assessment
→ exact limitation → production replacement → migration path.* Do **not** apologize for deliberate prototype
choices; present them as bounded trade-offs.

---

## 1. Limitation table

| Current limitation | Current mitigation | User impact | Production risk | Correct production change | Trigger |
| --- | --- | --- | --- | --- | --- |
| In-process ingestion (`BackgroundTasks`, `routes.py:133`) | status guard (`worker.py:58-66`), `failed` on error | doc may stall in `processing` on restart | lost/stuck ingestion, no retry | SQS/Celery + dedicated workers + visibility-timeout requeue | any restart during ingest; >1 replica |
| Stuck `processing` docs | chat treats them as "preparing" (`chat.py:191-203`) | stale status until manual delete | invisible backlog | reaper job + heartbeat/lease on ingest | doc `processing` beyond SLA |
| Synchronous CPU work (cross-encoder rerank in API proc, `rerank.py:46`) | small MiniLM, top-k bounded | tail latency under load | event-loop contention | move rerank to a worker/GPU service or hosted rerank (`rerank_provider`) | p95 latency or CPU saturation |
| Whole-file read into memory (`routes.py:55`) | 65 MB/700-page caps | large upload spikes RAM | OOM under concurrency | stream to storage; parse from object store | memory pressure at scale |
| No true tenant isolation (one shared corpus, public doc routes) | demo posture | any user sees any doc | data exposure | per-tenant tables/row-level security + authz on doc routes | first real multi-tenant user |
| Auth off by default (`anonymous_chat_allowed=True`) | JWT path implemented+tested (`auth.py`) | open endpoint | abuse, no attribution | enforce auth; OIDC/session; per-user rate limits | before any non-demo exposure |
| Cache not invalidated on corpus change/delete | TTL (24h), hygiene, rebuilt refs | stale answer possible | **clinical**: outdated dose served | corpus-version + prompt-version in cache key; purge on ingest/delete | any content update path |
| Provider timeouts / no circuit breaker | httpx timeouts, gemini retry, safe no-answer | slow/failed turns | cascading provider outage | circuit breaker + fallback provider + bulkhead | provider incident |
| Proxy-header trust (`get_client_ip`) | per-session limit is stronger | spoofable IP limit | rate-limit bypass | trusted-proxy allowlist / platform-provided client IP | behind a real LB/CDN |
| Numeric grounding: no derived math / unit conversion | exact verbatim match (tol 0.0) | correct computed answers refused | under-answering | audited arithmetic + safe unit conversion checker | dosing-by-weight questions |
| Lexical (0.15) grounding heuristic | second layer after citation validation | occasional loose pass/strict fail | ungrounded-looking answer | NLI/entailment grounding | grounding false-positives observed |
| No client→backend trace-id propagation | correlation from `query_audit_log.id` | pre-audit failures unlinked | slower incident triage | OpenTelemetry trace context from UI | first prod incident |
| In-process scheduler (`cache_scheduler.py`) | `run_singleton` advisory lock | jobs tied to app lifecycle | missed jobs if app down | external scheduler (K8s CronJob / EventBridge) | HA deployment |
| Docker: no CPU/mem limits, no log shipping | healthchecks only | noisy-neighbor, ephemeral logs | resource contention, lost logs | `deploy.resources` + centralized logging (CloudWatch/ELK) | shared host / prod |
| No live cloud deployment / IaC | `DEPLOYMENT.md` plan only | n/a (local) | drift plan↔reality | Terraform/CDK; ECS/EKS + RDS | go-live |
| CI branch filters (`master`, `codex/**`) | full suite on those | other branches unguarded | untested merges | run on all PRs | new branch naming |
| E2E doesn't cover upload→cited-answer on Next.js | one full-stack Chainlit E2E exists | gap on Next surface | regression escape | add Next full-stack upload→cite spec | UI change |
| Test DB destructiveness (`downgrade base`) | isolated test DB in CI | can't run full suite on a live DB | accidental data loss | dedicated ephemeral test DB per run | local test on shared DB |
| `content_hash` immutability (re-upload = new id) | documented assumption | no in-place doc update | versioning confusion | document-version model | edited source docs |

---

## 2. Local Docker runtime (today)

```mermaid
graph TD
  subgraph host["Docker host (docker-compose.yaml)"]
    FE[frontend :3000]
    CL[chainlit :8000]
    BE[backend :6100<br/>healthcheck /health]
    DB[(relational_db :5432<br/>pgvector/pgvector:pg16<br/>pg_isready)]
    V1[(uploads_volume)]
    V2[(page_images_volume)]
    V3[(db_volume)]
  end
  FE --> BE
  CL --> BE
  BE --> DB
  BE --- V1
  BE --- V2
  DB --- V3
```
No CPU/memory limits set; backend runs ingestion + schedulers in-process.

## 3. Production AWS progression (from `DEPLOYMENT.md`, DOCUMENTED ONLY)

```mermaid
graph TD
  U[Users] --> CF[CloudFront] --> ALB[ALB]
  ALB --> ECSf[ECS: Next.js]
  ALB --> ECSc[ECS: Chainlit]
  ALB --> ECSb[ECS: FastAPI API<br/>no in-proc ingestion]
  ECSb --> SQS[SQS ingestion queue]
  SQS --> W[ECS workers: parse/OCR/chunk/embed]
  ECSb --> RDS[(RDS Postgres + pgvector<br/>Multi-AZ)]
  W --> RDS
  ECSb --> S3[(S3: PDFs + page images)]
  ECSb --> SM[Secrets Manager: keys]
  EB[EventBridge cron] --> W2[eval / hygiene jobs]
  ECSb --> OT[OpenTelemetry → CloudWatch]
```

**Migration path (order):** (1) externalize storage to S3; (2) move ingestion to SQS + workers; (3) enforce
auth + per-tenant isolation; (4) add corpus/prompt-version cache keys + purge-on-change; (5) circuit breakers
+ trusted-proxy IP; (6) OpenTelemetry + log shipping; (7) IaC + Multi-AZ RDS; (8) PHI controls
(encryption/KMS, BAAs or self-hosted models, retention/erasure) **before** handling protected health
information.

## 4. The "before PHI" checklist (say this if asked "what before real health data?")
Identity + per-tenant isolation · access logging on document routes · encryption at rest with managed keys ·
BAAs with model providers or fully self-hosted models · data-retention & erasure policy · corpus-version cache
invalidation · durable ingestion · trusted-proxy IP handling. **No HIPAA claim until all are in place.**
