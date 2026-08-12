# 06 — Citation & Numeric Safety

**Analogy (12-year-old).** The writer is allowed to scribble little footnote numbers like "[card 2]" but is
**not** allowed to write the Sources page. The librarian reads the writer's footnotes, throws away any that
point to a card that doesn't exist, renumbers the rest neatly, turns them into tiny superscript numbers, and
builds the Sources page *from the library catalogue* — never from anything the writer claimed. And before
showing you a dose, the librarian checks the exact number actually appears on a real card.

**The one sentence that matters:** *the model proposes `[cite:n]` markers; the application validates and
renders them.* Filenames, page numbers, and the reference list are built from database metadata, never from
model prose.

---

## 1. The types (`app/chat/response_presenter.py`)

| Symbol | Lines | Role |
| --- | --- | --- |
| `CitationCandidate` | 125-145 | one retrieved chunk offered as a citable source; `reference_line()` renders Chicago style **from chunk metadata only** |
| `PresentedAnswer` | 148-161 | model answer converted to display_text + plain_text + validated citations + dropped_markers; `has_support` = has citations |
| `build_citation_candidates` | 164-184 | enumerate retrieved chunks as sources numbered from 1 (dedup by chunk_id) |
| `present_answer` | 187-243 | the whole validation/rendering pipeline |
| marker regexes | 55-59 | `_MARKER_RUN`, `_MARKER_ID`, `_MARKER_BEFORE_PUNCTUATION` |
| opening strippers | 63-78 | `_FILENAME_OPENING`, `_PREAMBLE_OPENING`, `_NAME_DELIMITER_OPENING` |
| `_INTERNAL_DETAIL` | 101-105 | drops sentences leaking `chunk id`, `reranker`, `hnsw`, `rrf`, … |
| `_NO_ANSWER_SIGNALS` | 108-122 | phrases meaning "corpus doesn't support this" |
| superscript map | 52 | `0-9 → ⁰-⁹` |

## 2. `present_answer` step by step (the mechanism)

> **File:** `app/chat/response_presenter.py` **Lines:** 187-243 **Symbol:** `present_answer`

1. **Move markers to sentence end** (`:194-197`): `_MARKER_BEFORE_PUNCTUATION` rewrites `5 ml [cite:1].` →
   `5 ml.[cite:1]` so later sentence splitting is reliable.
2. **Strip source-name openings** (`:198`, `strip_leading_source_prefix`): removes `guidance.pdf:` /
   `Based on X,` (peels up to 3 layered openings, only for names that match real sources).
3. **Strip internal-detail sentences** (`:199`): whole sentences mentioning retrieval internals are deleted.
4. **Collapse repeated sentences** (`:200`).
5. **Build `plain_text`** (`:202`): markers removed, whitespace normalized — this is what grounding checks run on.
6. **No-answer detection** (`:203-208`): if `is_no_answer(plain_text)` → return the canonical `NO_ANSWER_MESSAGE`.
7. **Validate + renumber markers** (`:210-218`): for each `[cite:raw_id]`, if `raw_id` is **not** in
   `by_number` (the real candidates), record it in `dropped`; otherwise assign the next compact number.
8. **Render superscripts** (`:220-222`): valid markers become sorted superscript digits; invalid marker runs
   render to `""` (dropped).
9. **Build citations from candidate metadata** (`:224-236`): each surviving citation copies chunk_id,
   document_id, title, filename, page, section, snippet **from the candidate**, not from model text.

## 3. Trace: `"Give 5 ml [cite:2]. An invented claim [cite:99]."`

Assume backend supplied 3 candidates (numbers 1,2,3), candidate 2 = chunk from `oral_rehydration.pdf` p.4.

| # | Stage | Result |
| --- | --- | --- |
| 1 | Candidate map | `by_number = {1,2,3}` |
| 2 | Raw markers found (`_MARKER_ID`) | `[2, 99]` |
| 3 | Marker→punctuation normalization | `Give 5 ml.[cite:2] An invented claim.[cite:99]` |
| 4 | Valid / invalid | `2` valid → renumber `{2:1}`; `99` invalid → `dropped=[99]` |
| 5 | Superscript render | `[cite:2]`→`¹`; `[cite:99]`→`""` |
| 6 | **display_text** | `Give 5 ml.¹ An invented claim.` |
| 7 | **plain_text** | `Give 5 ml. An invented claim.` |
| 8 | **citations** | `[{number:1, chunk_id:…, document_title:"Oral Rehydration", page_number:4}]` |
| 9 | **Sources** (`reference_line`) | `1. Oral Rehydration, p. 4.` (from metadata) |
| 10 | **dropped_markers** | `[99]` |

Then `_present` (`chat.py:376-406`) runs `filter_output` on `plain_text`. If "5 ml" is in the cited source
and lexical overlap ≥ 0.15, it passes; `has_support` is true (one citation), so the grounded display_text is
returned. If "An invented claim" had made the whole answer fall below lexical overlap, `filter_output` would
replace it with `SAFE_FALLBACK_MESSAGE`.

**Proven properties:**
- Filenames/pages are **not** trusted from prose — `reference_line` reads `document_title`/`page_number` off
  the `CitationCandidate` (`:138-145`), which came from `build_citation_candidates` reading the chunk row.
- Invalid marker ids (`99`) are **removed**, and remaining markers are **renumbered** so the Sources list
  never has a gap.
- User-facing text never exposes retrieval internals (`_strip_internal_details`, `_INTERNAL_DETAIL`).
- An answer whose citations don't survive → `require_sentence_citations` converts it to the no-answer
  (`chat.py:397-398`).

**TESTED:** `test_response_presenter.py` (217 lines) covers marker validation, dropping, renumbering,
superscripts, prefix stripping, no-answer detection. **RUNTIME-VERIFIED** in this audit (43 pure-logic tests
incl. this file passed; see `10_…`).

## 4. Numeric grounding

> **File:** `app/security/numeric_grounding.py` **Lines:** 55-107 **Symbols:** `extract_quantities`, `numeric_claims_supported`, `_same_quantity`

- **Extraction** (`_CLAIM_RE`, `:16`): `(number)(unit)` pairs — number `\d+(\.\d+)?(\s*/\s*\d+)?` (supports
  decimals and fractions like `1/2`), unit from a fixed vocabulary (`mg`, `ml`, `mg/kg`, `IU`, `tablets`,
  `%`, `/min`, time units, `z-score`, …).
- **Normalization** (`_UNIT_CANON`, `:17-45`): `hrs→hours`, `tabs→tablet`, `grams→g`, `µg→mcg`, etc.
- **Support test** (`numeric_claims_supported`, `:71-84`): every quantity in the answer must match some
  quantity in the source texts. `_same_quantity` (`:101-107`) requires **same canonical unit** and, at
  `tol = 0.0` (`settings.grounding_numeric_tolerance`), **exact value** (`|a-b| < 1e-9`).

### Trace: evidence says "5 ml", model says "10 ml"
`extract_quantities(answer) = [10 ml]`; `source_quantities = [5 ml]`. `_same_quantity(10 ml, 5 ml, 0)` → same
unit but `|10-5| ≥ 1e-9` → **False**. `numeric_claims_supported → (False, ["10 ml"])`. Inside
`deterministic_grounding_check` (`guardrails.py:156-166`) → `reason="numeric_grounding_fail"` →
`filter_output` returns `SAFE_FALLBACK_MESSAGE`, `status="filtered"` → `_present` returns the fallback,
`grounded=False`, **no citations**, and `chat.py:320` marks it **not cacheable**.

### Trace: evidence says "5 ml", model says "5 ml"
`_same_quantity(5 ml, 5 ml, 0)` → True → `numeric_claims_supported → (True, [])` → passes numeric; if lexical
overlap ≥ 0.15 and citations survive, the grounded answer is shown and is cache-eligible.

**Known blind spots (LIMITATION, state them proactively):**
- **Derived arithmetic is not supported.** "5 ml/kg × 12 kg = 60 ml" — if "60 ml" isn't verbatim in a source,
  it's rejected even though the math is correct. The guard checks *copied* numbers, not *computed* ones.
- **Unit conversion is not performed** (mg↔g etc. beyond the canonical map's aliasing).
- **Only quantities with a recognized unit** are checked; a bare integer with no unit is ignored (by design,
  to avoid false positives — `test_numeric_grounding.py::bare-int ignore`).
- **Tolerance 0.0 by policy** — safe for dosing, but brittle to legitimate rounding differences.

**TESTED:** `test_numeric_grounding.py` (supported/wrong dose, fraction normalization, bare-int ignore,
fabricated-dose filtered before send). **RUNTIME-VERIFIED** in this audit.

---

## 5. Capability table — citation validation

| Field | Content |
| --- | --- |
| Abstract capability | Convert model `[cite:n]` markers into validated, renumbered, superscript citations with a DB-built Sources list |
| 12-yr-old analogy | Writer scribbles footnote numbers; librarian builds the real Sources page from the catalogue |
| Implementation status | **IMPLEMENTED / TESTED / RUNTIME-VERIFIED** |
| Entry point | `_present` (`chat.py:376`) → `present_answer` (`response_presenter.py:187`) |
| Exact source | `response_presenter.py:164-243`; numeric `numeric_grounding.py:71-107` |
| Primary symbols | `build_citation_candidates`, `present_answer`, `CitationCandidate.reference_line`, `numeric_claims_supported` |
| Upstream caller | `chat.py` after generation |
| Downstream calls | `filter_output` (grounding/PII/leak) |
| Input | raw model answer + `list[RetrievalCandidate]` |
| Output | `(display_text, citations[], filter_status, filter_reason, grounded)` |
| Algorithm | move markers → strip openings/internals → validate ids → renumber → superscripts → build Sources from metadata; numeric exact-match |
| DB effects | none in presenter (reads happen upstream); cache-write decision downstream |
| External effects | none (fully deterministic) |
| Failure behavior | invalid markers dropped; unsupported numbers → SAFE_FALLBACK; no surviving citation → NO_ANSWER |
| Security relevance | **primary anti-fabrication boundary** — model can't invent sources/pages/numbers |
| Performance relevance | pure CPU regex; negligible |
| Test evidence | `test_response_presenter.py`, `test_numeric_grounding.py`, citation contract in `test_rag_system_integration.py` |
| Trade-off | strict exactness can reject correct-but-derived numbers (documented blind spot) |
| Production progression | add safe unit-conversion + audited arithmetic checker; expand unit vocabulary |
| Interview explanation | "The model only proposes markers. The app validates each against real candidates, drops invented ones, renumbers, renders superscripts, and builds Sources from database metadata. Numbers must appear verbatim in the cited source or the answer is downgraded to a safe no-answer." |
