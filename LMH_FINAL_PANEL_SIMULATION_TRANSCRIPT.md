# Last Mile Health — Senior Engineer, AI & Digital Health
## Final Panel Simulation — Master Transcript & Answer Guide

> **Candidate:** Wesala Joseph — Nairobi, Kenya
> **Role:** Senior Engineer, AI & Digital Health (Last Mile Health)
> **Evidence base:** the Jungletrees PDF-RAG assessment, audited at commit `4c44e35` on branch
> `codex/rag-precision-evidence-reliability-correctives`. Every code reference below is a real
> `file:line` in this repository — verified against `interview-code-ownership/` and
> `interview-prep-audit/`.
>
> **How to use this guide.** This is the full seven-persona simulation rendered as a transcript, so you
> can rehearse out loud. It contains all six simulation modes and every mandatory question type. Read
> each **Panel** line, answer it out loud *first*, then check yourself against the **Winning answer**.
> Marquee questions carry the full scoring block (six dimensions, strong/missing, follow-up) so you can
> internalise the rubric the real panel is using.

---

## Ground rules the guide enforces on you

Every strong **technical** answer follows five beats — do not skip one:

1. **Direct answer** (one sentence, no throat-clearing).
2. **Actual implementation** (name the `file:symbol`).
3. **Failure / limitation** (say it before they ask).
4. **Production progression** (what changes for real deployment, in what order).
5. **LMH / user relevance** (why a CHW, a clinician, or a program lead cares).

Every strong **behavioural** answer follows: real situation → your responsibility → specific action →
concrete result → learning applied to *this* role.

Three honesty rails you never cross, in any mode:

- Never claim HIPAA/PHI compliance, a production AWS deployment, a production DHIS2/Kobo/ODK/CommCare
  connector, native Android/iOS, production FHIR/HL7, or direct CHW field research.
- Never say "it can't hallucinate." Say "the model can't reach the user with an *invented citation or
  number*, because deterministic code validates both."
- Never quote a metric you didn't measure. The one number you may quote is the documented stress result
  (12/12, avg 94.44) — and you must label it "documented, not re-run just now."

---

## The revised 90-second introduction (memorise the shape, not the words)

> "I'm Wesala Joseph, an engineer based in Nairobi. My background is a bit unusual: I hold a BSc in
> Industrial Chemistry with Management, and I spent more than seven years in technical research and
> scientific data analysis — including Upwork Global Talent work — before I made a deliberate,
> self-directed transition into Python, statistics, machine learning, and full-stack AI systems.
>
> The reason I'm sitting here is the work itself. For your assessment I built a retrieval-augmented Q&A
> system over digital-health PDFs — FastAPI, PostgreSQL with pgvector, hybrid retrieval, a local
> cross-encoder reranker, and grounded generation. The part I'm proudest of isn't the model; it's that
> the model is *boxed in*. It writes prose and proposes citation markers, but deterministic, unit-tested
> code validates every citation and every number and builds the Sources list from the database — so it
> can't invent a source, a page, or a dose. That felt like the right instinct for health information.
>
> I'm honest about the edges: it's a prototype. Ingestion runs in-process, there's no live AWS
> deployment, no tenancy, and I make no compliance claim. I've mapped exactly what each of those becomes
> in production. What I'd bring to Last Mile Health is that combination — I can build the RAG and the
> safety rails, I can trace any line of it, and I come from a research and analysis discipline where being
> wrong about a number has consequences. That's the mindset I'd want near community health workers."

*Why it wins:* it leads with evidence, states the safety thesis in one line, pre-empts the gaps, and ties
to the mission — without a single unsupported claim.

---
---

# MODE 1 — FULL PANEL (60–75 minutes)

*A realistic final round. Seven personas, one question at a time, at least 40% follow-ups, starting
broad and probing weak areas. Marquee questions carry the full score block.*

---

### 🎙️ Panelist 1 — Director / Hiring Manager

**Panel:** "Before we go deep — in one minute, what did you actually build, and what did you deliberately
*not* build?"

**Winning answer:**
> "I built a grounded RAG chat over uploaded health PDFs. One FastAPI backend is the source of truth; two
> thin chat UIs — Next.js and Chainlit — POST the same `{message, session_id}` to `/api/v1/chat` and own
> no RAG logic. A PDF is validated at the edge, chunked to ~480 tokens, embedded to 1536-dim vectors, and
> indexed in Postgres/pgvector with an HNSW index plus a full-text `tsvector`. A question runs hybrid
> retrieval fused by Reciprocal Rank Fusion, a local cross-encoder rerank, grounded generation under a
> `[cite:n]` contract, then deterministic validation of citations and numbers.
>
> What I deliberately did **not** build: a durable ingestion queue, multi-tenant isolation, a live AWS
> deployment, and any PHI/HIPAA compliance. Those are scoped in `DEPLOYMENT.md` and
> `interview-code-ownership/14_…`, not pretended. Ingestion runs in-process via FastAPI `BackgroundTasks`
> (`documents/routes.py:133`), which is my single biggest prototype limitation — a restart mid-ingest can
> strand a document in `processing`."

| Dimension | Score | Note |
|---|---|---|
| Directness | 5 | Answers the exact question, both halves. |
| Technical accuracy | 5 | Every claim is code-backed. |
| Code evidence | 5 | `routes.py:133`, named docs. |
| Trade-off awareness | 5 | Names the biggest limitation unprompted. |
| LMH/user relevance | 4 | Could tie the "not built" list to safety-before-scale. |
| Honesty | 5 | No compliance or deployment claim. |

**Strong:** led with the safety architecture, volunteered the limitation. **Missing:** one sentence on
*why* that scoping is the right call for a small health-tech team. **Follow-up likely:** "You added a lot
for an assessment — where's the line between judgment and over-engineering?"

---

**Panel (follow-up):** "You added hybrid retrieval, reranking, an evidence gate, caching, idempotency,
audit, and a scheduled eval. For a 72-hour assessment, isn't that over-engineering?"

**Winning answer:**
> "The base RAG is small. Every extra layer targets a failure mode that is specifically *dangerous for
> health guidance*: irrelevant retrieval, an unsupported number, a fabricated citation, prompt injection
> in a document, a duplicate request double-charging a provider, a provider outage. Each one is
> deterministic and separately unit-tested — they're correctness decisions, not features.
>
> And I'll name what *is* over-engineering for a five-person team: the agentic retrieval cascade with
> query expansion, and the full scheduled-eval/anomaly stack. They show production judgment, but I'd gate
> them behind flags and collapse the multi-agent framing into plain functions until metrics justify it
> (`13_…` Q68, Q71). What I would *not* remove is the deterministic grounding and citation core — that's
> the actual value."

*Why it wins:* it reframes "features" as "failure modes," then does the thing weak candidates never do —
volunteers its own over-engineering and the deletion plan.

**Follow-up:** "Which feature shows production judgment rather than feature count?" → *Idempotency as a DB
invariant, the honest degraded mode, the SAVEPOINT around trace writes, and "only grounded+cited answers
are cacheable."*

---

**Panel:** "You're one of a handful of engineers. A CHW-facing feature and a data-integrity bug land the
same morning. How do you prioritise?"

**Winning answer:**
> "Integrity first, almost always — but I'd frame it by user harm, not by my preference. If the data bug
> can produce a wrong answer that reaches a health worker — say a stale cache serving an outdated dose
> after a corpus edit (`14_…`, the corpus-version cache gap) — that outranks a new feature, because in
> this domain a confident wrong answer is worse than a missing one. That asymmetry is literally encoded in
> my evidence gate: `post_retrieval_decision` only refuses numeric-intent-with-zero-digits, because a
> false refusal is a worse user experience but a false *answer* is a safety event (`evidence_gate.py`).
>
> Concretely: I'd triage the bug's blast radius from `query_audit_log` first, ship a contained mitigation,
> then return to the feature. And I'd communicate the trade-off to the program owner in plain language,
> because on a small team the cost of that decision is shared."

---

### 🎙️ Panelist 2 — Applied AI Lead

**Panel:** *(MANDATORY: RAG evidence-safety)* "Health workers will act on these answers. Convince me the
model cannot show a user a citation or a number it invented. Where is that in the code?"

**Winning answer:**
> "Two independent deterministic layers, both after generation.
>
> **Citations:** the model only ever emits `[cite:n]` markers — it never writes a filename or page. In
> `response_presenter.py:187 present_answer`, I move each marker to the sentence end, validate `n` against
> the candidate list I handed the model, **drop any id it invented** into `dropped_markers`, renumber so
> the Sources list has no gaps, and render Chicago superscripts. The Sources line itself is built by
> `reference_line` purely from `CitationCandidate` metadata that came off the chunk row — so a `[cite:99]`
> when only three sources exist is silently dropped, not shown (`13_…` Q15). Proven in
> `test_response_presenter.py`.
>
> **Numbers:** `numeric_grounding.py:71 numeric_claims_supported` extracts every value+unit from the
> answer and requires an exact match in the *cited* source — tolerance `0.0` by policy
> (`settings.py:86`). If the model says '10 ml' and the source says '5 ml', it returns
> `(False, ['10 ml'])`, the output filter (`guardrails.py:121 filter_output`) replaces the whole answer
> with `SAFE_FALLBACK_MESSAGE`, and — critically — that answer is **never cached** (`chat.py:320`).
>
> **What I am *not* claiming:** this stops *invented* numbers, not *wrong reasoning*. It does not validate
> derived arithmetic like 5 ml/kg × 12 kg = 60 ml unless '60 ml' appears verbatim, it doesn't do unit
> conversion beyond a canonical map, and it ignores bare unitless integers by design
> (`numeric_grounding.py:9-45`). In production I'd add an audited arithmetic checker and NLI-based
> entailment grounding. For a CHW, the guarantee I *can* make is the one that matters most: the system
> would rather say 'I don't have that' than hand over a confident fabricated dose."

| Dimension | Score | Note |
|---|---|---|
| Directness | 5 | Names both layers immediately. |
| Technical accuracy | 5 | Exact symbols, exact behaviour. |
| Code evidence | 5 | `present_answer:187`, `numeric_claims_supported:71`, `chat.py:320`. |
| Trade-off awareness | 5 | Volunteers the three blind spots. |
| LMH/user relevance | 5 | "Rather say I don't have that than fabricate a dose." |
| Honesty | 5 | Explicit "what I'm not claiming." |

**Strong:** the "not claiming" paragraph is what separates a senior answer from a demo pitch. **Missing:**
nothing material — optionally cite the test file names for both. **Follow-up:** "A citation can be valid
and still support an irrelevant answer — how do you catch *that*?"

---

**Panel (follow-up):** "Right — a citation can be *valid* but the sentence still isn't *supported* by it.
How do you catch that?"

**Winning answer:**
> "Correct — 'cited' is not 'supported,' and I treat them as different checks. Relevance is handled at
> retrieval time by the cross-encoder rerank score; grounding is a separate, post-citation check. In
> `guardrails.py`, `lexical_grounding_passes` requires each answer sentence to share at least 0.15
> term-overlap with its cited chunk, and numeric grounding runs on top of that. If a sentence has no
> surviving citation at all, `require_sentence_citations` (`chat.py:397`) converts the *whole* answer to
> the no-answer.
>
> I'm honest that 0.15 lexical overlap is a heuristic, not semantic entailment — it can pass something
> loosely worded or fail something correctly paraphrased. The production upgrade is an NLI/entailment
> model, which is in my limitations table (`14_…`). But the layering means a bad answer has to defeat
> rerank *and* lexical overlap *and* numeric grounding *and* citation validation to reach a user."

---

**Panel:** "How is your model chosen at runtime, and what happens when you have no API key at all?"

**Winning answer:**
> "`model_router.py:114 resolve` picks the cheapest *real-keyed* provider per task, scored by
> `blended_cost = input×4 + output` — input is weighted ×4 because chat turns send long context against a
> short answer, so input dominates real cost (`ModelOption.blended_cost:53`). Placeholder keys are
> rejected by `is_real_key` — under 16 chars, or `your-`/`changeme` — so an unconfigured system degrades
> honestly instead of 401-ing every call.
>
> With no key, `resolve` returns `None` and I fall back to a `DeterministicGenerationClient` that extracts
> sentences, and `/chat` surfaces `model_status.mode = "degraded"` with a plain-language notice
> (`model_router.py:178-189`). It doesn't crash and it doesn't *silently* give a worse answer — the user
> is told search is limited. My live probe during the audit showed `full/gemini`. That honest-degraded
> path is the kind of thing that matters when you're deploying to environments where a key or a network
> can genuinely be missing."

---

### 🎙️ Panelist 3 — Backend / Data Engineer

**Panel:** *(MANDATORY: SQL / transaction / concurrency)* "Two identical chat requests hit you at the same
instant — same session, same turn. Walk me through exactly what the database does so you don't generate
and bill twice."

**Winning answer:**
> "This is enforced as a database invariant, not application luck. The idempotency key is
> `f'{session_id}:{turn_seq}'` where `turn_seq` is the user-message count + 1 (`chat.py:125`). Both
> requests try to `INSERT` a `query_audit_log` row carrying that key, which has a `UNIQUE` constraint
> (`models.py`, the constraint is the real mechanism). Postgres lets exactly **one** INSERT win; the loser
> gets an `IntegrityError`.
>
> The winner runs the pipeline once. The loser goes into `_wait_for_duplicate` (`chat.py:515`) and **polls
> for the winner's answer** — and the detail I'd point to specifically is `chat.py:528`: it calls
> `await db.close()` *before each sleep*, so N concurrent duplicate polls don't pin N idle pooled
> connections. One generation happens; nobody is billed twice. This is **runtime-verified** in
> `test_chat.py`.
>
> **Failure edge:** if the original turn already terminally failed — say it was rate-limited —
> `_terminal_failure_status` (`chat.py:537`) surfaces that same terminal error rather than a phantom
> `in_flight`, so a retry doesn't hang. **Production progression:** polling is fine at this scale, but I'd
> move to `LISTEN/NOTIFY` or a pub/sub signal to avoid the poll loop under real concurrency. For LMH that
> matters because intermittent connectivity means clients *will* retry — idempotency is what keeps a
> flaky network from double-charging a provider or double-writing state."

| Dimension | Score | Note |
|---|---|---|
| Directness | 5 | "Database invariant, not application luck." |
| Technical accuracy | 5 | UNIQUE → one winner, loser polls. |
| Code evidence | 5 | `chat.py:125,515,528,537`. |
| Trade-off awareness | 5 | Poll-vs-pubsub named. |
| LMH/user relevance | 5 | Connects retries to flaky networks. |
| Honesty | 5 | "runtime-verified" is precise. |

**Strong:** the connection-release detail (`chat.py:528`) is interview gold — almost nobody volunteers
pool awareness. **Missing:** nothing. **Follow-up:** "Why does the connection-pool detail matter when you
scale to multiple replicas?"

---

**Panel (follow-up):** "Good. Now scale that to five API replicas. Where does the connection story bite
you, and where does the scheduler bite you?"

**Winning answer:**
> "Two different problems. **Connections:** each replica holds its own pool — default 10 + 20 overflow —
> so five replicas can multiply out to more connections than Postgres allows. Mitigation is bounded pools
> plus PgBouncer in front of RDS; the idempotency poller already releases connections between sleeps, so
> it doesn't make it worse. **Scheduler:** the cache/eval scheduler must *not* run on all five replicas.
> `scheduling/singleton.py run_singleton` takes a `pg_try_advisory_lock` per job, so only one replica wins
> the lock and runs it — the others no-op (`13_…` Q66). In production I'd take the scheduler out of the
> app entirely and use a K8s CronJob or EventBridge, which is in my limitations table."

---

**Panel:** "Your retrieval builds SQL with a vector literal. Is that a SQL-injection surface?"

**Winning answer:**
> "No, and I can show why. In `hybrid_search.py`, `_vector_literal` formats the embedding as `[v1,v2,…]`
> and passes it as a **bound** `:query_embedding` parameter cast to `vector` — it's parameterized, not
> string-concatenated user text. The one interpolated value is `hnsw.ef_search`, and that's guarded by
> `int(...)` so it can only ever be an integer (`SET LOCAL hnsw.ef_search = 40`, `hybrid_search.py:39`).
> The lexical side uses `plainto_tsquery`, which treats input as data, not query syntax. So retrieval has
> no injection surface. The honest caveat lives elsewhere: the *prompt* injection surface — a document
> that says 'ignore your instructions' — which is a different mitigation I can walk through."

---

**Panel:** "Why one Postgres for everything? Why not a dedicated vector database?"

**Winning answer:**
> "Because it keeps vectors, document metadata, chat history, caches, and the audit trail in **one
> transactional system** — no dual-write, no cross-store consistency problem. When I answer a question I
> read chunks and write an audit row in the same world. The trade-off I own: single-node HNSW has a
> scaling ceiling — at, say, a million chunks, index memory and query latency grow, and I'd tune
> `ef_search`, watch p95 and recall on my eval set, and move to a dedicated vector DB *when it's the
> measured bottleneck*, not before (`13_…` Q45, `17_…`). For a health program shipping a bounded corpus of
> guidelines, the operational simplicity of one datastore is worth far more than premature scale."

---

### 🎙️ Panelist 4 — Cloud / SRE Engineer

**Panel:** *(MANDATORY: browser-to-cloud packet flow)* "A CHW opens the Next.js chat in a browser and
sends a message. Trace the packet from the browser to the database and back. Be specific about hostnames."

**Winning answer:**
> "I'll do it on this stack, then map it to AWS.
>
> **Browser → backend.** The Next.js *browser* code calls the backend **directly** at
> `localhost:6100/api/v1` via `NEXT_PUBLIC_API_BASE_URL` (`frontend/src/lib/documentsCore.js
> getApiBaseUrl`). There's no Next.js server-side proxy. This is the canonical subtlety: the browser runs
> on the user's machine, so it *cannot* resolve a Docker Compose service name like `backend` — it must use
> the host-published port. The compose var `BACKEND_URL=http://backend:6100` exists on the frontend
> container but is only meaningful to server-side code. Because the origins differ, CORS matters:
> `main.py` allows `http://localhost:3000` and `:8000` explicitly, not `*`.
>
> **Into the backend.** The request passes middleware in this order —
> `InputValidation → SecurityHeaders → CORS → UnhandledError` (`main.py:40-49`) — hits `/api/v1/chat`,
> and inside the container the backend reaches Postgres as `relational_db:5432` via Compose's internal
> DNS (`DATABASE_URL`). Note `backend → localhost:5432` would fail — `localhost` inside a container is the
> container itself.
>
> **Back out.** The JSON answer returns over the same CORS-allowed origin; the browser renders Chicago
> superscripts.
>
> **AWS mapping (documented, not deployed):** CloudFront → ALB (TLS, health checks) → ECS task for the
> API; the API reaches RDS Postgres by its **private DNS endpoint**, gated by a security group instead of
> the bridge network, in a private subnet with no internet route; outbound model calls exit via NAT
> (`interview-prep-audit/12_…`, `DEPLOYMENT.md`). I want to be clear that second half is a plan — there's
> no live AWS deployment."

| Dimension | Score | Note |
|---|---|---|
| Directness | 5 | Traces it end to end. |
| Technical accuracy | 5 | `localhost`-in-container, CORS, DNS all correct. |
| Code evidence | 5 | `main.py:40-49`, `getApiBaseUrl`. |
| Trade-off awareness | 4 | Could note the browser-direct-call as a prod hardening item. |
| LMH/user relevance | 4 | Tie to TLS/edge for real users. |
| Honesty | 5 | Labels AWS as documented-only. |

**Strong:** the "browser can't resolve a container name" point, volunteered. **Missing:** one line that in
production you'd terminate TLS at the edge and not expose the backend port to the browser directly.
**Follow-up:** "Why is the middleware order — UnhandledError *inside* CORS — deliberate?"

---

**Panel (follow-up):** "Why is `UnhandledError` added *inside* CORS in your middleware stack? Why does
order matter?"

**Winning answer:**
> "Because middleware added inner-first means CORS wraps the error handler. If an exception escaped
> *outside* the CORS layer, the browser would see a response with no `Access-Control-Allow-Origin` header
> and report a phantom 'missing CORS header' error — masking the real 500. With `UnhandledError` inside
> CORS (`main.py:40-49`, `guardrails.py:227`), even a 500 comes back with CORS headers, so the browser
> shows the actual error. Order isn't cosmetic — it's the difference between debugging the real failure
> and chasing a fake CORS ghost."

---

**Panel:** *(MANDATORY: unknown-crash scenario)* "It's 2 a.m. A health worker reports the chat 'gave a
weird answer' yesterday. You don't know what broke. Walk me through your investigation."

**Winning answer:**
> "I have a deterministic trail designed for exactly this, and I'd follow the join key, not grep logs
> blindly.
>
> 1. **`query_audit_log`** — find the turn. It records `cache_status`, which model answered, whether it
>    was grounded, and `filter_reason`. That immediately tells me: was this a cache hit? a degraded model?
>    a filtered answer that still shipped? (`chat.py:768 _finalize_audit`.)
> 2. **`agent_trace_log`**, joined on `query_audit_log_id` — the per-decision trace: router choice, rerank
>    scores, any refusal. Written with a SAVEPOINT (`tracing.py:137 record_decision`) so a failed trace
>    write can never poison the actual request.
> 3. **`chat_messages`** — the exact answer text plus `source_chunk_ids`.
> 4. **`chunks`** — go to those chunk ids and ask the decisive question: *was the number actually in the
>    source, or did grounding have a blind spot?*
>
> That path is documented as the incident runbook in `09_…`. **The honest gap:** if the failure happened
> *before* the audit row was written — a pre-audit crash — I have no client-side trace id to correlate,
> because there's no OpenTelemetry trace context propagated from the UI yet. That's the first
> observability item in my production plan. For a health deployment, being able to answer 'why did this
> specific worker get this specific answer' is not optional, which is why the trail is a first-class table,
> not an afterthought."

| Dimension | Score | Note |
|---|---|---|
| Directness | 5 | "Follow the join key, not grep blindly." |
| Technical accuracy | 5 | Four-table path is exact. |
| Code evidence | 5 | `chat.py:768`, `tracing.py:137`. |
| Trade-off awareness | 5 | Pre-audit gap volunteered. |
| LMH/user relevance | 5 | "Why did this worker get this answer." |
| Honesty | 5 | Names the missing trace id. |

**Strong:** structured, ends at the *data*, admits the pre-audit blind spot. **Follow-up:** "How would
OpenTelemetry change that, and where would the trace context enter?"

---

**Panel:** "Your Docker stack — `docker compose down` versus `down -v`. What survives, and why does it
matter here specifically?"

**Winning answer:**
> "`down` keeps the named volumes — `db_volume`, `uploads_volume`, `page_images_volume` — so the database,
> uploaded PDFs, and page images all survive. `down -v` deletes the volumes: everything is gone. This
> matters here for a specific consistency reason I hit and fixed (commit `52df15`): the uploaded PDFs and
> page images live on volumes *separate* from the DB. If those file volumes were wiped while `db_volume`
> survived, I'd have `documents` rows marked `indexed` whose source file no longer exists — re-ingest and
> page-image fetch would then fail. The named volumes keep files consistent with the DB across
> recreation. In production this whole problem disappears because source files live in S3, not a container
> volume — which is exactly why 'externalize storage to S3' is step one of my migration path."

---

### 🎙️ Panelist 5 — Digital-Health Specialist

**Panel:** *(MANDATORY: DHIS2 / field-platform integration)* "Our data lives in DHIS2 and forms come
through Kobo and ODK. How would your system integrate with those? Be honest about what you've actually
built."

**Winning answer:**
> "Straight honesty first: I have **not** built a production DHIS2, Kobo, ODK, or CommCare connector, and
> I won't pretend the assessment contains one. What I *have* built is the shape that makes those
> integrations tractable, and I understand the platforms well enough to design the seam.
>
> DHIS2 exposes a Web API — the analytics and `dataValueSets` endpoints — and Kobo/ODK speak the
> OpenRosa/`/submission` API and export structured form data. My ingestion boundary is already a clean
> function: `worker.py:32 process_document(id)` takes an identifier and produces indexed, chunked,
> embedded content. A DHIS2 or Kobo connector would be a *new source adapter* feeding that same boundary —
> pull program documents, indicator definitions, or SOPs on a schedule, normalise them, and index them
> exactly like a PDF. The retrieval, grounding, citation, and audit layers downstream don't change.
>
> The parts I'd treat as real work, not glue: authentication and token refresh against a DHIS2 instance;
> respecting its data model rather than flattening it; and — most importantly — **not** ingesting
> patient-level PHI from Kobo submissions into a RAG corpus without the tenancy, encryption, and access
> controls I explicitly haven't built. For guidance documents and indicator metadata, the integration is a
> source adapter. For patient data, it's a compliance project first. I'd rather scope that correctly than
> claim a connector I don't have."

| Dimension | Score | Note |
|---|---|---|
| Directness | 5 | Leads with the honest boundary. |
| Technical accuracy | 5 | Correct API surfaces, correct seam. |
| Code evidence | 4 | `worker.py:32` as the integration point. |
| Trade-off awareness | 5 | Guidance-docs vs PHI distinction. |
| LMH/user relevance | 5 | Understands their actual stack. |
| Honesty | 5 | "I have not built a connector." |

**Strong:** turns a gap into an architecture answer without bluffing. **Follow-up:** "Where exactly in the
code does a new source adapter plug in, and what would you *not* let it do?"

---

**Panel (follow-up):** "Suppose we ingest indicator definitions from DHIS2 nightly. How do you keep the
RAG answers from going stale when those definitions change?"

**Winning answer:**
> "This lands on a limitation I already flag as clinical-grade: my caches have **no corpus-version key**
> (`14_…`). Today a paraphrased question can hit a semantically-cached answer built from an *old*
> definition, because the semantic cache only checks cosine ≥ 0.92 and model scope, not corpus freshness.
> Mitigations that exist: a 24-hour TTL, cache hygiene, and citations rebuilt from stored
> `source_chunk_ids` so a deleted chunk drops out. But that's not enough for changing definitions.
>
> The correct fix, which I'd sequence early for a DHIS2 feed: add a corpus-version (and prompt-version)
> component to the cache key and **purge on ingest/delete**. When the nightly sync changes a definition,
> the version bumps and every stale cached answer misses cleanly and re-derives. For LMH that's not a
> performance nicety — a stale indicator definition served confidently is exactly the kind of quiet wrong
> answer that erodes trust with the people relying on it."

---

### 🎙️ Panelist 6 — CHW Product Lead

**Panel:** *(MANDATORY: low-bandwidth / offline)* "Our users are community health workers on cheap Android
phones, often with intermittent 2G or no signal. How would this system work for them? What have you
actually solved versus what's aspirational?"

**Winning answer:**
> "Honestly: what I built is a *server-side* RAG service with two browser chat clients. It is **not** a
> native offline mobile app, and I won't claim it is. So let me separate what genuinely helps low-bandwidth
> users from what's still to build.
>
> **What actually helps today:** the response is compact text with citations, not a heavy payload — good
> for a thin pipe. The idempotency design (`chat.py:515`) directly serves flaky networks: if a CHW's
> request times out and the client retries, the UNIQUE key ensures one generation and returns the same
> answer, so a dropped connection doesn't double-charge or double-write. Caching (`cache/exact.py`,
> `cache/semantic.py`) means common questions return without re-running the model — cheaper and faster on
> a slow link. And the system fails *safe and legible*: on a missing model key it degrades honestly and
> tells the user, rather than hanging.
>
> **What's aspirational and how I'd build it:** true offline needs an on-device or edge story — a small
> local model or a synced subset of the corpus, an append-only queue of questions that syncs when
> connectivity returns, and conflict-free reconciliation. That's a real project, not a config flag, and
> it's the honest boundary: no native Android/iOS delivery exists here. **The design principle I'd carry
> in:** in a low-literacy, low-bandwidth setting, a confident wrong answer is more dangerous than a slow or
> absent one — which is why every safety rail I built prefers refusal over fabrication. That instinct is
> the part that transfers directly to CHW work."

| Dimension | Score | Note |
|---|---|---|
| Directness | 5 | Separates real from aspirational up front. |
| Technical accuracy | 5 | Idempotency/cache genuinely help thin pipes. |
| Code evidence | 4 | `chat.py:515`, cache modules. |
| Trade-off awareness | 5 | Names the offline project honestly. |
| LMH/user relevance | 5 | Low-literacy safety framing. |
| Honesty | 5 | "Not a native offline app." |

**Strong:** refuses to fake an offline story, then shows the design values already point the right way.
**Follow-up:** "Who owns the human escalation when the system refuses to answer?"

---

**Panel (follow-up):** "When your system says 'I don't have that in the sources,' what happens to the
health worker's actual question? Who owns the escalation?"

**Winning answer:**
> "Right now the system does the safe thing — it returns the no-answer rather than guessing — but I'll be
> honest that the *escalation loop itself is a product gap*, not something I built. A refusal that dead-ends
> is a poor experience for someone with a sick patient in front of them.
>
> How I'd design it: the no-answer should offer a path — log the unanswered question (I already have the
> audit trail to capture it), surface it to a supervising clinician or a triage queue, and, where a
> protocol exists, route to a human. The refusal is the *floor*, not the product. The engineering piece I
> own is making refusals visible and analysable — the unanswered-question stream is a signal about corpus
> gaps that a program lead should see. But *who* the human escalation point is — a supervisor, a hotline, a
> clinician — is a decision for the health program and the CHW workflow, and I'd want to design that
> *with* them, not impose it. The one thing I would never do is make the system fill the gap by guessing."

---

### 🎙️ Panelist 7 — Values / Capacity-Building Interviewer

**Panel:** *(MANDATORY: behavioural ownership story)* "Tell me about a time you owned something hard end to
end — where it would have been easy to cut a corner, and you didn't."

**Winning answer (situation → responsibility → action → result → learning):**
> "**Situation:** building this assessment, I got the whole RAG pipeline working — retrieval, generation,
> citations rendering nicely. It demoed well. But when I stress-tested it, I found the model would
> occasionally produce a number that *looked* cited but wasn't actually in the source. The easy corner to
> cut was to ship it — it was a prototype, and a reviewer might never hit that case.
>
> **Responsibility:** I decided that for a health-information system, a fabricated dose that reaches a user
> is the one failure I couldn't accept, prototype or not.
>
> **Action:** I built numeric grounding as a separate deterministic layer — `numeric_grounding.py:71
> numeric_claims_supported` — that extracts every value+unit from the answer and requires an exact match
> in the cited source, with the whole answer filtered to a safe fallback and never cached if it fails
> (`chat.py:320`). Then I wrote the tests to prove the '5 ml vs 10 ml' case actually gets filtered, and I
> documented the blind spots I *couldn't* close — derived arithmetic, unit conversion — rather than hide
> them.
>
> **Result:** the documented stress run scored 12/12, average 94.44 — and I'll flag that's the recorded
> result, not something I re-ran this minute. More importantly, I can now stand in front of a panel and say
> the model can't hand a user an invented number, and point at the code.
>
> **Learning applied to this role:** in health tech, the corner you're tempted to cut is usually the exact
> safety property that matters. I'd bring that instinct to LMH — build the demo, then go find the failure
> mode that would hurt a health worker, and close it before I call it done."

| Dimension | Score | Note |
|---|---|---|
| Directness | 5 | Clear situation and stakes. |
| Technical accuracy | 5 | Real code, real behaviour. |
| Code evidence | 5 | `numeric_grounding.py:71`, `chat.py:320`. |
| Trade-off awareness | 5 | Documents the blind spots. |
| LMH/user relevance | 5 | Ties the value to health safety. |
| Honesty | 5 | Labels the metric as recorded. |

**Strong:** it's a *real* story from the actual work, with the number labelled honestly. **Follow-up:**
"You worked largely solo on this. How do you collaborate and mentor when the stakes are shared?"

---

**Panel (follow-up):** "This was solo work. Last Mile Health is a small team building capacity in others.
How do you work with people who know less code than you — or more health context than you?"

**Winning answer:**
> "Two directions, and I've lived both. Coming from an Upwork and research background, most of my work
> *was* translating between people who don't share a vocabulary — I'd take a client's fuzzy business
> question and turn it into an analysis, then turn the result back into something they could act on. That's
> the same muscle as explaining to a program lead *why* the system refused to answer, in plain language,
> without hiding behind 'the model decided.'
>
> On the health-context side, I'd be the one who knows less — I have not done direct CHW field research,
> and I'd treat the clinicians and CHWs as the domain authority. My job is to make the system *legible* to
> them: surface the unanswered-question stream so they can see corpus gaps, show them the citations so they
> can verify, and design the escalation *with* them. On mentoring: the way I've documented this codebase —
> a feature-to-code matrix, a limitations table, walkthrough scripts — is deliberately how I'd onboard a
> junior engineer. I write things down so the knowledge isn't trapped in my head, which is the whole point
> of capacity-building rather than dependency."

---

### 🎙️ Director — closing

**Panel:** *(MANDATORY: honest-gap question)* "Last question from me. What's the one thing on this job
description you're genuinely weakest on — and don't give me a humble-brag."

**Winning answer:**
> "Production cloud operations and health-systems interoperability at real scale. Concretely: I have not
> run a live AWS deployment, I have not built a production DHIS2/Kobo/ODK connector, I have not shipped
> native mobile, and I have not worked inside a PHI-compliance regime. Those aren't things I've done and
> under-sold — they're genuine gaps.
>
> What I'd say alongside that: I've built the *seams* for all of them and I understand the target state —
> the S3/SQS migration path, the source-adapter boundary for DHIS2, the before-PHI checklist — so I'm not
> starting from zero, I'm starting from a plan. And the transition I already made — from industrial
> chemistry and research into shipping a full-stack AI system with deterministic safety rails — is
> evidence I close gaps deliberately rather than fake them. I'd expect to close the cloud-ops and
> interoperability gaps the same way, fast, and with senior engineers who've done it before. I'd rather
> you hire me knowing exactly where I'll need support than discover it later."

*Why it wins:* it answers the real question, refuses the humble-brag, and reframes the gap as a track
record of closing gaps — without inventing a single credential.

---
---

# MODE 2 — TECHNICAL PRESSURE TEST

*RAG, Python, SQL, cloud, networking — rapid, code-anchored, minimal preamble. Answer in the five-beat
shape; the panel will say "show me" if you wave your hands.*

**T1 — "Why lexical retrieval if your embeddings are already semantic?"**
> Exact tokens — drug names, policy codes, acronyms like IMCI, doses like `5 ml/kg` — are where dense
> vectors blur neighbours; lexical nails literal matches. `lexical_search` (`hybrid_search.py:77`) uses
> `ts_rank_cd` + `plainto_tsquery` over a generated `content_tsv`. I fuse both, I don't choose. *Avoid:*
> "embeddings make lexical redundant."

**T2 — "Why RRF instead of normalising and adding the scores?"**
> `ts_rank_cd` and cosine distance are different units and scales; normalising them is arbitrary and
> corpus-sensitive. RRF keeps only rank position: `Σ 1/(60+rank)`, `reciprocal_rank_fusion:126`. Its
> docstring literally says *"ordering-only, never confidence."* *Avoid:* "RRF gives the best answer."

**T3 — "What's `k`, and where is it set?"**
> `k=60`, `settings.rrf_k` (`settings.py:41`), used at `hybrid_search.py:135`. Larger `k` flattens the
> rank-position advantage. *Avoid:* guessing a number not in code.

**T4 — "Do the RRF math: a chunk ranked 1st lexical, 3rd vector."**
> `1/(60+1) + 1/(60+3) = 0.01639 + 0.01587 = 0.03226`. Agreement across both lists is what wins.

**T5 — "Why rerank *after* retrieval, not instead of it?"**
> A cross-encoder scores a (query, passage) pair jointly — accurate but O(candidates); you can't run it
> over the whole corpus. Retrieval cheaply narrows to 20, `_local_rerank` (`rerank.py:46`) re-scores those
> to top-5 via logits → sigmoid. *Avoid:* "rerank replaces retrieval."

**T6 — "Where do the reranker weights come from at runtime?"**
> Baked into the Docker image in a multi-stage build; `HF_HUB_OFFLINE=1` so nothing is fetched at runtime;
> lazy singleton `get_local_reranker`. CI asserts the offline guard (`ci.yml:115`). *Avoid:* "downloaded
> on first request."

**T7 — "Reranker unavailable — what happens?"**
> `get_local_reranker` raises a clear `RuntimeError` (`rerank.py:94`); tests inject a `FakeReranker`; a
> hosted path exists behind `rerank_provider`. *Avoid:* "it silently skips."

**T8 — "Top-k and top-n?"** → `retrieval_top_k=20`, `rerank_top_n=5`. Don't conflate them.

**T9 — "When does query expansion fire?"**
> Only when rerank confidence < `retrieval_agent_confidence_threshold=0.55`, capped at
> `max_iterations=3`, using the FAST model, falling back to the original query on failure
> (`retrieval_agent.py:159`). *Avoid:* "it always expands."

**T10 — "Vector operator and index?"**
> `<=>` cosine distance over HNSW `vector_cosine_ops(m=16, ef_construction=64)` (migration `0003:34`);
> per-query recall knob `SET LOCAL hnsw.ef_search = 40` (`hybrid_search.py:39`).

**T11 — "Is the pipeline async? Any CPU-bound step?"**
> All request handlers are async. The CPU-bound step is the cross-encoder rerank running *in the API
> process* — my tail-latency risk under load. Production: move rerank to a worker/GPU service or hosted
> reranker (`14_…`). *Avoid:* "everything is I/O-bound."

**T12 — "Where is the generation client built?"**
> Once, in `lifespan` (`main.py:25`), stored on `app.state` — not per request, to avoid a new HTTP client
> and a repeated provider-warning every turn.

**T13 — "How does the `tsvector` stay in sync with content?"**
> `content_tsv` is `GENERATED ALWAYS AS to_tsvector('english', content) STORED` (migration `0003:21`) —
> Postgres maintains it; the app *can't* forget to update it. English-only is the honest limitation.

**T14 — "Embedding dimension, and how does a 3072-dim Gemini model fit a 1536 column?"**
> Column is fixed `VECTOR(1536)`. Gemini's 3072-dim model is Matryoshka-truncated to 1536 and
> L2-normalised (`model_router.py:79`, `chunking.py:119`). *Avoid:* "just change the column" — that
> re-embeds the whole corpus.

**T15 — "Is a partially-embedded document ever committed?"**
> No. `validate_embedding_batch` guards shape; a failure raises and the whole doc goes `failed` in a fresh
> transaction — no half-indexed commit (`chunking.py:519`, `worker.py:146`).

**T16 — "SQL injection in retrieval?"** → None. Bound `:query_embedding` cast to `vector`; `ef_search`
guarded by `int()`; lexical via `plainto_tsquery`. The real injection surface is *prompt* injection, a
different mitigation.

**T17 — "Exact vs semantic cache — order and why?"**
> Exact first: `sha256(normalize_query(q))`, a hash lookup with no embedding cost (`cache/exact.py:41`).
> Semantic on miss: costs an embedding, then cosine ≥ 0.92 filtered by `embedding_model`
> (`cache/semantic.py:31`). Model-scoping is essential — a different model must never hit.

**T18 — "How can a stale cache cause a clinical error?"**
> A corpus edit changes the correct dose, but a paraphrased query still hits the old cached answer —
> there's no corpus-version cache key. Mitigations: 24h TTL, hygiene, rebuilt refs. Fix: corpus/prompt
> version in the key + purge on ingest/delete (`14_…`). This is my honest clinical-grade gap.

**T19 — "What is *never* cached?"**
> No-answers, filtered answers, provider failures, uncited answers. `eligible = passed AND citations`
> (`chat.py:320`). So a fabricated-number answer can't poison the cache.

**T20 — "Provider timeout and retry behaviour?"**
> httpx 60s (gemini), 20s (expansion); `_gemini_post_with_retry` up to 7 attempts, exponential backoff to
> 60s, honours `Retry-After`, no retry on 4xx. An endpoint-level generation failure returns a safe
> no-answer, uncached (`chat.py:293`). Production adds a circuit breaker + fallback provider (`14_…`).

**T21 — "Docker network vs AWS subnet — one sentence each."**
> Docker network = one host's virtual bridge with service-name DNS. AWS subnet = an AZ-spanning slice of a
> VPC CIDR. `backend → relational_db:5432` locally becomes `ECS task → RDS private DNS endpoint`, gated by
> a security group instead of a bridge network.

**T22 — "Why RDS in a private subnet, and why does it still need NAT?"**
> Private subnet = no internet route, so only the app security group can reach the DB — nothing from the
> public internet. It needs NAT for *outbound-only* calls (model APIs, package installs) without being
> reachable inbound.

**T23 — "Pool exhausted under load — what happens, and what did you already do about it?"**
> Requests wait or error. I already release the pooled connection between idempotency-poll sleeps
> (`chat.py:528`) so duplicate polls don't pin idle connections. Production: bounded pools + PgBouncer;
> per-replica pools are why five replicas can exhaust Postgres.

**T24 — "Did the full test suite pass when you audited this?"**
> I ran targeted subsets live: 43 pure-logic tests passed; 77 DB-backed tests passed on a throwaway
> Postgres; `test_migrations` failed as a *harness artifact* of my URL override — it's CI-green. I did
> **not** run all 41 test files here. *Avoid:* "all tests passed."

---
---

# MODE 3 — MISSION & PRODUCT

*CHW, low-resource, responsible AI, stakeholders. The panel cares whether you think about the human on the
other end, not just the model.*

**M1 — "Why RAG and not fine-tuning for health guidance?"**
> RAG grounds answers in *these specific* guideline PDFs with citations, and I can update the corpus
> without a training loop — critical when protocols change. Fine-tuning bakes knowledge in opaquely and is
> hard to audit or update. *Avoid:* "RAG stops hallucinations" — it *reduces* them with deterministic
> controls, and I can name each one.

**M2 — "A CHW asks something outside the uploaded guidelines. What should happen — and what does happen?"**
> It should refuse rather than guess, and it does: the evidence gate refuses external/current-fact
> questions before retrieval (`evidence_gate.py:55`), and an answer with no surviving citation becomes the
> no-answer (`chat.py:397`). The *product* gap I own is the escalation path after refusal — logging the
> question, surfacing it to a supervisor. The refusal is the safety floor, not the finished experience.

**M3 — *(responsible-AI / health-risk)* "What's the single most dangerous thing this system could do to a
health worker, and how have you constrained it?"**
> Hand over a confident, wrong, *specific* instruction — a dose, a frequency — that the worker acts on.
> I've constrained the two riskiest fabrication paths deterministically: numeric grounding requires every
> value+unit to appear verbatim in the cited source (`numeric_grounding.py:71`), and citation validation
> makes fabricated sources unreachable (`response_presenter.py:187`). What I have *not* constrained is
> wrong clinical *reasoning* over correct numbers — that needs domain validation and a human in the loop,
> which no model judge can substitute for. So the honest posture is: I've made fabrication hard and I've
> kept a human in the loop for correctness.

**M4 — "Can your evaluation prove the system is clinically correct?"**
> No — and I'd never claim it. The gold-standard eval + stress bank detect *engineering regressions* in
> retrieval, grounding, citations, refusal, and numeric support (`gold_standard/`). Clinical correctness
> needs domain expert validation and human oversight. The documented stress result — 12/12, avg 94.44 — is
> an engineering signal, not a safety certificate, and it was scored by a Gemini judge locally, which is
> not Opus-comparable (`09_…`). *Avoid:* citing that score as proof of clinical safety.

**M5 — "Low literacy, low bandwidth — what's the *design* principle you'd hold, regardless of tech?"**
> A confident wrong answer is more dangerous than a slow or absent one. Everything I built encodes that:
> the evidence gate's deliberate asymmetry (refuse rather than fabricate), numeric exact-match, "only
> grounded+cited is cacheable." For low-literacy users that principle is even stronger, because they have
> less ability to sanity-check a wrong answer — so the system must earn trust by being *reliably humble*.

**M6 — "How would this work with intermittent connectivity?"** *(see also Mode 1, Panelist 6)*
> Compact text responses over a thin pipe; idempotency means retries after a dropped connection return one
> answer, not duplicates (`chat.py:515`); caching serves common questions without the model. True offline —
> on-device model or synced corpus subset, a queue that syncs on reconnect — is a real project I have
> *not* built; there's no native mobile app here. I'd design it as sync-and-reconcile, not always-on.

**M7 — "A program lead asks 'can we trust it?' — no jargon. What do you say?"**
> "It answers only from the documents you gave it, it shows you the exact source and page for every claim
> so you can check it, and when it isn't sure it says so instead of guessing. It's a fast, careful
> librarian — not a doctor. And I can show you, for any answer a worker got, exactly which document it came
> from." That translation *is* the job as much as the code is.

**M8 — "What would you measure to know it's actually working for CHWs?"**
> Not model accuracy in the abstract — I'd watch: the refusal/no-answer rate and *what* is being refused
> (corpus gaps the program should fill), grounding-failure rate (safety rails firing), citation
> click-through if the UI supports it (are workers verifying?), and unanswered-question themes. Those come
> off `query_audit_log` and the trace log. The metric that would worry me most is a *rising* confident
> answer rate with a *falling* refusal rate on out-of-corpus topics — that's the system starting to
> over-reach.

**M9 — "Where does your chemistry-and-research background actually help here, honestly?"**
> Two ways, and I won't over-claim. First, discipline with numbers and evidence — in research, a number
> without a traceable source is worthless, which is exactly the instinct behind numeric grounding and
> citation validation. Second, translation: years of Upwork and analysis work was turning fuzzy questions
> into rigorous answers and back into plain language for non-technical clients — which is the
> stakeholder-communication half of this role. What it does *not* give me is clinical or field-CHW
> experience, so on those I'd defer to the domain experts.

---
---

# MODE 4 — GAP ATTACK

*The panel goes straight at what you haven't done: mobile, DHIS2, cloud operations, interoperability, and
the degree transition. The winning move in every answer: concede cleanly, show the seam, sequence the
work, never bluff.*

**G1 — "You've never deployed this to AWS. Why should we trust you with our infrastructure?"**
> "You shouldn't trust me with a claim I can't back — I haven't run a live AWS deployment, and I say so.
> What I can show is that I built for it: S3 storage exists behind a flag (`documents/storage.py`,
> `settings:119`), ingestion is a queue-ready function (`worker.py:32 process_document(id)`), and the
> target architecture is specified — CloudFront → ALB → ECS → RDS Multi-AZ, SQS workers, Secrets Manager
> (`DEPLOYMENT.md`, `12_…`). The migration path is ordered: S3 first, then SQS ingestion, then auth +
> tenancy, then versioned cache keys, then circuit breakers, then OTel, then IaC, then PHI controls. I'd
> execute that with SREs who've done it — but I'm starting from a plan and code seams, not a blank page."

**G2 — "No durable queue. Isn't in-process ingestion just a shortcut?"**
> "It's a deliberate trade, and I own its cost. `BackgroundTasks` demonstrated the async flow with *zero*
> extra infra for a reviewer — one `docker compose up`. The cost is durability: a restart between
> `processing` and `indexed` strands a document with no retry (`worker.py`, `14_…`). But
> `process_document(id)` is *already* the clean boundary for an SQS worker — moving it is a call-site
> change plus a reaper job with a visibility-timeout requeue. I'd productionise that first because it's the
> clearest scaling liability, which is exactly why it's item one in my plan. My biggest technical mistake
> was letting it share the web process this long."

**G3 — "No DHIS2/Kobo/ODK connector. That's core to our work."** *(see Mode 1, Panelist 5 for the full
version)*
> "Correct — I have not built one, and I won't pretend the assessment has it. But my ingestion boundary is
> a source-agnostic function, so a DHIS2/Kobo adapter is a *new source* feeding the same indexing,
> grounding, and audit layers — not a rewrite. The real work is auth/token refresh, respecting the data
> model, and *refusing* to pull patient-level PHI into a RAG corpus without the tenancy and encryption I
> haven't built. For guidance docs and indicator metadata it's an adapter; for patient data it's a
> compliance project first."

**G4 — "No native mobile. Our users live on Android phones."**
> "Right — I built a server-side service with browser chat clients, not a native app, and there's no
> offline mobile delivery here. What *does* help thin, flaky connections today: compact responses,
> retry-safe idempotency, caching, and honest degraded mode. True offline is a real project — on-device or
> edge model, synced corpus subset, a question queue that reconciles on reconnect. I'd scope it as
> sync-and-reconcile and I would not fake that it exists."

**G5 — "You claim safety, but you admit HIPAA non-compliance. Isn't that a contradiction?"**
> "No — they're different bars, and conflating them would be the dishonest move. My *engineering* safety
> is real: deterministic citation and numeric validation, an evidence gate, output filtering — all tested.
> *Compliance* is an organisational and infrastructural bar I explicitly have not met: no BAA with model
> providers, no PHI classification, no encryption/retention at the required level, auth off by default
> (`anonymous_chat_allowed=True`). My before-PHI checklist (`14_…`) lists exactly what's required — identity
> + tenancy, access logging on document routes, KMS encryption, BAAs or self-hosted models, retention and
> erasure, corpus-version cache invalidation, durable ingestion — and I make **no HIPAA claim until every
> item is in place**. Safe engineering is necessary but not sufficient for compliance, and I know the
> difference."

**G6 — "You have a chemistry degree, not a CS degree. Why are you a *senior* engineer?"**
> "Because seniority is what you can build and own, not what's on the certificate. The evidence is this
> system: a full-stack RAG service with deterministic safety rails, tested against a real pgvector
> database, with an audit trail I can trace line by line, and a limitations table I wrote *before* you
> asked. I made a self-directed transition from industrial chemistry and seven-plus years of research and
> data analysis into Python, ML, and full-stack AI — that's evidence I can go deep in an unfamiliar domain
> and ship. The research discipline is a feature here, not a gap: being wrong about a number had
> consequences in my old work too. What the degree *doesn't* give me is formal CS theory depth in a few
> areas, and where that shows I close it deliberately rather than bluff."

**G7 — "Name something you deliberately left unfinished, and don't dress it up."**
> "The real upload → index → cited-answer end-to-end test on the Next.js surface is scaffolded, not run —
> I have one full-stack Chainlit E2E, but the Next path has a gap (`14_…`). Tenancy and a Redis-backed
> cross-replica cache/rate-limit are planned, not built. And the AWS deployment is a document, not a
> running system. All of that is written down in my limitations table — I'd rather hand you the list than
> have you find it."

---
---

# MODE 5 — CODE NAVIGATION

*The panel repeatedly says "show me the code." No hand-waving — name the file, the symbol, the line, and
the one-liner. This is the "prove you built it" round. Open files in the order given so you never fumble.*

**Two-minute system overview (say this first, unprompted):**
> "RAG Q&A over uploaded PDFs for digital-health documents. Three processes — Next.js UI, Chainlit UI,
> FastAPI backend — and one PostgreSQL/pgvector datastore holding *everything*: documents, chunks with
> vectors, chat, caches, audit, eval. The backend is the single source of truth; both UIs POST
> `{message, session_id}` to `/api/v1/chat` and own no RAG logic. Upload → validate at the edge → chunk
> ~480 tokens → embed 1536-dim → HNSW + tsvector index. Query → idempotency → rate limit → cache →
> evidence gate → hybrid retrieval → RRF → cross-encoder rerank → grounded generation under `[cite:n]` →
> deterministic citation + numeric validation. The model writes prose and proposes markers; my code builds
> Sources from DB metadata. Biggest limitation: in-process ingestion isn't durable."

| Panel says | Open | Symbol / line | Your one-liner |
|---|---|---|---|
| "Show me the whole pipeline." | `app/api/v1/chat.py` | `chat():112` | idempotency→rate limit→cache→gate→retrieve→rerank→gen→present→filter→cache?→audit |
| "Show me idempotency." | `app/api/v1/chat.py` | `_claim_audit_row:482`, `_wait_for_duplicate:515` | UNIQUE claim; loser polls, releases connection at `:528` |
| "Show me hybrid retrieval." | `app/retrieval/hybrid_search.py` | `hybrid_search:139` | vector `<=>` ∪ lexical `ts_rank_cd`, fused by RRF |
| "Show me RRF." | `app/retrieval/hybrid_search.py` | `reciprocal_rank_fusion:126` | `Σ 1/(60+rank)`, ordering-only per docstring |
| "Show me reranking." | `app/retrieval/rerank.py` | `_local_rerank:46` | cross-encoder logits→sigmoid→top-5 |
| "Show me the evidence gate." | `app/chat/evidence_gate.py` | `pre/post_retrieval_decision:55` | refuse external pre-retrieval; numeric-no-digit post-retrieval |
| "Show me the prompt." | `app/core/orchestrator.py` | `assemble_generation_payload:16` | untrusted-content prefix + `<context id source page>` blocks |
| "Show me citations can't be invented." | `app/chat/response_presenter.py` | `present_answer:187` | validate/drop/renumber `[cite:n]`; Sources from metadata |
| "Show me numeric safety." | `app/security/numeric_grounding.py` | `numeric_claims_supported:71` | every value+unit must match cited source, tol 0.0 |
| "Show me the output filter." | `app/security/guardrails.py` | `filter_output:121` | grounding+numeric+leak canary+PII → `SAFE_FALLBACK` |
| "Show me prompt-injection handling." | `app/security/guardrails.py` | `sanitize_tool_result:107` | escape `<context>`, neutralize `System:`/`ignore previous…` |
| "Show me model routing." | `app/core/model_router.py` | `resolve:114` | cheapest real-keyed provider; `blended_cost=input×4+output` |
| "Show me the degraded path." | `app/core/model_router.py` | `:178` | no key → `DeterministicGenerationClient`, `model_status=degraded` |
| "Show me caching." | `app/cache/semantic.py` | `lookup_semantic_cache:31` | cosine ≥ 0.92, model-scoped |
| "Show me the upload worker." | `app/worker.py` | `process_document:32` | status guard → OCR/chunk/embed/index → `indexed`/`failed` |
| "Show me chunking." | `app/…/chunking.py` | `:358`, `:518`, `:542` | 480/0.15 windows → validate batch → INSERT `CAST(:embedding AS vector)` |
| "Show me the schema payoff." | `alembic/versions/0003` | `:34-39` | HNSW `vector_cosine_ops(m=16,ef_construction=64)` + GIN on tsvector |
| "Show me audit/trace." | `app/api/v1/chat.py`, `tracing.py` | `_finalize_audit:768`, `record_decision:137` | one join key; SAVEPOINT so a bad trace write can't poison the request |
| "Show me rate limiting." | `app/security/rate_limit.py` | `enforce_chat_rate_limit` | 30/session-h + 100/ip-h, *before* cache; IP spoofable (LIMIT) |
| "Show me how you test it." | `backend/app/tests/` | `test_rag_system_integration.py` | real pgvector, deterministic gen, stubbed reranker |

**If they say "prove the citation can't be faked" — the 30-second live trace:**
> "Model emits `[cite:99]` but only three candidates exist. `present_answer` (`:187`) checks 99 against
> the candidate list, it's not there, so 99 goes into `dropped_markers`, the remaining valid markers
> renumber so Sources has no gap, and `reference_line` builds the Sources entry from
> `CitationCandidate.metadata` off the chunk row — never from model text. `test_response_presenter.py`
> asserts exactly this."

---
---

# MODE 6 — RAPID FINAL ROUND

*20 questions, ~60 seconds each. One or two sentences, always with a `file:symbol`. No preamble — the
skill being tested is instant, honest recall.*

1. **One backend or two?** One FastAPI backend; both UIs are thin clients of `/api/v1/chat`. No UI owns
   RAG logic.
2. **Retrieval unit?** Structure-aware chunk, ~480 tokens, 15% overlap, with page + section
   (`chunking.py:358`).
3. **Distance metric?** Cosine, `<=>`, `vector_cosine_ops`, HNSW (`0003:34`).
4. **Fuse retrieval how?** RRF on ranks, `k=60`, not raw scores (`reciprocal_rank_fusion:126`).
5. **Top-k / top-n?** 20 retrieved, reranked to 5.
6. **Can the model invent a citation?** No — it emits `[cite:n]`; invalid ids dropped; Sources from
   metadata (`present_answer:187`).
7. **Numeric check?** Every value+unit must match the cited source verbatim, tolerance 0.0
   (`numeric_grounding.py:71`).
8. **What can numeric grounding miss?** Derived arithmetic, unit conversion, bare integers. Honest blind
   spots.
9. **Idempotency mechanism?** UNIQUE `session:turn` key; loser polls and releases the connection
   (`chat.py:515,528`).
10. **What's never cached?** No-answers, filtered, provider failures, uncited (`chat.py:320`).
11. **Semantic cache threshold?** Cosine ≥ 0.92, scoped by `embedding_model` (`semantic.py`).
12. **No model key — crash?** No — deterministic fallback + `model_status=degraded`, user told
    (`model_router.py:178`).
13. **Auth on?** No — `anonymous_chat_allowed=True`; JWT path implemented and tested but off by default
    (`auth.py:25`).
14. **HIPAA compliant?** No, and I make no such claim. Before-PHI checklist in `14_…`.
15. **backend → DB address?** `relational_db:5432` via Compose DNS — not `localhost`.
16. **Browser → backend address?** `localhost:6100` — the browser can't resolve a container name.
17. **`down` vs `down -v`?** `down` keeps volumes; `-v` deletes them — all data gone.
18. **Stuck-`processing` doc — recover how?** Re-upload now; SQS + reaper in production
    (`worker.py`, `14_…`).
19. **Biggest limitation?** In-process ingestion isn't durable — a restart can strand a doc; it's item one
    in my plan.
20. **First thing to productionise?** Durable SQS-backed ingestion + S3 source storage — both already have
    clean code seams.

*Scoring note for rapid round:* full marks = correct + a `file:symbol` + (where relevant) the honest
caveat, in under a breath. Any answer that claims something is production-ready, compliant, or "can't
hallucinate" is an automatic fail regardless of speed.

---
---

# FINAL PANEL REPORT

## Overall recommendation: **HIRE** — with a clearly scoped support plan

The candidate demonstrates senior-level *engineering judgment* and, unusually, senior-level *honesty*. The
build is real, deeply understood, and every claim is traceable to code. The gaps (cloud ops,
interoperability, mobile, PHI compliance) are genuine but are (a) correctly self-identified, (b)
architected-for, and (c) consistent with a demonstrated ability to close unfamiliar gaps deliberately. The
risk is not "will they inflate?" — the transcript shows the opposite — it's "can they execute the
production/interoperability roadmap with support?" That is a coachable, staffable risk, not a red flag.

## Score by competency (1–5)

| Competency | Score | Basis |
|---|---:|---|
| RAG / applied AI | 5 | Deterministic grounding + citation + numeric safety, fully code-anchored. |
| Backend / data / SQL | 5 | Idempotency-as-DB-invariant, transaction boundaries, pool awareness. |
| Cloud / SRE | 3 | Correct concepts and a real plan; **no live deployment or IaC**. |
| Digital-health interoperability | 2.5 | Understands DHIS2/Kobo *seam*; **no production connector**. |
| CHW / low-resource product | 3 | Strong safety instincts; **no offline mobile**, escalation loop unbuilt. |
| Responsible AI / safety | 5 | Refusal-over-fabrication encoded throughout; refuses to overclaim eval. |
| Communication / stakeholder translation | 4.5 | Plain-language translations are genuinely strong. |
| Honesty / self-awareness | 5 | Names every gap before the panel; no invented facts. |
| Ownership / behavioural | 4.5 | Real, code-backed ownership story; solo-work collaboration is the watch-item. |

## Top five strengths
1. **Deterministic safety architecture** — the model cannot ship an invented citation or number; both are
   validated in code and tested (`present_answer:187`, `numeric_claims_supported:71`).
2. **Total code ownership** — can trace any path to a `file:line` without notes.
3. **Calibrated honesty** — states limitations, labels the one metric as "documented, not re-run," makes
   no compliance claim.
4. **Production judgment over feature count** — idempotency-as-invariant, honest degraded mode, SAVEPOINT
   trace isolation, "only grounded+cited is cacheable."
5. **Stakeholder translation** — turns internals into plain language a program lead can trust.

## Top five risks
1. **No live cloud operations experience** — the AWS story is a plan, not scar tissue.
2. **No production interoperability** — DHIS2/Kobo/ODK connector is designed, not built.
3. **No offline/native mobile** — core to CHW reality; currently server-side only.
4. **Solo-work pattern** — collaboration and mentorship are asserted well but less *demonstrated*.
5. **Prototype-to-production distance** — durable ingestion, tenancy, PHI controls all still ahead.

## Statements that could sound memorised / generic (drill until they sound spontaneous)
- "The model writes prose; my code builds Sources from the database." — *true and strong, but you say it
  verbatim a lot.* Vary the phrasing so it reads as understanding, not a slogan.
- "A confident wrong answer is worse than a missing one." — *keep it, but always attach the specific code
  (`evidence_gate` asymmetry) so it's a design fact, not a platitude.*
- The five-beat structure can sound mechanical if every answer is visibly beat-1-through-5. Let short
  questions get short answers.

## Unsupported claims to remove entirely (never say these)
- ❌ "It can't hallucinate." → ✅ "It can't ship an invented citation or number."
- ❌ Any "production-ready," "deployed," or "at scale" phrasing about AWS.
- ❌ Any DHIS2/Kobo/ODK/CommCare "connector" or "integration" spoken of as built.
- ❌ "HIPAA-compliant" / "PHI-safe" in any form.
- ❌ Quoting 12/12 / 94.44 without "documented, scored by a Gemini judge locally, not re-run just now."
- ❌ Native mobile / offline app as existing.
- ❌ Any employer, incident, government deployment, or metric not in the repo.

## Ten questions to rehearse again (highest leverage)
1. Prove the model can't show an invented citation or number. *(Mode 1, P2 / Mode 5 live trace.)*
2. Two identical requests at once — what does the DB do? *(Mode 1, P3.)*
3. Trace a packet browser → DB → back, with hostnames. *(Mode 1, P4.)*
4. Unknown crash at 2 a.m. — investigation path. *(Mode 1, P4.)*
5. How would you integrate DHIS2/Kobo — honestly? *(Mode 1, P5 / Mode 4 G3.)*
6. Offline / intermittent connectivity for CHWs. *(Mode 1, P6 / Mode 3 M6.)*
7. Most dangerous thing the system could do to a health worker. *(Mode 3, M3.)*
8. Isn't this over-engineered for an assessment? *(Mode 1, P1 follow-up.)*
9. Your weakest area on this JD — no humble-brag. *(Mode 1, Director close.)*
10. Stale cache → clinical error, and the fix. *(Mode 2, T18 / Mode 1, P5 follow-up.)*

## Exact revised 90-second introduction
*(Use the version at the top of this guide — memorise its **shape** (evidence → safety thesis → honest
edges → mission fit), not the words, so it never sounds recited.)*

## Seven-day practice plan

**Day 1 — Ownership spine.** Re-read `interview-code-ownership/MASTER_…` and `11_FEATURE_TO_CODE…`. Out
loud, give the two-minute overview and the five-minute query walkthrough from memory, opening the real
files. Goal: zero fumbling on `file:symbol`.

**Day 2 — The four mandatory technical set-pieces.** Rehearse RAG evidence-safety, the concurrency/DB
answer, the packet-flow trace, and the unknown-crash investigation until each flows in the five-beat
shape. Record yourself; cut filler.

**Day 3 — Gap attack under pressure.** Have someone (or the simulator) fire Mode 4 at you cold. The win
condition is *clean concession + seam + sequence*, never a bluff. Re-run any answer where you hedged or
over-claimed.

**Day 4 — Mission & product.** Practice the plain-language translations (M7) and the responsible-AI answer
(M3) on a non-technical listener. If they can't repeat back "answers only from your documents, shows its
sources, says so when unsure," tighten it.

**Day 5 — Rapid round + honesty rails.** Run Mode 6 twice against the clock. Then drill the "unsupported
claims to remove" list until the corrected phrasings are automatic. Any slip into a banned claim = restart
the set.

**Day 6 — Behavioural + collaboration.** Rehearse the ownership story (numeric-grounding) and the
collaboration/mentorship answer. Prepare one more real behavioural story from your research/Upwork
background using situation→responsibility→action→result→learning. Address the solo-work risk head-on.

**Day 7 — Full dress rehearsal.** Run Mode 1 end to end, 60–75 minutes, no notes, out loud. Score yourself
on the six dimensions per answer. The bar to clear: every technical claim has a `file:symbol`, every gap is
volunteered before it's asked, and you never once say something the repo can't back.

---

*End of simulation transcript. Every code reference herein is verifiable in this repository at commit
`4c44e35`. If you bring a transcript from a real recruiter or panel conversation, re-run the simulator's
calibration step: compare predicted vs actual questions, note repeated language, and re-weight the modes
toward the mismatches.*
