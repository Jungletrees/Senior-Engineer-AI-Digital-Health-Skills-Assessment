# Last Mile Health Final Interview
# Exact Three-Person Panel Simulation, Predicted Questions, and Prepared Responses

## Interview confirmed by the invitation

**Format:** 45-minute video interview

**Panel:**

1. **Paul Kaumba — Senior Manager, Global Digital Health**
2. **Daniel Chaweza — Digital Health Specialist**
3. **Eric Owusu-Kumih — Director, Education**

The invitation confirms that the assessment stood out and that the team was impressed by the thought and effort in the submission. The final interview is therefore unlikely to be a basic screening. The panel will probably test whether Joseph can:

- personally explain and defend the submitted code;
- turn a technically advanced prototype into a restrained production design;
- apply the engineering patterns to real LMH programs and country systems;
- work with community health workers, Ministry teams, educators, and program staff;
- acknowledge experience gaps without losing confidence;
- communicate complex technology clearly within a short interview.

This document predicts likely questions. It does **not** contain leaked or guaranteed questions.

---

# 1. Evidence used to model the panel

## Confirmed from the invitation

| Panelist | Confirmed title | High-confidence responsibility inferred from title |
|---|---|---|
| Paul Kaumba | Senior Manager, Global Digital Health | Digital-health strategy, implementation across programs/countries, architecture, governance, partnerships, production judgment |
| Daniel Chaweza | Digital Health Specialist | Hands-on implementation, system integration, data flow, troubleshooting, field constraints, technical support |
| Eric Owusu-Kumih | Director, Education | Learning strategy, adult and institutional learning, CHW training, capacity building, adoption, knowledge transfer |

## Public information used cautiously

### Paul Kaumba

Public professional material identifies Paul as a senior global digital-health leader at LMH. His public comments emphasize enabling community health through digital systems, sharing implementation lessons, and resolving real implementation pain points. His public research record includes health-information-system implementation and primary-health topics.

**Prediction:** Paul is the most likely chair or strategic lead. He may start broadly, then test whether the architecture serves country programs, Ministries of Health, frontline workers, and long-term sustainability.

### Daniel Chaweza

The invitation confirms Daniel's role as Digital Health Specialist. Publicly searchable biographical information is limited and potentially ambiguous, so this guide does **not** assign him an invented career history.

LMH publicly included Daniel in a Global Digital Health Forum delegation highlighting Malawi and digital tools.

**Prediction:** Daniel is the most likely hands-on technical and implementation interviewer. Expect questions about the actual code, data movement, failure cases, integrations, low-resource implementation, and operational support.

### Eric Owusu-Kumih

Public professional material describes Eric as a global education leader in health-systems strengthening with a focus on adult and institutional learning, strategic development, innovation, and collaboration.

LMH has significant education work in blended learning for community health workers, combining digital self-learning with in-person training and measuring knowledge, practical skills, cost, and scale.

**Prediction:** Eric is likely to test whether Joseph can build technology that people learn from, trust, adopt, and sustain. He may focus less on RRF mathematics and more on educational usefulness, capacity transfer, low-literacy design, content governance, and human oversight.

---

# 2. Most realistic 45-minute interview structure

The exact sequence may differ, but this is the best working simulation.

| Time | Likely activity | Main owner |
|---:|---|---|
| 0:00–3:00 | Welcome, panel introductions, interview structure | Paul |
| 3:00–7:00 | "Tell us about yourself," motivation, assessment overview | Paul |
| 7:00–18:00 | Digital-health strategy, responsible AI, production trade-offs | Paul |
| 18:00–30:00 | Code walkthrough, integrations, failures, data and infrastructure | Daniel |
| 30:00–39:00 | Education, CHW usability, capacity building, adoption and learning | Eric |
| 39:00–42:00 | Cross-panel challenge or final behavioral question | Any panelist |
| 42:00–45:00 | Joseph's questions and closing | Paul |

Only **10–13 substantive questions** are likely to fit once follow-ups are included.

## Expected question distribution

- Paul: 3–4 main questions plus follow-ups
- Daniel: 3–4 main questions plus follow-ups
- Eric: 2–3 main questions plus follow-ups
- Cross-panel: 1–2 questions

---

# 3. Answer method for this panel

Use the **D-E-T-N** pattern.

1. **Direct answer** — answer immediately.
2. **Evidence** — name one implementation, result, or real experience.
3. **Trade-off** — state the limitation or alternative.
4. **Next step** — connect it to LMH production or users.

For code questions:

> "The entry point is `backend/app/api/v1/chat.py::chat()`. From there..."

For unproven experience:

> "I have not implemented that exact platform in production. The adjacent engineering pattern I can demonstrate is..., and I would validate the platform-specific behavior before delivery."

For product questions:

> "I would first observe the workflow and define the user outcome. I would not begin by choosing an AI feature."

## Answer-length rule

- Opening answer: 75–90 seconds
- Normal answer: 45–75 seconds
- Technical deep dive: 90 seconds, then offer the code path
- Follow-up: 20–40 seconds

Do not deliver a five-minute monologue unless asked.

---

# 4. The predicted live interview: most likely sequence

# Opening section

## Question 1 — Paul
## "Please tell us about yourself and walk us through why you are interested in this role."

**Probability:** Almost certain  
**Recommended length:** 75–90 seconds

### Prepared response

> Thank you for the opportunity. I am a Nairobi-based technical research and data professional who has progressively specialized in Python, machine learning, SQL, and full-stack AI applications. My academic foundation is Industrial Chemistry with Management, which trained me in scientific reasoning, quality control, and evidence-based work. Over more than seven years of technical research and data-science assignments, I deliberately developed deeper capability in Python, statistics, machine learning, APIs, databases, and application development.
>
> For this assessment I built a document-grounded AI system using Next.js, Chainlit, FastAPI, PostgreSQL, and pgvector. It supports PDF validation and OCR, hybrid lexical and vector retrieval, Reciprocal Rank Fusion, local reranking, model routing, deterministic citation and numeric validation, caching, idempotency, audit trails, and broad automated tests.
>
> I am interested in this role because it joins the technical areas I have built with a mission I find meaningful: reducing reporting burden, improving data visibility, and helping frontline health programs use reliable digital tools. I also understand that success at LMH is not simply deploying AI. It means selecting the right problem, working with users and Ministry teams, designing for low-resource settings, and leaving systems and staff stronger after implementation.

### Paul may interrupt with

> "What is the single strongest reason we should consider you?"

### Response

> My strongest combination is technical ownership plus evidence discipline. I can build and debug the system, but I also make assumptions, limitations, data lineage, safety controls, and evaluation explicit. That is important when software influences health workflows.

### Do not say

- "I have seven years of senior software engineering."
- "I am already an expert in every platform in the job description."
- "My degree is equivalent to a computer-science degree."

---

## Question 2 — Paul
## "Why Last Mile Health specifically?"

**Probability:** Almost certain

### Prepared response

> Last Mile Health's mission makes the engineering problem concrete. The users are community and frontline health workers, program teams, and government partners operating in places where distance, connectivity, training access, and reporting burden have direct consequences for care.
>
> I am also attracted to LMH's emphasis on country partnership and sustainability. A useful system cannot remain an impressive external prototype; it has to fit a Ministry workflow, use trusted content, work within local infrastructure, and build local operational capacity.
>
> My assessment reflects the same philosophy in a smaller system. The model is not trusted with source identity, numeric truth, authorization, or audit decisions. Those controls remain in deterministic code. I want to apply that engineering discipline to real workflows where improved data access and reduced burden can strengthen primary healthcare.

### Likely follow-up

> "Which LMH problem would you start with?"

### Prepared response

> I would not begin by selecting an AI technology. I would identify one high-burden workflow with a measurable outcome, clear data ownership, and a realistic human escalation path. I would observe the process, establish the current time and error burden, and build the smallest intervention that can be evaluated safely.

---

## Question 3 — Paul
## "Give us a concise overview of your assessment solution."

**Probability:** Almost certain  
**Recommended length:** 90 seconds

### Prepared response

> It is a retrieval-augmented question-answering system over uploaded PDF guidance. Next.js and Chainlit are thin clients. FastAPI is the single policy and orchestration boundary, and PostgreSQL with pgvector stores documents, chunks, vectors, conversations, caches, audit records, and evaluation data.
>
> During ingestion, the API validates size, PDF magic bytes, page count, and SHA-256 duplication. It creates a `processing` document and schedules a worker. The worker extracts text, detects structure, rasterizes pages, applies OCR when needed, chunks the content into roughly 480-token windows, embeds the chunks, and stores both pgvector embeddings and PostgreSQL full-text vectors.
>
> During a query, the backend claims an idempotency record, validates and rate-limits the request, checks exact and semantic caches, applies an evidence gate, performs lexical and vector retrieval, fuses the ranks with RRF, reranks locally, and supplies selected evidence to generation. The model returns prose with `[cite:n]` markers. Application code validates those markers, builds Sources from database metadata, checks numeric claims against evidence, filters unsafe output, writes audit data, and caches only grounded answers with surviving citations.
>
> The main prototype limitation is in-process ingestion. In production I would move storage to object storage and ingestion to a durable queue with dedicated workers and reconciliation.

### Code anchors

1. `backend/app/api/v1/chat.py::chat`
2. `backend/app/retrieval/hybrid_search.py::hybrid_search`
3. `backend/app/chat/response_presenter.py::present_answer`
4. `backend/app/security/numeric_grounding.py::numeric_claims_supported`
5. `backend/app/worker.py::process_document`

---

# Paul Kaumba section: strategy, health systems, and production judgment

## Question 4 — Paul
## "What part of your submission best demonstrates senior engineering judgment?"

**Probability:** Very high

### Prepared response

> The strongest example is the separation between probabilistic language generation and deterministic application enforcement.
>
> The model is allowed to synthesize language and propose citation markers. It is not allowed to define source metadata, approve numeric claims, authorize data access, create cache identity, decide idempotency, or write the final bibliography.
>
> `response_presenter.py` validates markers against retrieved chunks and builds page and source information from database metadata. `numeric_grounding.py` rejects an answer quantity that does not occur in the supporting evidence. The chat route caches only responses that pass filtering and retain citations.
>
> That boundary makes important behavior testable and auditable. It is more defensible in digital health than asking a stronger prompt to solve every safety problem.

### Likely follow-up

> "Does that eliminate hallucination?"

### Prepared response

> No. It narrows specific failure modes and converts many failures to a safe no-answer. Citation validation proves that a source was actually retrieved; it does not by itself prove that every sentence is semantically entailed. Human governance and ongoing evaluation remain necessary for higher-risk use cases.

---

## Question 5 — Paul
## "How would you decide whether an LMH workflow should use AI?"

**Probability:** Very high

### Prepared response

> I would use AI only when the workflow contains meaningful language, pattern, or prediction uncertainty that deterministic methods cannot handle efficiently.
>
> I would first define the user, decision, current burden, data owner, acceptable failure, and human escalation. I would then compare three options: process improvement without AI, deterministic automation, and AI-assisted automation.
>
> A good first use case has measurable value, such as reduced reporting time or faster access to approved guidance, and a bounded failure mode. I would avoid using generative AI for authorization, identity, exact calculations, or irreversible decisions when ordinary code can enforce them.
>
> The release decision should depend on an evaluation set representing countries, languages, user phrasing, and risk categories—not only a successful demonstration.

### Strong phrase to use

> "The problem chooses the architecture; the availability of AI does not choose the problem."

---

## Question 6 — Paul
## "How would you take your prototype into production for LMH?"

**Probability:** Very high

### Prepared response

> I would progress it in stages rather than move directly to Kubernetes.
>
> First, I would fix the existing CI branch filter and establish a clean release gate. Then I would externalize PDFs and page images to private object storage. Uploads would create durable queue messages, and dedicated idempotent workers would perform OCR, chunking, and embedding. A reaper would detect stale `processing` jobs.
>
> The API, chat, and workers could run as separately scalable containers on a managed service such as ECS Fargate. PostgreSQL and pgvector would move to managed RDS in private subnets. Identity, tenant or country authorization, secrets management, cache versioning, centralized logs, traces, backup restoration, and infrastructure as code would be required before real sensitive data.
>
> I would scale from measured bottlenecks. Chat replicas scale on request latency and concurrency; ingestion workers scale on queue age and throughput. Both are capped by database connections and model-provider quotas.

### Likely follow-up

> "Why not Kubernetes?"

### Prepared response

> Kubernetes is justified when service count, specialized scheduling, portability, or platform ownership creates value greater than its operational cost. For an initial small team, managed containers, RDS, S3, SQS, and managed observability provide the required reliability with less platform burden.

---

## Question 7 — Paul
## "How would this architecture support several countries with different policies and systems?"

**Probability:** High

### Prepared response

> I would separate the shared platform from country configuration and country-owned data.
>
> Shared services can provide ingestion, retrieval, evaluation, observability, and deployment patterns. Each country needs isolated data access, country-specific content versions, terminology, language, integration adapters, retention rules, and release approvals.
>
> A request should carry tenant and country context enforced in authorization and database queries, not only in the prompt. Content and cache keys should include country, corpus version, prompt policy, model policy, and safety version. Country clinical or program owners approve source content and evaluation sets.
>
> Integration adapters for DHIS2, CommCare, ODK, or country-specific systems should map into versioned canonical records while preserving the raw source and lineage. I would avoid forcing every country into one workflow merely because the codebase is shared.

---

## Question 8 — Paul
## "How do you protect community health worker agency when introducing AI?"

**Probability:** Very high because of LMH's public AI posture

### Prepared response

> I would design AI as decision support and knowledge access, not as an invisible authority.
>
> The interface should show the source, communicate uncertainty, support refusal and escalation, and never hide whether an answer is generated. The worker should remain able to use approved protocols and supervisors when the system is unavailable or uncertain.
>
> We should measure not only answer quality but also whether workers understand the advice, whether confidence is appropriate, whether they can challenge it, and whether the tool changes workload or referral behavior in unintended ways.
>
> High-risk content requires clinical governance, versioned protocols, human review of representative outputs, and a clear mechanism for reporting harmful or confusing responses.

---

## Question 9 — Paul
## "What would you do in your first 90 days?"

**Probability:** High

### Prepared response

> In the first month I would learn before redesigning. I would meet global and country digital-health, education, program, data, security, and Ministry counterparts; run existing systems; review incident history, architecture, roadmaps, governance, and data agreements; and observe at least one real user workflow.
>
> In the second month I would map the highest-burden workflows, integration boundaries, data-quality risks, and production bottlenecks. I would establish baseline measures and select one small, high-value improvement with a clear owner and evaluation plan.
>
> By the third month I would deliver or pilot that improvement, document the decision and operating model, transfer knowledge to the responsible team, and propose a prioritized roadmap across user value, reliability, security, and capacity building.
>
> I would not begin with a platform rewrite or a new AI agent before understanding the existing systems and country constraints.

---

# Daniel Chaweza section: code, implementation, integration, and troubleshooting

## Question 10 — Daniel
## "Walk us through the exact code path from a user question to a cited answer."

**Probability:** Almost certain

### Prepared response

> The entry point is `backend/app/api/v1/chat.py::chat()`.
>
> The route establishes or reuses the session, derives the turn idempotency key, and inserts a unique audit claim. It validates the message, rate-limits the session and client, then checks exact cache followed by semantic cache.
>
> If there is no cache hit, deterministic query analysis can reject current external facts before retrieval. The route verifies that indexed documents exist, records the chosen generation model, loads conversation context, and calls `assemble_generation_payload`.
>
> That orchestration performs vector and lexical search, RRF, local cross-encoder reranking, optional bounded expansion, and context construction. After a post-retrieval numeric-evidence check, the generation client produces prose with `[cite:n]`.
>
> `_present()` calls `build_citation_candidates`, `present_answer`, and `filter_output`. Invalid markers are removed, the Sources list is built from chunk metadata, unsupported numeric claims are rejected, and only a passed answer with surviving citations is cached. The route then writes chat messages, audit fields, token usage, cost, and returns the structured response.

### Offer

> "I would open `chat.py`, then `hybrid_search.py`, `rerank.py`, `response_presenter.py`, and `guardrails.py`."

---

## Question 11 — Daniel
## "Why use both lexical and vector search, and how does RRF work?"

**Probability:** Very high

### Prepared response

> Vector retrieval helps when the user's wording differs from the document. Lexical retrieval protects exact terms such as medicine names, acronyms, codes, and dosage strings.
>
> Vector search uses pgvector cosine distance. Lexical search uses a generated `content_tsv`, `plainto_tsquery`, and `ts_rank_cd`. Their raw scores are different units, so I combine rank positions using Reciprocal Rank Fusion:
>
> `score(d) = sum(1 / (k + rank_i(d)))`
>
> The code uses `k = 60`. A chunk ranked first lexically and third semantically gets `1/61 + 1/63`.
>
> RRF only orders candidates. It is not confidence. A local cross-encoder then scores question-chunk pairs, and separate evidence checks decide whether generation should proceed.

### Code anchor

`backend/app/retrieval/hybrid_search.py`

---

## Question 12 — Daniel
## "Show us how the system prevents invented sources and incorrect doses."

**Probability:** Very high

### Prepared response

> The model receives numbered evidence blocks and may produce markers such as `[cite:2]`. In `response_presenter.py`, the backend constructs a candidate map from retrieved chunks. `present_answer` parses every marker, drops numbers not in that map, moves markers to sentence endings, renumbers them, and renders superscripts.
>
> The title, filename, page number, section, snippet, and final reference line come from database-backed chunk metadata, not model prose.
>
> For numbers, `numeric_claims_supported` extracts recognized value-unit pairs from the answer and source text, canonicalizes units, and requires an exact match with zero tolerance. If the evidence says `5 ml` and the model says `10 ml`, the output filter replaces the answer with a safe fallback and it is not cached.
>
> The limitation is that this does not prove arbitrary calculations or every unit conversion. Those require a typed, clinically governed calculation tool.

---

## Question 13 — Daniel
## "What happens if two identical chat requests arrive at the same time?"

**Probability:** High

### Prepared response

> Both requests derive the same session and turn idempotency key and attempt to insert the audit claim. A unique database constraint allows one request to win. The other receives an integrity error and enters `_wait_for_duplicate`.
>
> The duplicate request checks whether the original completed or failed terminally. It closes its database session before sleeping so a burst of duplicates does not pin one connection per waiter. If the original is still running after the bounded wait, it returns `202` with `Retry-After`.
>
> This prevents duplicate generation and duplicate side effects. A stronger production API would also accept a client-generated request UUID, particularly for concurrent different messages in one session.

---

## Question 14 — Daniel
## "Your ingestion worker runs in the web process. What happens if the process crashes?"

**Probability:** Very high

### Prepared response

> The upload route has already written the document as `processing`, but FastAPI `BackgroundTasks` has no durable message or lease. If the process stops, the work disappears and the row can remain stuck.
>
> The current worker is idempotent when dispatched again because it rechecks the status, but there is no automatic redispatch or stale-job reaper.
>
> Production would upload the PDF to S3, write the document state transactionally, and publish an SQS message. A dedicated worker would claim the job with a visibility timeout, heartbeat or lease, bounded retries, and a dead-letter queue. The content hash would make replay idempotent. A reconciliation job would find stale `processing` documents and requeue or fail them visibly.

---

## Question 15 — Daniel
## "How would you integrate DHIS2, Kobo, ODK, and CommCare?"

**Probability:** Very high because the job description names them

### Prepared response

> I have not deployed those exact connectors in production, so I would begin with the target versions, authentication, metadata governance, and data ownership.
>
> Each source gets its own adapter because their semantics differ. DHIS2 may involve aggregate data or Tracker events and depends heavily on metadata IDs, organization units, periods, and import summaries. Kobo and ODK are submission-oriented and include form versions, repeat groups, attachments, edits, and deletion behavior. CommCare includes longitudinal cases and relationships.
>
> Every adapter lands immutable raw payloads with source ID, event time, ingestion time, cursor, and checksum. Versioned transformations map them to a canonical model. Invalid records go to quarantine with a reason and replay path. Cursors advance only after durable processing, and reconciliation compares source, landed, accepted, and published counts.
>
> I would use webhook notifications for latency where supported, but retain overlapping polling or reconciliation for correctness.

---

## Question 16 — Daniel
## "Trace a request from the user's laptop to a cloud service and database."

**Probability:** High because of prior panel feedback

### Prepared response

> The client resolves the domain through DNS, opens a TCP connection, and performs TLS. In the proposed AWS architecture, traffic reaches CloudFront and WAF, then an Application Load Balancer in public subnets.
>
> The ALB forwards the request to a private ECS task through its ENI. The task security group permits traffic only from the ALB security group. FastAPI checks middleware and route policy, then gets a pooled PostgreSQL connection to RDS in a private database subnet. The database security group permits port 5432 only from approved application or worker security groups.
>
> If the application calls an external model provider, the private task's route table sends outbound traffic through a NAT Gateway in a public subnet and then the Internet Gateway. Return traffic follows the established stateful flow.
>
> I would correlate ALB logs, request IDs, application traces, database metrics, and provider spans to isolate failures.

---

## Question 17 — Daniel
## "A production data flow suddenly fails. How do you troubleshoot it?"

**Probability:** Very high

### Prepared response

> I first identify the last known good stage and contain user impact. For an integration pipeline, I compare source availability, authentication, cursor state, raw landing count, validation rejection, transformation errors, publish count, and destination response.
>
> I preserve the raw payload and correlation ID so replay remains possible. I check whether a recent deployment, schema change, credential rotation, quota, network route, connection pool, or malformed source record explains the break.
>
> I prefer rollback, disabling the affected consumer, or pausing cursor advancement over making an untested emergency change. Once recovered, I reconcile counts, replay idempotently, document the timeline, and add a monitor or regression test for the failure class.
>
> A successful HTTP status is not enough; the pipeline must prove record-level acceptance and end-to-end reconciliation.

---

## Question 18 — Daniel
## "How would you scale and control cost?"

**Probability:** High

### Prepared response

> I would scale each workload by its bottleneck.
>
> Chat API tasks scale on request rate, concurrency, and p95 latency. Ingestion workers scale on queue age, pages per minute, chunks per minute, OCR time, and provider quota. OCR workers may use different CPU and memory from chat tasks.
>
> Every API replica owns a database pool, so the maximum connection demand is replicas multiplied by pool capacity, plus workers, migrations, and administration. Autoscaling limits must respect the RDS connection budget and external provider rate limits.
>
> Cost controls include exact and semantic cache, embedding batching, bounded top-K and expansion, output-token caps, task-specific model routing, object lifecycle policies, and budget alerts. A cheaper model is promoted only after it meets the same evaluation threshold for the use case.

---

## Question 19 — Daniel
## "Explain your CI/CD pipeline and identify a defect."

**Probability:** High

### Prepared response

> The workflow locks frontend dependencies, typechecks, tests, and builds the frontend; runs Chainlit tests; cold-builds the backend image; starts PostgreSQL; applies migrations; verifies health and offline reranker loading; runs the backend and RAG integration suites; checks migration downgrade and upgrade; cold-builds the full stack; runs Playwright; and requires a final verification job.
>
> The current repository default branch is `Main`, but the workflow still listens for `master` and `codex/**`. That means normal pushes and pull requests to `Main` do not automatically run it. Lint is also `continue-on-error`.
>
> I would fix those first, then add the primary Next.js upload-to-cited-answer test, immutable image tagging, security scanning, staging smoke tests, controlled migration execution, and rollback protection.

---

# Eric Owusu-Kumih section: education, adoption, capacity, and human-centered delivery

## Question 20 — Eric
## "Your assessment is a RAG chatbot. How could technology like this support education rather than just answer questions?"

**Probability:** Very high

### Prepared response

> I would treat the chatbot as one component of a learning system, not as a replacement for curriculum, practice, or supervision.
>
> It could provide just-in-time access to approved protocols, explain a concept in simpler language, retrieve the relevant learning module, generate practice questions from governed content, or help a supervisor identify topics that repeatedly cause difficulty.
>
> The source content must be versioned and approved, and answers should show their evidence. Learning interactions should be linked to defined competencies, not only chat volume. Difficult or high-risk cases should escalate to supervisors or structured learning activities.
>
> I would evaluate whether the tool improves knowledge retention, practical skill, confidence calibration, and service delivery—not simply whether users like the conversation.

---

## Question 21 — Eric
## "How would you design for community health workers with low literacy, multiple languages, and intermittent connectivity?"

**Probability:** Almost certain

### Prepared response

> I would start with field observation and co-design because "low literacy" is not one uniform user profile.
>
> The interface should use plain local language, short instructions, one primary action per screen, icons paired with text, large tap targets, visible confirmation, and clear pending or offline status. Audio or voice may help, but only after testing privacy, language quality, device capability, and noise conditions.
>
> The local device should preserve work without connectivity. Reference content can be preloaded or synchronized in small versioned packages. User actions go into an encrypted outbox and sync idempotently when the network returns.
>
> I would test task completion, error recovery, comprehension, time, abandonment, and confidence on the actual device and network. A responsive browser page alone does not prove suitability.

---

## Question 22 — Eric
## "How would you train LMH and Ministry staff to operate and maintain the tools you build?"

**Probability:** Almost certain because capacity building is explicit in the role

### Prepared response

> I would design capacity transfer as part of delivery, not as a final workshop.
>
> First I would identify the different roles: end users, supervisors, data stewards, system administrators, developers, and decision-makers. Each needs different competencies.
>
> Training would combine short explanation, hands-on practice with realistic scenarios, troubleshooting exercises, and supervised operation. I would provide layered documentation: user guides, operator runbooks, architecture and data-contract references, and incident procedures.
>
> I would use a train-the-trainer approach where appropriate, assess performance rather than attendance, and gradually transfer release, monitoring, and support responsibilities. Success means the local team can explain limitations, detect failures, make safe routine changes, and escalate unusual risks without depending on the original developer.

---

## Question 23 — Eric
## "How would you know that a digital learning product is working?"

**Probability:** Very high

### Prepared response

> I would measure several levels separately.
>
> **Access and usability:** completion, abandonment, offline sync success, support requests, and task errors.
>
> **Learning:** pre/post knowledge, practical-skill assessment, retention after time, and performance by language, geography, device, and learner group.
>
> **Behavior and service delivery:** whether workers apply the skill correctly, follow referral guidance, or reduce avoidable errors.
>
> **System outcomes:** training cost, time away from service, supervisor workload, update speed, and government ownership.
>
> Usage is not learning, and knowledge gain is not automatically improved care. The evaluation design should connect the intervention to the intended competency and service outcome while controlling for other changes.

---

## Question 24 — Eric
## "How would you ensure AI supports learning without weakening professional judgment?"

**Probability:** Very high

### Prepared response

> The system should make the learner think, not merely deliver an answer.
>
> It can ask the worker to describe the case, retrieve the relevant protocol, explain the reasoning, and present a structured check rather than immediately issuing an opaque recommendation. It should distinguish learning mode from live decision-support mode.
>
> The worker needs visible sources, uncertainty, and escalation. Supervisors should be able to see recurring learning needs without turning the system into punitive surveillance.
>
> I would measure confidence calibration—whether people know when they need help—because increased confidence without increased correctness is dangerous.

---

## Question 25 — Eric
## "How would you convert a technical system into an understandable learning experience for nontechnical staff?"

**Probability:** High

### Prepared response

> I would begin with the decisions and tasks staff own, not the internal architecture.
>
> For example, instead of teaching "semantic cache invalidation," I would teach: "When guidance is updated, old answers must stop being reused." Then I would show the operator action and the evidence that confirms it worked.
>
> I use layered explanation: a simple analogy, a real workflow, a diagram, a hands-on exercise, and then the deeper technical reference for maintainers.
>
> The learner should be able to perform the task, recognize a failure, and explain when to escalate. My code-ownership documentation follows that pattern by connecting abstract mechanisms to exact code, inputs, failures, and tests.

---

## Question 26 — Eric
## "Tell us about a time you had to teach or explain a complex subject."

**Probability:** High

### Prepared response framework

Use a truthful example from technical research, data analysis, ISO laboratory work, HR operations, or a client assignment.

> In one technical assignment, the audience needed to act on an analysis but did not need the statistical implementation details. My responsibility was to make the result understandable without hiding uncertainty.
>
> I first clarified the decision they needed to make. I separated the headline finding from the assumptions, used a visual or concrete analogy, and created a short step-by-step reference for the recurring task. I then asked them to explain the result back using a real case, which exposed where my explanation was still unclear.
>
> The lesson I would bring to LMH is that documentation is not knowledge transfer by itself. Capacity is demonstrated when the learner can perform, troubleshoot, and adapt the process.

### Important

Replace the general wording with one real personal example before rehearsal.

---

# Cross-panel questions

## Question 27 — Any panelist
## "What are you not claiming from this assessment?"

**Probability:** Almost certain

### Prepared response

> I am not claiming that the prototype is deployed on AWS, that it is ready for protected health information, that I have completed production DHIS2, CommCare, ODK, or Kobo integrations, or that I have delivered a native offline mobile application.
>
> I can demonstrate the adjacent engineering patterns: secure API design, PostgreSQL and migrations, idempotency, event-driven production architecture, data validation, RAG safety, CI/CD, troubleshooting, and evidence-based documentation.
>
> I prefer to make the boundary explicit because digital-health teams must assign risk accurately. I would verify platform-specific behavior in the target environment and work with the relevant country and Ministry teams before making production claims.

---

## Question 28 — Any panelist
## "You used AI tools while building this. How do we know you personally understand it?"

**Probability:** Very high

### Prepared response

> AI accelerated implementation and documentation, but I remained responsible for architecture, validation, corrections, and the final claims.
>
> I do not treat generated code or explanation as evidence. I trace the call graph, inspect migrations and constraints, run targeted tests, compare documentation with the implementation, reproduce failures, and record which dependencies were real or replaced.
>
> For example, the final audit maps the normal query path to exact symbols and distinguishes pure deterministic tests, real PostgreSQL tests, browser tests, and a live model call. It also records a migration-test limitation rather than presenting every result as successful.
>
> The standard I apply is: can I explain what calls the code, what state it changes, how it fails, what test proves it, and what I would change in production?

---

## Question 29 — Any panelist
## "Your academic background is not conventional software engineering. Why are you ready for a senior role?"

**Probability:** Very high

### Prepared response

> My degree is not the evidence I rely on for software depth. It gave me scientific reasoning, quantitative discipline, quality systems, and comfort with regulated evidence.
>
> The software evidence is the submitted repository: Python services, async APIs, PostgreSQL and pgvector, migrations, deterministic safety controls, Docker, CI design, integration tests, failure analysis, and the ability to defend the trade-offs end to end.
>
> My nontraditional path also strengthened my ability to learn independently and translate across disciplines. I am honest that I still need deeper repeated production exposure in some LMH-specific platforms. I would bring immediate capability in Python, SQL, applied AI, research, and documentation while growing quickly in the country-system and mobile areas.

---

## Question 30 — Any panelist
## "What is the biggest risk in hiring you?"

**Probability:** High

### Prepared response

> The biggest risk is that my breadth and speed of learning may be stronger than my repeated production experience in LMH's exact ecosystem—particularly national health-platform integrations, offline mobile delivery, and operating cloud services over a long lifecycle.
>
> I would reduce that risk through explicit experience boundaries, early pairing with existing owners, small reversible deliveries, production runbooks, strong observability, and rapid feedback from users.
>
> The corresponding advantage is that I have demonstrated I can enter a complex technical domain, build a substantial working system, identify its limitations, and develop evidence-backed ownership rather than hiding behind a high-level design.

---

## Question 31 — Paul or Eric
## "Tell us about a failure or mistake and what you learned."

**Probability:** High

### Prepared response option: persistence mismatch

> A concrete mistake in the assessment was persisting database records while initially leaving uploaded PDFs and page images only in the container writable layer. Recreating the application container could therefore leave an `indexed` document whose source file no longer existed.
>
> I corrected the local stack with named volumes, documented the inconsistency, and defined the production progression to object storage and reconciliation.
>
> The broader lesson was that persistence is an end-to-end property. Preserving one database is not enough if related state has a different lifecycle. I now trace every durable reference to the storage and recovery mechanism that supports it.

---

## Question 32 — Daniel or Paul
## "Which features would you remove to make the system easier for a small team to maintain?"

**Probability:** High

### Prepared response

> I would keep the core ingestion, hybrid retrieval, deterministic citation and numeric safety, idempotency, migrations, and audit trail.
>
> I would challenge or initially disable the LLM-assisted ingestion planner, broad multi-agent naming, optional query expansion, and some scheduled evaluation complexity unless metrics show they solve common failures.
>
> The production architecture would also start with managed containers and services rather than Kubernetes.
>
> My goal would be one clear request path, one source of policy truth, and complexity added only for measured retrieval, scale, security, or ownership needs.

---

## Question 33 — Paul
## "How would you balance speed of delivery with health-system safety?"

**Probability:** High

### Prepared response

> I would separate features by risk and reversibility.
>
> Low-risk internal summaries can move through rapid prototypes with human review. A tool influencing treatment, referral, or patient-specific decisions needs approved content, stronger evaluation, explicit refusal and escalation, access controls, auditability, and clinical governance.
>
> I would use feature flags, shadow mode, limited pilots, versioned evaluation sets, and rollback criteria. The system should fail safely and preserve the existing workflow until the new path has evidence.
>
> Speed comes from narrowing scope and automating validation—not from skipping the controls appropriate to the use case.

---

# 5. High-probability follow-up chains

The panel may combine perspectives rather than ask isolated questions.

## Chain A — From code to program value

### Paul

> "Why does hybrid retrieval matter to LMH?"

### Answer

> It improves the chance of finding both paraphrased concepts and exact clinical or program terms. That matters because a user may ask in natural language while the source contains a medicine name, indicator code, or policy wording.

### Daniel

> "Does RRF prove the result is correct?"

### Answer

> No. RRF combines ordering across retrieval methods. Reranking and evidence validation remain separate, and high-risk correctness still requires evaluation and human governance.

### Eric

> "How would the user understand that uncertainty?"

### Answer

> The interface should show the source, use plain confidence or escalation language rather than retrieval scores, and provide a safe path to the relevant protocol or supervisor.

---

## Chain B — From prototype weakness to production

### Daniel

> "What happens when ingestion crashes?"

### Answer

> The current `BackgroundTasks` job can disappear while the row remains `processing`.

### Paul

> "What is the production architecture?"

### Answer

> Object storage, SQS, idempotent workers, leases, retries, DLQ, reconciliation, and independent worker scaling.

### Eric

> "What does the user see?"

### Answer

> A clear `preparing`, `needs attention`, or retry state—not an indefinite spinner or internal queue terminology. Operators receive a runbook and dashboard for stuck jobs.

---

## Chain C — From AI answer to learning

### Eric

> "Could the chatbot train a health worker?"

### Answer

> It can support just-in-time learning, retrieval, explanation, and practice, but should sit inside a governed learning design.

### Daniel

> "How do you keep content current?"

### Answer

> Version the source corpus, include the version in cache identity, invalidate on content change, and retain source lineage.

### Paul

> "Who approves it?"

### Answer

> The responsible Ministry and clinical/program content owners, with defined release and rollback governance.

---

# 6. Backup question bank by actual panelist

These are less likely to all appear in 45 minutes but should be rehearsed.

# Paul Kaumba backup questions

## P1. "How would you establish a global digital-health architecture without ignoring country context?"

> Define shared platform capabilities and standards, but isolate country data, integrations, language, content, governance, and release approvals. Create extension points rather than country forks where possible, while accepting that some national systems require distinct workflows.

## P2. "How would you choose build versus buy?"

> Compare user fit, interoperability, security, total lifecycle cost, local operating capacity, roadmap control, data portability, and vendor dependence. Prefer an existing digital public good or managed service when it satisfies the need without creating unacceptable lock-in or workflow compromise.

## P3. "How do you work with Ministries of Health?"

> Begin with government priorities, ownership, governance, and existing architecture. Make data agreements and responsibilities explicit, include Ministry technical and program teams in design and testing, transfer operational capability, and plan for sustainable financing and maintenance.

## P4. "How would you govern model changes?"

> Version model, prompt, retrieval, corpus, safety rules, and evaluation set. Require regression thresholds, risk-based approval, canary or shadow deployment, monitoring, rollback, and a record connecting each response to the active versions.

## P5. "What metrics should leadership see?"

> User outcome, system reliability, data quality, safety, cost, and adoption separately. Examples: reporting time saved, task completion, sync success, pipeline freshness, answer support, refusal quality, p95 latency, incident rate, cost per successful workflow, and capacity-transfer progress.

## P6. "How would you manage external model providers?"

> Data-classify the use case, require appropriate contractual retention/training terms, minimize sensitive content, isolate secrets, set quotas and budgets, evaluate providers against the same tests, and maintain a safe degradation path.

## P7. "How would you approach interoperability?"

> Start from the national architecture and use case. Preserve source identifiers and lineage, map through a versioned canonical layer, apply relevant standards or implementation guides, and avoid treating syntactically valid FHIR or an HTTP 200 as proof of semantic interoperability.

## P8. "What would make you stop an AI pilot?"

> Safety regression, unacceptably poor user comprehension, bias across groups, excessive false confidence, unresolved data governance, operational burden exceeding value, or failure to demonstrate the intended outcome.

---

# Daniel Chaweza backup questions

## D1. "Async does not make CPU work faster. Where is that relevant?"

> OCR, PDF rasterization, parsing, and local cross-encoder reranking are CPU-heavy. Under load they can block API responsiveness. Production separates ingestion into workers and bounds or externalizes reranking.

## D2. "How do connection pools constrain scaling?"

> Maximum connections equal all replicas and workers multiplied by pool capacity, plus migrations and operations. Scale limits must respect RDS capacity; a proxy helps connection management but not slow queries.

## D3. "How do you validate a database index?"

> Match it to the actual query operator and use `EXPLAIN (ANALYZE, BUFFERS)` against representative data. Monitor latency, scans, cache behavior, maintenance cost, and recall where the index is approximate.

## D4. "Why PostgreSQL rather than a dedicated vector database?"

> One transactional system simplifies document/chunk integrity, deletion, metadata joins, caches, and audit at this scale. Split only when measured vector workload or operational requirements justify cross-system consistency.

## D5. "What is backpressure?"

> Bounded producer-to-consumer flow. A queue, worker concurrency, provider quota, database limit, and retry policy stop uploads from launching unlimited work and collapsing the system.

## D6. "How do you avoid retry storms?"

> Bounded retries, exponential backoff with jitter, circuit breakers, idempotency, global concurrency limits, and honoring provider `Retry-After`.

## D7. "What is readiness versus liveness?"

> Liveness determines whether a process should restart. Readiness determines whether it should receive traffic. A live process can be unready because a required dependency is unavailable.

## D8. "How would you investigate slow chat requests?"

> Break down cache, query embedding, lexical SQL, vector SQL, rerank, generation, output filtering, database waits, network time, retries, and response size using correlated traces and audit fields.

## D9. "How would you test an integration?"

> Contract tests for the adapter, fixture-based transformations, real sandbox tests where available, malformed and duplicate records, pagination, retries, late updates, partial destination acceptance, reconciliation, and replay.

## D10. "What is your database migration strategy?"

> Versioned Alembic history, clean-database and upgrade tests, expand-and-contract for destructive changes, a dedicated migration step, backward-compatible application overlap, and forward recovery.

---

# Eric Owusu-Kumih backup questions

## E1. "How do you distinguish information access from learning?"

> Information access answers the immediate question. Learning changes retained knowledge, skill, judgment, or behavior. The product and evaluation must name which outcome is intended.

## E2. "How do you localize content?"

> Work with language and clinical/program experts, preserve concept identifiers, test comprehension rather than literal translation, support local examples and audio where appropriate, version translations with source content, and measure performance by language.

## E3. "How would you design blended learning?"

> Use digital self-learning for repeatable concepts and flexible access; reserve in-person time for practice, feedback, peer learning, and assessment. Align both to competencies and use data to target additional support.

## E4. "What is a good assessment?"

> It measures the intended competency, includes realistic tasks, distinguishes recall from application, has clear scoring and feedback, is accessible to the learner population, and supports repeated improvement rather than only certification.

## E5. "How do you prevent training from becoming a one-off event?"

> Embed refreshers, job aids, supervisor coaching, analytics, content-update processes, ownership, and recurring support into the operating workflow. Measure retention and application over time.

## E6. "How would you use AI to create training content?"

> AI may draft or transform approved material, but subject experts review it. Preserve source lineage, use templates and learning objectives, check language and bias, pilot with users, and prohibit unreviewed generation for clinical instruction.

## E7. "How would you support trainers?"

> Give trainers facilitation guides, learner analytics, common misconception reports, practice scenarios, escalation support, and the ability to contextualize without changing controlled clinical content.

## E8. "How do you measure capacity transfer?"

> Staff can independently perform routine operations, troubleshoot common failures, explain risks, make approved changes, train others, and sustain the process after external support reduces.

---

# 7. Behavioral questions to personalize before the interview

The scripts below require real examples. Replace placeholders.

## B1. "Tell us about a difficult stakeholder situation."

Use:

1. Situation and stakeholder
2. Shared outcome
3. Evidence or misunderstanding
4. Your action
5. Result
6. Lesson for LMH

## B2. "Tell us about a project that did not go as planned."

Possible truthful domains:

- technical research assignment;
- database or Docker debugging;
- survey/statistical work;
- ISO laboratory or petroleum-quality work;
- HR/payroll or operational coordination;
- assessment ingestion or retrieval failure.

## B3. "Tell us how you prioritize independently."

Strong response:

> I define the expected result, identify the highest-risk dependency, make assumptions visible, and propose a short plan rather than waiting for detailed instructions. I communicate early when evidence changes the plan.

## B4. "Tell us about receiving difficult feedback."

Use a real instance. Show:

- no defensiveness;
- clarification;
- change made;
- result;
- durable learning.

---

# 8. Questions Joseph should ask the actual panel

Because the panel is known, tailor one question to each person.

## To Paul Kaumba

> Across LMH's country programs, which digital-health capability most needs stronger shared engineering today, and where must country-specific ownership remain deliberately separate?

## To Daniel Chaweza

> Which integration or reliability problem creates the most recurring operational burden for the digital-health team today?

## To Eric Owusu-Kumih

> How does the education team currently measure whether a digital tool improves retained skill and practice, rather than only access or course completion?

## Strong final question to the whole panel

> What would make you say after six months that the person in this role is creating exceptional value for LMH, Ministry partners, and frontline workers?

Choose two or three, depending on time.

---

# 9. A 45-minute mock-interview script

## Minute 0–3: welcome

Paul:

> "Thank you for joining. We will each ask a few questions, and we will leave time for your questions."

## Minute 3–7: opening

Paul:

1. Tell us about yourself and why this role.
2. Give us a concise assessment overview.

## Minute 7–18: Paul

3. What best demonstrates senior judgment?
4. How would you productionize it?
5. How do you protect CHW agency?
6. Follow-up on multi-country architecture or first 90 days.

## Minute 18–30: Daniel

7. Trace the code from query to cited answer.
8. Explain hybrid retrieval/RRF.
9. What happens on ingestion crash or duplicate request?
10. How would you integrate DHIS2/Kobo/ODK/CommCare?
11. Short debugging or packet-flow follow-up.

## Minute 30–39: Eric

12. How could this support learning?
13. Design for low literacy/language/offline.
14. How would you build Ministry and LMH capacity?
15. How would you measure learning impact?

## Minute 39–42: cross-panel

16. What are you not claiming?
17. Why should we trust AI-assisted work?
18. Biggest hiring risk or nontraditional background.

## Minute 42–45: Joseph's questions and close

---

# 10. Code-navigation card

| Challenge | Open | Symbol |
|---|---|---|
| Whole query path | `backend/app/api/v1/chat.py` | `chat()` |
| Vector retrieval | `backend/app/retrieval/hybrid_search.py` | `vector_search()` |
| Lexical retrieval | same | `lexical_search()` |
| RRF | same | `reciprocal_rank_fusion()` |
| Reranking | `backend/app/retrieval/rerank.py` | `_local_rerank()` |
| Evidence assembly | `backend/app/chat/orchestrator.py` | `assemble_generation_payload()` |
| Citation safety | `backend/app/chat/response_presenter.py` | `present_answer()` |
| Numeric safety | `backend/app/security/numeric_grounding.py` | `numeric_claims_supported()` |
| Output filtering | `backend/app/security/guardrails.py` | `filter_output()` |
| Idempotency | `backend/app/api/v1/chat.py` | `_claim_audit_row()`, `_wait_for_duplicate()` |
| Upload route | `backend/app/documents/routes.py` | upload handler |
| Ingestion worker | `backend/app/worker.py` | `process_document()` |
| OCR/rasterization | `backend/app/documents/processing.py` | page-processing functions |
| Cache | `backend/app/cache/` | exact and semantic lookup/write |
| Schema | `backend/alembic/versions/` | migrations |
| Audit | `backend/app/agents/tracing.py` | `record_decision()` |
| Integration tests | `backend/app/tests/` | RAG integration tests |
| Cloud plan | `DEPLOYMENT.md` | production progression |

---

# 11. Statements to avoid

Do not say:

- "The system cannot hallucinate."
- "The citations prove the answer is correct."
- "RRF is a confidence score."
- "The system is HIPAA compliant."
- "I deployed this on AWS."
- "I have production DHIS2 experience."
- "I built an offline mobile application."
- "All 266 tests use real models."
- "AI should replace supervisors."
- "Low-literacy users need only icons."
- "One global workflow will work in every country."

Prefer:

- "The controls reduce specific unsupported-output risks."
- "The application validates source identity; semantic support is evaluated separately."
- "I have not implemented that exact platform in production."
- "I would validate this with country users and system owners."
- "The prototype choice was reasonable for assessment scope; production requires..."

---

# 12. Final rehearsal checklist

Joseph should be able to deliver without notes:

- [ ] 90-second introduction
- [ ] 90-second system overview
- [ ] 60-second why LMH
- [ ] 90-second query-to-cited-answer path
- [ ] 60-second RRF explanation
- [ ] 60-second citation and numeric safety explanation
- [ ] 60-second ingestion-crash progression
- [ ] 75-second DHIS2/Kobo/ODK/CommCare integration approach
- [ ] 60-second offline/low-literacy design
- [ ] 60-second capacity-building approach
- [ ] 60-second responsible-AI and CHW-agency answer
- [ ] 60-second honest-gap answer
- [ ] two real behavioral stories
- [ ] three questions for the panel

## Whiteboard 1 — submitted RAG

```text
Next.js / Chainlit
        |
        v
FastAPI /chat
  idempotency -> validation -> rate limit
  exact cache -> semantic cache
  vector + lexical -> RRF -> rerank
  evidence gate -> generation [cite:n]
  citation + numeric + output validation
  cache eligible? -> messages + audit + cost
        |
        v
PostgreSQL + pgvector
```

## Whiteboard 2 — production

```text
Users
  |
CloudFront/WAF
  |
ALB
  |
ECS API -------------------- RDS PostgreSQL/pgvector
  |                                  |
  +-- S3 upload -> SQS -> ECS workers+
  |
  +-- NAT / approved external model provider

Identity + tenant/country scope
Secrets + logs + traces
Backups + restore tests
IaC + staged CI/CD
```

---

# 13. Final prediction

The most likely panel pattern is:

1. **Paul asks whether Joseph can choose and govern the right digital-health problem.**
2. **Daniel tests whether Joseph truly owns the code and can operate integrations and failures.**
3. **Eric tests whether Joseph can turn technology into learning, adoption, and sustainable capability.**

The strongest overall message is:

> "I can build and explain the system end to end, but I do not treat code or AI as the final outcome. The outcome is a reliable, understandable, maintainable tool that improves a real workflow and leaves frontline and Ministry teams with greater capacity and agency."
