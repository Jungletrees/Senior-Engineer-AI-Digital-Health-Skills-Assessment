# 12 — AWS Deployment & Networking

`DEPLOYMENT.md` already contains a real plan (AWS architecture, Lambda rationale, Bedrock switching,
DR, cost model, secrets). This file audits that plan against the code and gives you the networking
fundamentals to defend it.

## Target architecture (from DEPLOYMENT.md, validated against the code)

```
Route 53 → CloudFront + WAF
        → ALB (public subnets, TLS termination)
            ├─ ECS Fargate: Next.js
            ├─ ECS Fargate: Chainlit
            └─ ECS Fargate: FastAPI  (private subnets)
        SQS → ECS Fargate ingestion workers (private subnets)
        RDS PostgreSQL + pgvector (isolated DB subnets, Multi-AZ)
        S3 (source PDFs + page images)   ElastiCache/Redis (cache, rate limit)
        Secrets Manager / SSM + KMS      CloudWatch / OpenTelemetry
        Bedrock or external model APIs (via NAT / VPC endpoints)
```

### Fit check: does the code support this plan?
| Plan element | Code readiness | Change required |
|---|---|---|
| S3 for PDFs + page images | **Already coded** — `storage.py` `s3://` path, `UPLOAD_STORAGE_BACKEND`/`PAGE_IMAGE_STORAGE_BACKEND=s3` | set env + IAM + bucket |
| RDS pgvector | `DATABASE_URL` swap; migrations run via one-off task | point to RDS, run migration task |
| SQS ingestion workers | `worker.process_document(id)` is a clean, id-driven boundary | add producer (enqueue on upload) + consumer loop |
| Redis cache/rate limit | `CACHE_BACKEND`, `REDIS_URL` env exist; today Postgres-backed | implement Redis cache/rate-limit adapters |
| Bedrock/provider routing | `model_router` + provider clients already abstract this | add a Bedrock client behind the protocol |
| Secrets Manager | env-driven keys; router rejects placeholders | inject secrets at task start |
| Baked reranker weights | already in image (`HF_HUB_OFFLINE=1`) | none — image is deploy-ready |

**Panel line:** "The plan isn't aspirational hand-waving — the seams are in the code. S3 storage is
already implemented behind a backend flag, ingestion is a single id-driven function ready to sit
behind SQS, provider routing already abstracts Bedrock, and cache/Redis env vars are stubbed. Each
production step is triggered by a measured limitation, not added for appearance."

## Compute placement (defensible reasoning)
- **FastAPI → ECS Fargate (not Lambda):** it needs warm DB connection pools, the loaded local
  cross-encoder, predictable latency, and longer-lived HTTP — all awkward on Lambda cold starts and
  package limits.
- **Ingestion workers → ECS Fargate:** CPU-heavy OCR/rasterization/embedding; CPU-optimized tasks;
  scale independently of the API.
- **Lambda → lightweight glue only:** scheduled reconciliation (stuck-doc reaper), notifications,
  cleanup, small smoke checks. Not OCR/torch.

## SQS vs Kafka (say this)
> "SQS is sufficient for a document-ingestion queue: durability, retries, visibility timeouts, and a
> dead-letter queue cover the requirements. Kafka earns its complexity only with high event
> throughput, replay, ordered partition streams, or many independent consumers — none of which a PDF
> pipeline needs yet."

## RDS vs self-managed Postgres
Managed backups, patching, Multi-AZ failover, PITR, monitoring — less operational burden, and RDS
supports pgvector. Self-managing buys nothing here.

## Networking fundamentals (don't confuse layers)

### Docker bridge vs AWS VPC
- **Docker bridge** = a private virtual network **on one host**; containers get private IPs and talk
  by service-name DNS (`relational_db:5432`). This is `08`.
- **AWS VPC** = a logically isolated cloud network spanning AZs; **subnets** carve its CIDR into
  smaller networks, each tied to a route table and an AZ. **A Docker network is not an AWS subnet.**

### CIDR
`10.0.0.0/16` = 65,536 addresses; `/24` subnets like `10.0.1.0/24` (public-A), `10.0.2.0/24`
(public-B), `10.0.11.0/24` (private-A), `10.0.12.0/24` (private-B) = 256 each. Non-overlapping CIDRs
matter so routes are unambiguous and VPCs can peer.

### Public vs private subnet
"Public" ≠ "everything is exposed." A subnet is **public** when its route table routes
`0.0.0.0/0` to an **Internet Gateway**. A **private** subnet has no IGW route. Standard layering:
```
Internet → CloudFront/WAF → public ALB (public subnets) → ECS (private subnets) → RDS (isolated DB subnets)
```
RDS in isolated subnets = no internet path at all; only the app security group can reach it.

### NAT Gateway
Lets **private** subnets make **outbound** calls (Bedrock/provider APIs, package pulls) while
blocking unsolicited inbound. HA = one NAT per AZ; it costs money and per-GB. **VPC endpoints** are
the cheaper/safer alternative for AWS services (S3, Secrets Manager) — no internet hop.
**Analogy:** "A NAT gateway is an outgoing reception desk — private services can send letters out,
but outsiders can't start a conversation with them."

### ALB
Public ALB terminates TLS, health-checks targets, routes by path/host, supports WebSockets
(relevant for Chainlit). Internal ALB for service-to-service. Security-group-to-security-group rules
tie it to the app tier.

### Security groups (stateful firewalls) — example rules
```
ALB SG:  inbound 443 from internet;         outbound → app SG
App SG:  inbound app-port only from ALB SG;  outbound 5432 → DB SG; outbound 443 → NAT/VPC endpoints
DB SG:   inbound 5432 only from App SG
```
Stateful = return traffic is allowed automatically; you only write the initiating direction.

### Admin access
AWS Client VPN or **SSM Session Manager** (no open SSH port, IAM-authenticated, audited). Avoid
public port 22.

## Why each service (one line each, tie to a code fact)
- **CloudFront/WAF:** edge caching + rate/DoS rules in front of the ALB (the app's rate limiter is
  per-IP and DB-backed; WAF offloads volumetric abuse).
- **API Gateway (alt to ALB):** useful if you want managed authz/throttling; ALB is simpler for
  long-lived + WebSocket traffic.
- **RDS Proxy / PgBouncer:** only when replica × pool math approaches RDS `max_connections` (`07`).
- **KMS:** encrypt RDS/S3; **Secrets Manager/SSM:** inject keys; **Route 53:** DNS;
  **Cognito/OIDC:** the identity the prototype deferred.

## Cost & when-unnecessary
- Bedrock/provider cost dominates; the model router already picks the cheapest configured provider,
  so cost control starts in code.
- **Unnecessary until triggered:** Redis (until multi-replica rate-limit/cache coherence matters),
  SQS (until ingestion competes with API latency), Multi-AZ read replicas (until read load demands
  it), Kafka (likely never for this workload). Triggers are enumerated in `26`.
