# 18 — Software Engineering Fundamentals (taught from zero, anchored in this repo)

> **Why this document exists.** The other 35 documents in `interview-prep-audit/` and
> `../interview-code-ownership/` prove the *system*: what it does, where the code is, how it fails.
> None of them teach the *craft* underneath it. A full-text search across all 35 returns **zero**
> hits for SOLID, zero for polymorphism or encapsulation as taught concepts, zero for CAP, and two
> incidental mentions of Big-O. So a panel question like *"what does Single Responsibility mean and
> where did you apply it?"* or *"explain polymorphism using your own code"* had no prepared answer
> anywhere. This closes that gap.
>
> **Audit method.** Every `file:line` below was read in the working tree of branch
> `codex/rag-precision-evidence-reliability-correctives` at commit `4c44e35`. Paths are relative to
> `backend/`. Where the code is *good*, it is shown as a specimen. Where the code **strains or
> violates** the principle, that is shown too, named as such, with the fix — because a candidate who
> can only cite their own good code is a candidate who cannot yet see their own design.
>
> **Not a HIPAA claim, not a distributed system.** Nothing here upgrades the repo's honest posture:
> one Postgres store, strongly consistent, single-process background work. Part 5 teaches
> distributed-systems theory and labels every unbuilt piece `[PROD]`.

---

## Contents

- [Part 0 — How to use this guide](#part-0--how-to-use-this-guide)
  - [0.1 The six layers](#01-the-six-layers)
  - [0.2 Which layers to read, by goal](#02-which-layers-to-read-by-goal)
  - [0.3 Evidence-label legend](#03-evidence-label-legend)
  - [0.4 The kitchen metaphor map](#04-the-kitchen-metaphor-map)
  - [0.5 Why the guide is shaped this way](#05-why-the-guide-is-shaped-this-way)
- [Part 1 — Variables, functions, types, purity](#part-1--variables-functions-types-purity)
  - [1.1 A variable is a labelled jar](#11-a-variable-is-a-labelled-jar)
  - [1.2 Named values vs. magic numbers](#12-named-values-vs-magic-numbers)
  - [1.3 Constants, and why they earn names](#13-constants-and-why-they-earn-names)
  - [1.4 A function is a recipe card](#14-a-function-is-a-recipe-card)
  - [1.5 Types as executable documentation](#15-types-as-executable-documentation)
  - [1.6 Default, optional and keyword-only parameters](#16-default-optional-and-keyword-only-parameters)
  - [1.7 The `or` vs `is None` bug class](#17-the-or-vs-is-none-bug-class)
  - [1.8 The mutable-default trap](#18-the-mutable-default-trap)
  - [1.9 Pure functions](#19-pure-functions)
  - [1.10 Impure functions, and why they are allowed](#110-impure-functions-and-why-they-are-allowed)
  - [1.11 Making impure code pure: inject the clock](#111-making-impure-code-pure-inject-the-clock)
  - [1.12 Scope, module globals and the lazy singleton](#112-scope-module-globals-and-the-lazy-singleton)
  - [1.13 Config drift: two sources of truth](#113-config-drift-two-sources-of-truth)
  - [1.14 Level 1 checklist](#114-level-1-checklist)
- [Part 2 — Objects, classes, interfaces, composition](#part-2--objects-classes-interfaces-composition)
  - [2.1 An object is data with a name](#21-an-object-is-data-with-a-name)
  - [2.2 Data plus derived behaviour](#22-data-plus-derived-behaviour)
  - [2.3 Value objects and domain vocabulary](#23-value-objects-and-domain-vocabulary)
  - [2.4 Return a decision object, not a bare bool](#24-return-a-decision-object-not-a-bare-bool)
  - [2.5 Dataclass vs. Pydantic: validation at a trust boundary](#25-dataclass-vs-pydantic-validation-at-a-trust-boundary)
  - [2.6 A class with real state](#26-a-class-with-real-state)
  - [2.7 Encapsulation, and where we break it](#27-encapsulation-and-where-we-break-it)
  - [2.8 Inheritance: overriding attributes only](#28-inheritance-overriding-attributes-only)
  - [2.9 Inheritance: overriding `__init__` and calling `super()`](#29-inheritance-overriding-__init__-and-calling-super)
  - [2.10 Polymorphism, and the `isinstance` escape hatch](#210-polymorphism-and-the-isinstance-escape-hatch)
  - [2.11 Inheriting to plug into a framework](#211-inheriting-to-plug-into-a-framework)
  - [2.12 Same job, two mechanisms](#212-same-job-two-mechanisms)
  - [2.13 Inheritance for reuse is not "is-a"](#213-inheritance-for-reuse-is-not-is-a)
  - [2.14 Interfaces via structural typing](#214-interfaces-via-structural-typing)
  - [2.15 Interfaces without classes](#215-interfaces-without-classes)
  - [2.16 Composition over inheritance](#216-composition-over-inheritance)
  - [2.17 Decorators as composition](#217-decorators-as-composition)
  - [2.18 Enums vs. magic strings](#218-enums-vs-magic-strings)
  - [2.19 Level 2 checklist](#219-level-2-checklist)
- [Part 3 — SOLID](#part-3--solid)
  - [3.0 Where SOLID came from](#30-where-solid-came-from)
  - [3.1 S — Single Responsibility](#31-s--single-responsibility)
  - [3.2 O — Open/Closed](#32-o--openclosed)
  - [3.3 L — Liskov Substitution](#33-l--liskov-substitution)
  - [3.4 I — Interface Segregation](#34-i--interface-segregation)
  - [3.5 D — Dependency Inversion](#35-d--dependency-inversion)
  - [3.6 SOLID beyond OOP](#36-solid-beyond-oop)
  - [3.7 The SOLID scorecard for this repo](#37-the-solid-scorecard-for-this-repo)
- [Part 4 — Data structures, algorithms, Big-O](#part-4--data-structures-algorithms-big-o)
  - [4.1 Big-O from zero](#41-big-o-from-zero)
  - [4.2 Hashing](#42-hashing)
  - [4.3 Sets](#43-sets)
  - [4.4 Dicts as hash maps](#44-dicts-as-hash-maps)
  - [4.5 Sorting](#45-sorting)
  - [4.6 Algorithms: RRF worked by hand](#46-algorithms-rrf-worked-by-hand)
  - [4.7 When the data structure lives in the database](#47-when-the-data-structure-lives-in-the-database)
  - [4.8 Recursion, and bounded iteration instead](#48-recursion-and-bounded-iteration-instead)
  - [4.9 Complexity smells in this repo, with fixes](#49-complexity-smells-in-this-repo-with-fixes)
  - [4.10 The honest gap: no graphs or trees](#410-the-honest-gap-no-graphs-or-trees)
  - [4.11 Level 4 checklist](#411-level-4-checklist)
- [Part 5 — Distributed systems](#part-5--distributed-systems)
  - [5.0 What this system actually is](#50-what-this-system-actually-is)
  - [5.1 The eight fallacies of distributed computing](#51-the-eight-fallacies-of-distributed-computing)
  - [5.2 CAP and PACELC](#52-cap-and-pacelc)
  - [5.3 Idempotency](#53-idempotency)
  - [5.4 Races and coordination](#54-races-and-coordination)
  - [5.5 Retries, backoff, jitter, circuit breakers](#55-retries-backoff-jitter-circuit-breakers)
  - [5.6 Backpressure and rate limiting](#56-backpressure-and-rate-limiting)
  - [5.7 Timeouts and deadlines](#57-timeouts-and-deadlines)
  - [5.8 Caching theory](#58-caching-theory)
  - [5.9 Transactions, atomicity, partial failure](#59-transactions-atomicity-partial-failure)
  - [5.10 Graceful degradation](#510-graceful-degradation)
  - [5.11 Health checks](#511-health-checks)
  - [5.12 Schema evolution](#512-schema-evolution)
  - [5.13 Level 5 checklist](#513-level-5-checklist)
- [Part 6 — Synthesis: one question, every principle](#part-6--synthesis-one-question-every-principle)
- [Part 7 — Practice](#part-7--practice)
  - [7.1 Retrieval-practice questions](#71-retrieval-practice-questions)
  - [7.2 Code hunts](#72-code-hunts)
  - [7.3 The 7-day study schedule](#73-the-7-day-study-schedule)
  - [7.4 Flashcard appendix](#74-flashcard-appendix)
  - [7.5 The five things to never say](#75-the-five-things-to-never-say)

---

# Part 0 — How to use this guide

## 0.1 The six layers

Every concept in Parts 1–5 is taught in the same six layers. `06_RAG_AND_ML_CONCEPTS.md` uses five;
this guide adds a sixth because the rest of `interview-prep-audit/` closes each point with a
"Panel line:" — the exact sentence to say out loud.

| # | Layer | What it gives you |
|---|---|---|
| 1 | **Analogy** | A 12-year-old could follow it. Builds the mental hook. |
| 2 | **Plain English** | One or two sentences, no jargon. What you'd tell a colleague in a corridor. |
| 3 | **Technical** | The precise, language-agnostic definition, with the canonical source where one exists. |
| 4 | **In this repo** | `file.py:LINE` plus the symbol name. The proof. |
| 5 | **Trade-off / where we strain it** | The cost of the principle, and the places this codebase breaks it. |
| 6 | **Panel line** | A blockquote you can say verbatim under pressure. |

## 0.2 Which layers to read, by goal

| Your goal | Read |
|---|---|
| "I have never written code and need to understand what my own repo does" | Layers 1–2 of every concept, in order. Skip 3–6 on the first pass. |
| "I know the code but can't name the principles" | Layers 3–4. This is the most common gap for self-taught engineers. |
| "The panel is tomorrow" | Layer 6 of everything, then `18.7.4` (the flashcard table), then `18.6` (synthesis). One hour. |
| "They will ask what I'd do differently" | Layer 5 only. Every strained specimen in this guide is a prepared answer to *"what would you refactor?"* |
| "I want to be able to answer follow-ups, not recite" | All six, plus the code hunts in `18.7.2` — open the files yourself. |

**The one rule.** Never say a principle's name without immediately naming a `file:line`. A panel
hears "we followed SOLID" as a slogan and "the three error subclasses in `core/errors.py:23-39`
override only the two attributes that differ, which is why the handler at `:42` needs no changes"
as ownership.

## 0.3 Evidence-label legend

Same dialect as `02_CODEBASE_EVIDENCE_MAP.md`, reused so the labels mean one thing across the whole
prep set.

| Tag | Meaning |
|-----|---------|
| **[IMPL]** | Implemented in running code (verified by reading it) |
| **[TEST]** | Covered by an automated test (test file named) |
| **[RUN]** | Verified by a documented local/CI run (result quoted from repo docs) |
| **[PROTO]** | Deliberate prototype assumption, documented in the repo |
| **[LIMIT]** | Known limitation |
| **[PROD]** | Production recommendation, not built |
| **[UNVERIFIED]** | Could not be confirmed |

## 0.4 The kitchen metaphor map

**This guide uses a professional-kitchen metaphor family, deliberately.** The *library* universe —
librarian, filing drawers, the writer, footnotes, two searchers, careful examiner — is already owned
by `06`, `07`, `08`, `12` and `../interview-code-ownership/01`–`09`. Mixing families would make two
documents fight over the same image. If a panel hears you describe retrieval as a library and
design as a kitchen, that is coherent: they are different subjects.

| Concept | Kitchen analogy |
|---|---|
| Variable | A labelled storage jar — the label is the name, the contents are the value |
| Type | What the jar is *rated* to hold (a flour jar vs. a hot-oil jar) |
| Function | A recipe card: ingredients in → steps → dish out |
| Pure vs. impure function | A recipe using only what you hand it, vs. one that also changes the pantry |
| Class / Object | The blueprint for a mixer / the actual mixer bolted to the bench |
| Subclass | A stand mixer *is a* mixer, with a dough hook added |
| Interface / Protocol | The standard plug socket — any appliance with that plug works |
| Composition | A prep station *has a* mixer, oven and scale, rather than *being* one |
| SOLID | The five rules that stop a kitchen becoming chaos as it grows |
| Data structures | How you organise the pantry — open shelf, labelled bins, a wheel of recipe tabs |
| Big-O | How prep time grows as orders go from 10 to 10,000 |
| Distributed systems | The same restaurant in twelve cities, coordinating by telephone |

## 0.5 Why the guide is shaped this way

Two deliberate choices, stated once and then not belaboured.

- **Worked examples before problems.** Every concept shows a complete solved specimen from this repo
  *before* Part 7 asks you to find one yourself. This is the worked-example effect from Sweller's
  cognitive-load research: novices learn faster from studying complete solutions than from
  unstructured problem-solving, and the advantage reverses only once you are already expert.
- **Retrieval, not re-reading.** Part 7's questions hide their answers inside `<details>` blocks and
  the 7-day schedule re-tests earlier days. Re-reading a document feels like learning and mostly
  is not; being asked and failing, then seeing the answer, is what sticks. Under panel pressure you
  will be *retrieving*, so practise retrieving.

---

# Part 1 — Variables, functions, types, purity

Level 1 is the vocabulary everything else is built from. If Part 3's SOLID feels abstract, it is
almost always because one of these is still fuzzy.

## 1.1 A variable is a labelled jar

1. **Analogy.** A jar on a kitchen shelf has a label on the outside and contents on the inside.
   `FLOUR` is the label; two kilos of flour is the contents. You reach for the label, not for
   "the third jar from the left" — because the third jar moves.
2. **Plain English.** A variable is a name that stands for a value, so the rest of the code can
   refer to the value by meaning rather than by position or by re-typing it.
3. **Technical.** A binding of a name to a value in some scope. In Python the name is a reference
   to an object; assignment rebinds the name, it does not copy the object. A variable has a
   *lifetime* (how long it exists) and a *scope* (where the name is visible), both of which are
   properties of the binding, not of the value.
4. **In this repo.** `app/settings.py:26-45` [IMPL] opens a class of 78 named bindings:
   `retrieval_top_k: int = 20`, `rrf_k: int = 60`, `rerank_top_n: int = 5`. Every one of those
   numbers appears in the retrieval path *by name*, never as a digit.
5. **Trade-off.** Names are not free: a name that lies is worse than a literal. `settings.py`'s
   `hybrid_search_enabled` is honest; a field called `fast_mode` that actually switched providers
   would be a bug that no test can catch.
6. **Panel line.**
   > "Every tunable in the retrieval path is a named, typed field on one `Settings` object at
   > `app/settings.py:23`, so a reviewer can see the whole configuration surface in one file rather
   > than grepping for numbers."

## 1.2 Named values vs. magic numbers

1. **Analogy.** A recipe that says *"bake at 180"* is fine until someone asks whether that is
   Celsius, Fahrenheit, or the oven's own dial numbering. A jar labelled `OVEN_TEMP_C = 180`
   answers the question before it is asked.
2. **Plain English.** A "magic number" is a bare literal sitting in the middle of logic with no
   name explaining what it means or why it has that value.
3. **Technical.** Magic numbers couple a *policy decision* to a *code location*. Naming the value
   moves the decision to one place, makes it configurable without a code change, and — the part
   people forget — gives you somewhere to write down the *reasoning*.
4. **In this repo — the good side.** `app/settings.py` does not just name the numbers, it justifies
   the interesting ones in a comment attached to the name [IMPL]:
   - `:32-38` — five lines explaining why `embedding_batch_limit = 40` and
     `embedding_requests_per_minute = 70` are what they are: `batchEmbedContents` bills every item
     in a batch as a request against a ~100-rpm free-tier quota, so a batch of 100 exhausts the
     minute in one call and 429s.
   - `:70-72` — why `request_body_size_limit_bytes = 72 * 1024 * 1024` must stay above
     `max_pdf_size_mb = 65` plus multipart overhead: otherwise the middleware rejects a *legal*
     upload before the size check can produce a useful error message.

   That second comment is the whole lesson. The number encodes a relationship between two other
   numbers. Without the name and the comment, a well-meaning future edit to either one silently
   breaks upload error messages.
5. **Where we strain it** [LIMIT]. The same repo still has unnamed literals in decision code:

   | Literal | Location | What it actually is |
   |---|---|---|
   | `4000` | `app/security/guardrails.py:101` | The maximum chat message length — a product policy, hardcoded in a validator |
   | `0.15` | `app/security/guardrails.py:180` | The lexical-grounding pass threshold — a *safety* tuning knob, invisible to operators |
   | `range(40)` / `sleep(0.25)` | `app/api/v1/chat.py:516`, `:529` | Together, a 10-second duplicate-poll budget. Neither literal says "10 seconds"; you have to multiply them to find out. |

   The fix is identical in all three cases: a named field on `Settings` with a comment saying why.
   `0.15` is the most urgent, because it is a threshold that changes *refusal behaviour* — the thing
   the whole evidence story rests on — and tuning it currently requires a code change and a deploy.
6. **Panel line.**
   > "Most tunables are named and commented in `settings.py` — `:70-72` even documents why the body
   > limit must exceed the PDF limit. The gap I'd close first is `guardrails.py:180`: the `0.15`
   > grounding threshold is a safety knob that should be a named setting, because changing refusal
   > behaviour shouldn't need a code change."

## 1.3 Constants, and why they earn names

1. **Analogy.** The laminated card on the wall that says *"chicken: 74 °C core, no exceptions"*. It
   is not a preference you tune per service; it is a rule with a reason, posted where everyone sees
   it.
2. **Plain English.** A constant is a value fixed at module load and never reassigned — by
   convention `UPPER_CASE` in Python, which has no enforcement.
3. **Technical.** Constants differ from settings in *who* may change them. A setting is an operator's
   dial (environment-supplied, per-deployment). A constant is a developer's invariant: changing it
   is a code change because it changes program meaning, and reviewers should see it in a diff.
4. **In this repo.** `app/documents/chunk_strategy.py:42-49` [IMPL] is the model specimen — four
   lines of comment for two constants:
   ```python
   # A document needs enough headings to be *navigable*, not just to contain a bold line. One
   # heading in a 200-page scan is noise; a heading every few pages is a real hierarchy.
   MIN_HEADINGS = 3
   MIN_HEADINGS_PER_PAGE = 0.05
   ```
   and `:47-49` explains `FIXED_OVERLAP_RATIO = 0.15` by citing the brief itself ("the brief calls
   for 10-20%; 15% is the midpoint") and then the *purpose* — overlap is what stops a fact being cut
   in half at a chunk boundary when there is no structure to cut on instead.
   `app/generation/client.py:30-33` names `NO_ANSWER_ANSWER`, `MAX_CITED_BLOCKS = 3` and
   `MAX_SENTENCE_WORDS = 45`, and the comment at `:28-29` explains that the presenter *recognises*
   the `NO_ANSWER_ANSWER` string — so the constant is a contract between two modules, not decoration.
5. **Trade-off.** A constant shared as a *string* across module boundaries (`NO_ANSWER_ANSWER`) is a
   coupling: the presenter matching on wording means a copy-edit to that sentence is a behavioural
   change. A sentinel type or an explicit `no_answer: bool` on the result object would be sturdier.
   It is called out honestly in `05_GENERATION_ROUTING_AND_FAILURES.md`.
6. **Panel line.**
   > "`chunk_strategy.py:42-49` is how I try to write constants — the value is one line, the reason
   > is three, because in six months the reason is the part nobody can reconstruct."

## 1.4 A function is a recipe card

1. **Analogy.** A recipe card names what it needs (ingredients), what it does (steps), and what you
   get (a dish). Anyone can execute it without knowing who wrote it. Hand the same card to two
   cooks with the same ingredients and you should get the same dish.
2. **Plain English.** A function is a named block of work that takes inputs and gives back a result.
3. **Technical.** Its *signature* — name, parameters and their types, return type — is its public
   contract. Everything inside is implementation you are free to change. Callers depend on the
   contract; if you keep the contract and change the body, nothing downstream breaks. That single
   sentence is the seed of Parts 2 and 3.
4. **In this repo.** `app/core/cost.py:13 compute_cost` [IMPL]:
   ```python
   def compute_cost(model: str, input_tokens: int | None, output_tokens: int | None) -> Decimal | None:
   ```
   Read the signature alone and you know: it needs a model name and two token counts, either count
   may be missing, and the answer may be missing too. The docstring at `:15-18` explains the return
   type as a *decision*:

   > Missing pricing returns `None` instead of `0` so cost dashboards do not silently treat unpriced
   > usage as free.

   `Decimal` rather than `float` is the second decision in the same signature — money in binary
   floating point accumulates error, and the division at `:25` is by `Decimal("1000000")`, not
   `1e6`.
5. **Trade-off.** `-> Decimal | None` pushes work onto every caller: each one must decide what a
   missing cost means. That is the point — the alternative hides an unpriced model as `$0.00` and
   the finance answer is wrong with no error anywhere.
6. **Panel line.**
   > "`compute_cost` returns `Decimal | None`, not `float`, and `None` rather than `0` when pricing
   > is missing — because a silent zero in a cost dashboard is worse than a gap you can see."

## 1.5 Types as executable documentation

1. **Analogy.** A jar rated for hot oil, and one rated for dry flour. The rating does not stop a
   determined person pouring oil into the flour jar — it tells everyone what the jar is *for*, and
   lets an inspector catch the mistake before service.
2. **Plain English.** Type hints say what kind of value belongs in each slot. Python does not enforce
   them at runtime; a checker (mypy, pyright) enforces them before you ship.
3. **Technical.** Python's annotations are *gradual* typing: optional, erased at runtime, checked
   statically. `X | None` is the modern union spelling (PEP 604). `from __future__ import
   annotations` (PEP 563) makes annotations lazy strings so you can name a type before it exists —
   which is what allows forward and self-references without quotes.
4. **In this repo.** `from __future__ import annotations` opens essentially every module —
   `app/core/cost.py:3`, `app/agents/tracing.py:3` [IMPL]. The strongest specimen is
   `app/agents/tracing.py:22`:
   ```python
   def traced(agent_name: str) -> Callable[[Callable[..., Awaitable[T]]], Callable[..., Awaitable[T]]]:
   ```
   Dense, but it is a complete specification: `traced` takes a string and returns *a thing that
   takes an async function and returns an async function of the same return type*. `T` is a
   `TypeVar` (`:20`), so the type checker knows `@traced(...)` does not change what the wrapped
   function returns. That is the difference between a decorator you can trust and one that silently
   turns your `RerankResult` into `Any`.
5. **Trade-off** [LIMIT]. Hints are only as good as the checker you run, and CI does not gate on
   mypy — so the annotations are documentation and IDE support, not a guarantee. And they can lie
   locally: `app/api/v1/chat.py:444 _embedding_client(request: Request) -> Any` returns `Any`, which
   is a type hint that has given up. `Any` in a signature is a note saying "the real type here is
   one of several structural clients and nobody has written the protocol down yet."
6. **Panel line.**
   > "Types here are documentation the IDE can check — the generic `traced` decorator at
   > `tracing.py:22` preserves the wrapped function's return type. I'd be honest that CI doesn't
   > gate on a type checker, so they're a strong convention rather than a guarantee."

## 1.6 Default, optional and keyword-only parameters

1. **Analogy.** *"Season to taste — default one teaspoon of salt."* Most cooks accept the default;
   a cook with a reason overrides it. And some cards insist you name the quantity out loud, so
   nobody adds a tablespoon of salt where a tablespoon of sugar belonged.
2. **Plain English.** A default value lets callers omit an argument. Keyword-only parameters force
   callers to write the name, which stops position mix-ups.
3. **Technical.** Defaults are evaluated **once, at function definition time**, and belong to the
   function object (see `18.1.8`). A bare `*` in a signature makes everything after it keyword-only
   (PEP 3102) — the standard defence for functions with several same-typed arguments.
4. **In this repo.** `app/retrieval/rerank.py:30-36` [IMPL] is a four-default signature where each
   default means something different:
   ```python
   async def rerank(
       query: str,
       candidates: list[RetrievalCandidate],
       top_n: int | None = None,        # None = "use the configured default"
       reranker: Reranker | None = None,        # None = "build the real one yourself"
       hosted_rerank: HostedRerankFn | None = None,  # None = "no hosted path available"
   ) -> RerankResult:
   ```
   The `reranker=None` default is the **test seam**: production calls `rerank(query, candidates)` and
   gets the real cross-encoder; a test passes a five-line fake and never loads a model. Nothing about
   the production call site changes.
   `app/api/v1/chat.py:678-692 _finalize_no_answer` uses the other tool — a bare `*` before
   `reason`, `signals`, `retrieved_chunk_ids`, `agent_id`, `decision`, `retrieval_mode`. Six
   trailing parameters, several of them strings; positional calls would be a silent-swap waiting to
   happen, so the signature forbids them.
5. **Trade-off.** Every default is a decision made *for* the caller, and a default that is wrong for
   half of callers is worse than no default. `top_n: int | None = None` deliberately does not hardcode
   `5` — it defers to `settings.rerank_top_n` at `:38`, so there is still exactly one source of truth.
6. **Panel line.**
   > "`rerank`'s `reranker=None` parameter is the injection seam — production gets the real
   > cross-encoder, tests pass a five-line fake, and neither knows about the other. And
   > `_finalize_no_answer` makes its six trailing arguments keyword-only, because six same-typed
   > positional arguments is a bug generator."

## 1.7 The `or` vs `is None` bug class

This one is worth a whole section: two adjacent lines in the same function, one of which is a latent
bug in a shape that ships to production constantly.

1. **Analogy.** *"If they didn't say how many covers, assume twenty."* But a party that **cancelled**
   said zero. Treating "zero" as "didn't say" seats twenty people at an empty table.
2. **Plain English.** `x or default` uses the default whenever `x` is *falsy* — which includes `0`,
   `""`, `[]` and `False`, not just "missing". `x if x is None else …` distinguishes "missing" from
   "explicitly zero".
3. **Technical.** `or` tests truthiness; `is None` tests identity against the null sentinel. Any
   parameter whose legitimate value range *includes* a falsy value needs three-state logic:
   absent → default, present-and-falsy → honour it, present-and-truthy → honour it.
4. **In this repo — both patterns, adjacent.** `app/retrieval/hybrid_search.py:150-151` [IMPL]:
   ```python
   limit = top_k or settings.retrieval_top_k                                        # :150
   use_hybrid = settings.hybrid_search_enabled if hybrid_enabled is None else hybrid_enabled  # :151
   ```
   Line `151` is **correct**: a caller passing `hybrid_enabled=False` gets hybrid *off*. Had it been
   written `hybrid_enabled or settings.hybrid_search_enabled`, an explicit `False` would be
   overridden by a `True` setting — a flag that cannot be turned off, which is the kind of bug that
   costs an afternoon.

   Line `150` is **latent**: `top_k=0` means "use 20". Today no caller passes `0`, so it is not a
   live defect — but it is the same shape, one line apart, and the reason to read both is that the
   author got the boolean right and the integer wrong. `settings.rrf_k` at `:131` and
   `settings.rerank_top_n` at `rerank.py:38` share the pattern.
5. **Trade-off.** `x or default` is shorter and reads well, and for a string like a model name where
   `""` genuinely means "unset" it is the right idiom — `guardrails`-style empty-string-as-unset is
   used deliberately at `rerank.py:37` (`if settings.rerank_provider:`). The rule is not "never use
   `or`"; it is "use `or` only when every falsy value really does mean absent." `compute_cost`'s
   `input_tokens or 0` (`cost.py:24`) is safe for exactly that reason: `0 or 0` is `0`.
6. **Panel line.**
   > "`hybrid_search.py:150-151` has both idioms one line apart. The boolean uses `is None`, so an
   > explicit `False` is honoured; the integer uses `or`, so `top_k=0` would silently become 20.
   > No caller passes zero today, but it's the bug class I'd fix on sight."

## 1.8 The mutable-default trap

1. **Analogy.** Every recipe card says *"garnish: the herb bowl."* If it means **the one shared
   bowl**, then whatever the last cook dropped in it garnishes the next dish too.
2. **Plain English.** In Python, a default value is created once when the function or class is
   defined — so a mutable default like `[]` is shared by every call, and one caller's append
   leaks into the next.
3. **Technical.** Defaults live on the function object (`__defaults__`) or, for dataclasses, on the
   class. `default_factory` calls a fresh constructor per instance, which is why
   `dataclasses.field(default_factory=list)` exists and why `field(default=[])` raises.
4. **In this repo.** `app/cache/exact.py:20-28 CacheHit` [IMPL]:
   ```python
   @dataclass(slots=True)
   class CacheHit:
       answer: str
       source_doc_ids: list[UUID]
       cache_status: str
       similarity: float | None = None
       # Cached answers carry sentence-end superscripts, so the reference list must be
       # rebuildable from chunk metadata on a hit.
       source_chunk_ids: list[UUID] = field(default_factory=list)
   ```
   Two things at once: `default_factory=list` gives every `CacheHit` its own list, and the comment
   explains *why the field exists* — a cached answer keeps its superscript markers, so the Sources
   list has to be rebuildable from chunk ids on a cache hit. `slots=True` is the third: it forbids
   attribute typos at runtime and shrinks the object.
5. **Trade-off.** `default_factory` hides a constructor call in a declaration; for large defaults
   that is a per-instance allocation. Irrelevant here, and the alternative is a shared-state bug.
6. **Panel line.**
   > "`CacheHit` at `cache/exact.py:20` uses `field(default_factory=list)`, not `= []`, because a
   > mutable default is shared across instances — and `slots=True` so a typo'd attribute fails
   > loudly instead of silently creating a new one."

## 1.9 Pure functions

1. **Analogy.** A recipe that uses only what you hand it, changes nothing else in the kitchen, and
   produces the same dish every time from the same ingredients. You can test it at a bench with a
   measuring jug — no oven, no pantry, no service.
2. **Plain English.** A pure function's answer depends only on its arguments, and it changes nothing
   outside itself. No clock, no database, no network, no globals.
3. **Technical.** Referential transparency: any call can be replaced by its result without changing
   program behaviour. Consequences — trivially unit-testable, safe to cache and to reorder, and
   thread-safe by construction.
4. **In this repo.** Two flagship specimens [IMPL] [TEST]:
   - `app/retrieval/hybrid_search.py:126-136 reciprocal_rank_fusion` — ranked id lists in, a
     `dict[UUID, float]` of fused scores out. No `await`, no session, no clock. Which is why RRF can
     be tested by hand arithmetic (`app/tests/test_retrieval.py`) with no database at all.
   - `app/retrieval/query_analysis.py:282-309 analyze_query` — a whole classifier (intent, aliases,
     entities, attributes, numeric-evidence requirement) that is pure and, per its docstring,
     *"Never raises on user input"*. The module docstring at `:10-15` reasons out loud about why:

     > Pure, typed, and deterministic. No database access, no hosted-model calls, so it is fully
     > unit-testable and safe inside deterministic tests.

     And then `:18-20` explains the split — resolving an alias like `"document_1"` to a real
     document id needs the corpus, so that lives in a *separate* function, `resolve_document_ids`
     (`query_analysis.py:312`). Purity was preserved by moving the impure part out rather than by
     wishing it away. That is Single Responsibility discovered from first principles; Part 3
     returns to this exact pair.
5. **Trade-off.** Purity is not free — it forces the impure work somewhere, usually to a caller that
   is now longer and must thread values through. And a pure function can still be *wrong*: RRF is
   pure and its docstring at `:130` warns it is "ordering-only, never confidence", precisely because
   a pure number is easy to mistake for a meaningful one.
6. **Panel line.**
   > "`analyze_query` is pure by design and says so in its docstring — and the alias→document-id
   > lookup that needs the database was split into `resolve_document_ids` to keep it that way. The
   > payoff is that intent classification is unit-testable with no Postgres."

## 1.10 Impure functions, and why they are allowed

1. **Analogy.** *"Restock the pantry."* There is no version of that job that changes nothing — the
   change **is** the job.
2. **Plain English.** An impure function has side effects: it writes to a database, reads the clock,
   calls a network, mutates shared state. Most useful programs are a thin shell of impure code
   around a core of pure logic.
3. **Technical.** Side effects break referential transparency, so impure functions need integration
   tests, fakes, or transactional rollback rather than plain assertions. The discipline is not to
   avoid them but to keep them *at the edges* and *named honestly* — functional core, imperative
   shell.
4. **In this repo.** [IMPL]
   - `app/cache/exact.py:65-98 write_exact_cache` — its whole purpose is a Postgres
     `INSERT … ON CONFLICT DO UPDATE`. Note the guard at `:74-75`: `if not eligible: return`. The
     impure function refuses to act rather than making its caller decide.
   - `app/agents/tracing.py:62-113 _write_trace_row` — writes an audit row, and `traced` calls it
     from a `finally` block (`:42-54`) so a *failed* tool call still leaves a trace. Writing to a
     database inside a `finally` while an exception is in flight is where transactions get
     interesting — see `18.5.9`, which also shows that this particular call is **not** savepoint-
     protected while its sibling `record_decision` is.
5. **Trade-off.** The honest cost is that `rerank` (`rerank.py:28-43`) is *decorated* into impurity:
   `@traced` and `@chainlit_step` mean calling it may write a database row. The signature does not
   say so. That is a real readability cost accepted in exchange for tracing every tool call without
   editing every tool — see `18.2.13`.
6. **Panel line.**
   > "The pattern is a pure core with an impure shell: RRF and query analysis are pure, the cache
   > writes and trace writes are openly impure, and the trace write happens in a `finally` so a
   > failed tool still records why."

## 1.11 Making impure code pure: inject the clock

1. **Analogy.** *"Prep starts two hours before service."* If the card reads the wall clock, you can
   only test it at 4 p.m. If it takes "current time" as an ingredient, you can test 4 p.m., midnight
   and a leap second at your bench.
2. **Plain English.** If a function reads a global source of change — the clock, a random generator,
   the environment — pass that thing in as a parameter with a sensible default. Production omits it;
   tests supply it.
3. **Technical.** The narrowest form of dependency injection (`18.3.5`). It converts an untestable
   function into a pure one for all supplied inputs, while keeping the production call site
   unchanged. Applies equally to `now`, `uuid4`, `random`, and `os.environ`.
4. **In this repo.** `app/scheduling/cache_scheduler.py:95 _seconds_until_next_run` [IMPL] [TEST]:
   ```python
   def _seconds_until_next_run(cron: str, now: datetime | None = None) -> int:
       ...
       current = now or datetime.now(UTC)
   ```
   `:102` is the seam. Production calls it with one argument; a test pins `now` to 09:59:30 and
   asserts the delay to a `10 * * * *` cron is 30 seconds — deterministically, in microseconds, with
   no sleeping. Note also the documented degradation at `:96-100`: unsupported cron forms *fall back
   to a fixed interval rather than failing startup*, and every `except ValueError` returns
   `_interval_from_cron(cron)`. A scheduler that refuses to boot because someone typed a cron
   expression it doesn't parse is worse than one that ticks hourly.
5. **Trade-off.** `now: datetime | None = None` is a parameter that exists only for tests, and
   purists dislike that. The alternative — patching `datetime.now` with `unittest.mock` — reaches
   into module internals and breaks when the import style changes. An explicit parameter is honest
   about the dependency; the trade is one extra argument in the signature.
6. **Panel line.**
   > "Where a function needs the clock, the clock is a parameter — `_seconds_until_next_run(cron,
   > now=None)`. Production passes nothing, tests pin the time, and no test has to sleep or patch
   > `datetime`."

## 1.12 Scope, module globals and the lazy singleton

1. **Analogy.** The heavy stand mixer is bolted to the bench: expensive, so the kitchen owns exactly
   one, and it is not unboxed until the first order that needs it. But because everyone shares it,
   whatever the last cook left in the bowl is still there.
2. **Plain English.** A module-level variable is visible to everything in that module and lives for
   the whole process. Handy for expensive objects you want once; risky because it is shared
   mutable state.
3. **Technical.** Names bind in the nearest enclosing scope; `global` is required to *rebind* a
   module-level name from inside a function. A lazy singleton — "create on first use, reuse after" —
   trades startup time for a hidden dependency and, in threaded code, a race on first creation.
4. **In this repo.** `app/retrieval/rerank.py:25` declares `_LOCAL_RERANKER: Reranker | None = None`
   and `:88-100 get_local_reranker` fills it [IMPL]:
   ```python
   def get_local_reranker() -> Reranker:
       global _LOCAL_RERANKER
       if _LOCAL_RERANKER is None:
           try:
               from sentence_transformers import CrossEncoder
           except ImportError as exc:
               raise RuntimeError(
                   "sentence-transformers is required for local reranking; "
                   "inject a reranker in tests or configure RERANK_PROVIDER"
               ) from exc
           _LOCAL_RERANKER = CrossEncoder(settings.reranker_model)
       return _LOCAL_RERANKER
   ```
   Three separate lessons in twelve lines: the `import` is *inside* the function so a machine without
   `sentence-transformers` can still import the module; the error message names both escape routes
   (`inject a reranker in tests`, `configure RERANK_PROVIDER`); and `raise … from exc` preserves the
   original traceback. **The error message is why the seam at `rerank.py:34` exists** — the global
   makes the module hard to use in tests, so the parameter was added to route around the global.
5. **Trade-off** [LIMIT]. This is check-then-set with no lock: two coroutines arriving simultaneously
   on a cold process can both see `None` and both construct a `CrossEncoder`. Under asyncio the
   window is narrow (no `await` inside the block) but with a thread executor it is real. The cost is
   memory and a slow first request, not incorrectness — which is why it is acceptable here and would
   not be for a mutable cache.
6. **Panel line.**
   > "The local cross-encoder is a lazily-created module global, because loading it costs seconds and
   > we want one per process. It's also why `rerank` takes an optional `reranker` parameter — the
   > global is the reason the injection seam exists."

## 1.13 Config drift: two sources of truth

1. **Analogy.** The oven temperature is on the laminated wall card *and* on a sticky note by the
   dial. Someone updates the card. The sticky note keeps cooking at the old temperature.
2. **Plain English.** The same setting read two different ways in two different places will
   eventually disagree, and the bug appears far from either.
3. **Technical.** Single-source-of-truth. Duplicated configuration reads are a *latent* defect: the
   system behaves correctly while the two paths agree and produces incoherent results the moment
   they diverge. Worse when the two readers have different defaults.
4. **In this repo** [LIMIT]. `app/documents/chunking.py:288-305` defines four getters that read the
   environment directly:
   ```python
   def get_chunk_size_tokens() -> int:
       return int(os.getenv("CHUNK_SIZE_TOKENS", "480"))
   def get_embedding_model() -> str:
       return os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
   def get_embedding_dim() -> int:
       return int(os.getenv("EMBEDDING_DIM", "1536"))
   ```
   But `settings.embedding_model` and `settings.embedding_dim` already exist at
   `app/settings.py:30-31`, with the *same* defaults. Two readers, one variable. Today they agree
   because the defaults were copied correctly. The failure mode is specific and nasty: `embedding_dim`
   must match the `VECTOR(1536)` column width, so a divergence between the two readers is an
   ingestion path writing vectors of one width while the retrieval path assumes another.
   `FIXED_OVERLAP_RATIO = 0.15` in `chunk_strategy.py:49` is a **third** encoding of the overlap
   ratio that `get_chunk_overlap_ratio()` also defaults to.
5. **The fix.** Delete the getters; read `settings`. If the getters exist because `chunking.py` must
   be importable without `Settings` (a real constraint in scripts), then make them thin wrappers
   *over* `settings` rather than parallel readers of `os.environ`.
6. **Panel line.**
   > "Config hygiene is one of the honest gaps: `chunking.py:288-305` reads `EMBEDDING_MODEL` and
   > `EMBEDDING_DIM` straight from the environment while `settings.py:30-31` already owns them. They
   > agree today because the defaults were copied. I'd make the getters delegate to `settings`,
   > because a divergence there means vectors written at one width and queried at another."

## 1.14 Level 1 checklist

Answer these out loud before moving to Part 2. Each is a real panel opener.

| Question | The `file:line` you should reach for |
|---|---|
| Where is the configuration surface of this system? | `app/settings.py:23-156` |
| Show me a number whose *reason* is documented. | `settings.py:32-38` (batch/rpm), `:70-72` (body limit) |
| Show me a magic number you'd fix. | `guardrails.py:180` (`0.15`) |
| Show me a pure function and say why it matters. | `hybrid_search.py:126` / `query_analysis.py:282` |
| Show me how you test something that depends on time. | `cache_scheduler.py:95` (`now=None`) |
| Show me a bug class you know how to spot. | `hybrid_search.py:150` vs `:151` |
| Where is your shared mutable state? | `rerank.py:25` (`_LOCAL_RERANKER`) |

---

# Part 2 — Objects, classes, interfaces, composition

Level 1 was about single values and single steps. Level 2 is about **grouping** — putting related
data together, and letting two different things be used the same way.

A note before starting: this codebase has **no abstract base classes and no `abstractmethod`
anywhere** (verified: zero occurrences in `backend/app/`). Every interface is a `typing.Protocol`,
i.e. structural typing. That is a real design position, not an omission, and `18.2.14` argues it.

## 2.1 An object is data with a name

1. **Analogy.** A prep tray for one order: the ticket, the portion, the plating note, all in one
   tray that moves through the kitchen as a unit. Nobody carries three loose items and hopes they
   stay together.
2. **Plain English.** An object is a bundle of related values under one name, so you pass one thing
   around instead of five, and the compiler or the reader can see what belongs together.
3. **Technical.** A class defines the shape (the blueprint); an instance is one filled-in copy
   (the tray). A class with data and no behaviour is not a design failure — it is a *record*, and
   returning one instead of a tuple means callers use names rather than positions.
4. **In this repo.** `app/generation/result.py:15-21 GenerationResult` [IMPL]:
   ```python
   @dataclass(slots=True)
   class GenerationResult:
       answer: str
       model: str
       token_input: int
       token_output: int
       cost_usd: float
   ```
   Five fields, zero methods. The alternative — returning
   `(answer, model, token_input, token_output, cost)` — is a tuple where `result[2]` means nothing to
   a reader and where swapping the two token counts is invisible. Because it is an object, the audit
   row and the cost calculation both read `.token_input` by name.
5. **Trade-off.** An object is a commitment: adding a required field breaks every constructor call.
   `@dataclass(slots=True)` tightens it further — no arbitrary attributes, so `result.answr = …`
   raises instead of silently creating a new attribute. That is the trade you want for a value
   crossing module boundaries.
6. **Panel line.**
   > "`GenerationResult` is five fields and no methods — deliberately a record. It exists so the
   > audit row and the cost computation read `token_input` by name instead of indexing a tuple."

## 2.2 Data plus derived behaviour

1. **Analogy.** A price tag that can also tell you the price per kilo. It stores one thing and
   *computes* the other, so nobody has to remember the division.
2. **Plain English.** Put the calculation next to the data it depends on, so every caller gets the
   same answer.
3. **Technical.** A `@property` is a computed attribute: called like data, evaluated on access.
   Keeping a derived value as a property rather than a stored field removes the possibility of the
   stored copy going stale.
4. **In this repo.** `app/core/model_router.py:45-61 ModelOption` [IMPL]:
   ```python
   @dataclass(frozen=True, slots=True)
   class ModelOption:
       provider: str
       key_name: str
       model: str
       input_per_mtok: float
       output_per_mtok: float

       @property
       def blended_cost(self) -> float:
           return (self.input_per_mtok * 4.0) + self.output_per_mtok
   ```
   The docstring at `:55-60` is the interesting part — it explains the `4.0`:

   > Answers are short and prompts are long (a chat turn sends several document chunks), so ranking
   > on output price alone would pick the wrong model. Input is weighted heavily to match that shape.

   That is a *domain* judgement encoded as a property, in one place. `resolve()` at `:134` then reads
   `min(available, key=lambda option: option.blended_cost)` — the whole routing rule is one line
   because the weighting lives on the object.
5. **Trade-off.** `frozen=True` makes the object immutable, so a property can never disagree with its
   inputs — but it also means "changing" an option requires constructing a new one. For a catalogue
   of price rows read at request time, immutability is exactly right: nothing should be able to
   rewrite a price in place.
6. **Panel line.**
   > "`ModelOption.blended_cost` is a property, not a stored field, so the input-weighted cost can't
   > go stale — and the weighting rationale lives in its docstring, because a bare `* 4.0` in a
   > sort key is unreadable."

## 2.3 Value objects and domain vocabulary

1. **Analogy.** *"Two covers, no nuts, table nine"* fits on one ticket in kitchen language. You do
   not pass three separate scraps of paper and hope the cook reassembles the order.
2. **Plain English.** A value object names a concept from the problem domain, so code talks in the
   language of the domain instead of raw ints and strings.
3. **Technical.** Value objects are immutable, compared by value, and have no identity. Their real
   payoff is *vocabulary*: once `StructureProfile` exists, "does this document have a navigable
   hierarchy?" becomes a method call instead of a re-derived condition at each call site.
4. **In this repo.** `app/documents/chunk_strategy.py:52-74 StructureProfile` [IMPL]:
   ```python
   @dataclass(frozen=True, slots=True)
   class StructureProfile:
       """What the ingestion agent found in the document."""
       page_count: int
       heading_count: int
       ...
       @property
       def has_navigable_hierarchy(self) -> bool:
           return (
               self.heading_count >= MIN_HEADINGS
               and self.headings_per_page >= MIN_HEADINGS_PER_PAGE
           )
   ```
   And `:77-97 ChunkPlan` carries the *decision* plus the *reason for it*:
   `strategy`, `overlap_ratio`, `reason`, `profile` — with the docstring saying why the reason is a
   field: *"The chosen strategy plus the reason, which is persisted for the reviewer."*
   `as_metadata()` at `:85-97` serialises the whole thing into the JSON stored on the chunk row.

   That is the pattern worth naming out loud: **the object carries the explanation, so the
   explanation survives into the database.** A reviewer six months later can ask why a document was
   chunked one way and get an answer from data, not from a log that has rotated away.
5. **Trade-off.** Two small classes and a property where three local variables would have worked. For
   a decision that is persisted, audited, and read by a human reviewer, the ceremony pays. For a
   value used once inside a function, it would not.
6. **Panel line.**
   > "`ChunkPlan` stores the strategy, the overlap ratio *and* the reason, and `as_metadata()` writes
   > all three onto the chunk row — so 'why was this document chunked this way' is answerable from
   > the database instead of from logs."

## 2.4 Return a decision object, not a bare bool

1. **Analogy.** *"Don't send that out"* is not actionable. *"Don't send that out — no allergen check
   on file"* is. The reason has to travel with the refusal.
2. **Plain English.** When a check can fail for several different reasons, return an object holding
   the outcome *and* the reason, not just `True`/`False`.
3. **Technical.** A boolean return throws away information the caller needs and the auditor needs.
   A small result type keeps them together and makes the set of possible reasons a *type* rather than
   folklore.
4. **In this repo.** `app/chat/evidence_gate.py:43-52 EvidenceDecision` [IMPL] [TEST]:
   ```python
   @dataclass(slots=True, frozen=True)
   class EvidenceDecision:
       """Outcome of an evidence-sufficiency check."""
       sufficient: bool
       reason: NoAnswerReason | None = None

       @property
       def refused(self) -> bool:
           return not self.sufficient
   ```
   Three details, each deliberate:
   - `NoAnswerReason` (`:30-38`) is a `Literal` of seven exact strings —
     `external_current_fact`, `attribute_absent`, `low_evidence_confidence`,
     `missing_numeric_evidence`, `missing_required_document`, `retrieval_unavailable`,
     `provider_unavailable`. The comment at `:29` says where they go: *"Machine-readable no-answer
     reasons persisted to the trace (`agent_trace_log`)"*. A typo'd reason is a type error, not a
     mystery row in an audit table.
   - `refused` is a property whose only job is readability at the call site: `if decision.refused:`
     rather than `if not decision.sufficient:`. Negations read badly under pressure.
   - `frozen=True`, so nothing downstream can rewrite a refusal into an approval.
5. **Trade-off.** More types to keep in step: adding a refusal reason means editing the `Literal`.
   That is the *point* — the edit is visible in review, and any query grouping refusals by reason
   keeps working because the vocabulary is closed.
6. **Panel line.**
   > "The evidence gate returns an `EvidenceDecision`, not a bool, because the *reason* for refusing
   > is what gets persisted to `agent_trace_log` — and the seven reasons are a `Literal` type, so a
   > typo is a type error rather than an unqueryable audit row."

## 2.5 Dataclass vs. Pydantic: validation at a trust boundary

1. **Analogy.** Deliveries at the back door get weighed and inspected. Trays moving between two
   stations inside the kitchen do not — re-inspecting your own work at every step is waste.
2. **Plain English.** Use a plain dataclass for data your own code created; use a validating model
   for data arriving from outside — a request body, a provider's JSON, a database row.
3. **Technical.** `@dataclass` is a code generator: `__init__`, `__repr__`, `__eq__`, no runtime type
   checking. `pydantic.BaseModel` validates and coerces on construction, and costs measurable time
   per instance. The choice is a *trust boundary* question, not a style question.
4. **In this repo.** Both, chosen consistently [IMPL]:

   | Type | Base | Why |
   |---|---|---|
   | `ModelOption` (`core/model_router.py:46`) | `@dataclass(frozen=True, slots=True)` | Constructed only by `CATALOG` literals in the same file. Nothing untrusted reaches it. |
   | `GenerationResult` (`generation/result.py:16`) | `@dataclass(slots=True)` | Built by our own client code from a parsed provider response. |
   | `RetrievalCandidate` (`retrieval/models.py:10-27`) | `pydantic.BaseModel` | Built from **database rows** and passed across the retrieval → rerank → generation → citation chain. 15 fields, 9 of them optional, because different producers fill different subsets. |

   `RetrievalCandidate` is the right call for a second reason: it is the widest contract in the
   system. `vector_rank`, `lexical_rank`, `fused_score`, `rerank_logit`, `rerank_score` are all
   `| None` because a candidate from vector-only search legitimately has no lexical rank. Optionality
   *is* the contract, and Pydantic makes it explicit and validated rather than a convention.
5. **Trade-off** [LIMIT]. Pydantic validation is not free — for a 20-candidate retrieval it is
   negligible against a vector search, so the trade is obviously right here. But note the honest
   smell: a model where 9 of 15 fields are optional is a single type doing duty for four pipeline
   stages. A stricter design would have `VectorCandidate` → `FusedCandidate` → `RerankedCandidate`,
   each with only the fields that stage guarantees. The cost would be conversion code at every hop,
   which is why it was not done — but a panel asking "what's wrong with `RetrievalCandidate`?"
   deserves that answer.
6. **Panel line.**
   > "Pydantic where data crosses a trust boundary — `RetrievalCandidate` comes from database rows —
   > and plain frozen dataclasses for internal values like `ModelOption`. The honest smell is that
   > `RetrievalCandidate` has 11 optional fields because it serves four pipeline stages; stage-specific
   > types would be stricter at the cost of conversion at every hop."

## 2.6 A class with real state

1. **Analogy.** The pass: it holds the orders currently in flight. It is not a blueprint or a record
   — it changes as service proceeds, and that changing is its job.
2. **Plain English.** Some classes exist to hold state that evolves across many steps. Objects with
   methods that mutate their own fields belong here.
3. **Technical.** State is a liability you accept when the work is genuinely stateful. The safety
   condition is that the state's *lifetime and bound* are known: one instance per unit of work,
   bounded growth, not shared across requests.
4. **In this repo.** `app/agents/ingestion_agent.py:426 IngestionAgent` [IMPL] [TEST] is the one
   genuinely stateful class in the backend: a bounded tool-use loop that accumulates
   `PageAssessment` objects across iterations. Two things keep it safe:
   - The loop is **bounded** — `calculate_max_iterations(page_count, hard_ceiling)` at `:79` derives
     the ceiling from the document, and `settings.ingestion_agent_max_iterations_hard_ceiling = 320`
     (`settings.py:27`) caps it regardless. A model that keeps asking for tools cannot loop forever.
   - The instance is **per-document**: created inside the ingestion worker, discarded after. It is
     never a module global (contrast `18.1.12`).
5. **Trade-off.** Stateful and impure, so it is the hardest thing in the repo to test — which is
   exactly why `IngestionModelClient` (`:58-67`) is a `Protocol` with a deterministic implementation.
   The state stays; the *provider* is injected.
6. **Panel line.**
   > "`IngestionAgent` is the one class with real mutable state, and it's fenced two ways: iterations
   > are bounded by page count under a hard ceiling from settings, and the instance is per-document,
   > never shared."

## 2.7 Encapsulation, and where we break it

1. **Analogy.** The staff-only prep area. There is no lock on the door — the sign is a convention. It
   works right up until someone starts using your prep bench as a thoroughfare, and then your bench
   is part of everyone's workflow whether you like it or not.
2. **Plain English.** Encapsulation means an object keeps its internals to itself and exposes only
   what callers need. Python has no `private` keyword; a leading underscore is a promise.
3. **Technical.** The value of a private name is *freedom to change it*. Once an underscore-prefixed
   name is imported elsewhere, it is public API with a misleading name — the worst of both worlds,
   because refactoring it breaks callers who were never supposed to exist.
4. **In this repo — the convention holds broadly.** `_score_sentence`, `_redact`, `_local_rerank`,
   `_normalize`, `_classify_intent`, `_next_id`, `_record` are all module- or class-private helpers
   used only where they are defined [IMPL].
5. **Where we break it** [LIMIT]. `_gemini_post_with_retry` is defined in
   `app/documents/chunking.py:819` and imported **across three module boundaries**:
   - `app/generation/gemini_client.py:101`
   - `app/agents/judge_agent.py:102`
   - `app/agents/ingestion_agent.py:224`

   That underscore now protects nothing. The retry-and-backoff logic is genuinely the most valuable
   function in the repo (see `18.5.5`), so three modules wanting it is *correct* — the mistake is
   that its home is a chunking module and its name says "don't touch me". The fix is a rename and a
   move: `app/providers/gemini_http.py::post_with_retry`, public, tested on its own. That the
   embedding path, the generation path, the judge and the ingestion planner all reach into
   `chunking.py` is also a hint that the retry policy deserves to be a named shared component rather
   than a helper that happened to be written first in the ingestion path.
6. **Panel line.**
   > "The underscore convention mostly holds, but `_gemini_post_with_retry` in `chunking.py:819` is
   > imported by three other modules — so it's public API wearing a private name. I'd promote it to
   > `providers/gemini_http.py::post_with_retry`, because the retry policy is shared infrastructure,
   > not a chunking detail."

## 2.8 Inheritance: overriding attributes only

1. **Analogy.** Every stove in the chain is the same stove. The London kitchen's differs only in
   being wired for 240 volts. You do not redesign the stove; you change the one thing that differs.
2. **Plain English.** A subclass reuses everything from its parent and changes only what is
   different. Sometimes that is one or two values and no code at all.
3. **Technical.** Attribute lookup walks the MRO (method resolution order), so a subclass attribute
   shadows the parent's. If the parent's behaviour is written *in terms of* those attributes, a
   data-only subclass changes behaviour without overriding a single method.
4. **In this repo.** `app/core/errors.py:11-30` [IMPL] — the cleanest inheritance in the codebase:
   ```python
   class AppError(Exception):
       """Base application error rendered through the standard envelope."""
       status_code = 500
       code = "INTERNAL_ERROR"
       def __init__(self, message, details=None): ...

   class ValidationError(AppError):
       status_code = 422
       code = "VALIDATION_ERROR"

   class UnauthorizedError(AppError):
       status_code = 401
       code = "UNAUTHORIZED"
   ```
   Two class attributes each. No methods. And yet `app_error_handler` at `:42-56` renders any of them
   into the same JSON envelope, reading `exc.status_code` and `exc.code` off whatever instance
   arrives. Adding a `ConflictError(AppError)` with `status_code = 409` requires **zero** changes to
   the handler — which is Open/Closed (`18.3.2`) achieved by inheritance rather than by a registry.
5. **Trade-off.** This works because the hierarchy is one level deep and the parent is small. The
   failure mode of attribute-only inheritance is depth: five levels of subclass each overriding a
   different attribute, and no single file tells you what an instance will do. One level, three
   siblings, is where this pattern is strongest.
6. **Panel line.**
   > "`errors.py` is my clearest inheritance example: each subclass overrides only `status_code` and
   > `code`, and the single exception handler at `:42` renders all of them — so a new error type is
   > a three-line class and no handler change."

## 2.9 Inheritance: overriding `__init__` and calling `super()`

1. **Analogy.** The delivery-van stove needs everything the standard stove has, *plus* a gas-bottle
   gauge. You install the standard stove first, then add the gauge — you do not rebuild it from
   scratch and forget the thermostat.
2. **Plain English.** When a subclass needs extra data, it takes extra constructor arguments, hands
   the shared ones to the parent, and stores its own.
3. **Technical.** `super().__init__(...)` invokes the next `__init__` in the MRO. Omitting it is the
   classic subclass bug: the parent's fields are never set, and the object is half-built in a way
   that only fails later.
4. **In this repo.** `app/core/errors.py:33-39` [IMPL]:
   ```python
   class RateLimitExceededError(AppError):
       status_code = 429
       code = "RATE_LIMIT_EXCEEDED"

       def __init__(self, message: str, retry_after: int, details=None) -> None:
           super().__init__(message, details)
           self.retry_after = retry_after
   ```
   `retry_after` exists because HTTP 429 has a header no other error needs, and the payoff is at
   `:44-45`:
   ```python
   if isinstance(exc, RateLimitExceededError):
       headers["Retry-After"] = str(exc.retry_after)
   ```
   The extra state on the subclass is what lets one handler emit a correct `Retry-After` for one
   error type and no header for the rest.
5. **Trade-off.** The subclass's signature now differs from its parent's — a genuine (if minor)
   Liskov wrinkle: code that constructs `AppError(msg)` generically cannot construct this one.
   Acceptable because nothing constructs these polymorphically; they are raised by name.
6. **Panel line.**
   > "`RateLimitExceededError` is the one error that overrides `__init__` — it needs `retry_after`
   > for the HTTP header — and it calls `super().__init__` first so the base message and details are
   > still set."

## 2.10 Polymorphism, and the `isinstance` escape hatch

1. **Analogy.** *"Plate it."* Say it to the pastry cook and the grill cook and both do the right
   thing. You do not need to know which one is listening.
2. **Plain English.** Polymorphism means one call site works correctly for several different types,
   because each type knows how to behave.
3. **Technical.** Subtype polymorphism: the caller depends on the supertype's contract; dispatch
   happens at runtime. The tell for *good* polymorphism is the absence of type tests at the call
   site. Every `isinstance` in a dispatch position is polymorphism you did not manage to express in
   the type.
4. **In this repo.** `app/core/errors.py:42-56 app_error_handler` [IMPL]:
   ```python
   async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
       headers: dict[str, str] = {}
       if isinstance(exc, RateLimitExceededError):        # :44 — the escape hatch
           headers["Retry-After"] = str(exc.retry_after)
       return JSONResponse(
           status_code=exc.status_code,                    # polymorphic
           headers=headers,
           content={"error": {"code": exc.code, "message": exc.message, "details": exc.details}},
       )
   ```
   Registered once at `app/main.py:34` (`app.add_exception_handler(AppError, app_error_handler)`), it
   handles all three error types. Lines `:47-53` are genuinely polymorphic — they never ask what the
   exception is.

   **And line `:44` is the honest exception.** It is a type test in a dispatch position, and the
   textbook fix is to push the behaviour into the type: give `AppError` a
   `def response_headers(self) -> dict[str, str]: return {}` and have `RateLimitExceededError`
   override it to return `{"Retry-After": str(self.retry_after)}`. The handler then becomes
   `headers=exc.response_headers()` and never mentions a subclass. **Worth arguing both ways in a
   panel**: with exactly one special case, `isinstance` is three lines and obvious, whereas the
   virtual method adds an abstraction to serve one caller. The rule of thumb is that the second
   `isinstance` branch is when you refactor — the first can be honest pragmatism.
5. **Trade-off.** `isinstance` checks are also how you *lose* polymorphism gradually: each one is
   cheap, and the fifth one has quietly rebuilt a type switch you cannot extend without editing.
6. **Panel line.**
   > "The exception handler is polymorphic in `status_code`, `code` and `message` — it never asks
   > what error it got — with one deliberate `isinstance` at `:44` for the `Retry-After` header. If a
   > second header case appeared I'd move it to a `response_headers()` method on the base class."

## 2.11 Inheriting to plug into a framework

1. **Analogy.** The chain's supplier only accepts orders on their own form. You do not argue about
   the form; you fill it in, and your ordering process becomes theirs.
2. **Plain English.** Sometimes you inherit not for reuse but because a framework requires a
   particular shape — implement its method, and it calls you at the right time.
3. **Technical.** The Template Method pattern: the base class owns the algorithm and calls your
   override at a fixed point. `BaseHTTPMiddleware` owns the request/response plumbing and calls your
   `dispatch(request, call_next)`.
4. **In this repo.** Two middlewares by inheritance [IMPL]:
   - `app/security/guardrails.py:227-252 UnhandledErrorMiddleware(BaseHTTPMiddleware)` — wraps
     `call_next` in `try/except Exception`, logs, and returns a JSON 500 in the standard envelope.
     Its docstring `:228-236` is the best comment in the repo and is worth quoting almost verbatim in
     a panel: Starlette's `ServerErrorMiddleware` sits *outside* `CORSMiddleware`, so an exception
     that escapes the route is rendered into a bare 500 that never passes back through CORS; the
     browser then reports *"No 'Access-Control-Allow-Origin' header"* and whoever is debugging goes
     hunting a CORS misconfiguration **that does not exist**. Catching it *inside* CORS means the
     error response carries CORS headers and the browser shows the real failure.
   - `app/security/guardrails.py:255-260 SecurityHeadersMiddleware(BaseHTTPMiddleware)` — six lines,
     sets `X-Content-Type-Options: nosniff` and `X-Frame-Options: DENY`.

   The ordering is enforced and explained at `app/main.py:36-49`: *"Middleware added first is
   innermost"*, with a five-line comment repeating the CORS reasoning at the wiring site.
5. **Trade-off.** Framework inheritance couples you to that framework's internals — `dispatch`'s
   signature is Starlette's, and `# type: ignore[no-untyped-def]` at `:238` is the visible cost of
   its untyped `call_next`. Fine for middleware; a reason not to inherit from framework classes in
   your *domain* layer.
6. **Panel line.**
   > "Two middlewares inherit from `BaseHTTPMiddleware` to plug into Starlette's request cycle. The
   > interesting one is `UnhandledErrorMiddleware`: it exists so a 500 is rendered *inside* CORS,
   > because otherwise the browser reports a phantom CORS error and hides the real exception."

## 2.12 Same job, two mechanisms

This is the section that turns Part 2 from vocabulary into judgement.

1. **Analogy.** Two inspectors. One reads the finished dish as it leaves the pass — the standard
   form is enough. The other has to check ingredients *as they come off the truck*, before anything
   is unpacked, so the standard form does not fit and they work from the loading bay.
2. **Plain English.** Three middlewares do the same category of job. Two inherit from the framework's
   base class. The third cannot, and understanding *why* is more valuable than the pattern itself.
3. **Technical.** `BaseHTTPMiddleware` gives you a `Request` object — which means the body has been
   assembled. Raw ASGI middleware implements `async def __call__(self, scope, receive, send)` and
   sits *below* that abstraction, where the receive channel is still a stream of messages you can
   intercept, inspect and replay.
4. **In this repo.** `app/security/guardrails.py:62-97 InputValidationMiddleware` [IMPL] inherits
   from **nothing**:
   ```python
   class InputValidationMiddleware:
       def __init__(self, app: ASGIApp) -> None:
           self.app = app

       async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
           if scope["type"] != "http":
               await self.app(scope, receive, send)
               return
           ...
           while more_body:
               message = await receive()
               messages.append(message)          # :78 — keep every message
               ...
           if len(body) > settings.request_body_size_limit_bytes:
               ...
           replay = _replay_receive(messages)    # :95 — hand the stream back
           await self.app(scope, replay, send)
   ```
   It must drain the receive stream to measure the body, and having drained it, the downstream app
   would find nothing left — so it records every message and replays them. That is only possible at
   the ASGI level. Two further details worth noticing: `:69-71` passes non-HTTP scopes (WebSocket,
   lifespan) straight through untouched, and `:91-92` skips the null-byte check for
   `multipart/` content types, because a PDF upload legitimately contains `\x00` bytes.
5. **Trade-off** [LIMIT]. The cost is stated plainly: this middleware **buffers the entire request
   body in memory** to measure it. With `request_body_size_limit_bytes = 72 MB` and concurrent
   uploads, that is a real memory bound, and it is the reason the limit and the PDF size cap are
   coupled (`18.1.2`). A streaming check that aborts as soon as the running total exceeds the cap
   would be strictly better and is the `[PROD]` improvement.
6. **Panel line.**
   > "Three middlewares, two mechanisms. Two use Starlette's `BaseHTTPMiddleware`; the input
   > validator is raw ASGI, because it has to drain and *replay* the receive stream to measure the
   > body — which `BaseHTTPMiddleware` can't do. The honest cost is that it buffers the whole body in
   > memory."

## 2.13 Inheritance for reuse is not "is-a"

1. **Analogy.** A shared prep counter is not a chef. Bolting a knife rack to it does not make it one.
   If your job description says "must be able to plate a dish", the counter cannot take your shift.
2. **Plain English.** Inheriting to share code is not the same as being a kind of the parent. If the
   parent cannot do what the interface demands, then the parent is a helper, not a type.
3. **Technical.** Two distinct relationships get spelled the same way in Python. *Subtyping* says
   "anywhere a `Base` works, a `Derived` works". *Implementation reuse* says "`Derived` borrows
   `Base`'s code". Conflating them is the classic inheritance mistake.
4. **In this repo.** `app/agents/ingestion_agent.py:175-210 _HostedIngestionClient` [IMPL] holds the
   shared machinery for hosted ingestion planners: `_emitted` (tool-use id → name/args/signature),
   `_next_id()`, `_record()`. Its docstring `:176-184` explains why the bookkeeping exists — the
   bounded loop stores history in an Anthropic-style shape and never records the assistant's own
   tool-call turn, so each provider client must reconstruct the model turn from ids it previously
   emitted, and Gemini's `signature`/`native_id` must be echoed back verbatim.

   **But `_HostedIngestionClient` has no `next_tool_uses` method.** The `IngestionModelClient`
   Protocol (`:58-67`) requires exactly that one method. So the base class does **not** satisfy the
   protocol; only `GeminiIngestionClient` (`:213`) and `OpenAIIngestionClient` (`:302`) do. The
   underscore prefix is the author saying so: it is a private mixin, never a substitutable type.
   That is honest — and it is also the tell that this is reuse, not subtyping.
5. **Trade-off.** The alternative is composition: give each provider client a `_ToolUseLedger`
   collaborator instead of a parent. That removes the "abstract base that isn't abstract" ambiguity
   entirely, at the cost of one more object and `self._ledger.record(...)` instead of
   `self._record(...)`. In a language with real abstract classes you would declare
   `next_tool_uses` abstract on the base and get a compile-time error; with `Protocol` you get
   nothing until a type checker runs, so the underscore is carrying the whole warning.
6. **Panel line.**
   > "`_HostedIngestionClient` is shared implementation, not a type — it deliberately has no
   > `next_tool_uses`, so it doesn't satisfy `IngestionModelClient`; only the Gemini and OpenAI
   > subclasses do. If I were tightening it I'd make the ledger a collaborator instead of a parent,
   > because that removes the ambiguity structurally."

## 2.14 Interfaces via structural typing

1. **Analogy.** The standard plug socket. Any appliance whose plug fits, works. The socket does not
   check the brand, and no appliance has to register with the socket first.
2. **Plain English.** A `Protocol` says "anything with these methods will do". Classes do not declare
   that they implement it — they just have the right shape.
3. **Technical.** Structural (duck) typing vs. nominal typing. Nominal — Java interfaces, ABCs —
   requires an explicit declaration and gives you an error at definition time. Structural checks
   shape only, so it works with third-party classes you cannot modify and with test fakes that have
   no dependency on your abstractions at all. The trade: nothing tells you at runtime that a class
   *meant* to implement the protocol and got a signature wrong.
4. **In this repo — all six protocols, with every implementer** [IMPL]:

   | Protocol | Defined at | Method(s) | Implementers |
   |---|---|---|---|
   | `GenerationClient` | `generation/result.py:24-29` | `generate`, `summarize` | `AnthropicGenerationClient` (`anthropic_client.py:42`), `GeminiGenerationClient`, `OpenAIGenerationClient`, `DeterministicGenerationClient` (`generation/client.py`), plus four test doubles across four test modules (see Hunt 1 in `18.7.2`) |
   | `EmbeddingClient` | `documents/chunking.py:29-33` | `embed_texts` | `HostedEmbeddingClient`, `GeminiEmbeddingClient`, `DeterministicEmbeddingClient` (all `chunking.py`), `StaticEmbeddingClient` (`test_chat.py:37`), `CountingEmbeddingClient` (`test_embedding_reuse.py:30`) |
   | `Reranker` | `retrieval/rerank.py:16-20` | `predict` | `sentence_transformers.CrossEncoder` — a **third-party class that has never heard of this protocol** — plus `FakeReranker` (`test_rerank.py:12`) |
   | `JudgeModelClient` | `agents/judge_agent.py:16-18` | `score` | `AnthropicJudgeModelClient`, `GeminiJudgeModelClient`, `OpenAIJudgeModelClient`, `DeterministicJudgeModelClient` |
   | `ExpansionModelClient` | `retrieval/expand_query.py:18-22` | `expand` | hosted expansion client + test fakes |
   | `IngestionModelClient` | `agents/ingestion_agent.py:58-67` | `next_tool_uses` | `AnthropicMessagesClient` (`:111`), `GeminiIngestionClient` (`:213`), `OpenAIIngestionClient` (`:302`) |

   **`Reranker` is the argument for structural typing in one row.** `CrossEncoder` is somebody else's
   class from PyPI. It cannot inherit from our ABC, and we are not going to wrap it. Because
   `Reranker` is a `Protocol` that says "has `predict(pairs) -> Sequence[float]`", `CrossEncoder`
   satisfies it as-is, and so does a seven-line `FakeReranker`. Nominal typing would have forced an
   adapter class in the middle for no benefit.
5. **Trade-off** [LIMIT]. **Zero `ABC` and zero `abstractmethod` in the whole backend** is a
   deliberate, uniform position — and the cost is real: nothing fails at import time if an
   implementer's signature drifts, and CI does not run a type checker (`18.1.5`), so protocol
   conformance is enforced only by tests actually exercising each client. `18.3.3` shows two places
   where a signature matched and the *contract* did not.
6. **Panel line.**
   > "All six interfaces are `typing.Protocol` — structural typing, no ABCs anywhere in the backend.
   > `Reranker` is the clearest justification: `sentence_transformers.CrossEncoder` satisfies it
   > without knowing it exists, and so does a seven-line test fake. The cost is that conformance
   > isn't checked at import time, and CI doesn't run mypy."

## 2.15 Interfaces without classes

1. **Analogy.** *"Anyone who can whisk."* You do not need a job title, a badge, or an interview —
   you need one capability.
2. **Plain English.** If a collaborator only needs to do one thing, its interface can be a function
   type instead of a class.
3. **Technical.** A `Callable[...]` type alias is the minimal interface: one operation, no naming
   ceremony, and any function, lambda, bound method or callable object satisfies it. This is
   Interface Segregation (`18.3.4`) taken to its limit.
4. **In this repo.** [IMPL]
   - `app/agents/retrieval_agent.py:25-28` — four aliases, one per collaborator:
     ```python
     HybridSearchFn   = Callable[..., Awaitable[HybridSearchResult]]
     RerankFn         = Callable[..., Awaitable[RerankResult]]
     ExpandQueryFn    = Callable[..., Awaitable[QueryExpansionResult]]
     FetchPageImageFn = Callable[..., Awaitable[PageImageResult | None]]
     ```
   - `app/cache/service.py:31` — `FullPipelineFn = Callable[[], Awaitable[GeneratedAnswer]]`. The
     cache layer's contract with the rest of the system is *"give me a zero-argument thing that
     produces an answer if I need one"*. `answer_with_cache` (`:34`) never learns what generation is.
   - `app/retrieval/rerank.py:22` — `HostedRerankFn = Callable[[str, list[RetrievalCandidate], int], RerankResult]`.

   `FullPipelineFn` is the strongest of these: a closure carrying all the retrieval and generation
   state, handed to the cache as a *thunk*. It is why the cache module imports nothing from the
   generation module.
5. **Trade-off.** `Callable[..., Awaitable[X]]` with a literal `...` checks the return type and
   **nothing about the arguments**. That is a deliberate loosening — the retrieval agent's
   collaborators are called with keyword arguments that vary — but it means a wrong call signature
   surfaces at runtime, not in review. A named `Protocol` with a typed `__call__` would be stricter.
6. **Panel line.**
   > "Not every interface needs a class. The cache layer's contract is
   > `FullPipelineFn = Callable[[], Awaitable[GeneratedAnswer]]` — a thunk — which is why the cache
   > module imports nothing from generation. The trade is that `Callable[..., ...]` doesn't check
   > argument types."

## 2.16 Composition over inheritance

1. **Analogy.** A prep station *has* a mixer, an oven and a scale. It is not a kind of mixer. Swap
   the mixer for a better one and the station is unchanged.
2. **Plain English.** Prefer holding a collaborator to inheriting from it. "Has-a" is easier to
   change than "is-a", because you can swap a field and cannot swap a parent.
3. **Technical.** Inheritance is compile-time and total: you get the parent's whole interface,
   including parts you did not want, and you are coupled to its internals. Composition is
   runtime and selective — and it composes: an object can hold four collaborators, but has one
   parent.
4. **In this repo.** [IMPL]
   - `app/agents/retrieval_agent.py:34-44 RetrievalAgent.__init__` — the flagship:
     ```python
     def __init__(
         self,
         hybrid_search_fn: HybridSearchFn = hybrid_search,
         rerank_fn: RerankFn = rerank,
         expand_query_fn: ExpandQueryFn = expand_query,
         fetch_page_image_fn: FetchPageImageFn = fetch_page_image,
     ) -> None:
     ```
     Four collaborators, each defaulting to the real implementation. Production writes
     `RetrievalAgent()`; a test replaces one of the four and leaves the rest real. Notice this is
     *not* "inject everything" dogma — the defaults mean the common path has no wiring at all. That
     is the pattern worth defending: **injectable, with production defaults.**
   - `app/generation/anthropic_client.py:42-46 AnthropicGenerationClient` **wraps** the SDK rather
     than extending it: `self._client = client or anthropic.AsyncAnthropic(api_key=api_key)`. One
     line that is simultaneously composition (`has-a` SDK client), an injection seam (`client=` for
     tests), and insulation — an SDK breaking change touches this one file.
5. **Trade-off.** Composition means delegation boilerplate: `self._hybrid_search(...)` rather than
   `self.search(...)` inherited for free. For four collaborators that is four lines. And the
   `Callable[..., ...]` looseness from `18.2.15` applies.
6. **Panel line.**
   > "`RetrievalAgent` takes its four collaborators as constructor parameters that default to the
   > real implementations — production writes `RetrievalAgent()`, a test swaps one. And the Anthropic
   > client *wraps* the SDK rather than extending it, so an SDK change lands in one file."

## 2.17 Decorators as composition

1. **Analogy.** A clipboard at the pass logging every plate's time. It does not change the recipes;
   it wraps the handover.
2. **Plain English.** A decorator wraps a function to add behaviour around it — timing, logging,
   tracing — without editing the function.
3. **Technical.** A higher-order function returning a replacement callable. `functools.wraps`
   preserves the wrapped function's name and metadata, which matters when the wrapper *reads* that
   name. Decorators are function-level composition, and they stack bottom-up.
4. **In this repo.** Two decorators, stacked [IMPL]:
   - `app/agents/tracing.py:22-59 traced(agent_name)` — pops its own `trace_*` kwargs (`:29-33`) so
     the wrapped function never sees them, times the call with `time.monotonic()` (`:34`), and writes
     a trace row **in a `finally` block** (`:44`) so failures are recorded too. It uses
     `fn.__name__` as the `tool_name` (`:49`) — which is exactly why `@functools.wraps` at `:27` is
     load-bearing rather than decoration: without it, every trace row would say `wrapper`.
   - `app/chainlit_steps.py:16-32 chainlit_step(name, type)` — makes the same function render as a
     step in the Chainlit UI *when there is a Chainlit context*, and returns
     `await fn(*args, **kwargs)` untouched when there is not (`:26-27`). The backend therefore has
     zero hard dependency on Chainlit; the import is inside the `try`.
   - Stacked at `app/retrieval/rerank.py:28-29`:
     ```python
     @chainlit_step("rerank", "tool")
     @traced(agent_name="retrieval_agent")
     async def rerank(...)
     ```
     Order matters: `traced` is applied first (innermost, so it measures only `rerank`), and
     `chainlit_step` wraps the traced version. `AnthropicGenerationClient.generate` carries
     `@chainlit_step("generation", "llm")` at `anthropic_client.py:48`.
5. **Trade-off** [LIMIT]. Decorators make the signature lie. `rerank`'s declaration says nothing
   about `trace_db`, `trace_session_id` or `trace_input`, yet callers pass them and `traced` pops
   them off `**kwargs`. A reader of `rerank` alone cannot know those kwargs exist; a typo in
   `trace_db=` is silently forwarded to `rerank` and raises a confusing `TypeError`. That is a real
   cost, accepted because the alternative is threading a tracing parameter through every tool
   signature by hand.
6. **Panel line.**
   > "Tracing is a decorator, so no tool has tracing code in it — `@traced` pops its own kwargs and
   > writes the trace row in a `finally`, so failed calls are recorded too. The honest cost is that
   > the decorated signature doesn't mention the `trace_*` kwargs callers actually pass."

## 2.18 Enums vs. magic strings

1. **Analogy.** A printed ticket with tick-boxes beats a hand-written note. `"medium rare"`,
   `"med rare"` and `"mid-rare"` are three different notes and one intention.
2. **Plain English.** When a value can only be one of a fixed set, make that set a type. Then a typo
   fails immediately instead of quietly not matching.
3. **Technical.** An `Enum` gives a closed set, identity comparison (`is`), and a name to import.
   `typing.Literal` gives the closed set to a type checker without a runtime class — lighter, but no
   `.value` and no import-time guarantee.
4. **In this repo — three tiers, honestly ranked** [IMPL]:

   **Tier 1 — real enums.**
   - `Task` (`core/model_router.py:35-42`) — `CHAT` / `FAST`, subclassing `str, Enum` so it
     serialises as a plain string while comparing by identity. `resolve(Task.CHAT)` cannot be called
     with `"caht"`.
   - `QueryIntent` (`retrieval/query_analysis.py:31-42`) — nine members
     (`SINGLE_FACT`, `NUMERIC_FACT`, `MULTI_DOCUMENT_COMPARISON`, `ALL_DOCUMENTS`,
     `TABLE_OR_FIGURE`, `DOCUMENT_INVENTORY`, `OUT_OF_SCOPE_CURRENT_FACT`,
     `ENTITY_PRESENT_ATTRIBUTE_ABSENT`, `UNKNOWN`). This is the enum that most repays existing:
     the intent drives branching in the evidence gate and the retrieval agent, and `UNKNOWN` as an
     explicit member means "unclassified" is a stated outcome rather than a `None` everyone forgets
     to handle.
   - `ChunkStrategy` (`documents/chunk_strategy.py:36-38`) — `STRUCTURE_AWARE` / `FIXED_SIZE`, and
     note `ChunkPlan.as_metadata()` writes
     `self.strategy.value`, so the enum crosses into the database as its string.

   **Tier 2 — `Literal`.** `NoAnswerReason` (`chat/evidence_gate.py:30-38`) is a `Literal` of seven
   strings. Closed set, checked statically, no class. Defensible: these values are only ever written
   to an audit column, never branched on.

   **Tier 3 — bare strings** [LIMIT]. Several closed sets are *not* typed:

   | Closed set | Values | Compared as strings in |
   |---|---|---|
   | `cache_status` | `exact_hit`, `semantic_hit`, `miss` | `cache/exact.py:60`, `cache/service.py`, `api/v1/chat.py` |
   | document `status` | `processing`, `indexed`, `failed` | `documents/routes.py:101`, `documents/worker.py`, `retrieval` filters |
   | provider names | `gemini`, `openai`, `anthropic`, `voyage` | `model_router.py` `CATALOG` rows, `generation/client.py:57,61`, `chunking.py:346`, `ingestion_agent.py:416-421` |
   | message roles | `user`, `assistant`, `system_summary` | `chat/conversation.py:42,44` |

   `document status` is the one to name in a panel: `("indexed", "processing")` at
   `documents/routes.py:101` is a tuple of literals deciding whether a duplicate upload is returned
   or deleted-and-retried. A `DocumentStatus` enum would make that a typed comparison — and the same
   strings appear in the worker and in retrieval filters, so a typo in one place is a silent
   behavioural difference between two modules. Provider names are the second: they are the keys the
   four if/elif dispatchers in `18.3.2` switch on.
5. **Trade-off.** Enums cost an import and a conversion at every boundary — `.value` on the way to
   the database, a lookup on the way back — and Postgres has no idea your string was an enum. That
   is the honest reason bare strings persist for values that only ever round-trip through SQL.
6. **Panel line.**
   > "Where a value drives branching it's an enum — `Task`, `QueryIntent`, `ChunkStrategy` — and
   > `NoAnswerReason` is a `Literal` because it's only ever written to the trace. The gap I'd close
   > is document `status`: `('indexed', 'processing')` at `documents/routes.py:101` decides whether a duplicate
   > upload is returned or deleted, and those same strings are compared in the worker and in
   > retrieval filters."

## 2.19 Level 2 checklist

| Question | The `file:line` you should reach for |
|---|---|
| Show me an interface and everything that implements it. | `generation/result.py:24-29`, then the table in `18.2.14` |
| Why `Protocol` and not `ABC`? | Zero ABCs in the backend; `CrossEncoder` satisfies `Reranker` without knowing it exists |
| Show me inheritance you're proud of. | `core/errors.py:11-39` |
| Show me inheritance you'd change. | `_HostedIngestionClient` (`ingestion_agent.py:175`) — reuse masquerading as a type |
| Show me composition. | `retrieval_agent.py:34-44` (four injected collaborators) |
| Where do you break encapsulation? | `_gemini_post_with_retry`, imported by three modules |
| Show me polymorphism in your own code. | `core/errors.py:42-56`, and defend the `isinstance` at `:44` |
| Where would you add an enum? | Document `status` (`documents/routes.py:101`) |

---

# Part 3 — SOLID

## 3.0 Where SOLID came from

Five design principles collected by Robert C. Martin in *Design Principles and Design Patterns*
(2000); the acronym is Michael Feathers'. They were written for class-based OOP, which is why they
read as dated if you only ever meet the Java-flavoured version — but each one restates cleanly at
module, service and system level, which is what `18.3.6` does.

**The kitchen frame.** The five rules are what stop a kitchen becoming chaos as it grows from one
cook to forty. One job per station. Add a station rather than rewiring the kitchen. A stand-in must
be able to take the shift. Don't make the pastry cook learn the grill. And nobody hard-wires
themselves to one supplier.

**How to use Part 3 in a panel.** For each principle, know four things: the one-sentence definition,
the clean specimen, the strained specimen, and the fix. The strained specimen is the valuable half.
"We follow SOLID" is a slogan; "we violate OCP in exactly four dispatchers and here's the registry
that fixes it" is engineering.

## 3.1 S — Single Responsibility

1. **Analogy.** One station, one job. The grill does not also take phone orders — not because it
   couldn't, but because when service gets busy, the station that does two things fails at both, and
   nobody can tell which job broke.
2. **Plain English.** A unit of code should do one thing, so there is only ever one kind of reason to
   change it.
3. **Technical.** Martin's original: *"A class should have only one reason to change."* His later,
   sharper restatement: *"Gather together the things that change for the same reason; separate those
   that change for different reasons"* — SRP is about **axes of change and who requests them**, not
   about line count. A 300-line class with one reason to change is fine; a 30-line function that
   changes when either the product manager or the DBA asks is not.
4. **Clean specimens in this repo.** [IMPL]
   - `app/scheduling/singleton.py` — the whole file is 68 lines and does one thing: run a coroutine
     only if this process wins a Postgres advisory lock. One reason to change: the leader-election
     mechanism.
   - `app/retrieval/query_analysis.py:10-20` — the best SRP artefact in the repo, because the
     docstring **reasons out loud** about the split:

     > Pure, typed, and deterministic. No database access, no hosted-model calls…
     >
     > Resolving a detected alias (`"document_1"`, `"chevron"`) to a concrete document id needs the
     > corpus, so it lives in `resolve_document_ids`, kept separate from the pure classifier.

     Two responsibilities — classify the query (pure, `:282`) and look aliases up in the corpus
     (needs a database, `:312`) — separated *because they change for different reasons and have
     different dependencies*. That is SRP derived from first principles rather than applied as a
     rule.
   - `app/core/cost.py:13 compute_cost` — pricing arithmetic and nothing else.
5. **Where we strain it, badly** [LIMIT]. `app/api/v1/chat.py:113-373 chat()` is **~260 lines with
   roughly twenty responsibilities**: idempotency claim, duplicate-poll dispatch, rate limiting,
   input validation, session resolution, turn sequencing, conversation-context loading, query
   analysis, required-document resolution, pre-retrieval evidence gate, cache lookup, retrieval,
   post-retrieval gate, generation, grounding filters, citation presentation, cache write, audit
   write, trace write, and response assembly. It also commits at **four** points in its own body
   (`:130, 145, 157, 363`), and each of the three `_finalize_*` early-exit helpers commits as well
   (`:628, 666, 724`) — **seven commit points across the request path**, which means transaction
   boundaries are a property of a 260-line function rather than of a design.

   `app/documents/routes.py:38-141 upload_document` is the same shape and *documents its own
   violation*: its comments are literally numbered `# 1.` through `# 8.` (`:53, 58, 67, 75, 91, 94,
   114, 122`) — read file bytes, validate size, validate MIME by header bytes, validate page count,
   compute SHA-256, dedup check, store bytes, persist metadata. When a function needs numbered
   comments to be navigable, the numbers are the responsibilities.

   **The fix, concretely.** `chat()` already has the extraction targets sitting next to it as
   private helpers — `_lookup_cache` (`:449`), `_ensure_session` (`:460`), `_next_turn_seq` (`:471`),
   `_claim_audit_row` (`:482`), `_wait_for_duplicate` (`:515`), `_finalize_cached_hit` (`:599`),
   `_finalize_no_retrieval` (`:640`), `_finalize_no_answer` (`:678`). The refactor is not
   speculative: continue that existing pattern until `chat()` is a ~40-line orchestrator reading as
   *claim → gate → cache → retrieve → gate → generate → present → persist*, with each stage owning
   its own commit. Note the direction of travel is already right — those eight helpers are
   extractions somebody already did — which is the honest thing to say about it.
6. **Panel line.**
   > "`query_analysis.py` is my clean specimen: the pure classifier and the database-backed alias
   > lookup are separate functions, and the docstring says why. `chat()` at `chat.py:113` is my
   > violation — 260 lines, about twenty responsibilities, seven commit points across the path. The refactor path
   > already exists, since eight stages have been extracted as helpers; I'd keep going until `chat()`
   > is a 40-line orchestrator."

## 3.2 O — Open/Closed

1. **Analogy.** Adding a dessert station should mean wheeling in a station, not rewiring the kitchen.
   If a new station means the head chef edits four separate rotas, the kitchen is not extensible —
   it just has a lot of rotas.
2. **Plain English.** You should be able to add new behaviour by adding code, not by editing code
   that already works.
3. **Technical.** Martin: *"A module should be open for extension but closed for modification."*
   Mechanically: extension points via polymorphism or data, so the extension is a new row / new
   class, and no existing branch is touched. The test is not "did I write less code" but "**how many
   existing files does a new provider touch?**"
4. **Clean specimen.** `app/core/model_router.py:66-77 CATALOG` + `:114-134 resolve` [IMPL] is
   genuinely closed:
   ```python
   CATALOG: dict[Task, list[ModelOption]] = {
       Task.CHAT: [
           ModelOption("gemini", "GEMINI_API_KEY", "gemini-3.1-flash-lite", 0.10, 0.40),
           ModelOption("openai", "OPENAI_API_KEY", "gpt-4.1-mini", 0.40, 1.60),
           ModelOption("anthropic", "ANTHROPIC_API_KEY", "claude-sonnet-5", 3.00, 15.00),
       ],
       ...
   }
   ```
   `resolve()` filters on `is_real_key(os.getenv(option.key_name, ""))` and returns
   `min(available, key=lambda option: option.blended_cost)`. **Adding a provider to the routing
   decision is one data row.** No `if`, no new branch, no edit to `resolve`. `EMBEDDING_CATALOG`
   (`:79-86`) works the same way, and the comment at `:80-82` records the Matryoshka-truncation
   constraint that makes Gemini's 3072-dim model fit a fixed 1536-wide column.

   The module docstring at `:4-5` states the intent: *"Adding a provider means adding a row to
   `CATALOG` and a client behind the existing protocol — no call site changes."*
5. **Where the claim breaks down** [LIMIT]. That docstring is **half true**. Routing is closed;
   *instantiation* is not. Four hand-written if/elif dispatchers must each be edited to add a
   provider:

   | Dispatcher | Location | Switches on |
   |---|---|---|
   | `build_client` | `generation/client.py:54-68` | `option.provider == "gemini" / "openai"`, else Anthropic |
   | `get_embedding_client` | `documents/chunking.py:337-347` | `_is_gemini_model(model)`, then `routed.provider == "gemini"` |
   | `_default_client` (judge) | `agents/judge_agent.py:225-271` | `model.lower().startswith("claude" / "gemini" / "gpt-", "o1", "o3", "o4")` |
   | `default_ingestion_client` | `agents/ingestion_agent.py:399-423` | `option.provider == "anthropic" / "gemini" / "openai"` |

   Plus `generation_key_name` (`generation/client.py:44-51`) and `embedding_key_name`
   (`chunking.py:308-314`), which infer a provider from a **model-name prefix** — a fifth and sixth
   place encoding the same provider knowledge. Adding, say, Mistral means editing six files and
   hoping you found them all. That is textbook shotgun surgery, and it sits directly under a
   docstring claiming "no call site changes".

   **The fix.** One registry keyed by the same `ModelOption.provider` string the catalogue already
   carries:
   ```python
   # app/generation/registry.py
   GENERATION_FACTORIES: dict[str, Callable[[ModelOption], GenerationClient]] = {
       "gemini":    lambda o: GeminiGenerationClient(api_key=os.getenv(o.key_name, "")),
       "openai":    lambda o: OpenAIGenerationClient(api_key=os.getenv(o.key_name, ""), model=o.model),
       "anthropic": lambda o: AnthropicGenerationClient(api_key=os.getenv(o.key_name, "")),
   }

   def build_client(option: ModelOption) -> GenerationClient:
       return GENERATION_FACTORIES[option.provider](option)
   ```
   This extends an idiom the repo **already prefers over branching** — replacing conditionals with a
   lookup table. `CATALOG` (`model_router.py:66`), `JOB_LOCK_OFFSETS` (`scheduling/singleton.py:18-24`),
   `_UNIT_CANON` (`security/numeric_grounding.py:18-45`), `_KNOWN_ENTITIES`
   (`retrieval/query_analysis.py:74`) and `_THEME_KEYWORDS` (`documents/chunk_metadata.py:29`) are all
   data tables where a lesser codebase would have if/elif chains. **Be precise about the gap, though:
   every one of those maps to *data*, and there is no function-valued dispatch dict anywhere in the
   backend** — so the registry above is a genuine step, not a copy of an existing line. The honest
   framing is that the repo consistently reaches for a table instead of a branch *except* at the one
   seam where the branch is most expensive: constructing a provider client. The same registry shape
   applies to the embedding, judge and ingestion dispatchers, and it also removes the
   model-name-prefix guessing — the provider is already a field on `ModelOption`, so nothing needs to
   infer it from a string prefix.
6. **Panel line.**
   > "Routing is genuinely open/closed — a new provider is one row in `CATALOG` and `resolve` is a
   > `min()` over the table. But the docstring's 'no call site changes' overclaims: instantiation
   > still needs edits in four if/elif dispatchers plus two model-name-prefix helpers. I'd replace
   > them with a `provider → factory` dict keyed on `ModelOption.provider` — which is the same
   > table-instead-of-branch instinct the repo already shows in `CATALOG` and `JOB_LOCK_OFFSETS`,
   > just applied to factories instead of data."

## 3.3 L — Liskov Substitution

1. **Analogy.** If the rota says "grill cook", any grill cook can take the shift. A stand-in who
   needs the order shouted twice, or who takes four times as long, technically holds the job title —
   and has still broken the rota.
2. **Plain English.** Anything that claims to implement an interface must actually be usable
   everywhere that interface is expected — same shape *and* same promises.
3. **Technical.** Liskov (1987): if `S` is a subtype of `T`, objects of type `T` may be replaced with
   objects of type `S` without altering correctness. Behavioural, not just syntactic: preconditions
   may not be strengthened, postconditions may not be weakened, invariants must hold, and no new
   exceptions outside the declared contract. **A matching signature is necessary and not
   sufficient** — which is the whole lesson of this section.
4. **Clean specimen.** `app/generation/client.py:71-95 get_generation_client` [IMPL] returns either a
   hosted client (`build_client(option)`) or a `DeterministicGenerationClient()`, and
   `app/api/v1/chat.py:292` calls `.generate(...)` on whatever it got, unchanged. Four
   implementations, one call site, no type tests. That is Liskov working.

   **The mature nuance — and this is the answer that separates a senior candidate.**
   Substitutability of the *interface* is not equivalence of *quality*. The deterministic client
   satisfies `GenerationClient` perfectly and produces markedly worse answers: as
   `model_router.py:16-19` says, the local fallbacks *"cannot interpret a question; they can only
   extract sentences that share words with it."* Liskov is satisfied — and a naive reading ("it's
   substitutable, so we're fine") would be dishonest to the user.

   This repo's answer is to make the swap **observable rather than hidden**:
   `ModelStatus` (`model_router.py:147-154`) plus `current_status()` (`:178-189`) return a four-way
   matrix — full, no chat model, no embedding model, neither — each with plain-language notice text
   written for someone who does not know what an embedding is (`:159-175`). So the substitution is
   legal *and* disclosed. That is a design decision about honesty, not a technical necessity, and it
   is the strongest single thing to say about this codebase's values.
5. **Three strained specimens** [LIMIT]:

   **(1) The protocol abandoned.** `app/retrieval/rerank.py:22` declares
   `HostedRerankFn = Callable[[str, list[RetrievalCandidate], int], RerankResult]` — a completely
   different shape from `Reranker` (`:16-20`, which is `predict(pairs) -> Sequence[float]`). So
   `rerank()` at `:37-43` cannot substitute one for the other; it *branches*:
   ```python
   if settings.rerank_provider:
       if hosted_rerank is None:
           raise RuntimeError("RERANK_PROVIDER is configured but no hosted reranker is available")
       return hosted_rerank(query, candidates, limit)
   return _local_rerank(query, candidates, limit, reranker or get_local_reranker())
   ```
   Two reranking strategies that are *not* substitutable, so the call site carries an `if`. The fix
   is to define the seam at the level both actually share — "given a query and candidates, return a
   `RerankResult`" — and make the local cross-encoder path an implementation of *that*, with
   `Reranker`/`predict` demoted to an internal detail of the local implementation.

   **(2) The base that can't stand in for itself.** `_HostedIngestionClient` (`18.2.13`) has no
   `next_tool_uses`, so it does not satisfy `IngestionModelClient` even though its two subclasses do.

   **(3) The subtle one — signature-compatible, contract-incompatible.**
   `GeminiEmbeddingClient.embed_texts` (`documents/chunking.py`) matches `EmbeddingClient`'s
   signature exactly. But at `:196-199` it **sleeps between batches**:
   ```python
   # Pace the next batch so the rolling request rate stays under the free-tier
   # quota. Skip the pause after the final batch — nothing follows it.
   if rpm > 0 and index < len(batches) - 1:
       await asyncio.sleep((len(window) / rpm) * 60.0)
   ```
   With `embedding_batch_limit = 40` and `embedding_requests_per_minute = 70`, that is ~34 seconds of
   deliberate sleep *per batch boundary*. `HostedEmbeddingClient` does not sleep;
   `DeterministicEmbeddingClient` returns instantly. Three implementations of one protocol with
   latency profiles differing by three orders of magnitude — so a caller that is correct with one
   (a synchronous request path, say) may time out with another. **This is the canonical Liskov
   violation that no type checker can catch**: performance and timing are part of a contract, and
   nothing in `EmbeddingClient`'s type expresses "may block for tens of seconds."

   The fix is not to remove the pacing — it is *correct*, and the comment explains why. It is to make
   the contract say so: document a latency expectation on the protocol, or hoist pacing out of the
   client into the ingestion scheduler that can afford to wait, so the client stays fast and the
   *caller* owns the throttling decision.
6. **Panel line.**
   > "The clean case is that `/chat` calls `.generate()` on four different implementations without
   > knowing which. The nuance I'd raise is that substitutability of the interface isn't equivalence
   > of quality — the deterministic client satisfies the protocol and answers much worse, which is
   > exactly why `model_status` surfaces the degradation instead of hiding it. And my best violation
   > is `GeminiEmbeddingClient.embed_texts`: identical signature, but it sleeps ~34 seconds between
   > batches to respect a free-tier quota, so it isn't substitutable in a latency-sensitive path.
   > Timing is part of a contract and no type checker catches it."

## 3.4 I — Interface Segregation

1. **Analogy.** Don't make the pastry cook pass a grill exam to be allowed in the kitchen. If the
   only thing you need from someone is a whisked bowl, ask for that.
2. **Plain English.** Don't force an implementer to provide methods its callers never use.
3. **Technical.** Martin: *"Clients should not be forced to depend upon interfaces they do not
   use."* The observable symptom is a fat interface producing implementations full of stubs,
   `NotImplementedError`s, or — in Python — canned return values nobody reads.
4. **Clean specimen — and the payoff is measurable.** Four of six protocols are single-method:
   `EmbeddingClient.embed_texts`, `Reranker.predict`, `JudgeModelClient.score`,
   `IngestionModelClient.next_tool_uses`, `ExpansionModelClient.expand` (five, in fact). Because
   they are narrow, test doubles are trivially small [TEST]:
   ```python
   # app/tests/test_rerank.py:12-19 — the entire fake
   class FakeReranker:
       def __init__(self, logits: list[float]) -> None:
           self.logits = logits
           self.pairs_seen: list[tuple[str, str]] = []

       def predict(self, pairs: list[tuple[str, str]]) -> list[float]:
           self.pairs_seen = pairs
           return self.logits
   ```
   Eight lines, and `pairs_seen` even lets the test assert *what was sent* to the reranker.
   `CountingEmbeddingClient` (`test_embedding_reuse.py:30-38`) is nine lines and exists to count
   exactly how many texts reached the provider — which is how the "embeddings are reused, not
   recomputed" claim is tested at all.
5. **Where we strain it** [LIMIT]. `GenerationClient` (`generation/result.py:24-29`) bundles **two**
   unrelated operations:
   ```python
   class GenerationClient(Protocol):
       async def generate(self, payload: GenerationPayload, max_tokens: int) -> GenerationResult: ...
       async def summarize(self, messages: list[dict[str, str]], max_tokens: int) -> str: ...
   ```
   `app/chat/conversation.py:23 load_conversation_context` takes
   `generation_client: GenerationClient` (`:26`) and calls **only** `.summarize` (`:55`). It has no
   use for `generate`, but its type demands it.

   **The tax is countable.** Five test doubles across four test modules implement a `summarize` that mostly returns a canned
   string nobody asserts on — `test_chat.py:69-71`, `test_guardrails.py:44`,
   `test_audit_trail.py:45`, and *two* in `test_rag_system_integration.py` (`:127`, `:144`). In
   `FakeGenerationClient` the whole method is:
   ```python
   async def summarize(self, messages: list[dict[str, str]], max_tokens: int) -> str:
       self.summary_calls += 1
       return "latest generated summary"
   ```
   Every fake pays for a capability its test does not exercise, and the reverse is also true: any
   fake written for the *conversation* tests must stub `generate`.

   **The fix.** Split the protocol along the axis of use:
   ```python
   class Generator(Protocol):
       async def generate(self, payload: GenerationPayload, max_tokens: int) -> GenerationResult: ...

   class Summarizer(Protocol):
       async def summarize(self, messages: list[dict[str, str]], max_tokens: int) -> str: ...
   ```
   `load_conversation_context` then asks for `Summarizer`, `/chat`'s generation step asks for
   `Generator`, and the real clients satisfy both by having both methods — **no production code
   changes at all**, because structural typing means a class implementing two protocols declares
   nothing. That is the cheapest available SOLID fix in this repo: two type declarations, one
   annotation change, and five test fakes get smaller.
6. **Panel line.**
   > "Five of six protocols are single-method, which is why test doubles are eight lines. The
   > violation is `GenerationClient` bundling `generate` and `summarize`:
   > `load_conversation_context` only calls `summarize` but its type demands both, so five test
   > doubles stub a method they never assert on. Splitting it into `Generator` and `Summarizer`
   > costs nothing in production — with structural typing the real clients already satisfy both."

## 3.5 D — Dependency Inversion

1. **Analogy.** The recipe calls for "a stand mixer", not "the blue Kenwood in the corner". Then the
   kitchen can buy a different mixer without reprinting the recipes.
2. **Plain English.** Code should depend on an interface it names, and be *handed* the concrete thing
   — rather than reaching out and constructing it, or importing a global.
3. **Technical.** Martin: *"High-level modules should not depend on low-level modules; both should
   depend on abstractions."* Dependency **inversion** is the principle; dependency **injection** is
   the mechanism. The practical test: can you exercise this code without its real collaborators?
4. **Clean specimens.** [IMPL] [TEST]
   - **Request-scoped sessions.** `app/database.py:34-43 get_db` is an async generator that yields a
     session, rolls back on exception, and closes in `finally`. Every route declares
     `db: AsyncSession = Depends(get_db)` (`api/v1/chat.py:116`, `documents/routes.py:42`). No route
     constructs a session or knows the URL.
   - **Collaborators off `app.state`.** `app/api/v1/chat.py:440-441`:
     ```python
     def _generation_client(request: Request) -> GenerationClient:
         return getattr(request.app.state, "generation_client", None) or get_generation_client()
     ```
     Injected if present, built if not. Wired for real at `app/main.py:25` inside `lifespan`, with
     the comment explaining why it is built once: *"Constructing it per request would open a new HTTP
     client per chat turn and, worse, re-log the provider-selection warning on every call."*
     Wired for tests at `app/tests/test_chat.py:538-544`, which builds a whole `FastAPI` app with
     `app.state.embedding_client`, `app.state.retrieval_agent`, `app.state.generation_client` all
     fake and overrides `get_db` with a test session factory. **That test file is the proof the DI
     works** — the entire `/chat` endpoint runs with zero hosted providers.
   - **Constructor injection with production defaults** — `RetrievalAgent` (`18.2.16`).
   - **Parameter injection** — `rerank(reranker=...)` (`18.1.6`), `_seconds_until_next_run(now=...)`
     (`18.1.11`).
5. **Where we strain it** [LIMIT]. Three distinct leaks, worth ranking:

   **(a) The `settings` global.** `app/settings.py:159` is `settings = Settings()` at module scope,
   imported by ~20 modules and read at *call* time (`settings.retrieval_top_k`,
   `settings.rrf_k`, `settings.rerank_top_n`, …). Convenient and pervasive. It means no function
   that reads `settings` can be tested at two different configurations in one process without
   mutating a global — which is exactly what the tests do (`settings.rerank_top_n = …` in
   `test_rerank.py`), and mutating a global in a test suite is how tests start depending on order.

   **(b) `os.getenv` inside pure-looking functions — the worst of the three.**
   `app/core/model_router.py` calls `os.getenv` at `:109` (`configured_providers`), `:124` and `:130`
   (`resolve`), and `:140` (`resolve_embedding`). So:
   ```python
   def resolve(task: Task) -> ModelOption | None:
   ```
   *looks* pure — a `Task` in, a `ModelOption | None` out — and is not. Its result depends on ambient
   process environment, so two identical calls can return different answers, and testing it means
   `monkeypatch.setenv`. The fix is small and mechanical: `resolve(task, env: Mapping[str, str] =
   os.environ)`, exactly the clock-injection pattern from `18.1.11` applied to the environment.
   That would make the entire router pure and testable by argument.

   **(c) The module-level engine, used directly.** `app/database.py:25` creates
   `engine = create_async_engine(DATABASE_URL, **engine_kwargs)` at import, and
   `app/documents/worker.py:40` uses it directly rather than receiving a session — so the background
   worker bypasses the `get_db` seam entirely. This is also why `app/database.py:15-21` has to
   branch on the environment to pick `NullPool` versus `pool_size=10, max_overflow=20`: pooling
   policy is decided at import time, before anyone knows who is asking.
6. **Panel line.**
   > "The clean case is `/chat`: sessions come from `Depends(get_db)` and the generation, embedding
   > and retrieval collaborators come off `app.state`, so `test_chat.py:538` runs the whole endpoint
   > with fakes and no hosted providers. The leak I'd fix first is `model_router.resolve` — it calls
   > `os.getenv` internally, so a function that looks pure depends on ambient environment. Passing
   > an env mapping with a default would make it pure, same trick as injecting the clock."

## 3.6 SOLID beyond OOP

The principles were written about classes; they restate at every scale, and saying so is how you
show you understand them rather than memorised them.

| Principle | At class level | At module level (in this repo) | At service / system level |
|---|---|---|---|
| **SRP** | One reason to change | `cache/`, `retrieval/`, `generation/`, `security/` are separate packages with separate reasons to change | One service per bounded context; a queue consumer that both ingests and reports has two owners |
| **OCP** | Extend by subclass | `CATALOG` rows (`model_router.py:66`) and lookup tables instead of branches (`singleton.py:18`) | Add a consumer to an event stream rather than editing the producer |
| **LSP** | Subtype substitutable | Any `EmbeddingClient` swaps in — with the latency caveat of `18.3.3` | API versioning: `v2` must honour `v1`'s promises, or it needs a new path — hence `/api/v1/` |
| **ISP** | Narrow interfaces | Single-method protocols; `FullPipelineFn` as a one-call contract | Narrow endpoints and narrow message schemas; don't publish one fat event everyone filters |
| **DIP** | Inject collaborators | `Depends(get_db)`, `app.state` collaborators | Depend on a queue *interface*, so SQS↔Redis is a config change — which is precisely why the `[PROD]` migration in `DEPLOYMENT.md` is plausible rather than a rewrite |

The message-bus row is the one worth volunteering unprompted: the repo's documented production
progression (in-process `BackgroundTasks` → SQS + workers) is only cheap **because** ingestion
already talks to a session it was handed and a client it was given. DIP is what makes that a
deployment change rather than a rewrite. [PROD]

## 3.7 The SOLID scorecard for this repo

Say this table out loud once and you will never be caught claiming more than the code supports.

| Principle | Grade | Best evidence | Worst evidence | The fix |
|---|:--:|---|---|---|
| **S** | Mixed | `query_analysis.py:10-20` split with reasoning | `chat.py:113-373` (~260 lines, 8 commits) | Continue the existing helper extraction to a ~40-line orchestrator |
| **O** | Half | `CATALOG` + `resolve` — a provider is one data row | Four if/elif dispatchers + two prefix helpers | `provider → factory` dict, keyed on `ModelOption.provider` |
| **L** | Good, with a caveat | Four `GenerationClient`s, one call site | `GeminiEmbeddingClient` sleeps ~34 s/batch; `HostedRerankFn` abandons `Reranker` | Put latency in the contract; define the rerank seam where both paths agree |
| **I** | Strong | Five single-method protocols; 8-line fakes | `GenerationClient` bundles `generate` + `summarize` | Split into `Generator` + `Summarizer` — zero production change |
| **D** | Good, with leaks | `Depends(get_db)`, `app.state`, `test_chat.py:538` | `settings` global; `os.getenv` inside `resolve`; module-level engine used by `worker.py:40` | Inject an env mapping; hand the worker a session factory |

---

# Part 4 — Data structures, algorithms, Big-O

## 4.1 Big-O from zero

1. **Analogy.** Ten covers a night, forty covers, four hundred. Some prep tasks cost the same however
   many covers there are (lighting the oven). Some cost one unit per cover (plating). And some — like
   *"check every dish against every allergy card"* — cost cover × card, which is the one that kills
   you at four hundred.
2. **Plain English.** Big-O describes how the work grows as the input grows. It is not how *fast*
   something is; it is how fast the cost *increases*.
3. **Technical.** An upper bound on growth rate as *n* → ∞, with constants and lower-order terms
   dropped, because for large *n* they stop mattering. `3n + 200` is O(n). Dropping constants is why
   Big-O is about *scaling*, not about which of two implementations is faster today.

   **What is `n`?** The most common interview mistake is not naming it. In this repo, `n` is a
   different thing in every layer, and saying which one you mean is half the answer:

   | Where | `n` is |
   |---|---|
   | Retrieval | candidate chunks (`retrieval_top_k = 20`) |
   | Reranking | candidates × query pairs (`rerank_top_n = 5` survive) |
   | Ingestion | pages, then chunks per document (up to `max_pdf_pages = 700`) |
   | Embedding | chunks per batch (`embedding_batch_limit = 40`) |
   | Grounding checks | answer sentences × source characters |
   | The corpus | total chunks in the `chunks` table — the only `n` that grows without bound |

   The growth-rate table, with kitchen readings:

   | Class | Name | Kitchen reading | If n goes 10 → 10,000 |
   |---|---|---|---|
   | O(1) | constant | Light the oven — same however many covers | same |
   | O(log n) | logarithmic | Find a page in a sorted binder by halving | ~3 → ~13 |
   | O(n) | linear | Plate every dish | 1,000× |
   | O(n log n) | linearithmic | Sort tonight's tickets | ~1,300× |
   | O(n²) | quadratic | Every dish against every allergy card | **1,000,000×** |

   Also worth knowing: **amortised** cost (a dict resize is occasionally expensive, so *average*
   insertion is O(1)), and that Big-O ignores memory — a hash map buys O(1) lookup with space.
4. **In this repo.** The clearest single line to reason about is
   `app/retrieval/hybrid_search.py:195-202`: sorting 20-40 fused candidates is O(n log n) on a tiny
   *n*, so it is free. Meanwhile `chunks` grows with the corpus, and that is why the vector search at
   `:24-39` cannot be a linear scan — hence HNSW (`18.4.7`).
5. **Trade-off.** Big-O hides constants that dominate at real sizes. A network call is O(1) and costs
   200 ms; a 5,000-element in-memory sort is O(n log n) and costs microseconds. In this codebase
   **almost nothing is CPU-bound** — the costs are provider round-trips and database queries. So the
   honest engineering statement is: complexity analysis here matters most for *query counts* (the N+1
   in `18.4.9`) and for the *quadratic string work* in the grounding filters, not for the sorts.
6. **Panel line.**
   > "I'd start by naming `n`, because it's different per layer — 20 candidates in retrieval, up to
   > 700 pages in ingestion, unbounded chunks in the corpus. Sorting 40 candidates is O(n log n) on a
   > tiny n, so it's free. What actually costs us is round-trips, which is why the per-candidate page
   > image fetch matters more than any sort in the codebase."

## 4.2 Hashing

1. **Analogy.** A fingerprint for a dish. Same dish, same fingerprint, every time. Different dish,
   different fingerprint. You can compare fingerprints instantly without re-tasting.
2. **Plain English.** A hash turns any input into a fixed-size string that is effectively unique to
   that input. Same input always gives the same hash.
3. **Technical.** A cryptographic hash (SHA-256) is deterministic, fixed-length, one-way and
   collision-resistant. Its two uses here are **identity** (is this the same content?) and
   **fixed-size keys** (index a 40 KB string by 64 characters). It is *not* authentication — for that
   you need a keyed MAC.
4. **In this repo — four distinct uses, each teaching something different** [IMPL]:

   **(a) Document identity.** `app/documents/routes.py:92`:
   ```python
   content_hash = hashlib.sha256(file_bytes).hexdigest()
   ```
   The dedup check at `:94-97` then queries `Document.content_hash`, and — the important part — the
   uniqueness is **enforced by the schema**, not by the query: `app/models.py:78` declares
   `content_hash: Mapped[str] = mapped_column(CHAR(64), nullable=False, unique=True)`. Two
   simultaneous uploads of the same file cannot both pass the check-then-insert, because the second
   insert violates the constraint. That is `18.5.3`'s lesson arriving early.

   **(b) Canonicalise *before* you hash.** `app/cache/exact.py:31-38`:
   ```python
   def normalize_query(query: str) -> str:
       """Normalize exact-cache keys: lowercase, collapse spaces, trim punctuation."""
       collapsed = re.sub(r"\s+", " ", query.lower()).strip()
       return collapsed.rstrip(TRAILING_PUNCTUATION)

   def query_hash(query: str) -> str:
       return hashlib.sha256(normalize_query(query).encode("utf-8")).hexdigest()
   ```
   **This is the most transferable lesson in Part 4.** A hash is exact, and exactness is the problem:
   `"What is the dose?"`, `"what is the dose"` and `"What is the dose"` are three different hashes and
   one question. Normalising first — lowercase, collapse whitespace, strip trailing punctuation —
   turns a useless cache into a working one. The general rule: **any hash used as an equivalence key
   needs a canonical form defined first**, and that canonical form *is* your definition of "the
   same".

   **(c) A second hashing layer, at chunk granularity.** `app/documents/chunking.py:731` hashes each
   chunk's text (`content_hash=hashlib.sha256(content.encode("utf-8")).hexdigest()`), and
   `_embed_with_reuse` (`:213`) uses it to skip work already paid for. Its docstring at `:218-235`
   explains exactly why file-level dedup is not enough:

   > Document-level dedup (SHA-256 of the file bytes) already stops the *same file* being ingested
   > twice. It cannot help when the same content arrives as different bytes — a re-export, a re-scan,
   > the same protocol inside a larger bundle, the same boilerplate appendix in three different
   > guidelines.

   Two hashing layers at two granularities, each catching what the other cannot. And the safety
   condition is stated: rows are scoped to `embedding_model`, so a vector from a different model is
   never reused.

   **(d) A hash as a deterministic byte source.** `app/documents/chunking.py:807-816
   _hash_embedding` builds a fake embedding vector by walking SHA-256 bytes, re-hashing the digest
   when it runs out of bytes:
   ```python
   digest = hashlib.sha256(text_value.encode("utf-8")).digest()
   while len(values) < dimensions:
       for byte in digest:
           values.append((byte / 255.0) - 0.5)
           ...
       digest = hashlib.sha256(digest).digest()
   ```
   Same text always yields the same vector, so tests are deterministic and the no-keys path runs.
   And it is meaningless as *semantics* — which is precisely why `model_status` warns the user
   (`18.3.3`).

   **(e) Hashing is not authentication — the contrast.** `app/security/auth.py:71`:
   ```python
   def _sign(signing_input: bytes) -> bytes:
       return hmac.new(settings.jwt_secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
   ```
   `hmac` adds a **secret key**, so a forger who can compute SHA-256 still cannot produce a valid
   signature. And verification at `:48` uses `hmac.compare_digest(expected, actual)`, not `==`,
   because `==` short-circuits on the first differing byte and leaks — through timing — *how much* of
   a guess was right. `compare_digest` is constant-time.
5. **Trade-off.** Hash-based dedup means an *edited* document is an entirely new document — one
   changed byte, new hash, full re-ingest. Correct (the content genuinely differs), and it means
   versioning is not free. The chunk-level layer softens it: a re-export with one changed page reuses
   embeddings for every unchanged chunk.
6. **Panel line.**
   > "Hashing shows up four ways: SHA-256 of file bytes for document identity, with the uniqueness
   > enforced by a `UNIQUE` column rather than an application check; a *normalised* query hash for the
   > exact cache, because canonicalising before hashing is what makes the cache work at all;
   > per-chunk hashes so embeddings are reused across re-exports; and HMAC-SHA256 with
   > `compare_digest` for tokens — because a hash proves identity, not authenticity, and `==` on a
   > signature leaks timing."

## 4.3 Sets

1. **Analogy.** The allergy board by the door. You do not read a list top-to-bottom to check whether
   nuts are on it — you glance and know. And the board has no *order*: nothing on it is "third".
2. **Plain English.** A set stores unique items and answers "is this in here?" instantly, regardless
   of size. It has no order.
3. **Technical.** A hash set: O(1) average membership, insertion and deletion; O(n) for a list.
   Set algebra — union `|`, intersection `&`, difference `-` — runs in time proportional to the
   smaller operand, which turns nested loops into single operations. `frozenset` is the immutable
   variant, hashable and safe as a module constant.
4. **In this repo.** [IMPL]

   **(a) `frozenset` for O(1) membership.** `app/generation/client.py:35-41` — a 28-word
   `_STOPWORDS` frozenset. Every candidate sentence checks its words against it; a list would be a
   26-comparison scan per word. `frozenset` also makes it *immutable*, so no caller can accidentally
   mutate a shared module constant (`18.1.12`'s hazard, avoided by type choice).

   **(b) Set intersection as a scoring function.** `app/generation/client.py:164-165`:
   ```python
   scored = max(candidates, key=lambda sentence: len(_terms(sentence) & query_terms))
   if len(_terms(scored) & query_terms) < minimum_overlap:
   ```
   The "relevance" of a sentence *is* the size of a set intersection. And the comment above it at
   `:160-162` is the kind of reasoning worth quoting in a panel:

   > One shared generic word is not relevance. *"What treats a snake bite?"* shares "treat" with a
   > malaria chunk, which is enough to quote it back with a citation. A question with several content
   > words must match on more than one of them.

   So `minimum_overlap = 2 if len(query_terms) >= 3 else 1` (`:163`) — a threshold that adapts to
   query length, because the failure mode is a *confident wrong citation*.
   `app/retrieval/compaction.py:44` (`_terms`) and `app/security/guardrails.py:208-213` use the same
   set-intersection idea.

   **(c) The order-preserving dedup idiom, appearing five times.** A set for the membership test, a
   list for the order:
   ```python
   # app/agents/orchestrator.py:140-148
   unique: list[RetrievalCandidate] = []
   seen: set[UUID] = set()
   for chunk in chunks:
       if chunk.chunk_id in seen:
           continue
       seen.add(chunk.chunk_id)
       unique.append(chunk)
   ```
   Also at `app/chat/response_presenter.py:167` and `:378`, `app/api/v1/chat.py:829`, and
   `app/documents/document_inventory.py:188`. Why not just `list(set(chunks))`? **Because order is
   the ranking** — the whole point of retrieval is that candidate 1 beat candidate 2, and
   `set()` would throw that away. This idiom is exactly the "sets are fast, sets are unordered"
   trade-off resolved by using both structures for what each is good at.

   That it appears five times is also a mild DRY smell worth naming honestly: a shared
   `dedupe_preserving_order(items, key)` helper would remove five near-identical loops. It has not
   been extracted because the key differs each time (`chunk_id`, a string, a tuple) — which is an
   argument for a generic helper, not against one.

   **(d) The "sets have no order" hazard.** `app/scheduling/anomaly.py:22-28` declares
   `REQUEST_METRICS` as a **set literal** of five metric names, and `:156` iterates it:
   `for metric in REQUEST_METRICS:`. Iteration order of a set is unspecified — Python makes no
   promise, and it can differ between runs and versions. Harmless *here*, because each metric is
   evaluated independently and order does not affect the result. But it is exactly the shape that
   bites later: the day someone makes metric evaluation order-dependent (a budget consumed in order,
   a first-wins flag), the bug is nondeterministic and nearly untestable. If order ever matters, that
   set must become a tuple.
5. **Trade-off.** Sets need hashable elements (`RetrievalCandidate` is not hashable, which is *why*
   the idiom keys on `chunk_id`), they cost memory, and they discard order and duplicate counts. Use
   a set when the question is "is it there?"; a list when the question is "in what order?"; both when
   you need both.
6. **Panel line.**
   > "Sets do three jobs here: `frozenset` stopwords for O(1) membership, set *intersection* as the
   > relevance score in the deterministic generator, and the `seen: set[UUID]` idiom that dedups
   > while preserving order — because in retrieval the order *is* the ranking, so `list(set(...))`
   > would destroy the result. The one thing I'd flag is `REQUEST_METRICS` being a set that gets
   > iterated: fine today, since the metrics are independent, but set iteration order is unspecified."

## 4.4 Dicts as hash maps

1. **Analogy.** Labelled pigeonholes. You do not search the wall — you go straight to the slot.
2. **Plain English.** A dict maps keys to values with instant lookup. It is the tool that turns
   "search a list for a match" into "go straight to it".
3. **Technical.** A hash table: O(1) average lookup, insert and delete; O(n) worst case under
   pathological collisions. Since Python 3.7 dicts preserve **insertion order**, so a dict can serve
   as an ordered map — which is why some of the `seen`-set idioms could be dicts. The classic
   algorithmic win: replacing a nested scan (O(n·m)) with one pass to build an index and one pass to
   look up (O(n+m)).
4. **In this repo.** [IMPL]

   **(a) `defaultdict` as an accumulator.** `app/retrieval/hybrid_search.py:132`:
   ```python
   scores: dict[UUID, float] = defaultdict(float)
   for ranked in ranked_lists:
       for rank, chunk_id in enumerate(ranked, start=1):
           scores[chunk_id] += 1.0 / (rrf_k + rank)
   ```
   `defaultdict(float)` means a missing key starts at `0.0`, so the `+=` needs no
   `if chunk_id not in scores` guard. Two lines shorter, and — more importantly — one fewer branch to
   get wrong.

   **(b) A dict as a merge index — the O(n·m) → O(n+m) win.**
   `app/retrieval/hybrid_search.py:183-193` merges vector and lexical result lists:
   ```python
   candidates_by_id: dict[UUID, RetrievalCandidate] = {}
   for candidate in [*vector_candidates, *lexical_candidates]:
       existing = candidates_by_id.get(candidate.chunk_id)
       if existing is None:
           candidates_by_id[candidate.chunk_id] = candidate.model_copy()
           existing = candidates_by_id[candidate.chunk_id]
       existing.vector_rank = existing.vector_rank or candidate.vector_rank
       ...
       existing.fused_score = scores.get(candidate.chunk_id, 0.0)
   ```
   The same chunk can appear in both lists with *different fields populated* — a vector hit has
   `vector_rank` and `vector_distance`, a lexical hit has `lexical_rank` and `lexical_score`. The dict
   merges them in one pass. The alternative — for each vector candidate, scan the lexical list —
   is O(n·m). Note also `.model_copy()`, which avoids mutating the caller's objects, and that lines
   `:190-192` use the `is not None` three-state idiom from `18.1.7` for the float fields while
   `:188-189` use `or` for the ranks (ranks start at 1, so falsy-zero is not reachable — the same
   judgement call, made deliberately).

   `app/api/v1/chat.py:827` does the same trick for citations —
   `by_id = {row["chunk_id"]: row for row in rows}` — building an index from **one** batched query so
   the loop that follows is lookups rather than queries. That is the direct contrast with the N+1 in
   `18.4.9`.

   **(c) The embedding-reuse double index — the best complexity story in the repo.**
   `app/documents/chunking.py:213-278 _embed_with_reuse` collapses *N* embedding calls into
   `len(pending)`, using two hash-map layers:
   - `:240-253` — **one** `SELECT … WHERE content_hash = ANY(:hashes)` for every chunk hash at once,
     built into `cached` at `:254`. One query, not one per chunk.
   - `:259-262` — dedup *within* the request too:
     ```python
     pending: dict[str, PreparedChunk] = {}
     for chunk in chunks:
         if chunk.content_hash not in cached:
             pending.setdefault(chunk.content_hash, chunk)
     ```
     with the comment at `:256-258` explaining why: a document repeats content (a running header, a
     boilerplate warning on every page), and sending each copy would pay for the same text several
     times in one ingestion. `setdefault` is doing "first one wins" in a single call.
   - `:274` — exactly **one** provider call: `await client.embed_texts([...])` for the deduped
     pending set.
   - `:264-270` logs `total`, `reused`, `embedded` — so the saving is *observable*, not assumed.

   The complexity: naive is O(n) provider calls; this is O(1) queries + O(1) provider calls with
   O(n) hashing. On a document with heavy boilerplate the difference is the whole ingestion bill.

   **(d) Lookup tables instead of branches.** `_UNIT_CANON` (`app/security/numeric_grounding.py:18-45`)
   maps 27 unit spellings (`hrs`, `hr`, `hour`, `hours` → `hours`; `µg`, `ug` → `mcg`) to canonical
   forms — a dict where a lesser codebase has an if/elif ladder. `JOB_LOCK_OFFSETS`
   (`app/scheduling/singleton.py:18-24`) maps job name → advisory-lock offset. `CATALOG`
   (`model_router.py:66`) is the same instinct at the routing layer. As `18.3.2` notes, the one place
   this instinct is *missing* is provider-client construction, which is why four if/elif dispatchers
   exist.
5. **Trade-off.** Dicts cost memory and require hashable keys, and a dict index built for one pass is
   wasted work if the lists are tiny — for 20 candidates, the nested scan would also have been
   instant. The reason to write the dict version anyway is that `retrieval_top_k` is a *setting*: the
   nested version is fine at 20 and quietly bad at 500.
6. **Panel line.**
   > "The clearest one is `_embed_with_reuse`: two hash-map layers turn N embedding calls into one.
   > One batched `content_hash = ANY(...)` query builds a cache index, a dict dedups repeated text
   > *within* the request, and then exactly one provider call embeds what's genuinely new — and it
   > logs total/reused/embedded so the saving is measurable rather than assumed."

## 4.5 Sorting

1. **Analogy.** Tonight's tickets, ordered by priority — and when two tickets are equally urgent, by
   the time they came in, so the order is never a coin toss.
2. **Plain English.** Sorting arranges items by a key. When two items tie, you need a tie-breaker, or
   the order is arbitrary and can change between runs.
3. **Technical.** Python's `sorted()` is Timsort: O(n log n) worst case, **stable** (equal elements
   keep their relative order). A tuple key sorts lexicographically — first element, then second on
   ties, and so on. Descending on a numeric field is conventionally done by negating it, because that
   keeps one tuple key rather than needing multiple passes.
4. **In this repo — the three-level key.** `app/retrieval/hybrid_search.py:195-202` [IMPL]:
   ```python
   ordered = sorted(
       candidates_by_id.values(),
       key=lambda candidate: (
           -(candidate.fused_score or 0.0),
           candidate.vector_distance if candidate.vector_distance is not None else float("inf"),
           str(candidate.chunk_id),
       ),
   )[:limit]
   ```
   Four separate techniques in eight lines:
   - **Descending via negation** — `-(fused_score)` sorts highest-fused first inside an ascending
     sort.
   - **`or 0.0`** — a missing fused score is treated as zero. Safe here, since `0.0` and "missing"
     both mean "not fused" (contrast `18.1.7`).
   - **`float("inf")` as a "missing sorts last" sentinel** — a candidate with no
     `vector_distance` (a lexical-only hit) compares as infinitely far, so it loses every tie against
     a candidate that has one. Choosing `inf` rather than `None` is what makes the comparison legal
     at all, since `None < float` raises.
   - **`str(chunk_id)` as a deterministic final tie-break.** This is the detail worth volunteering
     unprompted: without it, two candidates with identical fused score and identical distance would
     be ordered by dict insertion, which depends on which search returned first — so **the same query
     could return differently-ordered citations on two runs**. In a system whose output is cited
     clinical text, that is an evaluation and reproducibility problem, not a cosmetic one. A UUID
     string is arbitrary but *stable*.
5. **Sort to select, sort again to present.** `app/retrieval/compaction.py:30` and `:41` [IMPL]:
   ```python
   for index, _, sentence in sorted(scored, key=lambda item: (-item[1], item[0])):   # :30
       ...
   return " ".join(sentence for _, sentence in sorted(selected, key=lambda item: item[0]))  # :41
   ```
   The first sort ranks sentences by query overlap (descending), tie-broken by original position, to
   *choose* which ones fit the token budget. The second sort restores **document order** so the
   compacted context reads as prose rather than as a relevance-ranked jumble. Two sorts, two
   different jobs, and the second one exists because a language model reading out-of-order fragments
   produces worse answers.
6. **Panel line.**
   > "The retrieval sort key is a three-level tuple: negated fused score, then vector distance with
   > `float('inf')` so a lexical-only hit sorts last, then the chunk UUID as a *deterministic*
   > tie-break — without that last element the same query could return differently-ordered citations
   > across runs. And compaction sorts twice on purpose: by relevance to select sentences, then back
   > into document order so the context reads as prose."

## 4.6 Algorithms: RRF worked by hand

1. **Analogy.** Two head chefs each rank tonight's specials. They score on different scales — one
   marks out of ten, one out of a hundred — so you cannot average their scores. You *can* reward
   whatever lands near the top of either list.
2. **Plain English.** Reciprocal Rank Fusion combines two ranked lists by giving each item points
   based on its *position*, not its score, then adding the points up.
3. **Technical.** For each list, an item at rank *r* scores `1 / (k + r)`; the fused score is the sum
   across lists. Cormack et al. (2009). `k` (here 60) damps the difference between top ranks so a
   single list cannot dominate. Complexity: O(Σ|list|) — one pass per list, one dict update per item.
   It uses *rank* precisely because raw cosine distance and `ts_rank_cd` are **incommensurable**:
   averaging them would be arithmetic on two different units.
4. **In this repo.** `app/retrieval/hybrid_search.py:126-136` (the pure function from `18.1.9`), with
   `rrf_k = 60` from `settings.rrf_k`. **Worked by hand** with a small `k` so the arithmetic is
   visible — take `k = 2`, vector list `[A, B, C]`, lexical list `[C, A, D]`:

   | Chunk | Vector rank → points | Lexical rank → points | Fused | Final order |
   |---|---|---|---|---|
   | A | 1 → 1/(2+1) = 0.3333 | 2 → 1/(2+2) = 0.2500 | **0.5833** | 1st |
   | C | 3 → 1/(2+3) = 0.2000 | 1 → 1/(2+1) = 0.3333 | **0.5333** | 2nd |
   | B | 2 → 1/(2+2) = 0.2500 | — | **0.2500** | 3rd |
   | D | — | 3 → 1/(2+3) = 0.2000 | **0.2000** | 4th |

   Read the result: **A wins because both searches liked it**, even though C was first in the lexical
   list. Appearing in both lists beats topping one — which is the entire design intent of hybrid
   retrieval, achieved by addition.

   **The documented bound.** `app/retrieval/models.py:33-35` states it in the type's own docstring:

   > `top_score` is a raw RRF fusion and ordering signal only. For two ranked lists it is bounded by
   > `2 / (rrf_k + 1)` and must never be used as a 0-1 confidence score; BC8's reranker owns
   > confidence.

   With `rrf_k = 60` the maximum possible fused score is `2/61 ≈ 0.0328`. **This is a lesson in
   documenting a value's range**: a number that looks like a probability, maxes out at 0.03, and would
   be silently wrong if anyone thresholded it at 0.5. Confidence is a separate concern, owned by the
   reranker's sigmoid — and the docstring at `:130` repeats the warning at the function itself
   ("ordering-only, never confidence").
5. **Trade-off.** RRF throws away magnitude: a vector hit at distance 0.01 and one at 0.4 both score
   `1/(k+1)` if they rank first. That is the price of scale-independence, and it is why a reranker
   runs *after* fusion to recover a real relevance signal on the top few.
6. **Panel line.**
   > "RRF gives each candidate `1/(k+rank)` per list and sums, so an item both searches liked beats an
   > item one search loved — that's the point of hybrid. It fuses ranks because cosine distance and
   > `ts_rank_cd` aren't commensurable. And it's ordering-only: with `k=60` the max possible score is
   > `2/61 ≈ 0.03`, which the docstring states explicitly so nobody mistakes it for a confidence."

## 4.7 When the data structure lives in the database

1. **Analogy.** You do not reorganise the pantry every time you need an ingredient — the shelving
   *is* the index, built once and maintained as stock changes.
2. **Plain English.** The most important data structure in this system is not in the Python code. It
   is an index inside Postgres.
3. **Technical.** HNSW (Hierarchical Navigable Small World) is a multi-layer proximity graph for
   approximate nearest-neighbour search: roughly O(log n) query time instead of O(n) for a brute-force
   scan over every vector. **Approximate** — it can miss a true nearest neighbour, and `ef_search`
   tunes how hard it looks: bigger means better recall and slower queries.
4. **In this repo.** [IMPL]
   - The index is declared in the model, `app/models.py:124`:
     ```python
     Index("chunks_embedding_hnsw_idx", "embedding", postgresql_using="hnsw",
           postgresql_ops={"embedding": "vector_cosine_ops"})
     ```
     with `m=16, ef_construction=64` set in migration `0003`.
   - It is **tuned per query**, `app/retrieval/hybrid_search.py:39`:
     ```python
     await db.execute(text(f"SET LOCAL hnsw.ef_search = {int(ef_search)}"))
     ```
     `SET LOCAL` scopes the setting to the current transaction, so one query's tuning cannot leak into
     the next request on a pooled connection — and pooling makes that a correctness point, not
     tidiness. `int(ef_search)` plus the `ValueError` guard at `:35-36` is also the injection defence,
     since this is an f-string into SQL: there is no parameter binding for a `SET`, so the value must
     be proven to be an integer.
   - The lexical half has its own structure: `chunks.content_tsv` is a **generated, persisted**
     `tsvector` column with a GIN index (`app/models.py:125`), so the inverted index is maintained by
     Postgres on write rather than computed per query.
5. **Trade-off.** Two indexes on the same table make writes slower and the table larger, and HNSW
   trades exactness for speed — a wrong `ef_search` silently reduces recall, which shows up as
   *worse answers*, never as an error. That is why it is a named setting (`hnsw_ef_search = 40`) and
   overridable per call.
6. **Panel line.**
   > "The most important data structure isn't in my Python — it's the HNSW graph index in Postgres,
   > which turns nearest-neighbour search from a linear scan into roughly O(log n). It's approximate,
   > so `ef_search` trades recall for latency, and we set it with `SET LOCAL` so tuning is scoped to
   > the transaction and can't leak across a pooled connection."

## 4.8 Recursion, and bounded iteration instead

1. **Analogy.** Unpacking a box that contains boxes. Same procedure at every level — but if nobody
   knows how deep it goes, you can be unpacking forever.
2. **Plain English.** A recursive function calls itself on a smaller piece of the problem. It needs a
   base case, or it never stops.
3. **Technical.** Each call consumes a stack frame; Python's default recursion limit is 1,000, and
   exceeding it raises `RecursionError`. Recursion suits *self-similar* structures — trees, nested
   JSON — where the shape of the data is itself recursive.
4. **In this repo — exactly one genuine recursion.** `app/agents/tracing.py:115-126 _redact` [IMPL]:
   ```python
   def _redact(value: Any) -> Any:
       if isinstance(value, str):
           return value if len(value) <= 240 else f"{value[:240]}...<redacted>"
       if isinstance(value, list):
           return [_redact(item) for item in value[:20]]
       if isinstance(value, tuple):
           return [_redact(item) for item in value[:20]]
       if isinstance(value, dict):
           return {str(key): _redact(item) for key, item in value.items()}
       if hasattr(value, "model_dump"):
           return _redact(value.model_dump())
       return value
   ```
   The structure is textbook: base cases first (`str` truncated, unrecognised types returned
   as-is), recursive cases for the container types. Three defences are already present — strings
   capped at 240 characters, lists and tuples capped at 20 items, and Pydantic models converted via
   `model_dump()` and re-walked so an ORM object cannot leak whole rows into an audit log.

   **And the gap** [LIMIT]: **there is no depth limit.** Width is bounded, depth is not. A payload
   nested ~1,000 levels deep raises `RecursionError` — and this function runs inside `traced`'s
   `finally` block (`tracing.py:44`), meaning an exception here fires *while another exception may be
   in flight*, in the code path whose entire job is to not break the request. The inputs are internal
   tool payloads today, so it is not currently reachable from user input. The fix is four characters
   of signature: `def _redact(value: Any, depth: int = 0)`, returning `"<max-depth>"` past, say, 10.
   That is a good answer to "what's a bug you'd fix before it happened?"
5. **The deliberate alternative — bounded iteration.**
   `app/chat/response_presenter.py:250-254`:
   ```python
   for _ in range(3):  # peel at most three layered openings, then stop.
       stripped = _strip_one_opening(text, names)
       if stripped == text:
           break
       text = stripped
   ```
   The problem is naturally recursive — strip an opening, then check whether another one is now
   exposed — and the author chose a `for` loop with a hard cap plus a fixed-point `break`. **Two
   termination conditions**: it stops when nothing changed, *or* after three attempts, whichever comes
   first. No stack growth, no runaway, and the cap is documented inline. Compare
   `IngestionAgent`'s bounded loop (`18.2.6`) — the same instinct at a different scale, and it is the
   dominant style in this codebase.
6. **Panel line.**
   > "`_redact` in the tracing module is the one genuine recursion — base cases first, and it already
   > bounds *width* at 20 items and 240 characters. It doesn't bound *depth*, which matters because it
   > runs in a `finally` block whose job is to never break the request; I'd add a depth parameter.
   > Everywhere else the codebase prefers bounded iteration — `for _ in range(3)` with a fixed-point
   > break rather than recursing."

## 4.9 Complexity smells in this repo, with fixes

Four honest findings. Naming your own hot spots, with the fix and the reason it has not been done, is
worth more than any clean specimen.

**(a) The N+1 query — the one that actually matters** [LIMIT].
`app/agents/retrieval_agent.py:440-450`:
```python
for candidate in reranked.candidates:
    page_image = await fetch_page_image_fn(db=db, candidate=candidate, ...)
    if page_image is not None:
        page_images.append(page_image)
```
One database round-trip **per reranked candidate**, sequentially awaited. With
`rerank_top_n = 5` that is 5 round-trips where 1 would do, and each carries a `traced` decorator, so
it is 5 more trace-row writes as well. The fix has two levels: batch it —
`WHERE (document_id, page_number) IN (...)` for all candidates at once, exactly the pattern
`app/api/v1/chat.py:823-827` already uses for citations (`bindparam(..., expanding=True)` then
`by_id = {row["chunk_id"]: row for row in rows}`) — or, if the per-candidate call must stay,
`asyncio.gather` them so the latency is one round-trip instead of five. **The batched version is the
right one**, and the pattern to copy is already in the repo. Why it survives: at `top_n = 5` the
absolute cost is small, and it is inside the agent rather than the hot cache path. But the *shape*
scales with a setting, which is what makes it worth fixing before someone raises `rerank_top_n`.

**(b) Quadratic string work in the grounding filter** [LIMIT].
`app/security/guardrails.py:172-213`:
```python
def lexical_grounding_passes(answer: str, source_texts: list[str]) -> bool:
    source_text = "\n".join(source_texts)
    sentences = [...]
    return max(_score_sentence(sentence, source_text) for sentence in sentences) >= 0.15

def _score_sentence(sentence: str, source_text: str) -> float:
    sentence_terms = set(re.findall(r"[A-Za-z0-9]+", sentence.lower()))
    source_terms = set(re.findall(r"[A-Za-z0-9]+", source_text.lower()))   # :209
    ...
    return len(sentence_terms & source_terms) / len(sentence_terms)
```
Line `:210` rebuilds `source_terms` — a full regex tokenisation and `.lower()` of the **entire
concatenated source text** — once per answer sentence. That is O(S × |source|) where S is the
sentence count. Hoisting the source tokenisation into the caller and passing the prepared set makes
it O(S + |source|). The set intersection was already the cheap part; the tokenisation is the cost.
With 5 cited chunks and a 10-sentence answer that is ~10 redundant tokenisations of several thousand
characters, on **every generated answer**, in the request path.

`app/security/numeric_grounding.py` has the same shape — claims × sentences — at a smaller
constant.

**(c) The magic threshold, again.** `:180`'s `>= 0.15` is the same unnamed literal from `18.1.2`,
here doing safety-critical work. Complexity and configurability are separate problems, but they are
in the same nine lines.

**(d) The counter-example, so the section is fair.** `_embed_with_reuse`
(`app/documents/chunking.py:213-278`, `18.4.4`) is the same author solving the same *category* of
problem — repeated work over a collection — correctly, with two hash-map layers, one batched query,
one provider call and a log line proving the saving. So the codebase demonstrably knows how to do
this; the smells above are places the discipline was not applied, not places it is absent.

| Smell | Location | Now | Fix | Becomes |
|---|---|---|---|---|
| N+1 page-image query | `retrieval_agent.py:440-450` | 5 round-trips | Batch with `expanding=True`, as `chat.py:823-827` does | 1 |
| Re-tokenised source | `guardrails.py:210` | O(S × \|source\|) | Hoist tokenisation to caller | O(S + \|source\|) |
| Claims × sentences | `numeric_grounding.py` | O(A × S) | Index claims by canonical unit | ~O(A + S) |
| *(counter-example)* | `chunking.py:213-278` | O(1) queries + O(1) calls | — | already right |

> **Panel line.**
> "My honest hot spots are an N+1 at `retrieval_agent.py:440` — one page-image query per reranked
> candidate, where the batched `expanding=True` pattern from `chat.py:823` would make it one — and
> `guardrails.py:210`, which re-tokenises the whole source text once per answer sentence, so an
> O(S × source) check that hoisting makes O(S + source). Neither is currently painful at
> `rerank_top_n = 5`, but both scale with a setting."

## 4.10 The honest gap: no graphs or trees

**There is no hand-rolled tree, graph, linked list, queue or heap in this codebase.** Say so plainly
— claiming otherwise is the fastest way to be caught. The structures in use are dicts, sets, lists,
tuples and dataclasses, plus indexes owned by Postgres. For a service whose real work is I/O, that
is the correct outcome: hand-written data structures here would be a warning sign, not a
qualification.

The closest analogues, offered as "what I'd point at if you asked me to find one":

| Classic structure | The nearest thing here |
|---|---|
| **Linked list** | The Alembic migration chain. Each version file holds `down_revision` pointing at its predecessor — `0016_semantic_cache_model_no_default.py:28` has `down_revision = "0015_trace_decisions"`. Eighteen nodes, traversed by following pointers, exactly a singly-linked list; `alembic upgrade head` is a traversal. |
| **Tree / hierarchy** | `Chunk.section_path` (`app/models.py:104`) — a *path-encoded* hierarchy. The document's heading tree is flattened into a string per chunk, so ancestry is a string prefix rather than parent pointers. This is the "materialised path" pattern, and it is deliberate: retrieval never needs to walk the tree, only to display and filter by path. |
| **Graph** | The HNSW index (`18.4.7`) is a proximity graph — built and traversed by pgvector, not by us. |
| **Queue** | `BackgroundTasks` (in-process, `documents/routes.py`) today; SQS in the documented production path `[PROD]`. |
| **Priority queue / heap** | Nothing. The candidate selection that would use one is a `sorted(...)[:limit]` (`hybrid_search.py:195-202`) — for n≈40 and k=20, sorting everything is simpler and no slower in practice than a heap. |

**Why `section_path` is the interesting answer.** A panel asking about trees is often asking whether
you can *choose* a representation. The materialised-path choice trades cheap ancestry queries
(`LIKE 'Chapter 3/%'`) for expensive structural edits (renaming a section rewrites every descendant
row). For a corpus that is ingested once and read many times, that trade is obviously right — and
being able to say *why* it is right is worth more than reciting a tree traversal.

## 4.11 Level 4 checklist

| Question | The `file:line` you should reach for |
|---|---|
| What is `n` in your system? | The table in `18.4.1` — different per layer |
| Show me a hash and say what enforces uniqueness. | `documents/routes.py:92` → `models.py:78` (`unique=True`) |
| Why normalise before hashing? | `cache/exact.py:31-38` |
| Show me hashing that is *not* for identity. | `chunking.py:807-816` (deterministic vectors), `security/auth.py:71` (HMAC) |
| Show me a set doing real work. | `generation/client.py:164-165` (intersection as a score) |
| Why not `list(set(candidates))`? | Order is the ranking — `orchestrator.py:140-148` |
| Show me an O(n·m) → O(n+m) fix. | `hybrid_search.py:183-193`; `chunking.py:213-278` |
| Explain your sort key. | `hybrid_search.py:195-202` — all three levels, including the UUID tie-break |
| Work RRF by hand. | The table in `18.4.6`, and the `2/(k+1)` bound |
| Where is your N+1? | `retrieval_agent.py:440-450` |
| Show me a recursion and its risk. | `tracing.py:115-126` — no depth limit |
| Do you have a tree? | No. `section_path` (`models.py:104`) is a materialised path; say why that's right |

---

# Part 5 — Distributed systems

## 5.0 What this system actually is

**Read this before any of the rest of Part 5.** The single fastest way to lose credibility in a
systems interview is to describe a prototype as a distributed system. So the honest baseline, stated
once:

| Claim | Status |
|---|---|
| One PostgreSQL store; no second datastore to keep in sync | [IMPL] |
| **Strongly consistent** — reads see committed writes, because there is one store | [IMPL] |
| Background ingestion runs **in-process** via FastAPI `BackgroundTasks` | [IMPL] [LIMIT] |
| Multiple app replicas are *anticipated* — hence Postgres advisory-lock leader election | [IMPL] |
| SQS, separate worker fleet, Redis, autoscaling | **[PROD] — documented in `DEPLOYMENT.md`, not built** |
| HIPAA compliance | **Never claimed. Not compliant.** |

**So why does Part 5 exist?** Two reasons. First, several genuinely distributed *problems* are
already live here — idempotency under retry, races between concurrent duplicate requests, leader
election across replicas, provider rate limits, partial failure inside a transaction — and the
repo has real code for each. Second, the panel will ask what happens when this grows, and the
difference between a good and a bad answer is whether you know the theory well enough to say which
parts you have solved and which you have only *documented*.

**Division of labour.** Part 5 teaches the *theory* and points at the code. The step-by-step
mechanism lives in the existing docs and is not restated here: `07` (Database & pgvector) for the
single-store and no-dual-write argument, `../interview-code-ownership/07_…` for security guardrails,
`../interview-code-ownership/08_…` for cache/idempotency/concurrency mechanics, `06.7` for the caching
implementation, `13` for failure modes and recovery,
`12` for the AWS deployment shape.

## 5.1 The eight fallacies of distributed computing

1. **Analogy.** Twelve branches of the same restaurant, coordinating by telephone. Every assumption
   that worked in one kitchen — *"I'll just shout to the grill"* — becomes a phone call that can be
   engaged, misheard, or answered by someone new.
2. **Plain English.** Eight things engineers assume about networks that are all false, and every one
   causes a specific class of outage.
3. **Technical.** L. Peter Deutsch listed seven at Sun Microsystems (1994); James Gosling added the
   eighth (~1997).
4. **Each fallacy, mapped to this repo:**

   | # | Fallacy | Where this repo meets it |
   |---|---|---|
   | 1 | **The network is reliable** | Defended for one provider: `_gemini_post_with_retry` catches `httpx.TransportError` and retries, with the docstring naming the real observed failure — *"a single DNS/connection blip … is a real failure mode on WSL2/Docker networking under load"* (`chunking.py:836-843`). [LIMIT] Not defended for OpenAI or Anthropic — see `18.5.5`. |
   | 2 | **Latency is zero** | Acknowledged: the whole two-tier cache exists because a generation round-trip is slow. Also the reason the duplicate-poller releases its connection between sleeps (`chat.py:519,528`). |
   | 3 | **Bandwidth is infinite** | `compact_chunk` (`retrieval/compaction.py:11`) trims chunk text to a token budget before sending; `_redact` (`tracing.py:115`) caps what is written to the trace. |
   | 4 | **The network is secure** | Partially: HMAC-signed session tokens (`security/auth.py:71`), input validation, security headers, prompt-injection neutralisation. [LIMIT] No TLS termination in the local stack, no mTLS between services — `[PROD]`. |
   | 5 | **Topology doesn't change** | Anticipated: `pg_try_advisory_lock` leader election (`singleton.py:32-68`) exists precisely because the replica count may change. |
   | 6 | **There is one administrator** | Faced honestly: three model providers, each with its own quotas, deprecations and outages, which is why `ModelStatus` exists at all. |
   | 7 | **Transport cost is zero** | Directly engineered: `blended_cost` routing (`model_router.py:55-61`), `compute_cost` per turn, `_embed_with_reuse` avoiding paid re-embedding. |
   | 8 | **The network is homogeneous** | The four provider dispatchers of `18.3.2` *are* this fallacy's refutation — three vendors with three auth schemes, three request shapes, three retry behaviours. Gemini needs `signature`/`native_id` echoed verbatim (`ingestion_agent.py:188-190`); the others do not. |
5. **Trade-off.** Defending against all eight is expensive, and a prototype that did so would not have
   shipped. The engineering judgement is *which* to defend: this repo defends 1 and 7 hardest
   (retries and cost), because those were the failures actually observed during ingestion.
6. **Panel line.**
   > "The fallacy this codebase paid for is 'the network is reliable' — a single 429 used to fail an
   > entire 659-page ingestion, which is why the Gemini client now retries transient errors with
   > backoff. The one I'd flag as unaddressed is homogeneity: three providers with three retry
   > behaviours, and only one of them actually retries."

## 5.2 CAP and PACELC

1. **Analogy.** The London and Nairobi branches can no longer reach each other. Either both keep
   serving from possibly-stale notes (available, inconsistent), or one stops serving until contact is
   restored (consistent, unavailable). You cannot have both while they are cut off.
2. **Plain English.** When a network splits a system in two, you must choose: keep answering with
   possibly-wrong data, or stop answering. You do not get to choose "neither".
3. **Technical.** Brewer's CAP theorem, formalised by Gilbert and Lynch (2002): under a network
   **P**artition you must sacrifice **C**onsistency or **A**vailability. The common misreading is
   "pick two of three" — partitions are not optional, so the real choice is CP or AP, **and only
   during a partition**. PACELC (Abadi, 2012) completes it: **P**artition → **A** or **C**;
   **E**lse (normal operation) → **L**atency or **C**onsistency.
4. **In this repo — and this is a "do not over-claim" section.** [IMPL]

   This system is **single-store and strongly consistent**. There is one PostgreSQL instance, so
   there is no replication boundary to partition and CAP does not bind in the way it would for a
   multi-node store. In PACELC terms it is **PC/EC** — trivially, by having nothing to trade.

   The corollary, which the repo's own docs make repeatedly (`07`, and
   `../interview-code-ownership/01_…`): **there is no dual-write inconsistency because there is only
   one store.** Vectors, text, chat history, cache and audit all live in the same Postgres, in the
   same transactions. A design with pgvector for embeddings and, say, Elasticsearch for lexical
   search would have to answer "what happens when one write succeeds and the other fails?" — and
   this one does not, because `chunks.embedding` and `chunks.content_tsv` are columns of the same
   row. `content_tsv` being a **generated, persisted** column (`models.py:125`) means Postgres itself
   guarantees the lexical index matches the text; it is not possible for them to disagree.

   Where partition tolerance *would* start to bind, honestly labelled `[PROD]`: the moment the
   documented production shape exists — SQS between API and workers, Redis for caching, a read
   replica for search — each of those is a new consistency boundary. A Redis cache is an AP store in
   front of a CP one, so cache staleness stops being a TTL question and becomes a correctness
   question.
5. **Trade-off.** One store is the reason consistency is easy and also the single point of failure:
   Postgres down means the whole system down, which `/health` reports as 503 (`18.5.11`). Every scale
   fix in `DEPLOYMENT.md` trades that simplicity for availability.
6. **Panel line.**
   > "I'd be careful not to over-claim here: this is a single-store, strongly consistent system, so
   > CAP doesn't really bind — in PACELC terms it's PC/EC by having nothing to trade. The design
   > consequence I *would* claim is that there's no dual-write problem, because the embedding and the
   > `tsvector` are columns of the same row and the `tsvector` is generated by Postgres. The moment we
   > add SQS or a Redis cache, each becomes a consistency boundary — and that's when a cache TTL turns
   > from a performance setting into a correctness one."

## 5.3 Idempotency

1. **Analogy.** The waiter is not sure the order got through and shouts it again. If the kitchen keys
   orders by ticket number, the second shout changes nothing. If it does not, the table gets two
   dinners.
2. **Plain English.** An idempotent operation can be performed twice and leave the same result as
   doing it once. Necessary because a client that times out cannot tell "it failed" from "it
   succeeded and the reply was lost".
3. **Technical.** Networks give **at-least-once** delivery, so retries are inevitable and duplicate
   *side effects* are the default hazard. The standard fix is a client-supplied or
   deterministically-derived key, with uniqueness enforced by the store. Note that idempotency and
   caching are different: idempotency is about not repeating an *effect*, caching about not repeating
   *work*.
4. **In this repo — the key insight is who enforces it.** [IMPL] [TEST]
   `app/api/v1/chat.py:125-133`:
   ```python
   turn_seq = await _next_turn_seq(db, session_id)
   idempotency_key = f"{session_id}:{turn_seq}"
   client_ip = get_client_ip(request)
   try:
       audit_id = await _claim_audit_row(db, session_id, idempotency_key, payload.message, client_ip)
       await db.commit()
   except IntegrityError:
       await db.rollback()
       return await _wait_for_duplicate(db, session_id, idempotency_key)
   ```
   **The uniqueness is enforced by the database, not by an application check.**
   `app/models.py:274` declares `idempotency_key: Mapped[str | None] = mapped_column(Text,
   unique=True)`, with a partial index at `:294-298` (`postgresql_where=text("idempotency_key IS NOT
   NULL")`). So the pattern is *insert and handle the failure*, not *check then insert* —
   because check-then-insert has a race between the check and the insert, and no amount of
   application code closes it. Two concurrent identical requests both attempt the insert; exactly one
   wins; the loser catches `IntegrityError` and becomes a poller.

   This is the single most transferable idea in Part 5: **make the database refuse, then handle the
   refusal.** The concurrency argument is won by a constraint, not by logic.

   **The contrast — content-addressed idempotency that deliberately is not a replay.**
   `app/documents/routes.py:94-112` looks similar (hash, look up, return the existing row) but its
   `else` branch at `:109-112` does something different:
   ```python
   if existing_document.status in ("indexed", "processing"):
       return { ... "deduplicated": True }
   else:
       # If a prior ingestion failed, clean it up and allow a fresh upload
       await db.delete(existing_document)
       await db.commit()
   ```
   A previously **failed** ingest is deleted and retried rather than replayed. That is the honest
   nuance: *idempotency does not mean "always return the cached result"*. It means the observable
   end state is the same as doing it once — and for a failed ingest, the correct end state is a
   fresh attempt, not a permanent tombstone of the failure.
5. **Trade-off** [LIMIT]. The chat key is **derived** (`session_id:turn_seq`), not client-supplied.
   Simpler — no header contract — but it means a client cannot express "this is a retry of *that*
   specific request", and `_next_turn_seq` is itself a read that can race. The `[PROD]` shape is a
   client-supplied `Idempotency-Key` header. Mechanism and the full race trace:
   `../interview-code-ownership/08_…`.
6. **Panel line.**
   > "Idempotency on `/chat` is enforced by a `UNIQUE` constraint on `idempotency_key`, not by an
   > application check — we insert and catch `IntegrityError`, because check-then-insert has a race
   > that application code can't close. The loser of the race polls for the winner's answer. And on
   > uploads it's content-addressed, where the interesting case is that a *failed* prior ingest is
   > deleted and retried rather than replayed — idempotency means the same end state, not always
   > returning the cached one."

## 5.4 Races and coordination

1. **Analogy.** Two cooks reach for the last portion. Either you have a rule about who takes it, or
   you have an argument. And the cook who loses should step away from the counter, not stand there
   blocking it.
2. **Plain English.** When two things happen at once, you need a rule that picks a winner — and the
   loser needs somewhere useful to go.
3. **Technical.** A race condition is when correctness depends on timing you do not control.
   Coordination primitives: locks (mutual exclusion), leases (locks that expire), and optimistic
   concurrency (try, detect conflict, retry). **Leader election** is the specific case of "exactly one
   process should do this job".
4. **In this repo.** [IMPL] [TEST]

   **(a) The loser polls, and releases its connection while doing so.**
   `app/api/v1/chat.py:515-534 _wait_for_duplicate` — 40 iterations of 0.25 s, and the detail worth
   the whole section is `:519, 525-528`:
   ```python
   await db.close()
   await asyncio.sleep(0.25)
   ```
   with the comment:

   > Release the pooled connection for the duration of the sleep. A burst of duplicate polls must not
   > each pin a connection while doing nothing; the next iteration's query re-acquires one. Without
   > this, N concurrent retries hold N idle connections.

   The pool is `pool_size=10, max_overflow=20` (`database.py:21`), so 30 duplicate pollers sleeping
   with connections held would **exhaust the pool and stall unrelated requests**. This is the
   distinctive class of distributed bug: not incorrect output, but a *resource* held during a wait,
   turning one slow request into a system-wide stall. And the loser is not left hanging — after 10
   seconds it returns `202` with `Retry-After: 2` and `status: in_flight` (`:530-534`), which is a
   protocol answer rather than a timeout.

   **(b) Leader election via Postgres advisory locks.**
   `app/scheduling/singleton.py:32-68 run_singleton`:
   ```python
   got_lock = bool((await db.execute(text("SELECT pg_try_advisory_lock(:lock_id)"), ...)).scalar_one())
   if not got_lock:
       logger.info("scheduler.skip job=%s reason=not_leader", job_name)
       return False
   try:
       await job_coro(db)
       return True
   finally:
       ...unlock...
   ```
   Four things done right in 37 lines: `pg_try_advisory_lock` is **non-blocking** (it returns false
   rather than queueing, so a follower skips instead of piling up); the unlock is in a `finally`, so a
   crashing job still releases; `if not db.is_active: await db.rollback()` before unlocking, because
   a failed transaction cannot execute the unlock statement otherwise; and a failed unlock is
   *logged as a warning and re-raised* rather than swallowed. `JOB_LOCK_OFFSETS` (`:18-24`) gives each
   job family a distinct lock id derived from one base key, so the five scheduled jobs do not contend
   with each other.

   No extra infrastructure — the lock is in the database everything already talks to, which is the
   right trade at this scale versus adding Redis or ZooKeeper.
5. **Trade-off** [LIMIT]. Advisory locks are held for the **session's** lifetime, so a process that
   hangs without dying holds the lock indefinitely — there is no lease or TTL. A wedged leader means
   the job silently stops running, and nothing currently alerts on "job has not run since". That is
   the honest gap, and the `[PROD]` fix is a lease with a heartbeat plus an alert on staleness.
6. **Panel line.**
   > "Two races, two mechanisms. On duplicate `/chat` requests the loser polls — and closes its
   > pooled connection between sleeps, because 30 pollers holding idle connections would exhaust a
   > 10+20 pool and stall unrelated requests. For scheduled jobs it's leader election with
   > `pg_try_advisory_lock`, non-blocking so followers skip, unlocked in a `finally`. The gap is that
   > advisory locks have no lease, so a hung leader stops the job silently."

## 5.5 Retries, backoff, jitter, circuit breakers

1. **Analogy.** The supplier's line is engaged. Redial immediately, forever, and you are part of the
   problem. Wait a little longer each time and you get through. But if the supplier has actually shut
   down, redialling for two minutes on every order stops your kitchen too — at some point you take
   them off the menu.
2. **Plain English.** Retry transient failures with increasing waits. Add randomness so callers do not
   retry in unison. And stop retrying entirely when the dependency is clearly down.
3. **Technical.** Four distinct ideas, commonly conflated:
   - **Retry** — try again on a *transient* failure. Requires classifying errors: retry 429 and 5xx,
     never a 400 or a 401.
   - **Exponential backoff** — double the wait each attempt, so load falls as failures persist.
   - **Jitter** — randomise the wait. Without it, N clients failing simultaneously retry
     simultaneously forever: the **thundering herd**.
   - **Circuit breaker** — after *k* consecutive failures, fail fast for a cooldown instead of
     retrying, then let one probe through. Without a breaker, retries **amplify** an outage: N
     clients × M attempts of load onto a dependency that is already failing.
4. **In this repo — the flagship.** `app/documents/chunking.py:819-880 _gemini_post_with_retry`
   [IMPL] is genuinely good code, and its docstring (`:826-843`) explains the *arithmetic*:

   > The backoff climbs to 60 s and runs enough attempts (2+4+8+16+32+60 ≈ 122 s of waiting) that a
   > request stuck behind a per-minute quota can wait the window out instead of giving up inside it —
   > the failure mode that a 5-attempt/30 s cap could not recover from.

   That is the whole discipline in one sentence: **the retry budget was derived from the dependency's
   actual window** (a per-minute quota), not picked as a round number. Also present:
   - `max_attempts: int = 7`, `delay = 2.0`, `delay = min(delay * 2, 60.0)` — capped exponential
     backoff.
   - Correct error classification: `if response.status_code == 429 or response.status_code >= 500`
     retries; anything else falls through to `response.raise_for_status()` and **raises
     immediately**. A 400 is a bug in our request and retrying it is pure waste.
   - `httpx.TransportError` retried like a 5xx (`:850-864`), with the docstring naming the observed
     cause: DNS/connection blips on WSL2/Docker under load, which are *not* status codes because they
     are raised from `client.post`.
   - **`Retry-After` honoured**: `wait = _retry_after_seconds(response) or delay` (`:868`) — the
     server's own instruction beats our guess. `_retry_after_seconds` (`:883`) tolerates a
     non-numeric header by returning `None` rather than raising.
   - Every retry logs status, attempt number and sleep duration — so a stalled ingestion is
     diagnosable from logs.
5. **Three honest gaps** [LIMIT]:

   **(a) No jitter.** The backoff is deterministic: 2, 4, 8, 16, 32, 60. Ten batches that hit the
   quota at the same moment will retry at the same moments, repeatedly — a self-inflicted thundering
   herd against the very quota they are waiting on. The fix is one line:
   `await asyncio.sleep(delay * (0.5 + random.random()))`.

   **(b) No circuit breaker anywhere in the codebase.** Spell out the consequence:
   *retries without a breaker amplify an outage.* If Gemini is down rather than throttling, **every**
   request pays the full ~122 s budget independently before failing. Ten concurrent ingestions means
   ten × 122 s of pointless waiting and 70 doomed requests. A breaker would fail the 3rd through
   1,000th call instantly and probe once per cooldown. This is the most important thing to volunteer
   in this section, because a breaker is precisely the thing a production system needs and this one
   does not have.

   **(c) Retry asymmetry.** Only the Gemini path retries. OpenAI and Anthropic calls have no retry
   wrapper at all, so identical transient failures behave completely differently depending on which
   provider `resolve()` happened to pick — and that choice depends on which API keys are configured.
   Combined with `18.2.7`'s finding that `_gemini_post_with_retry` is a *private* function imported
   across three modules, the fix is the same one: promote it to a shared, provider-agnostic
   `post_with_retry` in a `providers/` module, add jitter and a breaker there, and route all three
   providers through it.
6. **Panel line.**
   > "The Gemini retry path is the best code in the repo: seven attempts, capped exponential backoff,
   > it honours `Retry-After`, retries 429/5xx and transport errors but raises immediately on other
   > 4xx — and the budget was derived from the provider's per-minute window, about 122 seconds total.
   > Three gaps I'd name before anyone asks: no jitter, so batches retry in unison; **no circuit
   > breaker anywhere**, which means retries amplify an outage and every request pays the full 122
   > seconds independently; and only Gemini retries at all, so behaviour depends on which key happens
   > to be configured."

## 5.6 Backpressure and rate limiting

1. **Analogy.** *"We're full — book for eight-thirty"* is better than accepting forty covers and
   serving all of them badly. And when the supplier says one order a minute, you pace your own
   ordering rather than being cut off.
2. **Plain English.** Rate limiting protects you from callers. Backpressure is telling callers to slow
   down instead of collapsing. Client-side pacing protects your *dependencies* from you.
3. **Technical.** Inbound algorithms: fixed window (simple, allows a 2× burst at the boundary),
   sliding window, token bucket (allows controlled bursts), leaky bucket. Backpressure is the *signal*
   — HTTP 429 with `Retry-After` — that pushes the queue back to the client rather than letting it
   grow in your memory.
4. **In this repo — both directions.** [IMPL] [TEST]

   **Inbound**, `app/security/rate_limit.py:29-41 enforce_chat_rate_limit` — two **independent**
   limits, and the order matters:
   ```python
   session_count = await _count_session_rows(db, session_id)
   if session_count > settings.rate_limit_per_session_per_hour:      # 30/hour
       raise RateLimitExceededError("Rate limit exceeded for this chat session.", retry_after)
   ip_count = await _count_ip_rows(db, client_ip)
   if ip_count > settings.rate_limit_per_ip_per_hour:
       retry_after = await _retry_after_for_ip(db, client_ip)
       raise RateLimitExceededError("Rate limit exceeded for this client IP.", retry_after)
   ```
   Two limits because they defend different things: per-session stops one conversation running away;
   per-IP stops someone minting fresh sessions to evade it. It is a **fixed window** implemented by
   counting rows in `query_audit_log` within `rate_limit_window_seconds` — no extra store, and the
   audit log was already being written.

   **The `Retry-After` correctness bug worth telling as a story.** The comment at `:36-38` records it:

   > Retry-after for an IP breach must be computed from the IP's own window, not the session's. A
   > fresh session sharing a saturated IP has no session rows, so the old session-based value returned
   > the full window instead of the true wait.

   Two near-identical SQL functions exist — `_retry_after_for_session` (`:80`) and
   `_retry_after_for_ip` (`:99`) — each computing *"seconds until the oldest request in this window
   ages out"* from the relevant window. The lesson is general: **a `Retry-After` computed from the
   wrong window is worse than none**, because clients trust it and back off for longer than needed.
   And the correct value is derived from data (`min(created_at) + window - now()`), not from the
   window constant.

   **Outbound**, `app/documents/chunking.py:196-199` — client-side pacing so *we* do not trip the
   provider's quota:
   ```python
   if rpm > 0 and index < len(batches) - 1:
       await asyncio.sleep((len(window) / rpm) * 60.0)
   ```
   Note `rpm > 0` makes pacing switchable off for a paid tier, and skipping the pause after the final
   batch is a small correctness detail (nothing follows it). This is the same code that creates the
   Liskov problem in `18.3.3` — a design decision can be right locally and awkward globally, and
   saying so is more convincing than defending it as flawless.
5. **Trade-off** [LIMIT]. A fixed window allows a **2× burst at the boundary**: 30 requests in the
   last second of one hour and 30 in the first second of the next. A sliding window or token bucket
   would smooth it. Also, both limits cost a `COUNT(*)` query per request — cheap given an index, but
   it is database work on the hot path, which is exactly why the `[PROD]` answer is Redis. And the
   limits are per-process-agnostic *only because* they are stored in shared Postgres — an in-memory
   counter would break the moment there were two replicas.
6. **Panel line.**
   > "Two independent inbound limits — per session and per IP, because otherwise you evade the
   > session limit by minting sessions — implemented as a fixed window over rows already in
   > `query_audit_log`, so no extra store. The subtlety is `Retry-After`: it's computed from the
   > *breached* window's oldest row, because a fresh session on a saturated IP has no session rows and
   > the session-based value used to tell clients to wait the full hour. Outbound, the embedding
   > client paces itself under the provider's quota. The known weakness is that a fixed window allows
   > a 2× boundary burst."

## 5.7 Timeouts and deadlines

1. **Analogy.** A ticket with no time limit sits on the pass forever, holding a plate, a burner and a
   cook's attention.
2. **Plain English.** Every call to something you do not control needs a time limit, and the whole
   request needs an overall budget — otherwise one slow dependency holds resources indefinitely.
3. **Technical.** A **timeout** bounds one operation. A **deadline** (or budget) bounds the whole
   request and is *propagated* to each downstream call, so five 30 s timeouts cannot add up to 150 s.
   Timeouts interact with retries multiplicatively: 7 attempts × a 30 s timeout is a 210 s worst case
   from a single call site.
4. **In this repo.** [IMPL] [LIMIT] Timeouts exist per-call inside the provider clients, and the
   retry budget is explicitly reasoned about (~122 s of waiting, `18.5.5`). Two honest gaps:
   - **Every timeout is a hardcoded literal.** None of them is in `settings.py` — so tuning any of
     them for a slow network requires a code change and a deploy. This is `18.1.2` again, in the place
     it matters most operationally.
   - **There is no end-to-end request budget on `/chat`.** The endpoint can legitimately do: cache
     lookup → retrieval (vector + lexical + rerank) → possible query expansion → generation →
     grounding checks → persistence, each with its own timeout and one of them retrying seven times.
     Nothing measures the total and gives up. `started = time.monotonic()` at `chat.py:121` exists —
     but it is used for *latency reporting*, not for enforcement. The fix has a natural shape given
     that variable already exists: check remaining budget before each expensive stage and degrade to
     a no-answer rather than continuing.
5. **Trade-off.** Aggressive deadlines convert slow successes into failures, and for a generation call
   that legitimately takes 20 s, an over-tight budget makes the product worse. The right design is a
   generous total budget that is *enforced*, with the stage order arranged so that the cheap
   deterministic work happens first — which the pipeline already does (the pre-retrieval evidence
   gate refuses external-fact questions before spending anything).
6. **Panel line.**
   > "Per-call timeouts exist but every one is a hardcoded literal rather than a setting, and there's
   > no end-to-end budget on `/chat` — retrieval, expansion, generation and a seven-attempt retry can
   > each take their own time with nothing measuring the total. `chat.py:121` already captures
   > `time.monotonic()` for latency reporting, so the fix is to check remaining budget before each
   > expensive stage and degrade to a no-answer instead of continuing."

## 5.8 Caching theory

1. **Analogy.** Mise en place. Prep once, serve many times. The hazard is not the prep — it is the
   prep that is no longer what the recipe says, sitting there looking perfectly good.
2. **Plain English.** A cache stores an expensive result so the next identical request is cheap. The
   hard part is never the storing; it is knowing when what you stored has become wrong.
3. **Technical — the taxonomy this repo implements but does not name.** Worth knowing as vocabulary,
   because a panel may use the terms:

   | Concept | Meaning | This repo |
   |---|---|---|
   | **Cache-aside** | App checks cache, misses, computes, writes back | Yes — `answer_with_cache` (`cache/service.py:34`) takes the pipeline as a `FullPipelineFn` thunk and calls it only on a miss |
   | **Write-through / write-back** | Writes go through (or later) to the cache | Not used — nothing writes answers except the read path |
   | **TTL eviction** | Entries expire by age | Exact cache: `expires_at` set from `exact_cache_ttl_seconds` (`cache/exact.py:76`), deleted by the hygiene job |
   | **LRU eviction** | Least-recently-used entries dropped at a size cap | Semantic cache: `hygiene.py:14-27` deletes rows beyond `semantic_cache_max_rows` `ORDER BY last_used_at DESC OFFSET :max_rows` |
   | **Hit ratio economics** | Value = hit_ratio × cost_per_miss | The reason two tiers exist: an exact hit costs one indexed lookup, a semantic hit costs one embedding, a miss costs retrieval + generation |
   | **Thundering herd / cache stampede** | Many simultaneous misses on the same key all compute it | Partly mitigated *by accident*: `/chat`'s idempotency race means duplicate identical turns poll rather than all generating (`18.5.3`) — but two *different* sessions asking the same question do both generate |
   | **Invalidation** | Knowing when an entry is wrong | The hard problem — see below |

   **Two-tier design**: exact (normalised-hash lookup, `18.4.2`) then semantic (embed the query, HNSW
   nearest-neighbour over past queries, accept above a similarity threshold). Cheap-and-exact first,
   expensive-and-fuzzy second. The semantic tier is scoped by `embedding_model` so vectors from two
   models are never compared — which is exactly what migration `0016` protects (`18.5.12`).

4. **Invalidation — the honest gap** [LIMIT]. Cache entries record `source_doc_ids`, and the hygiene
   job (`app/cache/hygiene.py:11-57`) removes entries whose source documents have been **deleted**:
   both cache tables get an `EXISTS (SELECT … unnest(source_doc_ids) … WHERE NOT EXISTS (SELECT 1
   FROM documents …))` sweep (`:28-57`). Good — deletion is handled.

   **But content change is not.** If a document is re-uploaded with corrected content, it is a new
   `content_hash` and therefore a new document row, so cached answers citing the *old* document
   remain valid-looking until their TTL expires — and in a clinical-guidance system, a stale answer
   citing a superseded protocol is the highest-severity failure mode in the whole design. The
   mitigations that do exist: a TTL bounds the staleness window, `source_chunk_ids` on `CacheHit`
   (`cache/exact.py:28`) means the Sources list is rebuilt from live chunk metadata on every hit
   rather than served from the cached copy, and refusals are deliberately **not cached** (`eligible`
   gate at `exact.py:74-75`). The `[PROD]` fix is a corpus-version token in the cache key, so any
   ingestion invalidates every prior answer — which `06_…:88` already identifies as the same change
   needed for multi-tenancy.
5. **Trade-off.** Every cache is a bet that staleness costs less than latency. For clinical guidance
   that bet needs an explicit TTL and an explicit invalidation story, which is why the honest answer
   here is "TTL plus deletion sweep, no content-change invalidation" rather than "we cache answers".
6. **Panel line.**
   > "It's cache-aside, two tiers: exact on a normalised query hash, then semantic on query
   > embeddings, scoped by embedding model so vectors from two models never get compared. Eviction is
   > TTL for exact and LRU-by-`last_used_at` for semantic. The gap I'd name first is invalidation:
   > the hygiene job clears entries whose documents were *deleted*, but a corrected re-upload is a new
   > document, so cached answers citing the old one live until TTL. For clinical guidance that's the
   > highest-severity failure mode, and the fix is a corpus-version token in the cache key."

Mechanism, table shapes and the nine cache-status traces: `06.7` and
`../interview-code-ownership/08_…`.

## 5.9 Transactions, atomicity, partial failure

1. **Analogy.** An order is served complete or not at all. Nobody wants the main course and a note
   apologising for the missing vegetables. And a spillage while plating dessert must not force the
   whole table's meal to be remade.
2. **Plain English.** A transaction makes several database changes succeed together or not at all.
   The subtlety: in Postgres, one *failed statement* poisons the entire transaction, so catching the
   Python exception is not enough.
3. **Technical.** ACID. The specific mechanism here is a **SAVEPOINT**: a nested marker you can roll
   back to without abandoning the outer transaction. In PostgreSQL, after a statement errors the
   session is in a failed state and every subsequent statement raises `InFailedSQLTransactionError`
   until rollback — so a "best-effort" write inside a real transaction *must* be savepoint-scoped or
   it takes the real work down with it.
4. **In this repo — the best distributed-systems lesson in the codebase.**
   `app/agents/tracing.py:137-201 record_decision` [IMPL] [TEST]. Its docstring at `:159-166` is
   worth reading almost verbatim in a panel:

   > The write runs inside a SAVEPOINT, and that is load-bearing, not defensive dressing. This runs
   > inside the caller's transaction (the ingestion or chat transaction). When several documents
   > ingest at once, concurrent inserts into `agent_trace_log` can deadlock — Postgres kills one.
   > Catching the Python exception is not enough: the killed statement leaves the *whole outer
   > transaction* aborted, so the caller's very next statement fails with
   > `InFailedSQLTransactionError` and the real work is lost to a dropped audit row. `begin_nested()`
   > scopes the failure to the savepoint, which rolls back on its own, leaving the outer transaction
   > healthy to finish the ingestion.

   The code is `async with db.begin_nested():` at `:171`, wrapped in `try/except Exception` at
   `:170/:200` that logs and swallows — with the stated priority at `:156-157`: *"losing
   observability is strictly better than losing the answer."*

   **And it has a regression test that encodes the reasoning**, `app/tests/test_audit_trail.py:211`:
   ```python
   async def test_a_failed_trace_write_does_not_poison_the_caller_transaction(db_session) -> None:
       ...
       await record_decision(db_session, ..., document_id=uuid4())  # FK violation inside the savepoint
       # The outer transaction must still be usable. Before the savepoint fix this raised
       # InFailedSQLTransactionError.
       ok = (await db_session.execute(text("SELECT 1"))).scalar_one()
       assert ok == 1
   ```
   It forces the failure with a foreign-key violation, then asserts the session still works. The test
   name is a sentence, the docstring explains the failure mode, and the comment records what used to
   happen. **This is what "we learned it in production and wrote it down" looks like**, and it is a
   better answer to "tell me about a hard bug" than any anecdote.
5. **Trade-off, and a gap the guide found while verifying itself** [LIMIT].

   Savepoints are not free — each is a nested transaction with its own overhead, and one per traced
   decision on the hot path is a measurable cost for observability. Swallowing the exception also
   means a persistently failing trace write is *silent* except for a log line; nothing counts dropped
   traces or alerts on them. And the wider `[LIMIT]` from `18.3.1` applies: seven commit points across
   `chat()` means atomicity boundaries are a property of a 260-line function rather than a design.

   **But the sharpest finding is an asymmetry inside this very module.** There are two trace writers:
   - `record_decision` (`:137-201`) — savepoint-protected (`begin_nested()` at `:171`) *and* wrapped
     in `try/except Exception` that logs and swallows (`:200-201`).
   - `_write_trace_row` (`:62-113`) — **neither**. No savepoint, no `try/except`. And `traced` calls
     it from inside a `finally` block (`:42-54`).

   So the exact failure mode that `record_decision`'s docstring describes so well is *unprotected* in
   its sibling. Two consequences, both worse for being in a `finally`: a deadlocked or FK-violating
   tool-trace insert leaves the **outer transaction aborted**, so the caller's next statement dies
   with `InFailedSQLTransactionError` — and because it raises from a `finally`, it **replaces any
   exception already in flight**, so the original error is lost and the traceback points at the audit
   write instead of the real failure. The fix is to give `_write_trace_row` the same two wrappers its
   sibling already has, and `test_audit_trail.py:211` is the template for the regression test.

   This is worth volunteering unprompted, because the reasoning for the fix is already written down in
   the same file — it just was not applied to both writers.
6. **Panel line.**
   > "The lesson I'd lead with is that catching a Python exception isn't enough in Postgres — a failed
   > statement aborts the whole transaction, so the caller's next statement dies with
   > `InFailedSQLTransactionError`. `record_decision` runs in `begin_nested()`, a SAVEPOINT, so a
   > deadlocked audit insert rolls back alone and the ingestion still completes. There's a regression
   > test named after that exact property, and the priority is explicit: losing observability beats
   > losing the answer. What I'd fix is that the *other* writer in the same module,
   > `_write_trace_row`, has neither the savepoint nor the `try/except` — and it's called from a
   > `finally`, so it can both poison the transaction and replace the exception that was already in
   > flight."

## 5.10 Graceful degradation

1. **Analogy.** The wood oven is out. You do not close the restaurant — you serve the rest of the
   menu and **tell the table** the pizza is off. What you never do is serve them something else and
   let them assume it is what they ordered.
2. **Plain English.** When a dependency is missing, keep working at reduced capability and say so
   plainly.
3. **Technical.** Degradation is a spectrum: fail closed (refuse), fail open (proceed unprotected —
   usually wrong for a security control), or degrade with disclosure. The distinguishing question is
   *who finds out*. Silent degradation is the dangerous one, because it moves a technical failure into
   the user's judgement of the product without their knowledge.
4. **In this repo.** [IMPL] The written policy is in `app/core/model_router.py:16-21`:

   > **Missing or bad keys degrade, they never crash — and the user is told.** The local fallbacks
   > cannot interpret a question; they can only extract sentences that share words with it. That is a
   > legitimate offline mode, but presenting its output as if a model had reasoned over the documents
   > would be dishonest, so `/chat` returns a `model_status` the UI renders as a plain-language notice.

   Implemented as a four-way matrix in `current_status()` (`:178-189`):

   | Chat model | Embedding model | `mode` | Notice |
   |---|---|---|---|
   | ✗ | ✗ | `degraded` | `BOTH_NOTICE` |
   | ✗ | ✓ | `degraded` | `NO_MODEL_NOTICE` |
   | ✓ | ✗ | `degraded` | `NO_SEARCH_NOTICE` |
   | ✓ | ✓ | `full` | `None` |

   Three details make this more than a status flag. The notices (`:159-175`) are written **for a
   non-technical reader** — the comment at `:156-157` says so explicitly: *"this is shown in the chat
   window to someone who does not know what an embedding or a language model is, only that the answer
   might be worse than usual."* They name the remedy (*"Ask the developer/administrator to set up an
   AI model API key"*), so the notice is actionable rather than an apology. And `is_real_key`
   (`:91-101`) exists because **a placeholder is truthy**: without it, the `.env.example` string
   `your-api-key-here` selects a hosted client that fails on every call, which *"reads as a broken
   system rather than an unconfigured one."*

   **The point worth making out loud:** an observable degradation is an *engineering value
   judgement*, not a technical necessity. Nothing forced this system to tell the user; hiding the
   fallback would have been less code and would have demoed better. The decision to surface it is the
   thing to defend.
5. **Trade-off** [LIMIT]. Degradation paths are code that runs rarely and therefore rots quietly —
   the deterministic generator and hash embeddings are exercised by tests but never by users, so a
   regression there could sit undetected. And there is a fair argument that a system which cannot
   answer well should refuse rather than answer badly with a notice; the counter-argument is that the
   notice plus real citations still lets a reader verify the extracted sentences themselves.
6. **Panel line.**
   > "The policy is written into the router's docstring: degrade, never crash, and tell the user.
   > `current_status()` returns a four-way matrix and the notices are written for someone who doesn't
   > know what an embedding is, naming the fix. There's also `is_real_key`, because a placeholder key
   > is *truthy* — without it you'd select a hosted client that fails every call and looks like a
   > broken system rather than an unconfigured one. Surfacing degradation is a value judgement, not a
   > technical requirement, and it's the decision I'd defend hardest."

## 5.11 Health checks

1. **Analogy.** *"Are you open?"* answered by someone who actually looked at the kitchen, not by the
   sign on the door.
2. **Plain English.** A health endpoint tells an orchestrator whether to send traffic here. It must
   check the things the service actually needs.
3. **Technical.** Three distinct checks, commonly conflated: **liveness** (is the process alive? if
   not, restart it), **readiness** (can it serve traffic *now*? if not, remove from the load
   balancer), and **startup** (has it finished booting?). A liveness check that verifies a database
   is actively harmful — a database blip restarts every replica, which is a self-inflicted outage.
4. **In this repo.** `app/home/routes.py:78-89` [IMPL]:
   ```python
   @router.get("/health")
   async def health() -> JSONResponse:
       """Return backend/database health for Docker and load-balancer checks."""
       ...
           await session.execute(text("SELECT 1"))
       ...
           status_code=503,
           content={"status": "unhealthy", "database": "unavailable", "error": str(exc)},
   ```
   Two things right: it runs a **real query**, not a process check — a service whose database is
   unreachable cannot serve `/chat`, so reporting `ok` would be a lie. And the failure body is
   **diagnostic**: `503` plus `database: unavailable` plus the exception string, so whoever is paged
   knows which dependency broke without opening logs.
5. **Trade-off** [LIMIT]. There is **no readiness/liveness split** — one endpoint serves both, wired
   into Docker's healthcheck. So a transient database blip marks the container unhealthy and can
   trigger a restart, when the correct response is "stop routing traffic here for a moment". The
   `[PROD]` shape is `/health/live` (process only) and `/health/ready` (dependencies). Also, returning
   `str(exc)` is a small information-disclosure trade — useful internally, and something you would
   gate behind a non-public route before exposing this on the internet.
6. **Panel line.**
   > "`/health` runs a real `SELECT 1` and returns 503 with `database: unavailable` and the error
   > string, so the failing dependency is named. The gap is that there's no liveness/readiness split
   > — one endpoint feeds Docker's healthcheck, so a database blip can restart the container when the
   > right answer is to stop routing to it. I'd also gate the raw exception string before exposing
   > this publicly."

## 5.12 Schema evolution

1. **Analogy.** Changing the recipe cards while service continues. Every branch must be able to read
   the new card *and* the old one during the changeover.
2. **Plain English.** A migration changes the database structure. In a running system, code and schema
   change at different moments, so each change has to be safe in both orders.
3. **Technical.** Migrations should be **forward-only in practice**, **backwards-compatible during
   deploy** (the expand/contract pattern: add nullable column → deploy code that writes it →
   backfill → make it required → later drop the old one), and **reviewable** — the diff must show
   intent. A migration that locks a large table is an outage.
4. **In this repo.** Eighteen migrations, `0001` → `0018`, chained by `down_revision` pointers
   (`18.4.10`). The model specimen is
   `alembic/versions/0016_semantic_cache_model_no_default.py` [IMPL], and it is worth studying
   because the *reasoning* is 21 lines and the *change* is one:
   ```python
   def upgrade() -> None:
       op.execute("ALTER TABLE semantic_cache ALTER COLUMN embedding_model DROP DEFAULT")

   def downgrade() -> None:
       op.execute("ALTER TABLE semantic_cache "
                  "ALTER COLUMN embedding_model SET DEFAULT 'text-embedding-3-small'")
   ```
   The docstring (`:1-21`) explains a **correctness** migration, not a feature:

   > `semantic_cache.embedding_model` exists for exactly one reason: to stop a vector produced by one
   > embedding model being compared against a vector produced by another. Cosine distance between two
   > different embedding spaces is a number with no meaning, and a semantic cache that returns such a
   > "hit" serves a stale answer to an unrelated question.
   >
   > The column shipped with `DEFAULT 'text-embedding-3-small'`, which defeats that guarantee. Any
   > INSERT that omits the column does not fail — it silently labels its vectors as OpenAI's model. On
   > a Gemini deployment that means Gemini vectors filed under an OpenAI label… The failure is
   > invisible: no error, no log, just occasional wrong answers served from cache.
   >
   > Dropping the default converts that silent mislabel into a NOT NULL violation: loud, immediate,
   > and impossible to ship.

   Four things to point at: **a default was a bug, not a convenience** — it turned a required
   correctness label into an optional one; the fix **converts silent wrongness into a loud failure**,
   which is the single most useful instinct in this whole guide; it cites the correct shape already in
   the codebase (`chunks.embedding_model` has no default); and it states why existing rows are safe
   (`write_semantic_cache` has always passed the column explicitly), so the migration needs no
   backfill. Plus a **genuine `downgrade()`** — not a `pass`.
5. **Trade-off** [LIMIT]. Alembic's linear chain means two developers branching from the same head
   produce two migrations with the same `down_revision` and a merge conflict that is fiddly to
   resolve. And migrations here are run manually rather than gated in a deploy pipeline
   (`11` covers what CI does and does not do). Nothing in the current set is an
   online-DDL hazard, but `CREATE INDEX` on `chunks` at corpus scale would want
   `CONCURRENTLY` — worth saying before someone asks.
6. **Panel line.**
   > "Migration `0016` is the one I'd show: 21 lines of reasoning for a one-line change. A column
   > default was silently mislabelling Gemini vectors as OpenAI's model, so the semantic cache could
   > compare vectors across embedding spaces and serve a confident wrong answer with no error
   > anywhere. Dropping the default turns that silent mislabel into a NOT NULL violation. Turning
   > silent wrongness into loud failure is the instinct I'd most want to be judged on."

## 5.13 Level 5 checklist

| Question | Your answer |
|---|---|
| Is this a distributed system? | No — single store, strongly consistent. Background work is in-process. Distributed shape is `[PROD]` |
| Where does CAP bind? | It doesn't, yet. No dual-write because embedding and `tsvector` are columns of one row |
| How do you get idempotency? | `UNIQUE` constraint + catch `IntegrityError`, never check-then-insert (`chat.py:125-133`, `models.py:274`) |
| What does the losing racer do? | Polls, **releasing its pooled connection between sleeps** (`chat.py:519,525-528`), then 202 + `Retry-After` |
| How do you stop two replicas running one job? | `pg_try_advisory_lock`, non-blocking, unlocked in `finally` (`singleton.py:32-68`) |
| Show me your retry policy. | `chunking.py:819-880` — 7 attempts, capped backoff, honours `Retry-After`, raises on non-429 4xx |
| What's missing from it? | Jitter; **a circuit breaker anywhere**; and OpenAI/Anthropic don't retry at all |
| How do you shed load? | Fixed-window per-session and per-IP limits, `Retry-After` from the breached window (`rate_limit.py:29-41, 99-116`) |
| What happens on partial failure? | SAVEPOINT via `begin_nested()` (`tracing.py:171`), with a regression test named after the property |
| What happens with no API keys? | Degrade with a plain-language notice; four-way `ModelStatus` matrix (`model_router.py:178-189`) |
| Is your health check right? | Real `SELECT 1`, 503 with a named dependency — but no liveness/readiness split |
| Show me a migration you're proud of. | `0016` — a default was a bug; the fix makes silent wrongness loud |

---

# Part 6 — Synthesis: one question, every principle

**What this is.** One question — *"What is the recommended dose?"* — followed from HTTP request to
cited answer, annotated at each hop with **which fundamental is doing the work**. It is a
*fundamentals overlay*, not a re-trace: the 50-step mechanical walkthrough already exists in
`../interview-code-ownership/03_…` and this deliberately does not restate it. Read that document for
*what happens*; read this for *why the code is shaped that way*.

**Why this is the most valuable section for a panel.** Parts 1–5 teach principles one at a time,
which is how you learn them and not how you are asked about them. A panel asks *"walk me through a
request"* and then interrupts with *"why is that a separate function?"*. This section is the rehearsal
for the interruption.

| # | Hop | `file:line` | Fundamental doing the work |
|---|---|---|---|
| 1 | `POST /api/v1/chat` arrives; body size and null bytes checked before any route runs | `security/guardrails.py:62-97` | **Raw-ASGI middleware** — inheritance was *not* used, because the receive stream must be drained and replayed (`18.2.12`) |
| 2 | Session and DB session resolved | `chat.py:116` `Depends(get_db)`; `:123` `_ensure_session` | **Dependency inversion** — the route never constructs a session (`18.3.5`) |
| 3 | Collaborators read off `app.state`, with a production fallback | `chat.py:122`, `:440-441` | **DI with defaults** — one client per process, built at `main.py:25` (`18.2.16`) |
| 4 | Idempotency key derived; audit row claimed; `IntegrityError` → poll | `chat.py:125-133` | **A database constraint enforces uniqueness** — insert-then-handle, never check-then-insert (`18.5.3`) |
| 5 | Rate limits enforced, per session *and* per IP | `security/rate_limit.py:29-41` | **Backpressure**, with `Retry-After` computed from the breached window (`18.5.6`) |
| 6 | Exact then semantic cache checked | `chat.py:160` → `cache/service.py:34` | **Cache-aside** through a `FullPipelineFn` thunk — an **interface without a class** (`18.2.15`) |
| 7 | Query classified: intent, entities, numeric requirement | `chat.py:176` → `query_analysis.py:282` | **A pure function** — no DB, no model, so it is unit-testable (`18.1.9`) |
| 8 | An enum drives the branch | `QueryIntent` (`query_analysis.py:31-42`) | **Enum over magic string** — a typo is impossible, `UNKNOWN` is an explicit member (`18.2.18`) |
| 9 | Pre-retrieval gate: external-fact question refused before spending anything | `chat.py:178` → `evidence_gate.py` | **A decision object, not a bool** — `EvidenceDecision` carries the reason (`18.2.4`) |
| 10 | Router picks the cheapest capable model; the choice is recorded | `chat.py:207` `resolve(Task.CHAT)`; `:208-227` `record_decision` | **Open/closed by data** — `min()` over `CATALOG` (`18.3.2`); **`@property`** `blended_cost` (`18.2.2`) |
| 11 | Conversation context loaded; older turns summarised if needed | `chat.py:225` → `conversation.py:23` | **The ISP violation** — it needs only `summarize` but its type demands `generate` too (`18.3.4`) |
| 12 | Retrieval: vector + lexical, both bounded by settings | `hybrid_search.py:24`, `:77` | **The data structure lives in the database** — HNSW, `SET LOCAL ef_search` (`18.4.7`) |
| 13 | Two ranked lists fused | `hybrid_search.py:126-136` | **A pure function**, O(Σ\|list\|), `defaultdict` accumulator (`18.4.6`, `18.4.4`) |
| 14 | Candidates merged and ordered | `:183-193`, `:195-202` | **Dict as merge index** (O(n·m)→O(n+m)); **three-level sort key** with a deterministic UUID tie-break (`18.4.5`) |
| 15 | Rerank — hosted or local, decided by config | `rerank.py:37-43` | **The Liskov strain** — two non-substitutable shapes, so the call site branches (`18.3.3`) |
| 16 | A protocol lets any provider answer | `generation/result.py:24-29`; `chat.py:292` | **Structural typing** — four implementations, one call site, no type test (`18.2.14`) |
| 17 | Post-retrieval gate: a numeric question with no number in evidence is refused | `chat.py:276` | **Fail before spending** — the expensive call is last (`18.5.7`) |
| 18 | Generation; provider failure caught | `chat.py:292`, `:294-311` | **Graceful degradation** — schema-stable no-answer, never cached (`18.5.10`) |
| 19 | Citations validated, numbers checked, grounding scored | `chat.py:312` `_present` | **Set intersection as a score** (`18.4.3`); and the O(S × \|source\|) smell at `guardrails.py:210` (`18.4.9`) |
| 20 | A value object carries the result | `generation/result.py:15-21` | **Object over tuple** — `.token_input` by name (`18.2.1`) |
| 21 | Only a grounded, cited answer is cached | `chat.py:320` `eligible = filter_status == "passed" and bool(citations)` | **Named boolean** — the caching policy is one readable line (`18.1.2`) |
| 22 | Cache written; hash normalised first | `cache/exact.py:31-38` | **Canonicalise before you hash** (`18.4.2`) |
| 23 | Audit row finalised with cost | `chat.py:347` → `core/cost.py:13` | **`Decimal \| None`, not `float`** — a missing price is not `$0` (`18.1.4`) |
| 24 | Every agent decision persisted along the way | `tracing.py:137-201` | **SAVEPOINT via `begin_nested()`** — a dropped audit row must not abort the transaction (`18.5.9`) |
| 25 | An error becomes an HTTP status | `core/errors.py:42-56` | **Polymorphism** — the handler reads `status_code` off whichever subclass arrived (`18.2.10`) |

**The three sentences to have ready.**

> "The shape of the request is *cheap deterministic work first, expensive provider calls last*. Query
> analysis is a pure function, the evidence gate can refuse before retrieval, and generation — the
> only slow, costly, non-deterministic step — happens after everything that might make it
> unnecessary."

> "Every seam that could need swapping is a `Protocol` with an injected default: the generation
> client, the embedding client, the reranker, the retrieval agent. That's why `test_chat.py:538` can
> run this entire path with no API keys and no network."

> "And the honest counter-point: all 25 of those hops live inside one 260-line function. The
> principles are applied *within* `chat()`, not *to* it — which is the first thing I'd refactor,
> continuing the extraction that's already started with the eight `_finalize_*` and `_claim_*`
> helpers."

---

# Part 7 — Practice

## 7.1 Retrieval-practice questions

**How to use these.** Read the question, answer *out loud*, then open the answer. Failing first is
the point — recognising an answer you have just read is not the same as producing it under pressure.

### Level 1 — variables, functions, purity

<details>
<summary><strong>Q1.1</strong> What is the difference between <code>x or default</code> and
<code>x if x is None else default</code>, and where does this repo get it right and wrong in adjacent
lines?</summary>

`or` uses the default for any *falsy* value — `0`, `""`, `[]`, `False` — not just for missing.
`hybrid_search.py:151` is correct: `settings.hybrid_search_enabled if hybrid_enabled is None else
hybrid_enabled` honours an explicit `False`. `:150` is latent: `top_k or settings.retrieval_top_k`
turns `top_k=0` into 20. No caller passes 0 today, so it is a bug class rather than a live bug.
(`18.1.7`)
</details>

<details>
<summary><strong>Q1.2</strong> Why does <code>compute_cost</code> return <code>None</code> rather
than <code>0</code>, and why <code>Decimal</code> rather than <code>float</code>?</summary>

`core/cost.py:13-25`. `None` because a missing price is not a free call — the docstring says a `0`
would let cost dashboards "silently treat unpriced usage as free". `Decimal` because binary floats
accumulate error on money; note the division at `:25` is by `Decimal("1000000")`. (`18.1.4`)
</details>

<details>
<summary><strong>Q1.3</strong> How do you test a function that depends on the current time,
without patching or sleeping?</summary>

Inject the clock. `scheduling/cache_scheduler.py:95 _seconds_until_next_run(cron, now=None)` with
`current = now or datetime.now(UTC)` at `:102`. Production passes nothing; a test pins `now` and
asserts an exact delay. Same trick applies to `os.environ`, and `18.3.5` argues
`model_router.resolve` should use it. (`18.1.11`)
</details>

<details>
<summary><strong>Q1.4</strong> Name a magic number in this codebase, say what it actually means, and
say where it belongs.</summary>

Three good answers: `guardrails.py:101`'s `4000` is the max chat message length — a product policy
with no setting. `:180`'s `0.15` is the lexical-grounding pass threshold — a *safety* knob, and
`settings.py:85-86` already has a `grounding_numeric_check_enabled` / `grounding_numeric_tolerance`
namespace it should join. And `chat.py:516`/`:529` (`range(40)`, `sleep(0.25)`) are a 10-second poll
budget you have to multiply to discover. (`18.1.2`)
</details>

<details>
<summary><strong>Q1.5</strong> Why is <code>field(default_factory=list)</code> used instead of
<code>= []</code>?</summary>

`cache/exact.py:28`. A mutable default is created once and shared by every instance, so one caller's
`append` leaks into the next. `default_factory` constructs a fresh list per instance. Also note
`slots=True` on that dataclass: a typo'd attribute raises instead of silently creating a new one.
(`18.1.8`)
</details>

<details>
<summary><strong>Q1.6</strong> Where does this repo have two sources of truth for one value, and
what specifically goes wrong?</summary>

`chunking.py:288-305` reads `CHUNK_SIZE_TOKENS`, `CHUNK_OVERLAP_RATIO`, `EMBEDDING_MODEL` and
`EMBEDDING_DIM` straight from `os.environ`, while `settings.py:30-31` already owns
`embedding_model` and `embedding_dim` with the same defaults. They agree only because the defaults
were copied correctly. `embedding_dim` must match the `VECTOR(1536)` column, so a divergence means
vectors written at one width and queried at another. (`18.1.13`)
</details>

### Level 2 — objects and interfaces

<details>
<summary><strong>Q2.1</strong> Why <code>Protocol</code> and not <code>ABC</code>? Give the one
example that settles it.</summary>

`sentence_transformers.CrossEncoder` is a third-party class that satisfies `Reranker`
(`rerank.py:16-20`) without knowing the protocol exists — an ABC would have forced an adapter for no
benefit. There are **zero** `ABC`s and zero `abstractmethod`s in `backend/app/`. The cost, stated
honestly: nothing fails at import time if a signature drifts, and CI runs no type checker.
(`18.2.14`)
</details>

<details>
<summary><strong>Q2.2</strong> Explain polymorphism using your own code — then defend the one
<code>isinstance</code> in it.</summary>

`core/errors.py:42-56 app_error_handler` renders any `AppError` subclass by reading `status_code`,
`code`, `message` — it never asks what it got, so a new `ConflictError` needs no handler change. The
`isinstance` at `:44` adds `Retry-After` for `RateLimitExceededError` only. With exactly one special
case that is three obvious lines; the textbook fix is a `response_headers()` method on the base, and
the second such case is when you do it. (`18.2.10`)
</details>

<details>
<summary><strong>Q2.3</strong> Where is inheritance used for code reuse rather than subtyping, and
how would you know?</summary>

`_HostedIngestionClient` (`ingestion_agent.py:175-210`) holds the tool-use ledger shared by the
Gemini and OpenAI planners — but it has **no `next_tool_uses`**, so it does not satisfy
`IngestionModelClient` (`:58-67`). The underscore says so. Composition — a `_ToolUseLedger`
collaborator instead of a parent — would remove the ambiguity structurally. (`18.2.13`)
</details>

<details>
<summary><strong>Q2.4</strong> Three middlewares do the same category of job. Why does one of them
inherit from nothing?</summary>

`InputValidationMiddleware` (`guardrails.py:62-97`) must measure the request body, which means
draining the receive stream — and having drained it, it has to **replay** it (`:78` collects
messages, `:95` builds the replay). `BaseHTTPMiddleware` hands you an assembled `Request` and cannot
do that. The cost: it buffers the whole body (up to 72 MB) in memory. (`18.2.12`)
</details>

<details>
<summary><strong>Q2.5</strong> Where do you break encapsulation, and what is the fix?</summary>

`_gemini_post_with_retry` is defined in `chunking.py:819` and imported by three other modules —
`gemini_client.py:101`, `judge_agent.py:102`, `ingestion_agent.py:224`. It is public API wearing a
private name. Fix: promote it to `providers/gemini_http.py::post_with_retry`, which is also where
jitter and a circuit breaker belong (`18.5.5`). (`18.2.7`)
</details>

### Level 3 — SOLID

<details>
<summary><strong>Q3.1</strong> Give the SRP violation in this codebase, with numbers, and the
refactor.</summary>

`chat.py:113-373 chat()` — ~260 lines, roughly twenty responsibilities, and **seven** commit points
across the request path (four in the body at `:130, 145, 157, 363`; three more in the `_finalize_*`
helpers at `:628, 666, 724`). `documents/routes.py:38-141` is the same shape and numbers its own jobs `# 1.`–`# 8.` in
comments. The refactor is not speculative: eight stages are *already* extracted as helpers
(`_lookup_cache:449`, `_ensure_session:460`, `_claim_audit_row:482`, `_wait_for_duplicate:515`,
`_finalize_cached_hit:599`, …), so it is continuing an existing pattern to a ~40-line orchestrator.
(`18.3.1`)
</details>

<details>
<summary><strong>Q3.2</strong> Your router's docstring claims adding a provider needs no call-site
changes. Is that true?</summary>

Half. *Routing* is genuinely closed — a provider is one `ModelOption` row in `CATALOG`
(`model_router.py:66-77`) and `resolve` is a `min()` over the table. *Instantiation* is not: four
if/elif dispatchers (`generation/client.py:54-68`, `chunking.py:337-347`,
`judge_agent.py:225-271`, `ingestion_agent.py:399-423`) plus two model-name-prefix helpers
(`client.py:44-51`, `chunking.py:308-314`). Fix: a `provider → factory` dict keyed on
`ModelOption.provider`. (`18.3.2`)
</details>

<details>
<summary><strong>Q3.3</strong> Give a Liskov violation that no type checker could catch.</summary>

`GeminiEmbeddingClient.embed_texts` matches `EmbeddingClient` exactly, and sleeps
`(len(window)/rpm)*60` seconds between batches (`chunking.py:196-199`) — roughly 34 s per batch
boundary at `embedding_batch_limit=40`, `embedding_requests_per_minute=70`. `HostedEmbeddingClient`
doesn't sleep; `DeterministicEmbeddingClient` is instant. Three implementations whose latency differs
by orders of magnitude, so one is not substitutable in a latency-sensitive path. Timing is part of a
contract. (`18.3.3`)
</details>

<details>
<summary><strong>Q3.4</strong> What is the cheapest SOLID fix available in this repo, and what does
it cost in production code?</summary>

Splitting `GenerationClient` (`generation/result.py:24-29`) into `Generator` and `Summarizer`.
`conversation.py:23` takes a `GenerationClient` (`:26`) and calls only `.summarize` (`:55`), so five
test doubles across four modules stub a `generate` or a `summarize` they never assert on — `test_chat.py:69`,
`test_guardrails.py:44`, `test_audit_trail.py:45`, `test_rag_system_integration.py:127` and `:144`.
Production cost: **zero**. With structural typing the real clients satisfy both protocols by already
having both methods. (`18.3.4`)
</details>

<details>
<summary><strong>Q3.5</strong> Name a function that looks pure and is not.</summary>

`model_router.resolve(task)` — `Task` in, `ModelOption | None` out, and it calls `os.getenv` at
`:124` and `:130`. Its answer depends on ambient process environment, so two identical calls can
differ and testing needs `monkeypatch.setenv`. Fix: `resolve(task, env: Mapping[str, str] =
os.environ)` — the clock-injection pattern applied to the environment. (`18.3.5`)
</details>

### Level 4 — data structures and Big-O

<details>
<summary><strong>Q4.1</strong> Work RRF by hand for vector <code>[A,B,C]</code>, lexical
<code>[C,A,D]</code>, k=2. Who wins and why?</summary>

A wins with 1/3 + 1/4 = 0.5833; C is second with 1/5 + 1/3 = 0.5333; then B (0.25), D (0.20).
**A wins because both searches liked it**, even though C topped the lexical list — which is the whole
design intent of hybrid retrieval, achieved by addition. And with the real `rrf_k = 60` the maximum
possible score is `2/61 ≈ 0.033`, documented at `retrieval/models.py:33-35` so nobody mistakes it for
a confidence. (`18.4.6`)
</details>

<details>
<summary><strong>Q4.2</strong> Explain all three levels of the retrieval sort key.</summary>

`hybrid_search.py:195-202`. `-(fused_score or 0.0)` — descending via negation. Then
`vector_distance if … is not None else float("inf")` — a missing distance sorts *last*, and `inf`
rather than `None` because `None < float` raises. Then `str(chunk_id)` — a deterministic tie-break,
without which two equally-scored candidates would be ordered by dict insertion, so **the same query
could return differently-ordered citations across runs**. (`18.4.5`)
</details>

<details>
<summary><strong>Q4.3</strong> Why is a hash not enough for a query cache?</summary>

Because a hash is exact and questions are not. `"What is the dose?"`, `"what is the dose"` and
`"What is the dose"` are three hashes and one question. `cache/exact.py:31-38` normalises first —
lowercase, collapse whitespace, strip trailing punctuation — and *then* hashes. Any hash used as an
equivalence key needs a canonical form defined first, and that canonical form **is** your definition
of "the same". (`18.4.2`)
</details>

<details>
<summary><strong>Q4.4</strong> Why not just <code>list(set(candidates))</code> to dedup retrieval
results?</summary>

Because order *is* the ranking — a set would destroy the whole point of retrieval. Hence the
`seen: set[UUID]` + list idiom at `orchestrator.py:140-148`, `response_presenter.py:167`,
`chat.py:829` and two more: a set for O(1) membership, a list for order. (`18.4.3`)
</details>

<details>
<summary><strong>Q4.5</strong> Do you have a tree or a graph in this codebase?</summary>

No — and say so. No hand-rolled tree, graph, linked list, queue or heap. The nearest analogues: the
Alembic `down_revision` chain is a singly-linked list; `Chunk.section_path` (`models.py:104`) is a
*materialised path* — a hierarchy flattened into a string, chosen because retrieval never walks the
tree, only filters and displays by path; and HNSW is a proximity graph owned by pgvector. For an
I/O-bound service, hand-written data structures would be a warning sign. (`18.4.10`)
</details>

### Level 5 — distributed systems

<details>
<summary><strong>Q5.1</strong> Is this a distributed system? Where does CAP bind?</summary>

No. One PostgreSQL store, strongly consistent, background ingestion in-process. In PACELC terms
PC/EC, trivially — nothing to trade. The claim worth making: **no dual-write inconsistency, because
there is only one store** — `chunks.embedding` and `chunks.content_tsv` are columns of the same row
and the `tsvector` is generated by Postgres (`models.py:125`), so they cannot disagree. SQS, Redis
and worker fleets are `[PROD]`, documented not built. (`18.5.2`)
</details>

<details>
<summary><strong>Q5.2</strong> How is idempotency enforced, and why not with an application
check?</summary>

A `UNIQUE` constraint on `query_audit_log.idempotency_key` (`models.py:274`, partial index
`:294-298`); `chat.py:125-133` inserts and catches `IntegrityError`. Check-then-insert has a race
between the check and the insert that no application code can close. The loser becomes a poller. And
uploads show the nuance: a *failed* prior ingest is deleted and retried (`documents/routes.py:109-112`), so
idempotency means the same end state — not always replaying a cached result. (`18.5.3`)
</details>

<details>
<summary><strong>Q5.3</strong> What does the loser of the duplicate-request race do, and what is
the non-obvious detail?</summary>

It polls — 40 × 0.25 s (`chat.py:515-534`) — and **closes its pooled connection between sleeps**
(`:519`, comment at `:525-527`). The pool is 10 + 20 overflow, so 30 pollers holding idle
connections would exhaust it and stall unrelated requests. After 10 s it returns `202` with
`Retry-After: 2` and `status: in_flight`, which is a protocol answer rather than a timeout. That is
the distinctive distributed bug: not wrong output, but a *resource held during a wait*. (`18.5.4`)
</details>

<details>
<summary><strong>Q5.4</strong> Critique your own retry policy.</summary>

Good: 7 attempts, capped exponential backoff (`min(delay*2, 60)`), honours `Retry-After`, retries
429/5xx **and** `httpx.TransportError`, raises immediately on other 4xx, and the ~122 s budget was
derived from the provider's per-minute quota rather than picked round
(`chunking.py:819-880`). Missing: **jitter** (deterministic 2/4/8/16/32/60 means batches retry in
unison against the quota they are waiting on); **a circuit breaker anywhere in the codebase**, so
retries amplify a real outage and every request pays the full 122 s independently; and only Gemini
retries at all — OpenAI and Anthropic have no wrapper, so behaviour depends on which key is
configured. (`18.5.5`)
</details>

<details>
<summary><strong>Q5.5</strong> Why is catching a Python exception not enough around a database
write?</summary>

Because in Postgres a failed statement aborts the **whole transaction**: the caller's next statement
raises `InFailedSQLTransactionError`, so a dropped audit row takes the real work with it.
`tracing.py:171` wraps the trace insert in `async with db.begin_nested()` — a SAVEPOINT — so the
failure rolls back alone. There is a regression test named after exactly that property,
`test_audit_trail.py:211`, which forces an FK violation and then asserts the session still works.
The stated priority: losing observability beats losing the answer. (`18.5.9`)
</details>

<details>
<summary><strong>Q5.6</strong> What happens with no API keys configured, and why is
<code>is_real_key</code> necessary?</summary>

The system degrades and **says so**: `current_status()` (`model_router.py:178-189`) returns a
four-way matrix and a plain-language notice written for someone who does not know what an embedding
is (`:156-157` says so explicitly). `is_real_key` (`:91-101`) exists because **a placeholder is
truthy** — without it, `.env.example`'s `your-api-key-here` selects a hosted client that fails every
call, which "reads as a broken system rather than an unconfigured one". Surfacing degradation is a
value judgement, not a technical requirement. (`18.5.10`)
</details>

<details>
<summary><strong>Q5.7</strong> What is your cache invalidation story, and where does it fail?</summary>

TTL on the exact tier (`exact_cache_ttl_seconds`), LRU-by-`last_used_at` on the semantic tier
(`hygiene.py:14-27`), and a sweep that removes entries whose source documents were **deleted**
(`:28-57`). It fails on **content change**: a corrected re-upload is a new `content_hash` and so a new
document, leaving cached answers citing the superseded one until TTL. In clinical guidance that is
the highest-severity failure mode in the design. Fix: a corpus-version token in the cache key — the
same change `06_…:88` identifies for multi-tenancy. Mitigations that do exist: the Sources list is
rebuilt from live chunk metadata on every hit, and refusals are never cached. (`18.5.8`)
</details>

<details>
<summary><strong>Q5.8</strong> Show a migration where a default was a bug.</summary>

`alembic/versions/0016_semantic_cache_model_no_default.py` — 21 lines of reasoning, one line of
change. `semantic_cache.embedding_model` shipped with `DEFAULT 'text-embedding-3-small'`, so any
INSERT omitting it silently labelled Gemini vectors as OpenAI's model — and the semantic cache would
then compare vectors across embedding spaces and serve a confident wrong answer with no error
anywhere. Dropping the default turns a silent mislabel into a NOT NULL violation. Turning silent
wrongness into loud failure is the instinct to be judged on. (`18.5.12`)
</details>

## 7.2 Code hunts

Do these with the repo open. Each answer is verified; if yours differs, the code moved and you should
trust the code.

<details>
<summary><strong>Hunt 1.</strong> Name every implementer of <code>GenerationClient</code>, including
test doubles. How many?</summary>

**Eight.** Four production —
`GeminiGenerationClient` (`generation/gemini_client.py:35`),
`OpenAIGenerationClient` (`generation/openai_client.py:28`),
`AnthropicGenerationClient` (`generation/anthropic_client.py:42`),
`DeterministicGenerationClient` (`generation/client.py:105`).
Four in tests —
`FakeGenerationClient` (`tests/test_chat.py:46`),
`FakeGenerationClient` (`tests/test_guardrails.py:33`),
`CountingGenerationClient` (`tests/test_rag_system_integration.py:114`),
`ScriptedGenerationClient` (`tests/test_rag_system_integration.py:132`).

**The detail worth spotting:** `CountingGenerationClient` *subclasses*
`DeterministicGenerationClient` rather than duck-typing the protocol — the one test double in the
repo that uses inheritance, because it wants the real deterministic behaviour plus a counter.
</details>

<details>
<summary><strong>Hunt 2.</strong> Find three magic numbers in <code>guardrails.py</code> and say
which <code>settings.py</code> field each belongs in.</summary>

- `:101` — `if len(message) > 4000`. A product policy. Belongs as a new
  `max_chat_message_chars: int = 4000`; note `settings.py:67-68` already owns `max_pdf_size_mb` and
  `max_pdf_pages`, so there is an existing limits namespace.
- `:180` — `>= 0.15`, the lexical-grounding pass threshold. **The urgent one**, because it changes
  refusal behaviour. `settings.py:85-86` already has `grounding_numeric_check_enabled` and
  `grounding_numeric_tolerance`, so it belongs as `grounding_lexical_overlap_threshold`.
- `:116` — `for pattern in SANITIZE_PATTERNS[2:]`. **The nastiest of the three**, and arguably worse
  than a threshold: the `2` skips the first two patterns of the tuple at `:42-44`, because those two
  are HTML-escaped by the `replacements` dict at `:110-115` instead. It is a **positional coupling
  across 74 lines** — insert one pattern at the top of `SANITIZE_PATTERNS` and the escaping silently
  breaks with no test failure. Fix: split the tuple into two named tuples (`ESCAPED_PATTERNS`,
  `NEUTRALIZED_PATTERNS`) so no slice index is needed.
</details>

<details>
<summary><strong>Hunt 3.</strong> Find the one genuinely recursive function in the backend and say
what happens if input nesting is unbounded.</summary>

`_redact` at `tracing.py:115-126`. It bounds **width** — strings to 240 characters, lists and tuples
to 20 items — and converts Pydantic models via `model_dump()` before re-walking, so an ORM object
cannot leak a whole row into the audit log. It does **not** bound **depth**: ~1,000 levels of nesting
raises `RecursionError`. That matters more than it looks, because `_redact` runs inside `traced`'s
`finally` (`tracing.py:44`) — so it can raise *while another exception is in flight*, in the code path
whose entire job is not to break the request. Not reachable from user input today (payloads are
internal tool arguments). Fix: `def _redact(value, depth: int = 0)`, returning `"<max-depth>"` past
~10.
</details>

<details>
<summary><strong>Hunt 4.</strong> Find the N+1 query. Then find the batched pattern already in the
repo that fixes it.</summary>

The N+1 is `retrieval_agent.py:440-450`: `for candidate in reranked.candidates:` awaiting
`fetch_page_image_fn` once per candidate — 5 sequential round-trips at `rerank_top_n = 5`, each also
writing a trace row.

The fix is already written elsewhere: `chat.py:823-827` fetches citation metadata for *all* chunk ids
in one query using `.bindparams(bindparam("chunk_ids", expanding=True))` at `:825`, then builds
`by_id = {row["chunk_id"]: row for row in rows}` at `:827` and loops over lookups. Copy that. (The
weaker alternative is `asyncio.gather` over the existing per-candidate calls — one round-trip of
latency instead of five, but still five queries.)
</details>

<details>
<summary><strong>Hunt 5.</strong> Find the only place a protocol is abandoned rather than
implemented.</summary>

`rerank.py:22`. `HostedRerankFn = Callable[[str, list[RetrievalCandidate], int], RerankResult]` has a
completely different shape from `Reranker` (`:16-20`, `predict(pairs) -> Sequence[float]`), so
`rerank()` cannot substitute one for the other and branches instead at `:37-43` — including a
`RuntimeError` when `RERANK_PROVIDER` is set but no hosted function was injected. Fix: define the
seam where both paths actually agree — query + candidates → `RerankResult` — and make the local
cross-encoder an implementation of *that*, demoting `predict` to an internal detail.
</details>

<details>
<summary><strong>Hunt 6.</strong> Find a comment that documents a bug someone actually hit in
production, and explain it.</summary>

Several. The three strongest:
- `guardrails.py:228-236` — a 500 rendered *outside* `CORSMiddleware` makes the browser report a
  phantom "No 'Access-Control-Allow-Origin' header", sending the debugger after a CORS
  misconfiguration that does not exist. Hence `UnhandledErrorMiddleware` catching *inside* CORS. The
  reasoning is repeated at the wiring site, `main.py:36-39`.
- `rate_limit.py:36-38` — `Retry-After` for an IP breach used to be computed from the *session's*
  window, so a fresh session on a saturated IP had no session rows and got told to wait the full
  window instead of the true remainder.
- `tracing.py:159-166` — concurrent ingestion deadlocks an `agent_trace_log` insert; catching the
  Python exception left the outer transaction aborted, so a dropped audit row killed the ingestion.
  Hence `begin_nested()`.
</details>

<details>
<summary><strong>Hunt 7.</strong> Count the <code>db.commit()</code> calls in
<code>chat()</code> and say what that tells you.</summary>

**Four in `chat()`'s own body** — `:130` (claim the audit row), `:145` and `:157` (validation and
rate-limit failure paths), `:363` (the success path) — plus three more in the `_finalize_*` helpers it
returns through (`:628, 666, 724`), so **seven across the request path**. Every exit commits. It tells
you transaction boundaries are a property of a 260-line function rather than of a design — each stage commits so the next one starts clean, which is *why* the function resists being
split naively: extracting a stage means deciding who owns its commit. That is the real work in the
`18.3.1` refactor, and it is the honest answer to "why hasn't it been done yet".
</details>

<details>
<summary><strong>Hunt 8.</strong> Find a set that is iterated, and say why that is a latent
hazard.</summary>

`REQUEST_METRICS` at `scheduling/anomaly.py:22-28` is a set literal, iterated at `:156`. Python
makes no promise about set iteration order. Harmless today — each metric is evaluated independently
— but the day evaluation becomes order-dependent (a shared budget, a first-wins flag), the bug is
nondeterministic and nearly untestable. If order ever matters, it must be a tuple.
</details>

## 7.3 The 7-day study schedule

Each day: **new material**, then **spaced review** of an earlier day. The review is not optional —
it is the part that makes day 7 possible.

| Day | New (≈60–75 min) | Spaced review (≈15 min) | You can now… |
|---|---|---|---|
| **1** | `18.0` + Part 1 (`18.1.1`–`18.1.14`) | — | Open `settings.py`, `cost.py`, `hybrid_search.py:150-151` and narrate them |
| **2** | Part 2 up to `18.2.13` | Q1.1, Q1.3, Q1.6 | Name every protocol and say why not ABCs |
| **3** | Part 2 rest (`18.2.14`–`18.2.19`) | **Day 1 checklist `18.1.14`** — all 7 rows out loud | Draw the `GenerationClient` implementer table from memory |
| **4** | Part 3 (SOLID), all of it | Q2.1, Q2.3, Q2.5 | Give a clean *and* strained specimen for each of the five |
| **5** | Part 4 (Big-O) | **Day 2–3 checklist `18.2.19`**; re-work RRF by hand | Explain the three-level sort key and find the N+1 unaided |
| **6** | Part 5 (distributed) | **Day 4: the `18.3.7` scorecard** — five rows, grades and fixes | Say what this system *is* without over-claiming |
| **7** | Part 6 synthesis, then all of Part 7 | **Days 5–6 checklists `18.4.11`, `18.5.13`** | Walk the 25 hops and survive interruptions |

**If you only have one day** (four hours, in this order):

1. `18.0.4` — the metaphor map, so your analogies do not collide with `06`. *(5 min)*
2. `18.3.7` — the SOLID scorecard. Five rows, memorised. *(30 min)*
3. `18.6` — the 25-hop synthesis table, plus the three closing sentences verbatim. *(45 min)*
4. `18.7.4` — the flashcard table, cover the right column, work down it. *(60 min)*
5. `18.5.13` + `18.4.11` — the two checklists, out loud. *(40 min)*
6. `18.7.5` — the five things never to say. *(10 min)*
7. Then, with the repo open: Hunts 1, 3 and 4. *(50 min)*

**If you have one hour:** `18.3.7`, `18.7.4`, `18.7.5`, and the three sentences at the end of
`18.6`.

## 7.4 Flashcard appendix

Cover the right-hand column. Say the answer out loud, then check. Every row is a concept → code →
sentence triple.

| Concept | One-line definition | Repo anchor | Say this |
|---|---|---|---|
| Variable | A name bound to a value | `settings.py:26-45` | "Every retrieval tunable is a named typed field in one file" |
| Magic number | An unexplained literal in logic | `guardrails.py:180` (`0.15`) | "A safety threshold that should be a setting" |
| Constant | A developer invariant, not an operator dial | `chunk_strategy.py:42-49` | "Value in one line, reason in three" |
| Function signature | The public contract | `cost.py:13` | "`Decimal \| None` — a missing price isn't `$0`" |
| Type hints | Checkable documentation | `tracing.py:22` | "Generic decorator preserves the wrapped return type" |
| Keyword-only args | `*` forbids positional | `chat.py:678-692` | "Six same-typed trailing args would be a bug generator" |
| `or` vs `is None` | `or` treats `0`/`""`/`False` as absent | `hybrid_search.py:150` vs `:151` | "Boolean right, integer latent — one line apart" |
| Mutable default | Shared across instances | `cache/exact.py:28` | "`default_factory=list`, never `= []`" |
| Pure function | Output depends only on inputs | `query_analysis.py:282` | "Pure, so intent classification tests without Postgres" |
| Impure function | Has side effects | `cache/exact.py:65-98` | "Guards on `eligible` rather than making callers decide" |
| Clock injection | Pass `now` as a parameter | `cache_scheduler.py:95` | "Tests pin the time; nothing sleeps or patches" |
| Module global | Process-lifetime shared state | `rerank.py:25` | "Lazy singleton — and the reason the injection seam exists" |
| Config drift | Two readers of one value | `chunking.py:288-305` vs `settings.py:30-31` | "Same defaults today; a divergence writes wrong-width vectors" |
| Object | Related data under one name | `generation/result.py:15-21` | "Five fields, no methods — `.token_input` by name" |
| `@property` | Derived value, can't go stale | `model_router.py:55-61` | "Input weighted ×4 because prompts are long, answers short" |
| Value object | Domain vocabulary, immutable | `chunk_strategy.py:52-97` | "`ChunkPlan` persists the *reason*, so reviewers can ask why" |
| Decision object | Outcome + reason, not a bool | `evidence_gate.py:43-52` | "Seven refusal reasons as a `Literal`, written to the trace" |
| Dataclass vs Pydantic | Validate at trust boundaries | `ModelOption` vs `RetrievalCandidate` | "Pydantic for database rows; 11 optional fields is the smell" |
| Encapsulation | Internals stay internal | `_gemini_post_with_retry` × 3 imports | "Public API wearing a private name" |
| Inheritance (attributes) | Override only what differs | `errors.py:11-30` | "Two attributes each; the handler needs no change" |
| `super().__init__` | Build the parent first | `errors.py:33-39` | "429 needs `retry_after` for the header" |
| Polymorphism | One call site, many types | `errors.py:42-56` | "Reads `status_code` off whatever arrived" |
| `isinstance` smell | Unexpressed polymorphism | `errors.py:44` | "One case is pragmatism; the second is a refactor" |
| Framework inheritance | Template method | `guardrails.py:227-252` | "500 must render *inside* CORS or the browser lies" |
| Reuse ≠ is-a | Mixin, not a type | `ingestion_agent.py:175-210` | "No `next_tool_uses`, so it fails its own protocol" |
| Protocol | Structural typing | six protocols, zero ABCs | "`CrossEncoder` satisfies it without knowing it exists" |
| Function-typed interface | One-capability contract | `cache/service.py:31` | "A thunk — so cache imports nothing from generation" |
| Composition | Has-a, injected | `retrieval_agent.py:34-44` | "Four collaborators, defaulting to the real ones" |
| Decorator | Wrap without editing | `rerank.py:28-29` | "Tracing in a `finally`, so failures are recorded" |
| Enum | Closed set as a type | `QueryIntent` (`query_analysis.py:31-42`) | "`UNKNOWN` is an explicit member, not a `None`" |
| **SRP** | One reason to change | `query_analysis.py:10-20` / `chat.py:113-373` | "Pure classifier split from the DB lookup, and the docstring says why" |
| **OCP** | Extend without editing | `CATALOG` / four dispatchers | "Routing is closed; instantiation isn't" |
| **LSP** | Substitutable in behaviour | `chunking.py:196-199` | "Same signature, sleeps 34 seconds — timing is part of a contract" |
| **ISP** | Narrow interfaces | `GenerationClient` bundles two | "Splitting it costs nothing in production" |
| **DIP** | Depend on abstractions | `Depends(get_db)` / `resolve`'s `os.getenv` | "A function that looks pure reads ambient environment" |
| Big-O | How cost grows with n | the table in `18.4.1` | "Name `n` first — it's different per layer" |
| Hashing | Deterministic identity | `documents/routes.py:92` → `models.py:78` | "Uniqueness enforced by the column, not a query" |
| Canonicalise then hash | Define "the same" first | `cache/exact.py:31-38` | "Three spellings, one question" |
| HMAC vs hash | Keyed = authenticity | `security/auth.py:71`, `:48` | "`compare_digest`, because `==` leaks timing" |
| Set | O(1) membership, no order | `generation/client.py:164-165` | "Relevance *is* a set intersection size" |
| Ordered dedup | Set for tests, list for order | `orchestrator.py:140-148` | "Order is the ranking; `list(set(...))` destroys it" |
| Dict as index | O(n·m) → O(n+m) | `hybrid_search.py:183-193` | "One pass merges both result lists" |
| Batching | One query, one call | `chunking.py:213-278` | "N embeddings become one, and it logs the saving" |
| Sort key | Tuple, negate to descend | `hybrid_search.py:195-202` | "UUID tie-break, or citations reorder between runs" |
| RRF | `1/(k+rank)`, summed | `hybrid_search.py:126-136` | "Both lists liking it beats one loving it; max is 2/61" |
| HNSW | Proximity graph in Postgres | `models.py:124`, `hybrid_search.py:39` | "`SET LOCAL`, so tuning can't leak across a pooled connection" |
| Recursion | Self-call on a smaller piece | `tracing.py:115-126` | "Width bounded, depth not — and it runs in a `finally`" |
| N+1 | One query per item | `retrieval_agent.py:440-450` | "Five round-trips where the batched pattern at `chat.py:825` does one" |
| Fallacies | 8 false network assumptions | `chunking.py:836-843` | "'The network is reliable' is the one we paid for" |
| CAP / PACELC | Partition forces a choice | single store | "PC/EC by having nothing to trade" |
| Idempotency | Twice = once | `chat.py:125-133` | "Insert and catch `IntegrityError`; never check-then-insert" |
| Leader election | Exactly one runs the job | `singleton.py:32-68` | "Non-blocking `pg_try_advisory_lock`, unlocked in `finally`" |
| Connection hygiene | Don't hold what you're not using | `chat.py:519,525-528` | "30 pollers would exhaust a 10+20 pool" |
| Backoff | Wait longer each attempt | `chunking.py:819-880` | "Budget derived from the provider's per-minute window" |
| Jitter | Randomise the wait | **absent** | "Deterministic backoff means batches retry in unison" |
| Circuit breaker | Fail fast when it's down | **absent everywhere** | "Retries without a breaker amplify an outage" |
| Rate limiting | Two independent windows | `rate_limit.py:29-41` | "Per-IP too, or you evade by minting sessions" |
| `Retry-After` | From the breached window | `rate_limit.py:99-116` | "The wrong window is worse than no header" |
| Deadline | A budget for the whole request | **absent on `/chat`** | "`time.monotonic()` is captured but only reported" |
| Cache-aside | Compute on miss, write back | `cache/service.py:34` | "Two tiers: exact hash, then semantic" |
| Invalidation | Knowing when it's wrong | `hygiene.py:28-57` | "Deletion handled; content change isn't" |
| SAVEPOINT | Scope a partial failure | `tracing.py:171` | "A failed statement aborts the whole transaction" |
| Degradation | Reduced capability, disclosed | `model_router.py:178-189` | "Four-way matrix, plain-language notice, named remedy" |
| Health check | Verify real dependencies | `home/routes.py:78-89` | "Real `SELECT 1`; but no liveness/readiness split" |
| Migration | Reviewable schema change | `0016` | "A `DEFAULT` was the bug; the fix makes it loud" |
| Materialised path | Hierarchy as a string | `models.py:104` | "Cheap ancestry, expensive restructuring — right for read-heavy" |

## 7.5 The five things to never say

Each of these is technically arguable and reliably lands badly.

1. **"We follow SOLID."** Say which principle, at which `file:line`, and where you break it. The
   scorecard in `18.3.7` exists so you can be specific in one breath.
2. **"It's a distributed system."** It is one Postgres store with in-process background work. The
   distributed shape is `[PROD]`, documented in `DEPLOYMENT.md` and not built. Over-claiming here is
   the fastest way to lose a systems interviewer.
3. **"It can't hallucinate."** It can. Citations and numbers are *validated deterministically* and
   unsupported answers are converted to a refusal — that is a much stronger claim because it is
   true, and it is the claim the repo's own docs make.
4. **"That's just a prototype thing."** Every gap in this guide has a named fix and a reason it was
   deferred. "No circuit breaker, and here's what it would cost me" is ownership; "it's only a
   prototype" is a shrug.
5. **"It's HIPAA compliant."** Never. Not claimed anywhere in the repo, and `10` sets out the
   health-data risks honestly instead.

**And the one thing to always do:** when you name a principle, name a `file:line` in the same
sentence. That single habit is the difference between someone who has read about software
engineering and someone who has done it.
