---
name: crap-complexity-audit
description: This skill should be used when the user asks to "calculate CRAP score", "audit untested complexity", "combine coverage and cyclomatic complexity", "rank risky functions", "reduce CRAP below six", "find complex untested code", or create a complexity quality gate.
---

# CRAP Complexity Audit

Measure function-level change risk by combining cyclomatic complexity with test coverage. Produce a ranked audit and a remediation sequence; do not edit source code.

## Canonical formula

For function or method `m`:

```text
CRAP(m) = CC(m)^2 × (1 - coverage(m)/100)^3 + CC(m)
```

Require `coverage(m)` and `CC(m)` to refer to the same function. Reject repository-wide or file-wide coverage as a canonical function CRAP input unless the user explicitly accepts an approximation.

## Policy bands

Use repository policy when present. Otherwise report both defaults:

- **Target:** score `<= 6`, reflecting the strict Robert-inspired working target in the supplied interview.
- **Warning:** score `> 6 and <= 30`.
- **Critical:** score `> 30`, the historical high-risk threshold commonly associated with the metric.

Do not present either threshold as a universal law.

## Workflow

### 1. Establish a clean baseline

Run the existing test suite before collecting coverage. Record failures, skipped tests, flaky tests, and environment constraints. Do not attribute baseline failures to the audit.

### 2. Select compatible measurements

Discover existing complexity and coverage tools. Prefer function-level machine-readable output.

Read `references/language-adapters.md` for ecosystem options. Use Lizard only when its language support and parser limitations are acceptable.

Capture for each function:

- Stable symbol identifier
- File and start line
- Cyclomatic complexity
- Coverage percentage
- Coverage type: line, statement, branch, or estimated
- Tool and version

### 3. Validate input quality

Before calculation:

- Confirm coverage range is 0–100.
- Confirm complexity is at least 1.
- Match overloaded or nested symbols using file and line, not name alone.
- Exclude generated and vendored code by policy.
- Label partial test runs.
- Reject estimated coverage unless explicitly requested.

### 4. Calculate deterministically

Normalize records to `references/crap-input-schema.md` and run:

```bash
python "$CLAUDE_SKILL_DIR/scripts/calculate_crap.py" metrics.json \
  --format markdown \
  --target 6 \
  --critical 30
```

Use `--output report.md` to save output when requested.

Never calculate scores mentally for a large inventory when the script is available.

### 5. Interpret the score

For every high score determine whether the dominant cause is:

- High complexity with adequate coverage
- Low coverage with moderate complexity
- Both high complexity and low coverage
- Invalid or imprecise measurement

Do not recommend refactoring based on score alone. Inspect the function and its tests.

### 6. Apply the remediation decision order

Recommend:

1. Add characterization or behavior tests when important paths are not protected.
2. Re-run coverage and CRAP.
3. Split or reorganize the function when the score remains above policy.
4. Re-run tests, coverage, complexity, and CRAP.
5. Add a justified exception when irreducible complexity remains.

Do not game the score with tests that execute lines without meaningful assertions.

### 7. Produce the report

Use `templates/crap-audit-report.md` and include:

- Baseline test status
- Toolchain and coverage type
- Ranked functions
- Cause classification
- Recommended next action
- Measurement confidence
- Functions excluded and why

## Guardrails

- Do not edit code or tests.
- Do not mix coverage from one revision with complexity from another.
- Do not merge multiple functions into a file-level average.
- Do not claim 100% coverage proves correctness.
- Do not use CRAP as an employee-performance metric.
- Do not lower complexity by obscuring branches through metaprogramming or boolean algebra.
- Do not split functions merely to manipulate the number while preserving the same cognitive burden.

## Completion criteria

Complete the audit only after:

- Running or documenting the baseline test status
- Validating function-level input alignment
- Producing deterministic scores
- Classifying the dominant risk cause
- Ordering remediation by test protection before refactoring
- Reporting target, critical threshold, and policy source separately

## Resources

- `references/crap-metric.md` — Formula, interpretation, examples, and limitations
- `references/crap-input-schema.md` — Normalized JSON/CSV input contract
- `references/language-adapters.md` — Tool adapters by ecosystem
- `scripts/calculate_crap.py` — Deterministic CRAP calculator and report generator
- `templates/crap-audit-report.md` — Audit output format
